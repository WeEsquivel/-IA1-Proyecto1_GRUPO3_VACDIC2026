"""Pruebas unitarias para explicacion/3 y pista/2 (issue #17)."""

from pathlib import Path

import pytest

from app.motor import Motor

PROLOG = Path(__file__).resolve().parent.parent / "prolog"


@pytest.fixture(scope="module")
def motor():
    if not all((PROLOG / f).is_file() for f in ("reglas.pl", "medicamentos.pl", "caso1.pl")):
        pytest.skip("Faltan archivos base en prolog/ para probar explicacion/3")
    m = Motor()
    m.cargar()
    return m


def revelar_todo_caso1(motor):
    ids = []
    for hecho, args in (
        ("declaracion", "_, _, _, _"),
        ("evidencia", "_, _, _, _"),
        ("antecedente", "_, _, _"),
    ):
        filas = motor.consultar(f"{hecho}(caso1, Id, {args})")
        ids.extend(f["Id"] for f in filas)
    for id_ in ids:
        motor.consultar(f"revelar(caso1, {id_})")


def consultar_reglas(motor, conclusion):
    filas = motor.consultar(
        f"explicacion(caso1, {conclusion}, Reglas), member(regla(Nombre, Texto), Reglas)"
    )
    return {f["Nombre"]: f["Texto"] for f in filas}


def test_explicacion_diagnostico_caso1(motor):
    motor.consultar("reiniciar(caso1)")
    try:
        revelar_todo_caso1(motor)
        reglas = consultar_reglas(motor, "diagnostico(dengue)")
        assert {
            "compatibilidad_sintomas",
            "compatibilidad_antecedentes",
            "compatibilidad_evolucion",
            "criterios_minimos",
            "exclusion",
            "diagnostico_mas_probable",
            "alarma_clinica",
        }.issubset(reglas.keys())
        assert "Dengue" in reglas["diagnostico_mas_probable"]
    finally:
        motor.consultar("reiniciar(caso1)")


def test_explicacion_enfermedad_descartada(motor):
    motor.consultar("reiniciar(caso1)")
    try:
        revelar_todo_caso1(motor)
        reglas = consultar_reglas(motor, "descartada(faringitis)")
        assert "criterio_exclusion" in reglas
        assert "Faringitis bacteriana" in reglas["criterio_exclusion"]
    finally:
        motor.consultar("reiniciar(caso1)")


def test_explicacion_contradicciones(motor):
    motor.consultar("reiniciar(caso1)")
    try:
        revelar_todo_caso1(motor)
        reglas_ev = consultar_reglas(motor, "contradiccion(d2, e5)")
        assert "unificacion_tema" in reglas_ev
        assert "contradiccion_evidencia" in reglas_ev

        reglas_dec = consultar_reglas(motor, "contradiccion(d3, d4)")
        assert "unificacion_tema" in reglas_dec
        assert "contradiccion_declaraciones" in reglas_dec
    finally:
        motor.consultar("reiniciar(caso1)")


def test_explicacion_medicamentos_seguros_y_descartados(motor):
    motor.consultar("reiniciar(caso1)")
    try:
        revelar_todo_caso1(motor)
        reglas_seg = consultar_reglas(motor, "medicamento_seguro(paracetamol)")
        assert {"indicacion_terapeutica", "sin_contraindicaciones"}.issubset(reglas_seg.keys())

        reglas_desc = consultar_reglas(motor, "medicamento_descartado(ibuprofeno)")
        assert {"indicacion_terapeutica", "descarte_farmacologico", "referir_medico"}.issubset(
            reglas_desc.keys()
        )
    finally:
        motor.consultar("reiniciar(caso1)")


def test_pista_progresiva(motor):
    motor.consultar("reiniciar(caso1)")
    try:
        inicial = motor.consultar("pista(caso1, Texto)")
        assert len(inicial) == 1
        assert "prueba" in inicial[0]["Texto"].lower()

        revelar_todo_caso1(motor)
        final = motor.consultar("pista(caso1, Texto)")
        assert len(final) == 1
        assert "contradicción" in final[0]["Texto"].lower()
    finally:
        motor.consultar("reiniciar(caso1)")