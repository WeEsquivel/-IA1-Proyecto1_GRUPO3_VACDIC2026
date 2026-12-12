"""Exactitud del sistema sobre los casos de tests/casos_validacion.py.

Criterios del issue:
  - al menos 10 casos con diagnóstico y tratamiento esperados;
  - al menos 80 % de las consultas evaluadas resueltas correctamente;
  - se ejecutan en el CI en cada PR (el workflow corre todo `pytest`).

Cada caso se evalúa en un SWI-Prolog aparte, con una copia de prolog/ donde solo
cambian los datos del paciente.

Una "consulta" es una pregunta al sistema sobre un caso. Se evalúan cuatro por caso:
diagnóstico, medicamentos seguros, medicamentos descartados y si hay que referir.
"""

import os
import re
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

import pytest

from casos_validacion import CASOS

PROLOG = Path(__file__).resolve().parent.parent / "prolog"
UMBRAL = 0.80
MINIMO_DE_CASOS = 10
CONSULTAS = ("diagnostico", "seguros", "descartados", "referir")

pytestmark = pytest.mark.skipif(shutil.which("swipl") is None, reason="swipl no está en el PATH")

PACIENTE = re.compile(
    r'^paciente\((?P<caso>\w+), (?P<nombre>"[^"]*"), (?P<edad>\d+), (?P<peso>\d+), '
    r"(?P<embarazo>si|no), \[(?P<alergias>[^\]]*)\], \[(?P<cronicas>[^\]]*)\], "
    r"\[(?P<actuales>[^\]]*)\]\)\.$",
    re.MULTILINE,
)

CONSULTA_PROLOG = r"""
resumen(Caso) :-
    ( diagnostico_probable(Caso, E) -> true ; E = ninguno ),
    format("DIAGNOSTICO ~w~n", [E]),
    forall(med_seguro(Caso, M), format("SEGURO ~w~n", [M])),
    forall(med_descartado(Caso, M, _), format("DESCARTADO ~w~n", [M])),
    ( referir_medico(Caso, _) -> format("REFERIR si~n") ; format("REFERIR no~n") ).
"""


def lista(valores):
    return "[" + ", ".join(valores) + "]"


def caso_con_paciente(texto, cambios):
    """Devuelve el texto del caso con los datos del paciente cambiados."""
    encontrado = PACIENTE.search(texto)
    assert encontrado, "No se encontró el hecho paciente/8 en el archivo del caso"
    datos = encontrado.groupdict()
    for clave in ("alergias", "cronicas", "actuales"):
        datos[clave] = lista(cambios[clave]) if clave in cambios else f"[{datos[clave]}]"
    datos["embarazo"] = cambios.get("embarazo", datos["embarazo"])
    nuevo = (
        f'paciente({datos["caso"]}, {datos["nombre"]}, {datos["edad"]}, {datos["peso"]}, '
        f'{datos["embarazo"]}, {datos["alergias"]}, {datos["cronicas"]}, {datos["actuales"]}).'
    )
    return texto[: encontrado.start()] + nuevo + texto[encontrado.end():]


def ejecutar(caso, carpeta):
    """Corre el caso en un swipl aparte y devuelve lo que respondió el sistema."""
    copia = carpeta / "prolog"
    shutil.copytree(PROLOG, copia)
    archivo = copia / f"{caso['base']}.pl"
    texto = archivo.read_text(encoding="utf-8")
    if caso.get("paciente"):
        archivo.write_text(caso_con_paciente(texto, caso["paciente"]), encoding="utf-8")

    consulta = copia / "_consulta.pl"
    consulta.write_text(CONSULTA_PROLOG, encoding="utf-8")

    base = caso["base"]
    if "reveladas" in caso:
        revelar = ", ".join(f"revelar({base}, {i})" for i in caso["reveladas"]) or "true"
    else:  # el usuario ya descubrió todo
        revelar = f"forall(hallazgo({base}, Id, _, _), revelar({base}, Id))"
    meta = (
        f"consult(['reglas.pl', 'medicamentos.pl', '{base}.pl', '_consulta.pl']), "
        f"{revelar}, resumen({base})"
    )
    proceso = subprocess.run(
        ["swipl", "-q", "-f", "none", "-g", meta, "-t", "halt"],
        cwd=copia,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        env={**os.environ, "LC_ALL": "C.UTF-8"},
    )
    assert proceso.returncode == 0, f"swipl falló:\n{proceso.stderr}"

    respuesta = {"diagnostico": None, "seguros": set(), "descartados": set(), "referir": False}
    for linea in proceso.stdout.splitlines():
        etiqueta, _, valor = linea.partition(" ")
        if etiqueta == "DIAGNOSTICO":
            respuesta["diagnostico"] = None if valor == "ninguno" else valor
        elif etiqueta == "SEGURO":
            respuesta["seguros"].add(valor)
        elif etiqueta == "DESCARTADO":
            respuesta["descartados"].add(valor)
        elif etiqueta == "REFERIR":
            respuesta["referir"] = valor == "si"
    return respuesta


@lru_cache(maxsize=None)
def evaluar(id_caso, carpeta_base):
    caso = next(c for c in CASOS if c["id"] == id_caso)
    carpeta = Path(carpeta_base) / id_caso
    carpeta.mkdir(parents=True, exist_ok=True)
    obtenida = ejecutar(caso, carpeta)
    return {c: obtenida[c] == caso[c] for c in CONSULTAS}, obtenida


@pytest.fixture(scope="module")
def carpeta_trabajo(tmp_path_factory):
    return str(tmp_path_factory.mktemp("validacion"))


def test_hay_al_menos_diez_casos_con_diagnostico_y_tratamiento_esperados():
    assert len(CASOS) >= MINIMO_DE_CASOS
    assert len({c["id"] for c in CASOS}) == len(CASOS), "Hay ids de caso repetidos"
    for caso in CASOS:
        for clave in ("id", "base", "diagnostico", "seguros", "descartados", "referir"):
            assert clave in caso, f"Al caso {caso.get('id')} le falta '{clave}'"


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso, carpeta_trabajo):
    """Cada caso debe acertar sus cuatro consultas."""
    aciertos, obtenida = evaluar(caso["id"], carpeta_trabajo)
    errores = [
        f"{c}: esperado {caso[c]!r}, obtenido {obtenida[c]!r}" for c in CONSULTAS if not aciertos[c]
    ]
    assert not errores, f"{caso['id']}\n  " + "\n  ".join(errores)


def test_exactitud_global_de_al_menos_80_por_ciento(carpeta_trabajo):
    total = correctas = 0
    filas = []
    for caso in CASOS:
        aciertos, _ = evaluar(caso["id"], carpeta_trabajo)
        total += len(aciertos)
        correctas += sum(aciertos.values())
        filas.append((caso["id"], sum(aciertos.values()), len(aciertos)))
    exactitud = correctas / total

    resumen = os.environ.get("GITHUB_STEP_SUMMARY")
    if resumen:
        with open(resumen, "a", encoding="utf-8") as salida:
            salida.write("### Exactitud del sistema\n\n")
            salida.write(f"**{correctas} de {total} consultas correctas ({exactitud:.0%})**, mínimo {UMBRAL:.0%}.\n\n")
            salida.write("| Caso | Consultas correctas |\n|---|---|\n")
            for nombre, bien, de in filas:
                salida.write(f"| {nombre} | {bien} de {de} |\n")

    assert exactitud >= UMBRAL, f"Exactitud {exactitud:.0%} ({correctas}/{total}); el mínimo es {UMBRAL:.0%}"
