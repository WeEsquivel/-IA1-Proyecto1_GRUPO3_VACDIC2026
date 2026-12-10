"""Comprueba /api/casos/{caso}/analisis/... contra la base de conocimiento (carpeta prolog/).

No es una prueba de pytest por sí sola: la lanza test_analisis.py en un proceso aparte.
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import bitacora as modulo  # noqa: E402
from app.analisis import router as analisis  # noqa: E402
from app.api import router as api  # noqa: E402
from app.consulta import router as consulta  # noqa: E402
from app.motor import Motor  # noqa: E402

# Una declaración y la otra parte con la que choca, en cada caso (ver los comentarios de cada caso*.pl).
PAR = {"caso1": ("d2", "e5"), "caso2": ("d3", "e4"), "caso3": ("d4", "a3")}
CASOS = [c for c in PAR if (RAIZ / "prolog" / f"{c}.pl").is_file()]

motor = Motor()
motor.cargar()
app = FastAPI()
for router in (api, consulta, modulo.router, analisis):
    app.include_router(router)
app.add_middleware(modulo.RegistroDeAcciones)
app.state.motor = motor
cliente = TestClient(app)


def consultar(caso, ruta):
    respuesta = cliente.get(f"/api/casos/{caso}/analisis/{ruta}")
    assert respuesta.status_code == 200, (caso, ruta, respuesta.status_code, respuesta.text)
    return respuesta.json()


def revelar(caso, id_):
    assert cliente.post(f"/api/casos/{caso}/revelar/{id_}").status_code == 200


def comprobar(caso):
    cliente.post(f"/api/casos/{caso}/reiniciar")
    a, b = PAR[caso]

    # 1. Sin descubrir nada, el sistema no sabe ni muestra nada.
    enfermedades = consultar(caso, "criterios")["enfermedades"]
    assert len(enfermedades) == 4, enfermedades
    for e in enfermedades:
        assert (e["compatible"], e["cumple_minimos"], e["excluida"], e["apoyos"]) == (False, False, None, []), e
    assert consultar(caso, "contradicciones")["contradicciones"] == []
    assert consultar(caso, "probabilidad")["probabilidades"] == []
    assert consultar(caso, "pista")["pista"], "debería haber una pista aunque no se haya descubierto nada"

    # 2. Una sola de las dos partes no es una contradicción; con las dos, sí, y con sus textos.
    revelar(caso, a)
    assert consultar(caso, "contradicciones")["contradicciones"] == [], "mostró una contradicción con una parte sin descubrir"
    revelar(caso, b)
    pares = consultar(caso, "contradicciones")["contradicciones"]
    assert any({p["a"]["id"], p["b"]["id"]} == {a, b} for p in pares), pares
    for p in pares:
        assert p["a"]["texto"] and p["b"]["texto"], p
        assert "hallazgo" not in (p["a"]["clase"], p["b"]["clase"]), p
    ids = [frozenset((p["a"]["id"], p["b"]["id"])) for p in pares]
    assert len(ids) == len(set(ids)), "hay contradicciones repetidas"

    # 3. Con todo descubierto, exactamente una enfermedad llega a probabilidad alta.
    for fila in motor.consultar(f"hallazgo({caso}, Id, _, _)"):
        revelar(caso, fila["Id"])
    enfermedades = {e["id"]: e for e in consultar(caso, "criterios")["enfermedades"]}
    niveles = {p["id"]: p["nivel"] for p in consultar(caso, "probabilidad")["probabilidades"]}
    assert sorted(niveles.values()).count("alta") == 1, niveles
    alta = next(e for e, n in niveles.items() if n == "alta")
    assert enfermedades[alta]["compatible"] and enfermedades[alta]["cumple_minimos"] and enfermedades[alta]["excluida"] is None
    for id_, nivel in niveles.items():
        if enfermedades[id_]["excluida"]:
            assert nivel == "baja", (id_, nivel)
    assert all(a["texto"] for e in enfermedades.values() for a in e["apoyos"])

    # 4. La bitácora anotó las consultas.
    categorias = {e["categoria"] for e in cliente.get(f"/api/casos/{caso}/bitacora").json()["entradas"]}
    assert {"analisis", "pista"} <= categorias, categorias

    # 5. Datos concretos del caso 1, que se pueden razonar a mano con caso1.pl.
    if caso == "caso1":
        assert niveles["dengue"] == "alta"
        assert enfermedades["faringitis"]["excluida"] and enfermedades["influenza"]["excluida"]
        assert enfermedades["covid19"]["excluida"] is None and enfermedades["covid19"]["no_descartable"] is True
        todos = {frozenset((p["a"]["id"], p["b"]["id"])) for p in consultar(caso, "contradicciones")["contradicciones"]}
        assert {frozenset(("d2", "e5")), frozenset(("d3", "d4"))} <= todos, todos

    cliente.post(f"/api/casos/{caso}/reiniciar")
    assert consultar(caso, "contradicciones")["contradicciones"] == [], "reiniciar no limpió lo descubierto"
    print(f"OK {caso}: criterios, contradicciones, probabilidad, pista y bitácora")


if not CASOS:
    raise SystemExit("No hay ningún caso en prolog/")
for caso in CASOS:
    comprobar(caso)
