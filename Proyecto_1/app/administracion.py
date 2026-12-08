"""API administración: medicamentos y base de conocimiento.

Los datos se leen siempre desde Prolog. Los cambios se escriben en prolog/medicamentos.pl y se recargan.
"""
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path as Ruta
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, field_validator

from app.api import consultar, obtener_motor
from app.catalogo import Catalogo
from app.motor import CARPETA, Motor
from app.prolog_io import (
    ATOMO, CERROJO_ARCHIVOS, ErrorEscritura, escribir_y_recargar, leer_texto, ruta_prolog, texto_valido,
)

ARCHIVO_MEDICAMENTOS = "medicamentos.pl"
LIMITE_FILAS = 500
LIMITE_REGLAS = 200_000

router = APIRouter(prefix="/api/admin")

# Hechos que puede mostrar el visor (contrato, sección 3) y el nombre de sus columnas.
COLUMNAS = {
    "caso": ["Caso", "Nombre", "Motivo"],
    "paciente": ["Caso", "Nombre", "Edad", "Peso (kg)", "Embarazo", "Alergias", "Crónicas", "Medicamentos actuales"],
    "enfermedad": ["Caso", "Enfermedad", "Nombre"],
    "evidencia": ["Caso", "Id", "Tipo", "Tema", "Valor", "Texto"],
    "antecedente": ["Caso", "Id", "Tema", "Valor", "Texto"],
    "declaracion": ["Caso", "Id", "Quién", "Tema", "Valor", "Texto"],
    "criterio": ["Caso", "Enfermedad", "Hallazgo"],
    "exclusion": ["Caso", "Enfermedad", "Hallazgo"],
    "inicio": ["Caso", "Hallazgo", "Día"],
    "sintoma_alarma": ["Caso", "Hallazgo"],
    "asociada": ["Caso", "Enfermedad", "Otra"],
    "medicamento": ["Id", "Principio activo", "Indicaciones", "Contraindicaciones", "Interacciones", "Dosis"],
    "indicado": ["Enfermedad", "Medicamento"],
    "alternativa_de": ["Descartado", "Alterno"],
    "requiere_medico": ["Medicamento"],
}


# ---------------------------------------------------------------- modelos

def _sin_control(valor: str) -> str:
    if not texto_valido(valor):
        raise ValueError("no puede tener saltos de línea ni caracteres de control")
    return valor


TextoCorto = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120), AfterValidator(_sin_control)]
TextoLargo = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=400), AfterValidator(_sin_control)]
Atomo = Annotated[str, StringConstraints(pattern=ATOMO)]


class MedicamentoEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    principio: TextoCorto
    indicaciones: list[TextoCorto] = Field(min_length=1, max_length=10)
    contraindicaciones: list[Atomo] = Field(default_factory=list, max_length=30)
    interacciones: list[Atomo] = Field(default_factory=list, max_length=30)
    dosis: TextoLargo
    indicado_para: list[Atomo] = Field(default_factory=list, max_length=30)
    alternativas: list[Atomo] = Field(default_factory=list, max_length=5)
    requiere_medico: bool = False

    @field_validator("indicaciones", "contraindicaciones", "interacciones", "indicado_para", "alternativas")
    @classmethod
    def sin_repetidos(cls, valores):
        return list(dict.fromkeys(valores))


class MedicamentoNuevo(MedicamentoEntrada):
    id: Atomo


# ---------------------------------------------------------------- lectura desde Prolog

def opcional(meta: str) -> str:
    """Consulta que no falla si el predicado todavía no existe en la base."""
    return f"catch(({meta}), error(existence_error(procedure, _), _), fail)"


def carpeta_de(motor: Motor) -> Path:
    return Path(getattr(motor, "_carpeta", CARPETA))


def leer_estado(motor: Motor) -> dict:
    filas = consultar(motor, "medicamento(Id, P, I, C, N, D)")
    indicados = consultar(motor, "indicado(E, M)")
    alternativas = consultar(motor, opcional("alternativa_de(D, A)"))
    requieren = {f["M"] for f in consultar(motor, opcional("requiere_medico(M)"))}
    enfermedades = {f["E"]: f["N"] for f in consultar(motor, "enfermedad(C, E, N)")}
    for f in indicados:
        enfermedades.setdefault(f["E"], f["E"])

    medicamentos = [
        {
            "id": f["Id"],
            "principio": f["P"],
            "indicaciones": f["I"],
            "contraindicaciones": f["C"],
            "interacciones": f["N"],
            "dosis": f["D"],
            "indicado_para": [i["E"] for i in indicados if i["M"] == f["Id"]],
            "alternativas": [a["A"] for a in alternativas if a["D"] == f["Id"]],
            "requiere_medico": f["Id"] in requieren,
        }
        for f in filas
    ]
    return {
        "medicamentos": medicamentos,
        "enfermedades": [{"id": e, "nombre": n} for e, n in sorted(enfermedades.items())],
    }


def validar_referencias(id_med: str, datos: MedicamentoEntrada, estado: dict) -> None:
    ids = {m["id"] for m in estado["medicamentos"]}
    conocidas = {e["id"] for e in estado["enfermedades"]}
    errores = []
    for otro in datos.alternativas:
        if otro == id_med:
            errores.append("Un medicamento no puede ser alternativa de sí mismo")
        elif otro not in ids:
            errores.append(f"La alternativa «{otro}» no existe en el catálogo")
    if conocidas:
        for enf in datos.indicado_para:
            if enf not in conocidas:
                errores.append(f"La enfermedad «{enf}» no existe en los casos cargados")
    if errores:
        raise HTTPException(status_code=422, detail="; ".join(errores))


