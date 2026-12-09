"""Pruebas de la bitácora.

Usan los endpoints reales de api.py y consulta.py con un motor simulado (sin Prolog), así se comprueba que la bitácora entiende lo que de verdad responde la API.
Si alguien cambia el texto de una consulta a Prolog, MotorFalso lo avisa con un error claro.
"""
import re
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import bitacora as modulo
from app.api import router as api_router
from app.bitacora import Bitacora, RegistroDeAcciones, bitacora
from app.consulta import router as consulta_router
from app.motor import ErrorMotor

DECLARACIONES = [
    ("d1", "paciente", "Tengo fiebre desde hace tres días."),
    ("d2", "familiar", "Se queja de dolor de cabeza."),
]
ANTECEDENTES = [("a1", "Viajó a una zona con mosquitos.")]
EVIDENCIAS = [
    ("e1", "sintoma", "Fiebre de 39 grados.", 1),
    ("e2", "signo", "Erupción en el tronco.", 3),
    ("e3", "prueba", "Plaquetas bajas.", 4),
]
ENFERMEDADES = {"dengue": "Dengue", "influenza": "Influenza"}


class MotorFalso:
    """Imita las consultas que hacen api.py y consulta.py, con el estado `descubierto` en memoria."""

    def __init__(self):
        self.descubierto = set()
        self.falla = False
        self.probable = "dengue"

    def _pendiente(self, caso, id_, con_negacion):
        visto = (caso, id_) in self.descubierto
        return (not visto) if con_negacion else visto

    def consultar(self, meta):
        if self.falla:
            raise ErrorMotor("fallo de prueba")

        if m := re.fullmatch(r"revelar\((\w+), (\w+)\)", meta):
            self.descubierto.add((m[1], m[2]))
            return [{}]
        if m := re.fullmatch(r"reiniciar\((\w+)\)", meta):
            self.descubierto = {d for d in self.descubierto if d[0] != m[1]}
            return [{}]

        if m := re.fullmatch(r"declaracion\((\w+), Id, (paciente|familiar), Tema, Valor, Texto\), (\\\+ )?descubierto\(\w+, Id\)", meta):
            return [
                {"Id": i, "Quien": q, "Tema": "t", "Valor": "v", "Texto": t}
                for i, q, t in DECLARACIONES if q == m[2] and self._pendiente(m[1], i, bool(m[3]))
            ]
        if m := re.fullmatch(r"declaracion\((\w+), Id, Quien, Tema, Valor, Texto\), (\\\+ )?descubierto\(\w+, Id\)", meta):
            return [
                {"Id": i, "Quien": q, "Tema": "t", "Valor": "v", "Texto": t}
                for i, q, t in DECLARACIONES if self._pendiente(m[1], i, bool(m[2]))
            ]
        if m := re.fullmatch(r"antecedente\((\w+), Id, Tema, Valor, Texto\), (\\\+ )?descubierto\(\w+, Id\)", meta):
            return [
                {"Id": i, "Tema": "t", "Valor": "v", "Texto": t}
                for i, t in ANTECEDENTES if self._pendiente(m[1], i, bool(m[2]))
            ]
        if m := re.fullmatch(r"evidencia\((\w+), Id, Tipo, Tema, Valor, Texto\), (\(Tipo = sintoma ; Tipo = signo\)|Tipo = prueba), (\\\+ )?descubierto\(\w+, Id\)", meta):
            tipos = {"sintoma", "signo"} if "sintoma" in m[2] else {"prueba"}
            return [
                {"Id": i, "Tipo": tipo, "Tema": "t", "Valor": "v", "Texto": t}
                for i, tipo, t, _ in EVIDENCIAS if tipo in tipos and self._pendiente(m[1], i, bool(m[3]))
            ]
        if m := re.fullmatch(r"evidencia\((\w+), Id, Tipo, Tema, Valor, Texto\), descubierto\(\w+, Id\), inicio\(\w+, Id, Dia\)", meta):
            return [
                {"Id": i, "Tipo": tipo, "Tema": "t", "Valor": "v", "Texto": t, "Dia": dia}
                for i, tipo, t, dia in EVIDENCIAS if (m[1], i) in self.descubierto
            ]

        if m := re.fullmatch(r"candidata\((\w+), (\w+)\)", meta):
            return [{}] if m[2] in ENFERMEDADES else []
        if m := re.fullmatch(r"candidata\((\w+), E\), enfermedad\(\w+, E, Nombre\)", meta):
            return [{"E": e, "Nombre": n} for e, n in ENFERMEDADES.items()]
        if m := re.fullmatch(r"enfermedad\((\w+), (\w+), Nombre\)", meta):
            return [{"Nombre": ENFERMEDADES[m[2]]}] if m[2] in ENFERMEDADES else []
        if re.fullmatch(r"diagnostico_probable\((\w+), E\)", meta):
            return [{"E": self.probable}] if self.probable else []
        if m := re.fullmatch(r"diagnostico_probable\((\w+), (\w+)\)", meta):
            return [{}] if m[2] == self.probable else []

        if m := re.fullmatch(r"caso\((\w+), Nombre, Motivo\)", meta):
            return [{"Nombre": "Caso de prueba", "Motivo": "Fiebre."}]
        if meta == "caso(C, Nombre, Motivo)":
            return [{"C": "caso91", "Nombre": "Caso de prueba", "Motivo": "Fiebre."}]
        if meta == "descubierto(C, Id)":
            return [{"C": c, "Id": i} for c, i in self.descubierto]
        if m := re.fullmatch(r"paciente\((\w+), Nombre, Edad, Peso, Embarazo, Alergias, Cronicas, Meds\)", meta):
            return [{"Nombre": "Ana", "Edad": 29, "Peso": 60, "Embarazo": "no", "Alergias": [], "Cronicas": [], "Meds": []}]
        if re.match(r"(probabilidad|med_seguro|med_descartado|alternativa|referir_medico|explicacion)\(", meta):
            return []
        raise AssertionError(f"MotorFalso no conoce esta consulta: {meta}")


