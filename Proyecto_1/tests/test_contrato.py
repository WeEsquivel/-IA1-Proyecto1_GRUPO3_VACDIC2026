"""Pruebas del contrato entre Prolog y Python (docs/contrato.md).

Se activan solas cuando existen los archivos reales de Prolog:
  - prolog/reglas.pl             -> verifica que existan los predicados del contrato
  - prolog/caso1.pl, caso2, caso3 -> verifica la cantidad de hechos por caso

Mientras esos archivos no estén en el repositorio, las pruebas se omiten (skipped).
"""

import os
from pathlib import Path

import pytest

from app.motor import Motor

CARPETA = Path(__file__).resolve().parent.parent / "prolog"

# Predicados que consulta Python (sección 4 del contrato) y los de la sección 7.
PREDICADOS = [
    ("candidata", 2), ("compatible", 3), ("cumple_minimos", 2), ("excluida", 3),
    ("no_descartable", 2), ("alarma", 2), ("referir_medico", 2), ("contradiccion", 3),
    ("probabilidad", 3), ("diagnostico_probable", 2), ("complicacion", 3),
    ("med_seguro", 2), ("med_descartado", 3), ("alternativa", 3),
    ("explicacion", 3), ("pista", 2), ("revelar", 2), ("reiniciar", 1),
]

# Predicados que ya están implementados en reglas.pl: siempre se exigen.
ENTREGADOS = {
    "candidata", "compatible", "cumple_minimos", "excluida", "no_descartable", "alarma",
    "referir_medico", "contradiccion", "probabilidad", "diagnostico_probable", "complicacion",
    "med_seguro", "med_descartado", "alternativa", "revelar", "reiniciar",
}

# Cantidad de hechos por caso (sección 3 del contrato).
HECHOS_POR_CASO = [("enfermedad", 3, 4), ("evidencia", 6, 10), ("antecedente", 5, 5), ("declaracion", 6, 5)]

hay_reglas = (CARPETA / "reglas.pl").is_file()
estricto = os.environ.get("CONTRATO_ESTRICTO") == "1"


@pytest.fixture(scope="module")
def motor():
    m = Motor()
    m.cargar()
    return m


@pytest.mark.skipif(not hay_reglas, reason="todavía no existe prolog/reglas.pl")
@pytest.mark.parametrize("nombre,aridad", PREDICADOS)
def test_predicado_del_contrato_existe(motor, nombre, aridad):
    existe = motor.consultar(f"current_predicate({nombre}/{aridad})") != []
    if not existe and not estricto and nombre not in ENTREGADOS:
        pytest.xfail(f"pendiente: {nombre}/{aridad} todavía no está en reglas.pl")
    assert existe, f"Falta {nombre}/{aridad}, que fija docs/contrato.md"


@pytest.mark.parametrize("caso", ["caso1", "caso2", "caso3"])
@pytest.mark.parametrize("hecho,aridad,esperados", HECHOS_POR_CASO)
def test_cantidad_de_hechos_por_caso(motor, caso, hecho, aridad, esperados):
    if not (CARPETA / f"{caso}.pl").is_file():
        pytest.skip(f"todavía no existe prolog/{caso}.pl")
    argumentos = ", ".join([caso] + ["_"] * (aridad - 1))
    filas = motor.consultar(f"aggregate_all(count, {hecho}({argumentos}), N)")
    assert filas[0]["N"] == esperados, f"{caso}: se esperaban {esperados} hechos {hecho}/{aridad}"
