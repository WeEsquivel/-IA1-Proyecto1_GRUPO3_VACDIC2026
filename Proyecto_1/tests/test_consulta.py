"""Pruebas de las rutas de app/consulta.py con un motor simulado.

El motor falso devuelve respuestas fijas según el predicado de la consulta y
registra lo que recibe, así se comprueba el formato JSON y que el interrogatorio
revela la información de a una pieza.
"""

import pytest
from fastapi.testclient import TestClient

from app.api import obtener_motor
from app.main import app
from app.motor import ErrorMotor

PENDIENTES = [
    {"Id": "d1", "Quien": "paciente", "Tema": "fiebre", "Valor": "si", "Texto": "Tengo fiebre."},
    {"Id": "d2", "Quien": "familiar", "Tema": "erupcion", "Valor": "no", "Texto": "No tiene erupción."},
]


class MotorFalso:
    def __init__(self, respuestas=None, error=None):
        self.respuestas = respuestas or {}
        self.error = error
        self.metas = []

    def consultar(self, meta):
        self.metas.append(meta)
        if self.error:
            raise self.error
        respuesta = self.respuestas.get(meta.split("(")[0], [])
        if callable(respuesta):
            return respuesta(meta)
        return respuesta


@pytest.fixture
def cliente():
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def usar(motor):
    app.dependency_overrides[obtener_motor] = lambda: motor
    return motor


@pytest.mark.parametrize("ruta, texto", [
    ("/", "Casos clínicos disponibles"),
    ("/consulta", "Selecciona un caso"),
    ("/consulta/caso1", "Sala de consulta"),
    ("/medicamentos", "Catálogo de medicamentos"),
    ("/administracion", "Base de conocimiento"),
    ("/administracion", "Casos clínicos"),
])
def test_paginas(cliente, ruta, texto):
    respuesta = cliente.get(ruta)
    assert respuesta.status_code == 200
    assert texto in respuesta.text
    assert "/static/estilos.css" in respuesta.text


def test_archivos_estaticos(cliente):
    assert cliente.get("/static/estilos.css").status_code == 200
    assert cliente.get("/static/app.js").status_code == 200


def test_pagina_de_caso_con_identificador_invalido(cliente):
    assert cliente.get("/consulta/otro").status_code == 422


def test_lista_de_casos(cliente):
    usar(MotorFalso({
        "caso": [
            {"C": "caso1", "Nombre": "Caso 1", "Motivo": "Fiebre"},
            {"C": "caso2", "Nombre": "Caso 2", "Motivo": "Dolor"},
        ],
        "descubierto": [{"C": "caso1", "Id": "d1"}],
    }))
    assert cliente.get("/api/casos").json() == {"casos": [
        {"id": "caso1", "nombre": "Caso 1", "motivo": "Fiebre", "estado": "en_investigacion"},
        {"id": "caso2", "nombre": "Caso 2", "motivo": "Dolor", "estado": "sin_iniciar"},
    ]}


def test_detalle_del_caso(cliente):
    usar(MotorFalso({
        "caso": [{"Nombre": "Caso 1", "Motivo": "Fiebre alta"}],
        "paciente": [{
            "Nombre": "Ana", "Edad": 32, "Peso": 62, "Embarazo": "no",
            "Alergias": ["penicilina"], "Cronicas": [], "Meds": ["ibuprofeno"],
        }],
        "candidata": [{"E": "dengue", "Nombre": "Dengue"}],
    }))
    assert cliente.get("/api/casos/caso1").json() == {
        "caso": "caso1",
        "nombre": "Caso 1",
        "motivo": "Fiebre alta",
        "paciente": {
            "nombre": "Ana", "edad": 32, "peso_kg": 62, "embarazo": "no",
            "alergias": ["penicilina"], "cronicas": [], "medicamentos_actuales": ["ibuprofeno"],
        },
        "candidatas": [{"id": "dengue", "nombre": "Dengue"}],
    }


def test_caso_inexistente_devuelve_404(cliente):
    usar(MotorFalso())
    assert cliente.get("/api/casos/caso9").status_code == 404


def test_interrogatorio_cuenta_lo_pendiente(cliente):
    usar(MotorFalso({
        "declaracion": lambda meta: PENDIENTES if "\\+" in meta else [],
        "antecedente": lambda meta: [{"Id": "a1", "Tema": "viaje", "Valor": "si", "Texto": "Viajó."}] if "\\+" in meta else [],
    }))
    respuesta = cliente.get("/api/casos/caso1/interrogatorio").json()
    assert respuesta["declaraciones"] == []
    assert respuesta["antecedentes"] == []
    assert respuesta["pendientes"] == {"paciente": 1, "familiar": 1, "antecedentes": 1}