@pytest.fixture
def entorno():
    bitacora.limpiar()
    motor = MotorFalso()
    app = FastAPI()
    app.include_router(api_router)
    app.include_router(consulta_router)
    app.include_router(modulo.router)
    app.add_middleware(RegistroDeAcciones)
    app.state.motor = motor
    yield TestClient(app), motor
    bitacora.limpiar()


def descripciones(cliente, caso="caso91"):
    return [e["descripcion"] for e in cliente.get(f"/api/casos/{caso}/bitacora").json()["entradas"]]


# ---------------------------------------------------------------- qué se anota

def test_empieza_vacia(entorno):
    cliente, _ = entorno
    assert cliente.get("/api/casos/caso91/bitacora").json() == {"caso": "caso91", "total": 0, "entradas": []}


def test_interrogar_anota_lo_que_respondio_la_persona(entorno):
    cliente, _ = entorno
    cliente.post("/api/casos/caso91/interrogar/paciente")
    cliente.post("/api/casos/caso91/interrogar/familiar")
    cliente.post("/api/casos/caso91/interrogar/antecedentes")
    datos = cliente.get("/api/casos/caso91/bitacora").json()
    assert [e["descripcion"] for e in datos["entradas"]] == [
        "Interrogó al paciente: «Tengo fiebre desde hace tres días.»",
        "Interrogó a un familiar: «Se queja de dolor de cabeza.»",
        "Revisó los antecedentes: «Viajó a una zona con mosquitos.»",
    ]
    assert [e["categoria"] for e in datos["entradas"]] == ["paciente", "familiar", "antecedente"]
    assert [e["n"] for e in datos["entradas"]] == [1, 2, 3]
    assert datos["total"] == 3


def test_examinar_y_pruebas(entorno):
    cliente, _ = entorno
    cliente.post("/api/casos/caso91/examinar/examen")
    cliente.post("/api/casos/caso91/examinar/pruebas")
    entradas = cliente.get("/api/casos/caso91/bitacora").json()["entradas"]
    assert entradas[0]["descripcion"] == "Examinó al paciente: «Fiebre de 39 grados.»" and entradas[0]["categoria"] == "examen"
    assert entradas[1]["descripcion"] == "Solicitó una prueba: «Plaquetas bajas.»" and entradas[1]["categoria"] == "prueba"


def test_cuando_ya_no_hay_nada_nuevo_tambien_queda_anotado(entorno):
    cliente, _ = entorno
    for _ in range(3):
        cliente.post("/api/casos/caso91/interrogar/paciente")   # solo hay 1 declaración del paciente
    assert descripciones(cliente)[1:] == ["Interrogó al paciente: no hay más información disponible."] * 2


def test_diagnostico_que_coincide(entorno):
    cliente, _ = entorno
    assert cliente.post("/api/casos/caso91/diagnosticar", json={"enfermedad": "dengue"}).status_code == 200
    assert descripciones(cliente) == ["Emitió su diagnóstico: Dengue. Coincide con el del sistema."]


