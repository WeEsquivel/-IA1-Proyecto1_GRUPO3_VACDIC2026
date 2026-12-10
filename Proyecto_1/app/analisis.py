"""Análisis del caso.

Lo que el sistema puede decirle al usuario con lo que ya descubrió: qué criterios cumple cada enfermedad, qué se contradice, qué tan probable es cada enfermedad.
Toda la deducción la hace Prolog (contrato, secciones 4 y 8); aquí solo se consulta y se da formato.
"""
import re

from fastapi import APIRouter, Depends, HTTPException

from app.api import CASO, consultar, obtener_motor
from app.motor import Motor

router = APIRouter(prefix="/api/casos/{caso}/analisis")

# Los identificadores salen de Prolog, pero se validan antes de volver a usarlos en una consulta.
ID = re.compile(r"^[a-z][a-z0-9_]*$")


def exigir_caso(motor: Motor, caso: str) -> None:
    if not consultar(motor, f"caso({caso}, Nombre, Motivo)"):
        raise HTTPException(status_code=404, detail="Caso no encontrado")


@router.get("/criterios")
def criterios(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    # Para cada enfermedad candidata: compatibilidad, criterios mínimos, exclusión y hallazgos que la apoyan.
    exigir_caso(motor, caso)
    candidatas = consultar(motor, f"candidata({caso}, E), enfermedad({caso}, E, Nombre)")
    compatibles = {f["E"] for f in consultar(motor, f"compatible({caso}, E, Ev)")}
    enfermedades = []
    for fila in candidatas:
        enf = fila["E"]
        if not ID.match(enf):
            continue
        excluida = consultar(motor, f"excluida({caso}, {enf}, Motivo)")
        apoyos = consultar(
            motor,
            f"criterio({caso}, {enf}, Id), descubierto({caso}, Id), "
            f"( evidencia({caso}, Id, _, _, _, Texto) ; antecedente({caso}, Id, _, _, Texto) )",
        )
        enfermedades.append({
            "id": enf,
            "nombre": fila["Nombre"],
            "compatible": enf in compatibles,
            "cumple_minimos": bool(consultar(motor, f"cumple_minimos({caso}, {enf})")),
            "excluida": excluida[0]["Motivo"] if excluida else None,
            "no_descartable": bool(consultar(motor, f"no_descartable({caso}, {enf})")),
            "apoyos": [{"id": a["Id"], "texto": a["Texto"]} for a in apoyos],
        })
    return {"caso": caso, "enfermedades": enfermedades}


def detalle_hallazgo(motor: Motor, caso: str, id_: str) -> dict:
    # Texto y clase (declaración, evidencia o antecedente) de un hallazgo.
    filas = consultar(motor, f"declaracion({caso}, {id_}, Quien, Tema, Valor, Texto)")
    if filas:
        return {"id": id_, "clase": "declaracion", "quien": filas[0]["Quien"], "texto": filas[0]["Texto"]}
    filas = consultar(motor, f"evidencia({caso}, {id_}, Tipo, Tema, Valor, Texto)")
    if filas:
        return {"id": id_, "clase": "evidencia", "texto": filas[0]["Texto"]}
    filas = consultar(motor, f"antecedente({caso}, {id_}, Tema, Valor, Texto)")
    if filas:
        return {"id": id_, "clase": "antecedente", "texto": filas[0]["Texto"]}
    return {"id": id_, "clase": "hallazgo", "texto": id_}


@router.get("/contradicciones")
def contradicciones(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    # Pares de hallazgos que se contradicen y que el usuario ya descubrió.
    exigir_caso(motor, caso)
    # La condición `descubierto` va dentro de la consulta a Prolog: nunca se muestra algo no revelado.
    filas = consultar(
        motor,
        f"contradiccion({caso}, A, B), descubierto({caso}, A), descubierto({caso}, B)",
    )
    vistos = set()
    pares = []
    for fila in filas:
        a, b = fila["A"], fila["B"]
        if not (ID.match(a) and ID.match(b)):
            continue
        # Dos declaraciones que se contradicen aparecen en los dos órdenes: se cuentan una vez.
        clave = frozenset((a, b))
        if clave in vistos:
            continue
        vistos.add(clave)
        pares.append({"a": detalle_hallazgo(motor, caso, a), "b": detalle_hallazgo(motor, caso, b)})
    return {"caso": caso, "contradicciones": pares}


@router.get("/probabilidad")
def probabilidad(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    # Nivel de probabilidad de cada enfermedad. Vacío mientras no se haya descubierto nada.
    exigir_caso(motor, caso)
    filas = consultar(motor, f"probabilidad({caso}, E, Nivel), enfermedad({caso}, E, Nombre)")
    return {
        "caso": caso,
        "probabilidades": [{"id": f["E"], "nombre": f["Nombre"], "nivel": f["Nivel"]} for f in filas],
    }


@router.get("/pista")
def pista(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    exigir_caso(motor, caso)
    filas = consultar(motor, f"pista({caso}, Texto)")
    return {"caso": caso, "pista": filas[0]["Texto"] if filas else None}