def test_interrogar_revela_la_primera_declaracion_pendiente(cliente):
    motor = usar(MotorFalso({"declaracion": [PENDIENTES[0]]}))
    respuesta = cliente.post("/api/casos/caso1/interrogar/paciente").json()
    assert respuesta["revelado"] == {
        "id": "d1", "tema": "fiebre", "valor": "si", "texto": "Tengo fiebre.", "quien": "paciente",
    }
    assert "declaracion(caso1, Id, paciente, Tema, Valor, Texto)" in motor.metas[0]
    assert motor.metas[1] == "revelar(caso1, d1)"


def test_interrogar_antecedentes(cliente):
    motor = usar(MotorFalso({
        "antecedente": [{"Id": "a1", "Tema": "viaje", "Valor": "si", "Texto": "Viajó."}],
    }))
    respuesta = cliente.post("/api/casos/caso1/interrogar/antecedentes").json()
    assert respuesta["revelado"] == {"id": "a1", "tema": "viaje", "valor": "si", "texto": "Viajó."}
    assert motor.metas[-1] == "revelar(caso1, a1)"


def test_interrogar_sin_nada_pendiente_no_revela(cliente):
    motor = usar(MotorFalso())
    respuesta = cliente.post("/api/casos/caso1/interrogar/familiar").json()
    assert respuesta["revelado"] is None
    assert len(motor.metas) == 1


@pytest.mark.parametrize("ruta", ["/api/casos/caso1/interrogar/otro", "/api/casos/otro/interrogar/paciente"])
def test_parametros_invalidos_se_rechazan(cliente, ruta):
    motor = usar(MotorFalso())
    assert cliente.post(ruta).status_code == 422
    assert motor.metas == []


def test_error_de_prolog_devuelve_503(cliente):
    usar(MotorFalso(error=ErrorMotor("fallo")))
    assert cliente.get("/api/casos").status_code == 503


SINTOMA = {"Id": "e1", "Tipo": "sintoma", "Tema": "fiebre", "Valor": "si", "Texto": "Fiebre de 39 grados."}
PRUEBA = {"Id": "e9", "Tipo": "prueba", "Tema": "plaquetas", "Valor": "bajas", "Texto": "Plaquetas en 90 mil."}


def test_examen_separa_hallazgos_y_pruebas(cliente):
    usar(MotorFalso({
        "evidencia": lambda meta: (
            [] if "\\+" in meta else [SINTOMA] if "sintoma" in meta else [PRUEBA]
        ),
    }))
    respuesta = cliente.get("/api/casos/caso1/examen").json()
    assert respuesta["examen"] == [
        {"id": "e1", "tipo": "sintoma", "tema": "fiebre", "valor": "si", "texto": "Fiebre de 39 grados."}
    ]
    assert respuesta["pruebas"][0]["id"] == "e9"
    assert respuesta["pendientes"] == {"examen": 0, "pruebas": 0}


def test_examen_cuenta_lo_pendiente(cliente):
    usar(MotorFalso({
        "evidencia": lambda meta: [SINTOMA, PRUEBA] if "\\+" in meta else [],
    }))
    assert cliente.get("/api/casos/caso1/examen").json()["pendientes"] == {"examen": 2, "pruebas": 2}


def test_examinar_revela_el_primer_hallazgo_pendiente(cliente):
    motor = usar(MotorFalso({"evidencia": [SINTOMA]}))
    respuesta = cliente.post("/api/casos/caso1/examinar/examen").json()
    assert respuesta["revelado"]["id"] == "e1"
    assert "sintoma" in motor.metas[0] and "signo" in motor.metas[0]
    assert motor.metas[1] == "revelar(caso1, e1)"


def test_solicitar_prueba_consulta_el_tipo_prueba(cliente):
    motor = usar(MotorFalso({"evidencia": [PRUEBA]}))
    respuesta = cliente.post("/api/casos/caso1/examinar/pruebas").json()
    assert respuesta["revelado"]["tipo"] == "prueba"
    assert "Tipo = prueba" in motor.metas[0]
    assert motor.metas[1] == "revelar(caso1, e9)"


def test_examinar_sin_nada_pendiente_no_revela(cliente):
    motor = usar(MotorFalso())
    assert cliente.post("/api/casos/caso1/examinar/pruebas").json()["revelado"] is None
    assert len(motor.metas) == 1


