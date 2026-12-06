"""Pruebas de la API web."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def cliente():
    # El "with" ejecuta el ciclo de vida de la app (carga del motor Prolog).
    with TestClient(app) as c:
        yield c


def test_salud(cliente):
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok"}


def test_pagina_de_inicio(cliente):
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200
    assert "text/html" in respuesta.headers["content-type"]


def test_motor_queda_cargado_en_la_app(cliente):
    assert cliente.app.state.motor is not None


@pytest.mark.parametrize("caso", ["xyz", "caso", "CASO1", "caso-1"])
def test_caso_con_formato_invalido_se_rechaza(cliente, caso):
    respuesta = cliente.get(f"/api/casos/{caso}/enfermedades")
    assert respuesta.status_code == 422


def test_hallazgo_con_formato_invalido_se_rechaza(cliente):
    respuesta = cliente.post("/api/casos/caso1/revelar/Mayuscula")
    assert respuesta.status_code == 422
