"""Pruebas de integración clínica y lógica para el Caso 2 (issue #21)."""

from pathlib import Path

import pytest

from app.motor import Motor

PROLOG = Path(__file__).resolve().parent.parent / "prolog"


@pytest.fixture(scope="module")
def motor():
    if not all((PROLOG / f).is_file() for f in ("reglas.pl", "medicamentos.pl", "caso2.pl")):
        pytest.skip("Faltan archivos base en prolog/ para probar caso2.pl")
    m = Motor()
    m.cargar()
    return m


def revelar_todo_caso2(motor):
    ids = []
    for hecho, args in (
        ("declaracion", "_, _, _, _"),
        ("evidencia", "_, _, _, _"),
        ("antecedente", "_, _, _"),
    ):
        filas = motor.consultar(f"{hecho}(caso2, Id, {args})")
        ids.extend(f["Id"] for f in filas)
    for id_ in ids:
        motor.consultar(f"revelar(caso2, {id_})")


def test_diagnostico_y_probabilidades_caso2(motor):
    motor.consultar("reiniciar(caso2)")
    try:
        revelar_todo_caso2(motor)
        diag = motor.consultar("diagnostico_probable(caso2, Enf)")
        assert diag == [{"Enf": "intoxicacion_alimentaria"}]

        probs = {
            f["Enf"]: f["Nivel"]
            for f in motor.consultar("probabilidad(caso2, Enf, Nivel)")
        }
        assert probs == {
            "intoxicacion_alimentaria": "alta",
            "gastroenteritis_viral": "media",
            "amebiasis": "baja",
            "gastritis": "baja",
        }
    finally:
        motor.consultar("reiniciar(caso2)")


def test_exclusiones_y_no_descartables_caso2(motor):
    motor.consultar("reiniciar(caso2)")
    try:
        revelar_todo_caso2(motor)
        excluidas = {f["Enf"] for f in motor.consultar("excluida(caso2, Enf, _)")}
        assert excluidas == {"amebiasis", "gastritis"}

        no_desc = {f["Enf"] for f in motor.consultar("no_descartable(caso2, Enf)")}
        assert "gastroenteritis_viral" in no_desc
        assert "intoxicacion_alimentaria" in no_desc
    finally:
        motor.consultar("reiniciar(caso2)")


def test_alarma_y_medicamentos_embarazo_caso2(motor):
    motor.consultar("reiniciar(caso2)")
    try:
        revelar_todo_caso2(motor)
        alarmas = [f["Id"] for f in motor.consultar("alarma(caso2, Id)")]
        assert alarmas == ["e6"]

        referir = motor.consultar("referir_medico(caso2, Motivo)")
        assert any("deshidratación" in f["Motivo"].lower() for f in referir)

        seguros = {f["Med"] for f in motor.consultar("med_seguro(caso2, Med)")}
        assert seguros == {"suero_oral", "paracetamol"}

        descartados = {
            f["Med"]: f["Motivo"]
            for f in motor.consultar("med_descartado(caso2, Med, Motivo)")
        }
        assert set(descartados.keys()) == {"ibuprofeno", "naproxeno", "loperamida"}
        for motivo in descartados.values():
            assert "embarazo" in motivo.lower()
    finally:
        motor.consultar("reiniciar(caso2)")