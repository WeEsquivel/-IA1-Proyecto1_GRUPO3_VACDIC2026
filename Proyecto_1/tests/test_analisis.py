"""Pruebas del análisis del caso (issue #25).

Tres capas:
- Con un motor simulado: formato de las respuestas y protecciones (nada sin descubrir, ids validados).
- La bitácora anota cada consulta de análisis.
- Contra la base de conocimiento REAL (prolog/), en un proceso aparte porque pyswip comparte un
  solo motor Prolog por proceso y no debe mezclarse con las demás pruebas.
"""
import re
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import bitacora as modulo
from app.analisis import router as analisis_router
from app.bitacora import RegistroDeAcciones, bitacora
from app.motor import ErrorMotor

RAIZ = Path(__file__).resolve().parent.parent


class MotorFalso:
    """Responde según el texto de la consulta. Una consulta desconocida falla con un mensaje claro."""

    def __init__(self, *respuestas, error=None):
        self.respuestas = respuestas
        self.error = error
        self.metas = []

    def consultar(self, meta):
        self.metas.append(meta)
        if self.error:
            raise self.error
        for patron, resultado in self.respuestas:
            m = re.fullmatch(patron, meta)
            if m:
                return resultado(m) if callable(resultado) else resultado
        raise AssertionError(f"MotorFalso no conoce esta consulta: {meta}")


CASO = (r"caso\((\w+), Nombre, Motivo\)", lambda m: [{"Nombre": "Caso", "Motivo": "Fiebre"}] if m[1] == "caso91" else [])

CRITERIOS = [
    CASO,
    (r"candidata\(caso91, E\), enfermedad\(caso91, E, Nombre\)",
     [{"E": "dengue", "Nombre": "Dengue"}, {"E": "influenza", "Nombre": "Influenza"}]),
    (r"compatible\(caso91, E, Ev\)", [{"E": "dengue", "Ev": ["e1", "e2"]}]),
    (r"excluida\(caso91, (\w+), Motivo\)", lambda m: [{"Motivo": "Antígeno negativo"}] if m[1] == "influenza" else []),
    (r"cumple_minimos\(caso91, (\w+)\)", lambda m: [{}] if m[1] == "dengue" else []),
    (r"no_descartable\(caso91, (\w+)\)", lambda m: [{}] if m[1] == "dengue" else []),
    (r"criterio\(caso91, (\w+), Id\), descubierto\(caso91, Id\), "
     r"\( evidencia\(caso91, Id, _, _, _, Texto\) ; antecedente\(caso91, Id, _, _, Texto\) \)",
     lambda m: [{"Id": "e1", "Texto": "Fiebre de 39 grados."}, {"Id": "a2", "Texto": "Picaduras de zancudo."}]
     if m[1] == "dengue" else []),
]

PARES = [
    {"A": "d2", "B": "e5"},        # declaración contra evidencia
    {"A": "d3", "B": "d4"},        # declaración contra declaración...
    {"A": "d4", "B": "d3"},        # ...que llega también en el otro orden
    {"A": "d9", "B": "a1"},        # declaración contra antecedente
    {"A": "RARO; halt", "B": "e1"},  # un id que no es válido
]
HALLAZGOS = {
    "d2": ("paciente", "No me ha salido ninguna erupción."),
    "d3": ("paciente", "No he tomado ningún medicamento."),
    "d4": ("paciente", "Ayer tomé ibuprofeno."),
    "d9": ("familiar", "Se queja de la cara desde hace dos semanas."),
}
CONTRADICCIONES = [
    CASO,
    (r"contradiccion\(caso91, A, B\), descubierto\(caso91, A\), descubierto\(caso91, B\)", PARES),
    (r"declaracion\(caso91, (\w+), Quien, Tema, Valor, Texto\)",
     lambda m: [{"Quien": HALLAZGOS[m[1]][0], "Texto": HALLAZGOS[m[1]][1]}] if m[1] in HALLAZGOS else []),
    (r"evidencia\(caso91, (\w+), Tipo, Tema, Valor, Texto\)",
     lambda m: [{"Tipo": "signo", "Texto": "Erupción en tronco y brazos."}] if m[1] == "e5" else []),
    (r"antecedente\(caso91, (\w+), Tema, Valor, Texto\)",
     lambda m: [{"Texto": "Alergia a la penicilina."}] if m[1] == "a1" else []),
]