def test_linea_temporal_ordena_por_dia(cliente):
    usar(MotorFalso({
        "evidencia": [{**PRUEBA, "Dia": 5}, {**SINTOMA, "Dia": 1}],
    }))
    eventos = cliente.get("/api/casos/caso1/linea-temporal").json()["eventos"]
    assert [e["id"] for e in eventos] == ["e1", "e9"]
    assert [e["dia"] for e in eventos] == [1, 5]


@pytest.mark.parametrize("ruta", ["/api/casos/caso1/examinar/otro", "/api/casos/otro/examinar/examen"])
def test_examinar_con_parametros_invalidos(cliente, ruta):
    motor = usar(MotorFalso())
    assert cliente.post(ruta).status_code == 422
    assert motor.metas == []


def motor_resultado():
    return usar(MotorFalso({
        "diagnostico_probable": [{"E": "dengue"}],
        "enfermedad": [{"Nombre": "Dengue"}],
        "probabilidad": [{"E": "dengue", "Nivel": "media"}],
        "med_seguro": [{"M": "paracetamol"}],
        "med_descartado": [{"M": "ibuprofeno", "Motivo": "Contraindicado en Dengue"}],
        "alternativa": [{"D": "ibuprofeno", "A": "referir_medico"}],
        "referir_medico": [{"Motivo": "Síntoma de alarma: Plaquetas bajas"}],
        "medicamento": [{"Nombre": "Paracetamol"}],
        "explicacion": [{"N": "exclusion", "T": "Ningún criterio de exclusión se cumple"}],
    }))


def test_resultado_junta_tratamiento_descartes_y_reglas(cliente):
    motor_resultado()
    datos = cliente.get("/api/casos/caso1/resultado").json()
    assert datos["sistema"]["id"] == "dengue"
    assert datos["sistema"]["nombre"] == "Dengue"
    assert datos["sistema"]["reglas"] == [{"nombre": "exclusion", "texto": "Ningún criterio de exclusión se cumple"}]
    assert datos["seguros"][0]["nombre"] == "Paracetamol"
    assert datos["seguros"][0]["reglas"]
    assert datos["descartados"][0]["alternativa"] == "referir_medico"
    assert datos["descartados"][0]["motivo"] == "Contraindicado en Dengue"
    assert datos["referir"] == ["Síntoma de alarma: Plaquetas bajas"]


def test_resultado_pide_las_reglas_a_prolog(cliente):
    motor = motor_resultado()
    cliente.get("/api/casos/caso1/resultado")
    assert any(m.startswith("explicacion(caso1, diagnostico(dengue)") for m in motor.metas)
    assert any("medicamento_descartado(ibuprofeno)" in m for m in motor.metas)


def test_resultado_sin_informacion_devuelve_vacio(cliente):
    usar(MotorFalso())
    datos = cliente.get("/api/casos/caso1/resultado").json()
    assert datos["sistema"] is None
    assert datos["seguros"] == [] and datos["descartados"] == [] and datos["referir"] == []


def test_diagnosticar_compara_con_prolog(cliente):
    motor = usar(MotorFalso({
        "candidata": [{}],
        "diagnostico_probable": lambda meta: [{"E": "dengue"}] if "dengue" in meta.split(",")[1] or "E)" in meta else [],
        "enfermedad": [{"Nombre": "Dengue"}],
    }))
    acierto = cliente.post("/api/casos/caso1/diagnosticar", json={"enfermedad": "dengue"}).json()
    assert acierto["coincide"] is True
    assert acierto["sistema"]["id"] == "dengue"
    assert "candidata(caso1, dengue)" in motor.metas


def test_diagnosticar_distinto_no_coincide(cliente):
    usar(MotorFalso({
        "candidata": [{}],
        "diagnostico_probable": lambda meta: [{"E": "dengue"}] if "E)" in meta else [],
        "enfermedad": [{"Nombre": "X"}],
    }))
    datos = cliente.post("/api/casos/caso1/diagnosticar", json={"enfermedad": "influenza"}).json()
    assert datos["coincide"] is False
    assert datos["sistema"]["id"] == "dengue"


def test_diagnosticar_rechaza_no_candidata_y_ids_raros(cliente):
    usar(MotorFalso())
    assert cliente.post("/api/casos/caso1/diagnosticar", json={"enfermedad": "gripe"}).status_code == 422
    assert cliente.post("/api/casos/caso1/diagnosticar", json={"enfermedad": "a); halt"}).status_code == 422
    assert cliente.post("/api/casos/caso1/diagnosticar", json={}).status_code == 422


def test_resultado_con_prolog_caido_da_503(cliente):
    usar(MotorFalso(error=ErrorMotor("fallo")))
    assert cliente.get("/api/casos/caso1/resultado").status_code == 503
