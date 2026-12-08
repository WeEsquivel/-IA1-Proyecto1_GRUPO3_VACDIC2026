from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Path as Ruta, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app.api import CASO, consultar, obtener_motor
from app.motor import Motor

BASE = Path(__file__).resolve().parent

router = APIRouter()
plantillas = Jinja2Templates(directory=BASE / "templates")

Tipo = Literal["paciente", "familiar", "antecedentes"]
Examen = Literal["examen", "pruebas"]
TIPOS_EXAMEN = {"examen": "(Tipo = sintoma ; Tipo = signo)", "pruebas": "Tipo = prueba"}


def declaraciones(filas):
    return [
        {"id": f["Id"], "quien": f["Quien"], "tema": f["Tema"], "valor": f["Valor"], "texto": f["Texto"]}
        for f in filas
    ]


def antecedentes(filas):
    return [
        {"id": f["Id"], "tema": f["Tema"], "valor": f["Valor"], "texto": f["Texto"]}
        for f in filas
    ]


def hallazgos(filas):
    return [
        {"id": f["Id"], "tipo": f["Tipo"], "tema": f["Tema"], "valor": f["Valor"], "texto": f["Texto"]}
        for f in filas
    ]


@router.get("/consulta", response_class=HTMLResponse)
def pagina_consulta(request: Request):
    return plantillas.TemplateResponse(request, "consulta.html", {"seccion": "consulta"})


@router.get("/consulta/{caso}", response_class=HTMLResponse)
def pagina_caso(request: Request, caso: str = CASO):
    return plantillas.TemplateResponse(request, "caso.html", {"seccion": "consulta", "caso": caso})


@router.get("/medicamentos", response_class=HTMLResponse)
def pagina_medicamentos(request: Request):
    return plantillas.TemplateResponse(request, "medicamentos.html", {"seccion": "medicamentos"})


@router.get("/administracion", response_class=HTMLResponse)
def pagina_administracion(request: Request):
    return plantillas.TemplateResponse(request, "administracion.html", {"seccion": "administracion"})


@router.get("/api/casos")
def casos(motor: Motor = Depends(obtener_motor)):
    filas = consultar(motor, "caso(C, Nombre, Motivo)")
    con_progreso = {f["C"] for f in consultar(motor, "descubierto(C, Id)")}
    return {
        "casos": [
            {
                "id": f["C"],
                "nombre": f["Nombre"],
                "motivo": f["Motivo"],
                "estado": "en_investigacion" if f["C"] in con_progreso else "sin_iniciar",
            }
            for f in filas
        ]
    }