PROBABILIDAD = [
    CASO,
    (r"probabilidad\(caso91, E, Nivel\), enfermedad\(caso91, E, Nombre\)",
     [{"E": "dengue", "Nivel": "alta", "Nombre": "Dengue"}, {"E": "influenza", "Nivel": "baja", "Nombre": "Influenza"}]),
]


@pytest.fixture
def entorno():
    bitacora.limpiar()

    def armar(motor):
        app = FastAPI()
        app.include_router(analisis_router)
        app.include_router(modulo.router)
        app.add_middleware(RegistroDeAcciones)
        app.state.motor = motor
        return TestClient(app), motor

    yield armar
    bitacora.limpiar()


def analisis(cliente, ruta, caso="caso91"):
    return cliente.get(f"/api/casos/{caso}/analisis/{ruta}")


# ---------------------------------------------------------------- criterios

def test_criterios_resume_cada_enfermedad(entorno):
    cliente, _ = entorno(MotorFalso(*CRITERIOS))
    datos = analisis(cliente, "criterios").json()
    dengue, influenza = datos["enfermedades"]
    assert dengue == {
        "id": "dengue", "nombre": "Dengue", "compatible": True, "cumple_minimos": True,
        "excluida": None, "no_descartable": True,
        "apoyos": [{"id": "e1", "texto": "Fiebre de 39 grados."}, {"id": "a2", "texto": "Picaduras de zancudo."}],
    }
    assert influenza["compatible"] is False and influenza["cumple_minimos"] is False
    assert influenza["excluida"] == "Antígeno negativo" and influenza["apoyos"] == []


# ---------------------------------------------------------------- contradicciones

def test_contradicciones_con_textos_y_sin_repetidos(entorno):
    cliente, _ = entorno(MotorFalso(*CONTRADICCIONES))
    pares = analisis(cliente, "contradicciones").json()["contradicciones"]
    assert len(pares) == 3                       # d3 y d4 solo una vez; el id raro se descarta
    assert pares[0]["a"] == {"id": "d2", "clase": "declaracion", "quien": "paciente", "texto": "No me ha salido ninguna erupción."}
    assert pares[0]["b"] == {"id": "e5", "clase": "evidencia", "texto": "Erupción en tronco y brazos."}
    assert (pares[1]["a"]["id"], pares[1]["b"]["id"]) == ("d3", "d4")
    assert pares[2]["b"] == {"id": "a1", "clase": "antecedente", "texto": "Alergia a la penicilina."}


def test_contradicciones_solo_pide_lo_ya_descubierto(entorno):
    cliente, motor = entorno(MotorFalso(*CONTRADICCIONES))
    analisis(cliente, "contradicciones")
    assert any("descubierto(caso91, A), descubierto(caso91, B)" in m for m in motor.metas)


def test_un_id_invalido_nunca_llega_a_prolog(entorno):
    cliente, motor = entorno(MotorFalso(*CONTRADICCIONES))
    analisis(cliente, "contradicciones")
    assert not any("halt" in m for m in motor.metas)


# ---------------------------------------------------------------- probabilidad y pista

def test_probabilidad_por_enfermedad(entorno):
    cliente, _ = entorno(MotorFalso(*PROBABILIDAD))
    assert analisis(cliente, "probabilidad").json()["probabilidades"] == [
        {"id": "dengue", "nombre": "Dengue", "nivel": "alta"},
        {"id": "influenza", "nombre": "Influenza", "nivel": "baja"},
    ]


def test_probabilidad_vacia_si_no_se_ha_descubierto_nada(entorno):
    cliente, _ = entorno(MotorFalso(CASO, (r"probabilidad\(caso91, E, Nivel\), enfermedad\(caso91, E, Nombre\)", [])))
    assert analisis(cliente, "probabilidad").json()["probabilidades"] == []


def test_pista(entorno):
    cliente, _ = entorno(MotorFalso(CASO, (r"pista\(caso91, Texto\)", [{"Texto": "Revisa las plaquetas."}])))
    assert analisis(cliente, "pista").json() == {"caso": "caso91", "pista": "Revisa las plaquetas."}


def test_pista_sin_respuesta(entorno):
    cliente, _ = entorno(MotorFalso(CASO, (r"pista\(caso91, Texto\)", [])))
    assert analisis(cliente, "pista").json()["pista"] is None


# ---------------------------------------------------------------- errores