def cargar_utf8(motor: Motor) -> None:
    #Vuelve a cargar medicamentos.pl declarando UTF-8, sin escribir nada en el archivo.
    ruta = carpeta_de(motor) / ARCHIVO_MEDICAMENTOS
    if ruta.is_file():
        consultar(motor, f"load_files({ruta_prolog(ruta)}, [encoding(utf8)])")


def motor_admin(motor: Motor = Depends(obtener_motor)) -> Motor:
    cargar_utf8(motor)
    return motor


def guardar(motor: Motor, operacion) -> None:
    ruta = carpeta_de(motor) / ARCHIVO_MEDICAMENTOS
    with CERROJO_ARCHIVOS:
        try:
            catalogo = Catalogo(leer_texto(ruta))
        except FileNotFoundError as error:
            raise HTTPException(status_code=500, detail="No existe prolog/medicamentos.pl") from error
        operacion(catalogo)
        try:
            escribir_y_recargar(motor, ruta, catalogo.a_texto())
        except ErrorEscritura as error:
            raise HTTPException(status_code=500, detail=str(error)) from error


def buscar(estado: dict, id_med: str):
    return next((m for m in estado["medicamentos"] if m["id"] == id_med), None)


# ---------------------------------------------------------------- medicamentos

@router.get("/medicamentos")
def listar_medicamentos(motor: Motor = Depends(motor_admin)):
    return leer_estado(motor)


@router.post("/medicamentos", status_code=201)
def crear_medicamento(datos: MedicamentoNuevo, motor: Motor = Depends(motor_admin)):
    estado = leer_estado(motor)
    if buscar(estado, datos.id):
        raise HTTPException(status_code=409, detail="Ya existe un medicamento con ese id")
    validar_referencias(datos.id, datos, estado)
    guardar(motor, lambda catalogo: catalogo.crear(datos.model_dump()))
    return buscar(leer_estado(motor), datos.id)


@router.put("/medicamentos/{id_med}")
def actualizar_medicamento(
    datos: MedicamentoEntrada,
    id_med: str = Ruta(pattern=ATOMO),
    motor: Motor = Depends(motor_admin),
):
    estado = leer_estado(motor)
    if not buscar(estado, id_med):
        raise HTTPException(status_code=404, detail="Medicamento no encontrado")
    validar_referencias(id_med, datos, estado)
    guardar(motor, lambda catalogo: catalogo.actualizar({**datos.model_dump(), "id": id_med}))
    return buscar(leer_estado(motor), id_med)


@router.delete("/medicamentos/{id_med}")
def eliminar_medicamento(id_med: str = Ruta(pattern=ATOMO), motor: Motor = Depends(motor_admin)):
    estado = leer_estado(motor)
    if not buscar(estado, id_med):
        raise HTTPException(status_code=404, detail="Medicamento no encontrado")
    usado_por = [m["id"] for m in estado["medicamentos"] if id_med in m["alternativas"] and m["id"] != id_med]
    if usado_por:
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar: es alternativa de " + ", ".join(usado_por),
        )
    guardar(motor, lambda catalogo: catalogo.eliminar(id_med))
    return {"eliminado": id_med}


# ---------------------------------------------------------------- base de conocimiento

@router.get("/conocimiento")
def conocimiento(motor: Motor = Depends(motor_admin)):
    carpeta = carpeta_de(motor)
    nombres = ["reglas.pl", "medicamentos.pl"] + sorted(p.name for p in carpeta.glob("caso*.pl"))
    hechos = []
    for nombre, columnas in COLUMNAS.items():
        variables = ", ".join(f"A{i}" for i in range(len(columnas)))
        filas = consultar(motor, opcional(f"aggregate_all(count, {nombre}({variables}), N)"))
        hechos.append({
            "predicado": nombre,
            "columnas": columnas,
            "total": filas[0]["N"] if filas else 0,
        })
    return {"archivos": [n for n in nombres if (carpeta / n).is_file()], "hechos": hechos}


@router.get("/conocimiento/hechos/{predicado}")
def hechos(predicado: str = Ruta(pattern=ATOMO), motor: Motor = Depends(motor_admin)):
    if predicado not in COLUMNAS:
        raise HTTPException(status_code=404, detail="Hecho desconocido")
    columnas = COLUMNAS[predicado]
    variables = [f"A{i}" for i in range(len(columnas))]
    filas = consultar(motor, opcional(f"{predicado}({', '.join(variables)})"))
    return {
        "predicado": predicado,
        "columnas": columnas,
        "total": len(filas),
        "filas": [[f[v] for v in variables] for f in filas[:LIMITE_FILAS]],
    }


@router.get("/conocimiento/reglas")
def reglas(motor: Motor = Depends(motor_admin)):
    ruta = carpeta_de(motor) / "reglas.pl"
    if not ruta.is_file():
        return {"archivo": "reglas.pl", "existe": False, "contenido": ""}
    contenido = ruta.read_text(encoding="utf-8", errors="replace")
    return {"archivo": "reglas.pl", "existe": True, "contenido": contenido[:LIMITE_REGLAS]}