@router.get("/api/casos/{caso}")
def detalle(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    datos = consultar(motor, f"caso({caso}, Nombre, Motivo)")
    if not datos:
        raise HTTPException(status_code=404, detail="Caso no encontrado")
    pacientes = consultar(
        motor, f"paciente({caso}, Nombre, Edad, Peso, Embarazo, Alergias, Cronicas, Meds)"
    )
    candidatas = consultar(motor, f"candidata({caso}, E), enfermedad({caso}, E, Nombre)")
    paciente = None
    if pacientes:
        p = pacientes[0]
        paciente = {
            "nombre": p["Nombre"],
            "edad": p["Edad"],
            "peso_kg": p["Peso"],
            "embarazo": p["Embarazo"],
            "alergias": p["Alergias"],
            "cronicas": p["Cronicas"],
            "medicamentos_actuales": p["Meds"],
        }
    return {
        "caso": caso,
        "nombre": datos[0]["Nombre"],
        "motivo": datos[0]["Motivo"],
        "paciente": paciente,
        "candidatas": [{"id": f["E"], "nombre": f["Nombre"]} for f in candidatas],
    }


@router.get("/api/casos/{caso}/interrogatorio")
def interrogatorio(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    reveladas = consultar(
        motor, f"declaracion({caso}, Id, Quien, Tema, Valor, Texto), descubierto({caso}, Id)"
    )
    pendientes = consultar(
        motor, f"declaracion({caso}, Id, Quien, Tema, Valor, Texto), \\+ descubierto({caso}, Id)"
    )
    previos = consultar(
        motor, f"antecedente({caso}, Id, Tema, Valor, Texto), descubierto({caso}, Id)"
    )
    previos_pendientes = consultar(
        motor, f"antecedente({caso}, Id, Tema, Valor, Texto), \\+ descubierto({caso}, Id)"
    )
    return {
        "caso": caso,
        "declaraciones": declaraciones(reveladas),
        "antecedentes": antecedentes(previos),
        "pendientes": {
            "paciente": sum(1 for f in pendientes if f["Quien"] == "paciente"),
            "familiar": sum(1 for f in pendientes if f["Quien"] == "familiar"),
            "antecedentes": len(previos_pendientes),
        },
    }


@router.post("/api/casos/{caso}/interrogar/{tipo}")
def interrogar(caso: str = CASO, tipo: Tipo = Ruta(), motor: Motor = Depends(obtener_motor)):
    if tipo == "antecedentes":
        filas = consultar(
            motor, f"antecedente({caso}, Id, Tema, Valor, Texto), \\+ descubierto({caso}, Id)"
        )
    else:
        filas = consultar(
            motor,
            f"declaracion({caso}, Id, {tipo}, Tema, Valor, Texto), \\+ descubierto({caso}, Id)",
        )
    if not filas:
        return {"caso": caso, "tipo": tipo, "revelado": None}
    fila = filas[0]
    consultar(motor, f"revelar({caso}, {fila['Id']})")
    item = {"id": fila["Id"], "tema": fila["Tema"], "valor": fila["Valor"], "texto": fila["Texto"]}
    if tipo != "antecedentes":
        item["quien"] = tipo
    return {"caso": caso, "tipo": tipo, "revelado": item}


def meta_examen(caso, examen, pendiente):
    negacion = "\\+ " if pendiente else ""
    return (
        f"evidencia({caso}, Id, Tipo, Tema, Valor, Texto), {TIPOS_EXAMEN[examen]}, "
        f"{negacion}descubierto({caso}, Id)"
    )


@router.get("/api/casos/{caso}/examen")
def examen(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    resultado = {"caso": caso}
    pendientes = {}
    for clave in TIPOS_EXAMEN:
        resultado[clave] = hallazgos(consultar(motor, meta_examen(caso, clave, False)))
        pendientes[clave] = len(consultar(motor, meta_examen(caso, clave, True)))
    resultado["pendientes"] = pendientes
    return resultado


@router.post("/api/casos/{caso}/examinar/{tipo}")
def examinar(caso: str = CASO, tipo: Examen = Ruta(), motor: Motor = Depends(obtener_motor)):
    filas = consultar(motor, meta_examen(caso, tipo, True))
    if not filas:
        return {"caso": caso, "tipo": tipo, "revelado": None}
    consultar(motor, f"revelar({caso}, {filas[0]['Id']})")
    return {"caso": caso, "tipo": tipo, "revelado": hallazgos(filas[:1])[0]}


@router.get("/api/casos/{caso}/linea-temporal")
def linea_temporal(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    filas = consultar(
        motor,
        f"evidencia({caso}, Id, Tipo, Tema, Valor, Texto), descubierto({caso}, Id), inicio({caso}, Id, Dia)",
    )
    eventos = [{**hallazgos([f])[0], "dia": f["Dia"]} for f in filas]
    return {"caso": caso, "eventos": sorted(eventos, key=lambda e: e["dia"])}


class Propuesta(BaseModel):
    enfermedad: str = Field(pattern=r"^[a-z][a-z0-9_]*$")


def reglas_de(motor, caso, conclusion):
    filas = consultar(motor, f"explicacion({caso}, {conclusion}, Reglas), member(regla(N, T), Reglas)")
    return [{"nombre": f["N"], "texto": f["T"]} for f in filas]


def nombre_enfermedad(motor, caso, enfermedad):
    filas = consultar(motor, f"enfermedad({caso}, {enfermedad}, Nombre)")
    return filas[0]["Nombre"] if filas else enfermedad


def nombre_medicamento(motor, med):
    filas = consultar(motor, f"medicamento({med}, Nombre, _, _, _, _)")
    return filas[0]["Nombre"] if filas else med


@router.get("/api/casos/{caso}/resultado")
def resultado(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    probable = consultar(motor, f"diagnostico_probable({caso}, E)")
    sistema = None
    if probable:
        enf = probable[0]["E"]
        sistema = {
            "id": enf,
            "nombre": nombre_enfermedad(motor, caso, enf),
            "reglas": reglas_de(motor, caso, f"diagnostico({enf})"),
        }
    niveles = consultar(motor, f"probabilidad({caso}, E, Nivel)")
    seguros = [
        {
            "id": f["M"],
            "nombre": nombre_medicamento(motor, f["M"]),
            "reglas": reglas_de(motor, caso, f"medicamento_seguro({f['M']})"),
        }
        for f in consultar(motor, f"med_seguro({caso}, M)")
    ]
    alternativas = {
        f["D"]: f["A"] for f in consultar(motor, f"alternativa({caso}, D, A)")
    }
    descartados = [
        {
            "id": f["M"],
            "nombre": nombre_medicamento(motor, f["M"]),
            "motivo": f["Motivo"],
            "alternativa": alternativas.get(f["M"]),
            "reglas": reglas_de(motor, caso, f"medicamento_descartado({f['M']})"),
        }
        for f in consultar(motor, f"med_descartado({caso}, M, Motivo)")
    ]
    referir = [f["Motivo"] for f in consultar(motor, f"referir_medico({caso}, Motivo)")]
    return {
        "caso": caso,
        "sistema": sistema,
        "probabilidades": [
            {"id": f["E"], "nombre": nombre_enfermedad(motor, caso, f["E"]), "nivel": f["Nivel"]}
            for f in niveles
        ],
        "seguros": seguros,
        "descartados": descartados,
        "referir": referir,
    }


@router.post("/api/casos/{caso}/diagnosticar")
def diagnosticar(propuesta: Propuesta, caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    enf = propuesta.enfermedad
    if not consultar(motor, f"candidata({caso}, {enf})"):
        raise HTTPException(status_code=422, detail="La enfermedad no es candidata de este caso")
    probable = consultar(motor, f"diagnostico_probable({caso}, E)")
    coincide = bool(consultar(motor, f"diagnostico_probable({caso}, {enf})"))
    return {
        "caso": caso,
        "elegido": {"id": enf, "nombre": nombre_enfermedad(motor, caso, enf)},
        "sistema": (
            {"id": probable[0]["E"], "nombre": nombre_enfermedad(motor, caso, probable[0]["E"])}
            if probable
            else None
        ),
        "coincide": coincide,
    }
