#Ayudantes para escribir archivos .pl desde la web sin romper la base de conocimiento.
import os
import re
import threading
from pathlib import Path

from app.motor import ErrorMotor, Motor

# Mismo patrón que usa api.py para los identificadores.
ATOMO = r"^[a-z][a-z0-9_]{0,59}$"
_ATOMO = re.compile(ATOMO)
# Controles, saltos de línea y separadores Unicode de línea.
_CONTROL = re.compile("[\x00-\x1f\x7f-\x9f\u2028\u2029]")

# Un solo escritor a la vez.
CERROJO_ARCHIVOS = threading.RLock()


class ErrorEscritura(Exception):
    pass


def es_atomo(valor) -> bool:
    return isinstance(valor, str) and bool(_ATOMO.match(valor))


def texto_valido(valor: str) -> bool:
    return not _CONTROL.search(valor)


def atomo(valor: str) -> str:
    if not es_atomo(valor):
        raise ValueError(f"Identificador no válido: {valor!r}")
    return valor


def cadena(valor: str) -> str:
    # Texto como cadena de Prolog entre comillas dobles
    if not texto_valido(valor):
        raise ValueError("El texto no puede tener saltos de línea ni caracteres de control")
    return '"' + valor.replace("\\", "\\\\").replace('"', '\\"') + '"'


def lista_atomos(valores) -> str:
    return "[" + ", ".join(atomo(v) for v in valores) + "]"


def lista_cadenas(valores) -> str:
    return "[" + ", ".join(cadena(v) for v in valores) + "]"


def ruta_prolog(ruta: Path) -> str:
    # Ruta para usar dentro de un objetivo
    return "'" + Path(ruta).as_posix().replace("\\", "\\\\").replace("'", "\\'") + "'"


def leer_texto(ruta: Path) -> str:
    with open(ruta, encoding="utf-8", newline="") as archivo:
        return archivo.read()


def _guardar(ruta: Path, texto: str) -> None:
    with open(ruta, "w", encoding="utf-8", newline="") as archivo:
        archivo.write(texto)


def _comprobar_sintaxis(motor: Motor, ruta: Path) -> None:
    motor.consultar(
        f"setup_call_cleanup(open({ruta_prolog(ruta)}, read, S, [encoding(utf8)]), "
        "(repeat, read_term(S, T, []), T == end_of_file, !), close(S))"
    )


def escribir_y_recargar(motor: Motor, ruta, texto: str) -> None:
    # Reemplaza el archivo con `texto` y lo vuelve a cargar en Prolog.
    ruta = Path(ruta)
    temporal = ruta.with_name(ruta.name + ".tmp")
    with CERROJO_ARCHIVOS:
        original = leer_texto(ruta)
        try:
            _guardar(temporal, texto)
            try:
                _comprobar_sintaxis(motor, temporal)
            except ErrorMotor as error:
                raise ErrorEscritura("El archivo resultante no es Prolog válido; no se guardó nada") from error
            os.replace(temporal, ruta)
        finally:
            temporal.unlink(missing_ok=True)

        try:
            motor.consultar(f"consult({ruta_prolog(ruta)})")
        except ErrorMotor as error:
            _guardar(ruta, original)
            try:
                motor.consultar(f"consult({ruta_prolog(ruta)})")
            except ErrorMotor:
                pass
            raise ErrorEscritura("No se pudo recargar la base; se restauró el archivo anterior") from error


def crear_y_cargar(motor: Motor, ruta, texto: str) -> None:
    # Crea un archivo nuevo y lo carga. Si algo falla, no deja nada escrito.
    ruta = Path(ruta)
    temporal = ruta.with_name(ruta.name + ".tmp")
    with CERROJO_ARCHIVOS:
        if ruta.exists():
            raise ErrorEscritura("El archivo ya existe")
        try:
            _guardar(temporal, texto)
            try:
                _comprobar_sintaxis(motor, temporal)
            except ErrorMotor as error:
                raise ErrorEscritura("El archivo resultante no es Prolog válido; no se guardó nada") from error
            os.replace(temporal, ruta)
        finally:
            temporal.unlink(missing_ok=True)
        try:
            motor.consultar(f"consult({ruta_prolog(ruta)})")
        except ErrorMotor as error:
            try:
                motor.consultar(f"unload_file({ruta_prolog(ruta)})")
            except ErrorMotor:
                pass
            ruta.unlink(missing_ok=True)
            raise ErrorEscritura("No se pudo cargar el caso nuevo; no se guardó nada") from error
