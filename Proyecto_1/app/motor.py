import threading
from pathlib import Path

from pyswip import Prolog
from pyswip.prolog import PrologError

CARPETA = Path(__file__).resolve().parent.parent / "prolog"

# Hechos que se reparten en varios archivos de casos.
HECHOS = [
    "caso/3", "paciente/8", "enfermedad/3", "evidencia/6", "antecedente/5",
    "declaracion/6", "criterio/3", "exclusion/3", "inicio/3",
    "sintoma_alarma/2", "asociada/3", "medicamento/6", "indicado/2",
]


class ErrorMotor(Exception):
    pass


def a_json(valor):
    if isinstance(valor, (str, int, float)):
        return valor
    if isinstance(valor, bytes):
        return valor.decode("utf-8")
    if isinstance(valor, (list, tuple)):
        return [a_json(v) for v in valor]
    return str(valor)


class Motor:
    def __init__(self, carpeta=CARPETA):
        self._carpeta = Path(carpeta)
        self._prolog = Prolog()
        self._cerrojo = threading.Lock()
        for hecho in HECHOS:
            list(self._prolog.query(f"multifile({hecho})"))

    def cargar(self):
        archivos = ["reglas.pl", "medicamentos.pl"]
        archivos += sorted(p.name for p in self._carpeta.glob("caso*.pl"))
        cargados = []
        with self._cerrojo:
            for nombre in archivos:
                ruta = self._carpeta / nombre
                if ruta.is_file():
                    self._prolog.consult(ruta.as_posix())
                    cargados.append(nombre)
        return cargados

    def consultar(self, meta):
        with self._cerrojo:
            try:
                return [
                    {k: a_json(v) for k, v in fila.items()}
                    for fila in self._prolog.query(meta)
                ]
            except PrologError as error:
                raise ErrorMotor(str(error)) from error

    def cumple(self, meta):
        return bool(self.consultar(meta))
