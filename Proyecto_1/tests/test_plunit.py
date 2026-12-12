"""Corre las pruebas unitarias en plunit de las reglas (tests/prolog/reglas_test.pl).

Así `pytest` también cubre las pruebas escritas en Prolog: si una falla, falla
esta prueba y se muestra la salida de plunit. El CI además las ejecuta en un
paso propio para que se vean por separado en el registro.
"""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO = Path("tests") / "prolog" / "reglas_test.pl"

pytestmark = pytest.mark.skipif(shutil.which("swipl") is None, reason="swipl no está en el PATH")


def test_pruebas_plunit_de_las_reglas():
    proceso = subprocess.run(
        ["swipl", "-f", "none", "-g", "ejecutar", "-t", "halt", str(ARCHIVO)],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
        env={**os.environ, "LC_ALL": "C.UTF-8"},
        stdin=subprocess.DEVNULL,
    )
    salida = proceso.stdout + proceso.stderr
    assert proceso.returncode == 0, f"Fallaron pruebas de plunit:\n{salida}"
    assert "tests passed" in salida, f"plunit no informó el resultado:\n{salida}"
