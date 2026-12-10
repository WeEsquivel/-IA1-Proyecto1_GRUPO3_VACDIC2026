"""Bitácora de la consulta.

Anota cada acción del usuario con su fecha y hora, y se puede consultar desde:
- Pantalla de consulta (GET /api/casos/{caso}/bitacora)
- Python (`from app.bitacora import bitacora; bitacora.entradas("caso1")`

Cómo: Un middleware mira las respuestas de las acciones del usuario y, si salieron bien, anota una frase. Así no hay que tocar cada endpoint.
Para una acción nueva, basta con agregar una fila a ACCIONES.

Se guarda en memoria, por caso, y se borra al reiniciar el caso, igual que lo que Prolog tiene descubierto (`descubierto/2`).
"""
import json
import logging
import re
import threading
from collections import deque
from datetime import datetime, timezone

from fastapi import APIRouter

from app.api import CASO

LIMITE_POR_CASO = 500
avisos = logging.getLogger(__name__)


class Bitacora:
    def __init__(self, limite: int = LIMITE_POR_CASO):
        self._limite = limite
        self._cerrojo = threading.Lock()
        self._entradas = {}
        self._contadores = {}

    def registrar(self, caso: str, categoria: str, descripcion: str) -> dict:
        with self._cerrojo:
            n = self._contadores.get(caso, 0) + 1
            self._contadores[caso] = n
            entrada = {
                "n": n,
                "momento": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "categoria": categoria,
                "descripcion": descripcion,
            }
            self._entradas.setdefault(caso, deque(maxlen=self._limite)).append(entrada)
            return dict(entrada)

    def entradas(self, caso: str) -> list:
        with self._cerrojo:
            return [dict(e) for e in self._entradas.get(caso, ())]

    def reiniciar(self, caso: str) -> None:
        with self._cerrojo:
            self._entradas.pop(caso, None)
            self._contadores.pop(caso, None)

    def limpiar(self) -> None:
        with self._cerrojo:
            self._entradas.clear()
            self._contadores.clear()


bitacora = Bitacora()


# ---------------------------------------------------------------- qué se anota

def _interrogar(bit, m, datos):
    caso, tipo = m.group(1), m.group(2)
    sujeto, categoria = {
        "paciente": ("Interrogó al paciente", "paciente"),
        "familiar": ("Interrogó a un familiar", "familiar"),
        "antecedentes": ("Revisó los antecedentes", "antecedente"),
    }[tipo]
    item = datos.get("revelado")
    detalle = f"«{item['texto']}»" if item else "no hay más información disponible."
    bit.registrar(caso, categoria, f"{sujeto}: {detalle}")


def _examinar(bit, m, datos):
    caso, tipo = m.group(1), m.group(2)
    sujeto, categoria, vacio = {
        "examen": ("Examinó al paciente", "examen", "no hay más hallazgos."),
        "pruebas": ("Solicitó una prueba", "prueba", "no hay más pruebas disponibles."),
    }[tipo]
    item = datos.get("revelado")
    detalle = f"«{item['texto']}»" if item else vacio
    bit.registrar(caso, categoria, f"{sujeto}: {detalle}")


def _diagnosticar(bit, m, datos):
    caso = m.group(1)
    elegido = datos["elegido"]["nombre"]
    sistema = datos.get("sistema")
    if datos.get("coincide"):
        cierre = "Coincide con el del sistema."
    elif sistema:
        cierre = f"El sistema propone {sistema['nombre']}."
    else:
        cierre = "El sistema todavía no tiene información suficiente."
    bit.registrar(caso, "diagnostico", f"Emitió su diagnóstico: {elegido}. {cierre}")


def _revelar(bit, m, datos):
    bit.registrar(m.group(1), "otro", f"Reveló el hallazgo {m.group(2)}.")


def _reiniciar(bit, m, datos):
    bit.reiniciar(m.group(1))


def _criterios(bit, m, datos):
    bit.registrar(m.group(1), "analisis", "Analizó los criterios de las enfermedades candidatas.")