@pytest.mark.parametrize("ruta", ["criterios", "contradicciones", "probabilidad", "pista"])
def test_caso_inexistente_da_404(entorno, ruta):
    cliente, _ = entorno(MotorFalso(*CRITERIOS))
    assert analisis(cliente, ruta, caso="caso92").status_code == 404


@pytest.mark.parametrize("ruta", ["criterios", "contradicciones", "probabilidad", "pista"])
def test_caso_mal_formado_da_422(entorno, ruta):
    cliente, motor = entorno(MotorFalso(*CRITERIOS))
    assert analisis(cliente, ruta, caso="otro").status_code == 422
    assert motor.metas == []


@pytest.mark.parametrize("ruta", ["criterios", "contradicciones", "probabilidad", "pista"])
def test_prolog_caido_da_503(entorno, ruta):
    cliente, _ = entorno(MotorFalso(error=ErrorMotor("fallo")))
    assert analisis(cliente, ruta).status_code == 503


def test_no_revela_el_diagnostico_probable(entorno):
    """El diagnóstico final (#26) es del usuario: ninguna consulta de análisis pide diagnostico_probable."""
    cliente, motor = entorno(MotorFalso(*CRITERIOS, *CONTRADICCIONES[1:], *PROBABILIDAD[1:],
                                        (r"pista\(caso91, Texto\)", [{"Texto": "x"}])))
    for ruta in ("criterios", "contradicciones", "probabilidad", "pista"):
        analisis(cliente, ruta)
    assert not any("diagnostico_probable" in m for m in motor.metas)


# ---------------------------------------------------------------- bitácora

def entradas(cliente):
    return cliente.get("/api/casos/caso91/bitacora").json()["entradas"]


def test_la_bitacora_anota_cada_consulta(entorno):
    cliente, _ = entorno(MotorFalso(
        *CRITERIOS, *CONTRADICCIONES[1:], *PROBABILIDAD[1:], (r"pista\(caso91, Texto\)", [{"Texto": "Revisa las plaquetas."}]),
    ))
    for ruta in ("criterios", "contradicciones", "probabilidad", "pista"):
        analisis(cliente, ruta)
    registro = entradas(cliente)
    assert [e["descripcion"] for e in registro] == [
        "Analizó los criterios de las enfermedades candidatas.",
        "Revisó las contradicciones: encontró 3.",
        "Consultó la probabilidad de cada enfermedad.",
        "Pidió una pista: «Revisa las plaquetas.»",
    ]
    assert [e["categoria"] for e in registro] == ["analisis", "analisis", "analisis", "pista"]


def test_bitacora_cuando_no_hay_nada_todavia(entorno):
    cliente, _ = entorno(MotorFalso(
        CASO,
        (r"contradiccion\(caso91, A, B\), descubierto\(caso91, A\), descubierto\(caso91, B\)", []),
        (r"probabilidad\(caso91, E, Nivel\), enfermedad\(caso91, E, Nombre\)", []),
        (r"pista\(caso91, Texto\)", []),
    ))
    for ruta in ("contradicciones", "probabilidad", "pista"):
        analisis(cliente, ruta)
    assert [e["descripcion"] for e in entradas(cliente)] == [
        "Revisó las contradicciones: todavía no encontró ninguna.",
        "Consultó la probabilidad de cada enfermedad. Todavía no hay información suficiente.",
    ]                                            # sin pista no hay nada que anotar


def test_lo_que_falla_no_se_anota(entorno):
    cliente, _ = entorno(MotorFalso(*CRITERIOS))
    analisis(cliente, "criterios", caso="caso92")        # 404
    assert entradas(cliente) == []
    cliente, motor = entorno(MotorFalso(error=ErrorMotor("fallo")))
    analisis(cliente, "criterios")                       # 503
    assert entradas(cliente) == []


def test_los_get_que_no_son_acciones_no_se_anotan(entorno):
    cliente, _ = entorno(MotorFalso())
    cliente.get("/api/casos/caso91/bitacora")
    assert entradas(cliente) == []


# ---------------------------------------------------------------- contra la base de conocimiento real

def test_contra_la_base_de_conocimiento_real():
    pytest.importorskip("pyswip")
    if not (RAIZ / "prolog" / "reglas.pl").is_file():
        pytest.skip("No hay prolog/reglas.pl")
    resultado = subprocess.run(
        [sys.executable, str(Path(__file__).with_name("_integracion_analisis.py"))],
        cwd=RAIZ, capture_output=True, text=True, timeout=180,
    )
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
