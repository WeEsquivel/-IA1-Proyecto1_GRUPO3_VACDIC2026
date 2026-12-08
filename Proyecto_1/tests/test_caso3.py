"""Pruebas de integración clínica y farmacológica para el Caso 3 (issue #22)."""

from pathlib import Path

import pytest

from app.motor import Motor

PROLOG = Path(__file__).resolve().parent.parent / "prolog"


@pytest.fixture(scope="module")
def motor():
    if not all((PROLOG / f).is_file() for f in ("reglas.pl", "medicamentos.pl", "caso3.pl")):
        pytest.skip("Faltan archivos base en prolog/ para probar caso3.pl")
    m = Motor()
    m.cargar()
    return m


def revelar_todo_caso3(motor):
    ids = []
    for hecho, args in (
        ("declaracion", "_, _, _, _"),
        ("evidencia", "_, _, _, _"),
        ("antecedente", "_, _, _"),
    ):
        filas = motor.consultar(f"{hecho}(caso3, Id, {args})")
        ids.extend(f["Id"] for f in filas)
    for id_ in ids:
        motor.consultar(f"revelar(caso3, {id_})")


def test_diagnostico_y_probabilidades_caso3(motor):
    motor.consultar("reiniciar(caso3)")
    try:
        revelar_todo_caso3(motor)
        diag = motor.consultar("diagnostico_probable(caso3, Enf)")
        assert diag == [{"Enf": "sinusitis"}]

        probs = {
            f["Enf"]: f["Nivel"]
            for f in motor.consultar("probabilidad(caso3, Enf, Nivel)")
        }
        assert probs["sinusitis"] == "alta"
        assert probs["rinitis_alergica"] == "baja"
        assert probs["bronquitis"] == "baja"
    finally:
        motor.consultar("reiniciar(caso3)")


def test_exclusiones_no_descartables_y_sin_alarma_caso3(motor):
    motor.consultar("reiniciar(caso3)")
    try:
        revelar_todo_caso3(motor)
        excluidas = {f["Enf"] for f in motor.consultar("excluida(caso3, Enf, _)")}
        assert excluidas == {"rinitis_alergica", "bronquitis"}

        no_desc = {f["Enf"] for f in motor.consultar("no_descartable(caso3, Enf)")}
        assert {"sinusitis", "resfriado_comun"}.issubset(no_desc)

        assert motor.consultar("alarma(caso3, Id)") == []
    finally:
        motor.consultar("reiniciar(caso3)")


def test_restricciones_medicamentos_caso3(motor):
    motor.consultar("reiniciar(caso3)")
    try:
        revelar_todo_caso3(motor)
        seguros = {f["Med"] for f in motor.consultar("med_seguro(caso3, Med)")}
        assert seguros == {"paracetamol"}

        descartados = {
            f["Med"]: f["Motivo"].lower()
            for f in motor.consultar("med_descartado(caso3, Med, Motivo)")
        }
        assert set(descartados.keys()) == {"amoxicilina", "ibuprofeno", "pseudoefedrina"}
        assert "alergia a penicilina" in descartados["amoxicilina"]
        assert "interacción con enalapril" in descartados["ibuprofeno"]
        assert "hipertension arterial" in descartados["pseudoefedrina"]
        assert "interacción con enalapril" in descartados["pseudoefedrina"]

        alt = motor.consultar("alternativa(caso3, amoxicilina, Alterno)")
        assert alt == [{"Alterno": "referir_medico"}]
    finally:
        motor.consultar("reiniciar(caso3)")