def _contradicciones(bit, m, datos):
    n = len(datos["contradicciones"])
    detalle = "todavía no encontró ninguna." if n == 0 else f"encontró {n}."
    bit.registrar(m.group(1), "analisis", f"Revisó las contradicciones: {detalle}")


def _probabilidad(bit, m, datos):
    texto = "Consultó la probabilidad de cada enfermedad."
    if not datos["probabilidades"]:
        texto += " Todavía no hay información suficiente."
    bit.registrar(m.group(1), "analisis", texto)


def _pista(bit, m, datos):
    pista = datos.get("pista")
    if pista:
        bit.registrar(m.group(1), "pista", f"Pidió una pista: «{pista}»")


# (método, ruta, qué hacer). Solo cuentan si la respuesta fue exitosa.
ACCIONES = [
    ("POST", re.compile(r"^/api/casos/(caso[0-9]+)/interrogar/(paciente|familiar|antecedentes)$"), _interrogar),
    ("POST", re.compile(r"^/api/casos/(caso[0-9]+)/examinar/(examen|pruebas)$"), _examinar),
    ("POST", re.compile(r"^/api/casos/(caso[0-9]+)/diagnosticar$"), _diagnosticar),
    ("POST", re.compile(r"^/api/casos/(caso[0-9]+)/revelar/([a-z][a-z0-9_]*)$"), _revelar),
    ("POST", re.compile(r"^/api/casos/(caso[0-9]+)/reiniciar$"), _reiniciar),
    ("GET", re.compile(r"^/api/casos/(caso[0-9]+)/analisis/criterios$"), _criterios),
    ("GET", re.compile(r"^/api/casos/(caso[0-9]+)/analisis/contradicciones$"), _contradicciones),
    ("GET", re.compile(r"^/api/casos/(caso[0-9]+)/analisis/probabilidad$"), _probabilidad),
    ("GET", re.compile(r"^/api/casos/(caso[0-9]+)/analisis/pista$"), _pista),
]


def _buscar(metodo: str, ruta: str):
    for metodo_accion, patron, manejador in ACCIONES:
        if metodo == metodo_accion:
            m = patron.match(ruta)
            if m:
                return manejador, m
    return None


class RegistroDeAcciones:
    """Middleware ASGI. Deja pasar la respuesta tal cual y anota la acción antes de enviar el final."""

    def __init__(self, app, bitacora: Bitacora = bitacora):
        self.app = app
        self.bitacora = bitacora

    async def __call__(self, scope, receive, send):
        accion = _buscar(scope["method"], scope["path"]) if scope["type"] == "http" else None
        if accion is None:
            await self.app(scope, receive, send)
            return

        manejador, coincidencia = accion
        estado = 500
        cuerpo = bytearray()

        async def enviar(mensaje):
            nonlocal estado
            if mensaje["type"] == "http.response.start":
                estado = mensaje["status"]
            elif mensaje["type"] == "http.response.body":
                cuerpo.extend(mensaje.get("body", b""))
                if not mensaje.get("more_body", False) and 200 <= estado < 300:
                    # Antes de que el cliente reciba el final, así su siguiente consulta ya la ve.
                    self._anotar(manejador, coincidencia, bytes(cuerpo))
            await send(mensaje)

        await self.app(scope, receive, enviar)

    def _anotar(self, manejador, coincidencia, cuerpo: bytes) -> None:
        try:
            manejador(self.bitacora, coincidencia, json.loads(cuerpo))
        except Exception:  # la bitácora nunca debe romper la acción del usuario
            avisos.exception("No se pudo anotar la acción en la bitácora")


# ---------------------------------------------------------------- consulta

router = APIRouter(prefix="/api/casos/{caso}")


@router.get("/bitacora")
def ver_bitacora(caso: str = CASO):
    entradas = bitacora.entradas(caso)
    return {"caso": caso, "total": len(entradas), "entradas": entradas}
