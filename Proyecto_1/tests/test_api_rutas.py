"""Pruebas de las rutas de app/api.py con un motor simulado.

No dependen de las reglas reales de Prolog: el motor falso devuelve respuestas
fijas y registra las consultas que recibe. Así se comprueba el formato JSON que
fija docs/contrato.md y que la API pide a Prolog los predicados correctos.
"""

import pytest
from fastapi.testclient import TestClient

from app.api import obtener_motor
from app.main import app
from app.motor import ErrorMotor


class MotorFalso:
    def __init__(self, respuestas=None, error=None):
        self.respuestas = respuestas or {}
        self.error = error
        self.metas = []

    def consultar(self, meta):
        self.metas.append(meta)
        if self.error:
            raise self.error
        return self.respuestas.get(meta.split("(")[0], [])


@pytest.fixture
def cliente():
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def usar(motor):
    app.dependency_overrides[obtener_motor] = lambda: motor
    return motor


def test_enfermedades(cliente):
    motor = usar(MotorFalso({
        "candidata": [{"E": "dengue"}, {"E": "influenza"}],
        "compatible": [{"E": "dengue", "Ev": ["e1", "e2", "e3"]}],
    }))
    respuesta = cliente.get("/api/casos/caso1/enfermedades")
    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "caso": "caso1",
        "candidatas": ["dengue", "influenza"],
        "compatibles": [{"enfermedad": "dengue", "evidencias": ["e1", "e2", "e3"]}],
    }
    assert motor.metas == ["candidata(caso1, E)", "compatible(caso1, E, Ev)"]


def test_enfermedades_sin_nada_descubierto_devuelve_listas_vacias(cliente):
    usar(MotorFalso())
    assert cliente.get("/api/casos/caso1/enfermedades").json() == {
        "caso": "caso1", "candidatas": [], "compatibles": [],
    }


def test_evidencias_solo_las_descubiertas(cliente):
    motor = usar(MotorFalso({"evidencia": [
        {"Id": "e5", "Tipo": "signo", "Tema": "erupcion", "Valor": "si", "Texto": "Erupción en tronco"},
    ]}))
    respuesta = cliente.get("/api/casos/caso1/evidencias")
    assert respuesta.json() == {"caso": "caso1", "evidencias": [
        {"id": "e5", "tipo": "signo", "tema": "erupcion", "valor": "si", "texto": "Erupción en tronco"},
    ]}
    assert "descubierto(caso1, Id)" in motor.metas[0]


def test_revelar_pide_a_prolog_revelar_el_hallazgo(cliente):
    motor = usar(MotorFalso())
    respuesta = cliente.post("/api/casos/caso1/revelar/e5")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"caso": "caso1", "revelado": "e5"}
    assert motor.metas == ["revelar(caso1, e5)"]


def test_reiniciar_pide_a_prolog_reiniciar_el_caso(cliente):
    motor = usar(MotorFalso())
    respuesta = cliente.post("/api/casos/caso2/reiniciar")
    assert respuesta.json() == {"caso": "caso2", "reiniciado": True}
    assert motor.metas == ["reiniciar(caso2)"]


def test_contradicciones(cliente):
    usar(MotorFalso({"contradiccion": [{"A": "d2", "B": "e5"}, {"A": "d3", "B": "d4"}]}))
    assert cliente.get("/api/casos/caso1/contradicciones").json() == {
        "caso": "caso1",
        "contradicciones": [{"a": "d2", "b": "e5"}, {"a": "d3", "b": "d4"}],
    }


def test_diagnostico_con_resultado(cliente):
    usar(MotorFalso({
        "diagnostico_probable": [{"E": "dengue"}],
        "probabilidad": [{"E": "dengue", "Nivel": "alta"}, {"E": "influenza", "Nivel": "baja"}],
    }))
    assert cliente.get("/api/casos/caso1/diagnostico").json() == {
        "caso": "caso1",
        "diagnostico": "dengue",
        "probabilidades": [
            {"enfermedad": "dengue", "nivel": "alta"},
            {"enfermedad": "influenza", "nivel": "baja"},
        ],
    }


def test_diagnostico_sin_nada_descubierto_es_nulo(cliente):
    usar(MotorFalso())
    assert cliente.get("/api/casos/caso1/diagnostico").json() == {
        "caso": "caso1", "diagnostico": None, "probabilidades": [],
    }


def test_medicamentos(cliente):
    usar(MotorFalso({
        "med_seguro": [{"M": "paracetamol"}, {"M": "suero_oral"}],
        "med_descartado": [{"M": "ibuprofeno", "Motivo": "Riesgo de sangrado en dengue"}],
        "alternativa": [{"D": "amoxicilina", "A": "azitromicina"}],
    }))
    assert cliente.get("/api/casos/caso1/medicamentos").json() == {
        "caso": "caso1",
        "seguros": ["paracetamol", "suero_oral"],
        "descartados": [{"medicamento": "ibuprofeno", "motivo": "Riesgo de sangrado en dengue"}],
        "alternativas": [{"descartado": "amoxicilina", "alterno": "azitromicina"}],
    }


@pytest.mark.parametrize("metodo,ruta", [
    ("get", "/api/casos/caso1/enfermedades"),
    ("get", "/api/casos/caso1/evidencias"),
    ("get", "/api/casos/caso1/contradicciones"),
    ("get", "/api/casos/caso1/diagnostico"),
    ("get", "/api/casos/caso1/medicamentos"),
    ("post", "/api/casos/caso1/revelar/e1"),
    ("post", "/api/casos/caso1/reiniciar"),
])
def test_error_del_motor_responde_503(cliente, metodo, ruta):
    usar(MotorFalso(error=ErrorMotor("fallo interno")))
    respuesta = getattr(cliente, metodo)(ruta)
    assert respuesta.status_code == 503
    assert respuesta.json() == {"detail": "La base de conocimiento no pudo resolver la consulta"}


@pytest.mark.parametrize("ruta", [
    "/api/casos/caso1/revelar/e1%29%3Bhalt%28",   # e1);halt(
    "/api/casos/caso1/revelar/E1",
    "/api/casos/caso1/revelar/1e",
    "/api/casos/caso1%3Bhalt/enfermedades",       # caso1;halt
])
def test_valores_peligrosos_no_llegan_a_prolog(cliente, ruta):
    motor = usar(MotorFalso())
    respuesta = cliente.post(ruta) if "revelar" in ruta else cliente.get(ruta)
    assert respuesta.status_code == 422
    assert motor.metas == []