def test_diagnostico_que_no_coincide(entorno):
    cliente, _ = entorno
    cliente.post("/api/casos/caso91/diagnosticar", json={"enfermedad": "influenza"})
    assert descripciones(cliente) == ["Emitió su diagnóstico: Influenza. El sistema propone Dengue."]


def test_diagnostico_sin_informacion_del_sistema(entorno):
    cliente, motor = entorno
    motor.probable = None
    cliente.post("/api/casos/caso91/diagnosticar", json={"enfermedad": "influenza"})
    assert descripciones(cliente) == ["Emitió su diagnóstico: Influenza. El sistema todavía no tiene información suficiente."]


def test_revelar_directo(entorno):
    cliente, _ = entorno
    cliente.post("/api/casos/caso91/revelar/e2")
    assert descripciones(cliente) == ["Reveló el hallazgo e2."]


# ---------------------------------------------------------------- qué NO se anota

def test_lo_que_falla_no_se_anota(entorno):
    cliente, motor = entorno
    # Enfermedad que no es candidata: la API responde 422.
    assert cliente.post("/api/casos/caso91/diagnosticar", json={"enfermedad": "tifoidea"}).status_code == 422
    # Datos inválidos.
    assert cliente.post("/api/casos/caso91/diagnosticar", json={"enfermedad": "X"}).status_code == 422
    # Prolog caído.
    motor.falla = True
    assert cliente.post("/api/casos/caso91/interrogar/paciente").status_code == 503
    motor.falla = False
    assert descripciones(cliente) == []


def test_las_consultas_de_solo_lectura_no_se_anotan(entorno):
    cliente, _ = entorno
    for ruta in ("", "/interrogatorio", "/examen", "/linea-temporal", "/resultado", "/bitacora"):
        assert cliente.get(f"/api/casos/caso91{ruta}").status_code == 200
    assert descripciones(cliente) == []


# ---------------------------------------------------------------- reinicio y aislamiento

def test_reiniciar_borra_la_bitacora_y_la_numeracion(entorno):
    cliente, _ = entorno
    cliente.post("/api/casos/caso91/interrogar/paciente")
    cliente.post("/api/casos/caso91/reiniciar")
    assert cliente.get("/api/casos/caso91/bitacora").json()["entradas"] == []
    cliente.post("/api/casos/caso91/interrogar/paciente")
    assert cliente.get("/api/casos/caso91/bitacora").json()["entradas"][0]["n"] == 1


def test_cada_caso_tiene_su_bitacora(entorno):
    cliente, _ = entorno
    cliente.post("/api/casos/caso91/interrogar/paciente")
    cliente.post("/api/casos/caso92/interrogar/familiar")
    cliente.post("/api/casos/caso92/reiniciar")
    assert len(descripciones(cliente, "caso91")) == 1
    assert descripciones(cliente, "caso92") == []


def test_caso_con_formato_invalido(entorno):
    cliente, _ = entorno
    assert cliente.get("/api/casos/otro/bitacora").status_code == 422


# ---------------------------------------------------------------- robustez

def test_la_respuesta_llega_igual_aunque_la_bitacora_falle(entorno, monkeypatch):
    cliente, _ = entorno

    def explotar(*args, **kwargs):
        raise RuntimeError("fallo de la bitácora")

    monkeypatch.setattr(bitacora, "registrar", explotar)
    respuesta = cliente.post("/api/casos/caso91/interrogar/paciente")
    assert respuesta.status_code == 200
    assert respuesta.json()["revelado"]["texto"] == "Tengo fiebre desde hace tres días."


# ---------------------------------------------------------------- almacén

def test_momento_en_utc_y_ordenado():
    bit = Bitacora()
    antes = datetime.now(timezone.utc) - timedelta(seconds=2)
    primera = bit.registrar("caso1", "paciente", "a")
    segunda = bit.registrar("caso1", "paciente", "b")
    momento = datetime.fromisoformat(primera["momento"])
    assert momento.tzinfo is not None and momento >= antes
    assert primera["momento"] <= segunda["momento"] and (primera["n"], segunda["n"]) == (1, 2)


def test_limite_por_caso_descarta_lo_mas_viejo():
    bit = Bitacora(limite=3)
    for i in range(5):
        bit.registrar("caso1", "otro", f"acción {i}")
    assert [e["descripcion"] for e in bit.entradas("caso1")] == ["acción 2", "acción 3", "acción 4"]
    assert bit.entradas("caso1")[-1]["n"] == 5


def test_entradas_devuelve_copias():
    bit = Bitacora()
    bit.registrar("caso1", "otro", "x")
    bit.entradas("caso1")[0]["descripcion"] = "alterada"
    assert bit.entradas("caso1")[0]["descripcion"] == "x"
