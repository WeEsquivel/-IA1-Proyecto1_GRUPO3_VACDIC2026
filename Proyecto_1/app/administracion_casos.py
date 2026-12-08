"""API administración de casos clínicos.

Los datos se leen siempre desde Prolog. Los cambios se escriben en prolog/casoN.pl y se recargan.
Solo se editan los hechos básicos del caso; los criterios y las reglas no se tocan.
"""
from fastapi import APIRouter, Depends, HTTPException, Path as Ruta

from app.administracion import carpeta_de, opcional
from app.api import consultar, obtener_motor
from app.casos import CASO_ID, ArchivoCaso, CasoEntrada, CasoNuevo, texto_nuevo
from app.motor import Motor
from app.prolog_io import CERROJO_ARCHIVOS, ErrorEscritura, crear_y_cargar, escribir_y_recargar, leer_texto

router = APIRouter(prefix="/api/admin/casos")
CASO = Ruta(pattern=CASO_ID)


def _texto(valor) -> str:
    return str(valor)


def leer_caso(motor: Motor, caso: str):
    datos = consultar(motor, f"caso({caso}, Nombre, Motivo)")
    if not datos:
        return None
    p = consultar(motor, f"paciente({caso}, N, Edad, Peso, Emb, Alergias, Cronicas, Meds)")
    inicios = {f["Id"]: f["Dia"] for f in consultar(motor, opcional(f"inicio({caso}, Id, Dia)"))}
    paciente = None
    if p:
        f = p[0]
        paciente = {
            "nombre": f["N"], "edad": f["Edad"], "peso_kg": f["Peso"], "embarazo": f["Emb"],
            "alergias": f["Alergias"], "cronicas": f["Cronicas"], "medicamentos_actuales": f["Meds"],
        }
    return {
        "id": caso,
        "nombre": datos[0]["Nombre"],
        "motivo": datos[0]["Motivo"],
        "paciente": paciente,
        "enfermedades": [
            {"id": f["E"], "nombre": f["N"]} for f in consultar(motor, f"enfermedad({caso}, E, N)")
        ],
        "evidencias": [
            {"id": f["Id"], "tipo": f["Tipo"], "tema": f["Tema"], "valor": _texto(f["Valor"]),
             "texto": f["Texto"], "dia": inicios.get(f["Id"])}
            for f in consultar(motor, f"evidencia({caso}, Id, Tipo, Tema, Valor, Texto)")
        ],
        "antecedentes": [
            {"id": f["Id"], "tema": f["Tema"], "valor": _texto(f["Valor"]), "texto": f["Texto"]}
            for f in consultar(motor, f"antecedente({caso}, Id, Tema, Valor, Texto)")
        ],
        "declaraciones": [
            {"id": f["Id"], "quien": f["Quien"], "tema": f["Tema"], "valor": _texto(f["Valor"]), "texto": f["Texto"]}
            for f in consultar(motor, f"declaracion({caso}, Id, Quien, Tema, Valor, Texto)")
        ],
    }


def validar_referencias(motor: Motor, caso: str, datos: CasoEntrada) -> None:
    # Los criterios del caso no se editan aquí, así que no pueden quedar apuntando a algo que ya no existe.
    enfermedades = {e.id for e in datos.enfermedades}
    hallazgos = {h.id for grupo in (datos.evidencias, datos.antecedentes, datos.declaraciones) for h in grupo}
    errores = []
    for tabla in ("criterio", "exclusion"):
        for f in consultar(motor, opcional(f"{tabla}({caso}, E, Id)")):
            if f["E"] not in enfermedades:
                errores.append(f"La enfermedad «{f['E']}» tiene {tabla}s en el caso")
            if f["Id"] not in hallazgos:
                errores.append(f"El hallazgo «{f['Id']}» lo usan los {tabla}s del caso")
    for f in consultar(motor, opcional(f"sintoma_alarma({caso}, Id)")):
        if f["Id"] not in hallazgos:
            errores.append(f"El hallazgo «{f['Id']}» es un síntoma de alarma del caso")
    if errores:
        raise HTTPException(status_code=422, detail="; ".join(dict.fromkeys(errores)))


@router.get("")
def listar(motor: Motor = Depends(obtener_motor)):
    filas = consultar(motor, "caso(C, Nombre, Motivo)")
    return {"casos": [{"id": f["C"], "nombre": f["Nombre"], "motivo": f["Motivo"]} for f in filas]}


@router.get("/{caso}")
def detalle(caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    datos = leer_caso(motor, caso)
    if datos is None:
        raise HTTPException(status_code=404, detail="Caso no encontrado")
    return datos


@router.post("", status_code=201)
def crear(datos: CasoNuevo, motor: Motor = Depends(obtener_motor)):
    ruta = carpeta_de(motor) / f"{datos.id}.pl"
    contenido = datos.model_dump(exclude={"id"})
    with CERROJO_ARCHIVOS:
        if ruta.exists() or consultar(motor, f"caso({datos.id}, _, _)"):
            raise HTTPException(status_code=409, detail="Ya existe un caso con ese id")
        try:
            crear_y_cargar(motor, ruta, texto_nuevo(datos.id, contenido))
        except ErrorEscritura as error:
            raise HTTPException(status_code=500, detail=str(error)) from error
    return leer_caso(motor, datos.id)


@router.put("/{caso}")
def actualizar(datos: CasoEntrada, caso: str = CASO, motor: Motor = Depends(obtener_motor)):
    ruta = carpeta_de(motor) / f"{caso}.pl"
    actual = leer_caso(motor, caso)
    if actual is None or not ruta.is_file():
        raise HTTPException(status_code=404, detail="Caso no encontrado")
    validar_referencias(motor, caso, datos)
    contenido = datos.model_dump()
    with CERROJO_ARCHIVOS:
        archivo = ArchivoCaso(leer_texto(ruta))
        archivo.aplicar(caso, contenido, ids_evidencia_previas=[e["id"] for e in actual["evidencias"]])
        try:
            escribir_y_recargar(motor, ruta, archivo.a_texto())
        except ErrorEscritura as error:
            raise HTTPException(status_code=500, detail=str(error)) from error
        # Lo que el usuario ya había descubierto puede apuntar a hallazgos que cambiaron.
        consultar(motor, opcional(f"reiniciar({caso})"))
    return leer_caso(motor, caso)
