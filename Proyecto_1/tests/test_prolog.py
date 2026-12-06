"""Pruebas del motor Prolog cargado desde Python con PySwip."""

from pathlib import Path

import pytest
from pyswip import Prolog

ARCHIVO = Path(__file__).resolve().parent.parent / "prolog" / "prueba.pl"


@pytest.fixture(scope="module")
def prolog():
    p = Prolog()
    p.consult(ARCHIVO.as_posix())
    return p


def test_enfermedades_candidatas(prolog):
    candidatas = [str(r["E"]) for r in prolog.query("enfermedad(caso1, E)")]
    assert candidatas == ["dengue", "influenza", "covid19", "faringitis"]


def test_mejor_diagnostico(prolog):
    mejores = [str(r["E"]) for r in prolog.query("mejor(caso1, E)")]
    assert mejores == ["dengue"]


def test_caso_inexistente_no_tiene_diagnostico(prolog):
    assert list(prolog.query("mejor(caso_que_no_existe, _)")) == []
