"""Edición de los hechos básicos de un caso en prolog/casoN.pl.

Solo se reescriben las cláusulas de caso/3, paciente/8, enfermedad/3, evidencia/6,
antecedente/5, declaracion/6 e inicio/3 del caso que cambia. Los criterios, las
exclusiones y el resto de hechos del archivo no se tocan.
"""
import re
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field, StringConstraints, model_validator

from app.prolog_io import ATOMO, atomo, cadena, lista_atomos, texto_valido

CASO_ID = r"^caso[0-9]{1,6}$"
RE_NUMERO = re.compile(r"^-?[0-9]+(\.[0-9]+)?$")
RE_ATOMO = re.compile(ATOMO)

# Cantidades que fija el contrato (docs/contrato.md, sección 3).
CANTIDADES = {"enfermedades": 4, "evidencias": 10, "antecedentes": 5, "declaraciones": 5}

CODIFICACION = ":- encoding(utf8)."
MARCA = "% Agregado desde el módulo administrativo"
PREDICADOS_BASICOS = [
    "caso/3", "paciente/8", "enfermedad/3", "evidencia/6", "antecedente/5",
    "declaracion/6", "inicio/3", "criterio/3", "evolucion/4", "minimos/5",
    "exclusion/3", "no_concluyente/4", "sintoma_alarma/2", "umbral_alarma/3",
    "alarma_con/3", "asociada/3",
]
CABECERA = (
    ":- multifile " + ",\n             ".join(", ".join(PREDICADOS_BASICOS[i:i + 5]) for i in range(0, len(PREDICADOS_BASICOS), 5)) + ".\n"
    ":- discontiguous " + ",\n                 ".join(", ".join(PREDICADOS_BASICOS[i:i + 5]) for i in range(0, len(PREDICADOS_BASICOS), 5)) + "."
)


# ---------------------------------------------------------------- modelos

def _sin_control(valor: str) -> str:
    if not texto_valido(valor):
        raise ValueError("no puede tener saltos de línea ni caracteres de control")
    return valor


def _a_texto(valor):
    return str(valor) if isinstance(valor, (int, float)) and not isinstance(valor, bool) else valor


def _valor(valor: str) -> str:
    if RE_NUMERO.match(valor) or RE_ATOMO.match(valor):
        return valor
    raise ValueError("debe ser si, no, un número o un identificador en minúsculas")


TextoCorto = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120), AfterValidator(_sin_control)]
TextoLargo = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=400), AfterValidator(_sin_control)]
Atomo = Annotated[str, StringConstraints(pattern=ATOMO)]
Valor = Annotated[str, BeforeValidator(_a_texto), StringConstraints(strip_whitespace=True, max_length=60), AfterValidator(_valor)]


class Paciente(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: TextoCorto
    edad: int = Field(ge=0, le=120)
    peso_kg: float = Field(gt=0, le=400)
    embarazo: Literal["si", "no"]
    alergias: list[Atomo] = Field(default_factory=list, max_length=30)
    cronicas: list[Atomo] = Field(default_factory=list, max_length=30)
    medicamentos_actuales: list[Atomo] = Field(default_factory=list, max_length=30)


class Enfermedad(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: Atomo
    nombre: TextoCorto


class Evidencia(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: Atomo
    tipo: Literal["sintoma", "signo", "prueba"]
    tema: Atomo
    valor: Valor
    texto: TextoLargo
    dia: int | None = Field(default=None, ge=0, le=365)


class Antecedente(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: Atomo
    tema: Atomo
    valor: Valor
    texto: TextoLargo


class Declaracion(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: Atomo
    quien: Literal["paciente", "familiar"]
    tema: Atomo
    valor: Valor
    texto: TextoLargo


class CasoEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: TextoCorto
    motivo: TextoLargo
    paciente: Paciente
    enfermedades: list[Enfermedad]
    evidencias: list[Evidencia]
    antecedentes: list[Antecedente]
    declaraciones: list[Declaracion]

    @model_validator(mode="after")
    def revisar(self):
        errores = []
        for campo, cantidad in CANTIDADES.items():
            if len(getattr(self, campo)) != cantidad:
                errores.append(f"{campo} debe tener {cantidad} elementos")
        enfermedades = [e.id for e in self.enfermedades]
        if len(set(enfermedades)) != len(enfermedades):
            errores.append("Hay enfermedades con el mismo id")
        hallazgos = [h.id for grupo in (self.evidencias, self.antecedentes, self.declaraciones) for h in grupo]
        if len(set(hallazgos)) != len(hallazgos):
            errores.append("Hay hallazgos con el mismo id")
        if errores:
            raise ValueError("; ".join(errores))
        return self


class CasoNuevo(CasoEntrada):
    id: Annotated[str, StringConstraints(pattern=CASO_ID)]


# ---------------------------------------------------------------- Prolog

def valor_prolog(valor: str) -> str:
    return valor if RE_NUMERO.match(valor) else atomo(valor)


def numero(valor) -> str:
    return str(int(valor)) if float(valor) == int(valor) else repr(float(valor))


def bloques(caso: str, d: dict) -> dict:
    """Líneas de cada predicado para el caso `caso` a partir de los datos validados."""
    p = d["paciente"]
    c = atomo(caso)
    return {
        "caso": [f"caso({c}, {cadena(d['nombre'])}, {cadena(d['motivo'])})."],
        "paciente": [
            f"paciente({c}, {cadena(p['nombre'])}, {p['edad']}, {numero(p['peso_kg'])}, {atomo(p['embarazo'])}, "
            f"{lista_atomos(p['alergias'])}, {lista_atomos(p['cronicas'])}, {lista_atomos(p['medicamentos_actuales'])})."
        ],
        "enfermedad": [f"enfermedad({c}, {atomo(e['id'])}, {cadena(e['nombre'])})." for e in d["enfermedades"]],
        "evidencia": [
            f"evidencia({c}, {atomo(e['id'])}, {atomo(e['tipo'])}, {atomo(e['tema'])}, {valor_prolog(e['valor'])}, {cadena(e['texto'])})."
            for e in d["evidencias"]
        ],
        "antecedente": [
            f"antecedente({c}, {atomo(a['id'])}, {atomo(a['tema'])}, {valor_prolog(a['valor'])}, {cadena(a['texto'])})."
            for a in d["antecedentes"]
        ],
        "declaracion": [
            f"declaracion({c}, {atomo(x['id'])}, {atomo(x['quien'])}, {atomo(x['tema'])}, {valor_prolog(x['valor'])}, {cadena(x['texto'])})."
            for x in d["declaraciones"]
        ],
        "inicio": [f"inicio({c}, {atomo(e['id'])}, {int(e['dia'])})." for e in d["evidencias"] if e.get("dia") is not None],
    }


ORDEN = ["caso", "paciente", "enfermedad", "evidencia", "antecedente", "declaracion", "inicio"]
TITULOS = {
    "caso": "Caso", "paciente": "Paciente", "enfermedad": "Enfermedades candidatas",
    "evidencia": "Evidencias", "antecedente": "Antecedentes", "declaracion": "Declaraciones",
    "inicio": "Línea temporal",
}


def texto_nuevo(caso: str, d: dict) -> str:
    partes = [f"% {caso.capitalize()}: {d['nombre']}", "", CODIFICACION, "", CABECERA, ""]
    hechos = bloques(caso, d)
    for pred in ORDEN:
        if hechos[pred]:
            partes += [f"% {TITULOS[pred]}", *hechos[pred], ""]
    return "\n".join(partes)


# ---------------------------------------------------------------- edición del archivo

def clausulas(texto: str):
    """Rangos (inicio, fin) de cada cláusula, sin contar comentarios ni cadenas."""
    rangos = []
    i, n, inicio = 0, len(texto), None
    while i < n:
        c = texto[i]
        if c == "%":
            while i < n and texto[i] != "\n":
                i += 1
            continue
        if texto.startswith("/*", i):
            fin = texto.find("*/", i + 2)
            i = n if fin < 0 else fin + 2
            continue
        if c.isspace():
            i += 1
            continue
        if inicio is None:
            inicio = i
        if c in "\"'":
            i += 1
            while i < n and texto[i] != c:
                i += 2 if texto[i] == "\\" else 1
            i += 1
            continue
        if c == "." and (i + 1 >= n or texto[i + 1].isspace() or texto[i + 1] == "%"):
            rangos.append((inicio, i + 1))
            inicio = None
        i += 1
    return rangos


def compacto(texto: str) -> str:
    """El texto sin espacios fuera de las cadenas, para comparar cláusulas sin fijarse en el formato."""
    salida, cierre, i = [], None, 0
    while i < len(texto):
        c = texto[i]
        if cierre:
            salida.append(c)
            if c == "\\" and i + 1 < len(texto):
                i += 1
                salida.append(texto[i])
            elif c == cierre:
                cierre = None
        elif c in "\"'":
            cierre = c
            salida.append(c)
        elif not c.isspace():
            salida.append(c)
        i += 1
    return "".join(salida)


def _patron(pred: str, caso: str):
    return re.compile(rf"^{pred}\(\s*{re.escape(caso)}\s*,")


class ArchivoCaso:
    def __init__(self, texto: str):
        self.eol = "\r\n" if "\r\n" in texto else "\n"
        self.texto = texto.replace("\r\n", "\n")

    def a_texto(self) -> str:
        texto = self.texto
        if CODIFICACION not in texto:
            texto = CODIFICACION + "\n\n" + texto
        return texto.replace("\n", self.eol)

    def _de(self, pred, caso, filtro=None):
        patron = _patron(pred, caso)
        encontrados = []
        for inicio, fin in clausulas(self.texto):
            cuerpo = self.texto[inicio:fin]
            if patron.match(cuerpo) and (filtro is None or filtro(cuerpo)):
                encontrados.append((inicio, fin))
        return encontrados

    def _linea_completa(self, inicio, fin):
        # Si la cláusula ocupa líneas enteras, se quita también el salto de línea.
        antes = self.texto.rfind("\n", 0, inicio) + 1
        if self.texto[antes:inicio].strip() == "":
            inicio = antes
            despues = self.texto.find("\n", fin)
            resto = self.texto[fin:] if despues < 0 else self.texto[fin:despues]
            if resto.strip() == "":
                fin = len(self.texto) if despues < 0 else despues + 1
        return inicio, fin

    def reemplazar(self, pred, caso, lineas, filtro=None, despues_de=None):
        """Deja las cláusulas de `pred` del caso iguales a `lineas`.

        Se compara cláusula por cláusula: las que no cambian conservan su formato original
        y solo se reescriben, agregan o quitan las que sí cambian.
        """
        previas = self._de(pred, caso, filtro)
        if not previas:
            self._agregar(caso, lineas, despues_de)
            return
        if len(lineas) > len(previas):
            _, fin = self._linea_completa(*previas[-1])
            extra = "\n".join(lineas[len(previas):]) + "\n"
            self.texto = self.texto[:fin] + extra + self.texto[fin:]
        for i in reversed(range(len(previas))):
            inicio, fin = previas[i]
            if i >= len(lineas):
                a, b = self._linea_completa(inicio, fin)
                self.texto = self.texto[:a] + self.texto[b:]
            elif compacto(self.texto[inicio:fin]) != compacto(lineas[i]):
                self.texto = self.texto[:inicio] + lineas[i] + self.texto[fin:]

    def _agregar(self, caso, lineas, despues_de):
        if not lineas:
            return
        nuevo = "\n".join(lineas)
        ancla = self._de(despues_de, caso) if despues_de else []
        if ancla:
            _, fin = self._linea_completa(*ancla[-1])
            self.texto = self.texto[:fin] + nuevo + "\n" + self.texto[fin:]
            return
        base = self.texto if self.texto.endswith("\n") else self.texto + "\n"
        self.texto = base + "\n" + MARCA + "\n" + nuevo + "\n"

    def aplicar(self, caso, d, ids_evidencia_previas=()):
        hechos = bloques(caso, d)
        self.reemplazar("caso", caso, hechos["caso"])
        self.reemplazar("paciente", caso, hechos["paciente"], despues_de="caso")
        self.reemplazar("enfermedad", caso, hechos["enfermedad"], despues_de="paciente")
        self.reemplazar("evidencia", caso, hechos["evidencia"], despues_de="enfermedad")
        self.reemplazar("antecedente", caso, hechos["antecedente"], despues_de="evidencia")
        self.reemplazar("declaracion", caso, hechos["declaracion"], despues_de="antecedente")
        ids = set(ids_evidencia_previas) | {e["id"] for e in d["evidencias"]}
        self.reemplazar(
            "inicio", caso, hechos["inicio"],
            filtro=lambda cuerpo: re.match(rf"^inicio\(\s*{re.escape(caso)}\s*,\s*([a-z][a-z0-9_]*)", cuerpo).group(1) in ids,
            despues_de="declaracion",
        )
