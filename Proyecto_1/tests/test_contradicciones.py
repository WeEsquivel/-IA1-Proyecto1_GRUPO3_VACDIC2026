"""Pruebas de la deteccion de contradicciones (issue #13, regla R8).

Hay dos grupos:

1. Pruebas de la regla `prolog/contradicciones.pl` con casos de ejemplo. Corren
   siempre, en un proceso aparte de SWI-Prolog para no mezclarse con las reglas
   reales cuando existan.
2. Pruebas con los 3 casos reales de docs/casos.md. Se omiten mientras no
   existan `prolog/reglas.pl` y `prolog/caso1.pl` a `caso3.pl`.
"""

import shutil
import subprocess
from pathlib import Path

import pytest

from app.motor import Motor

PROLOG = Path(__file__).resolve().parent.parent / "prolog"
REGLA = PROLOG / "contradicciones.pl"

# Parte de reglas.pl segun docs/contrato.md, seccion 7, mas casos de ejemplo.
BASE = '''
:- dynamic descubierto/2.
:- discontiguous declaracion/6, evidencia/6, antecedente/5.
revelar(Caso, Id) :- \\+ descubierto(Caso, Id), assertz(descubierto(Caso, Id)).
revelar(_, _).
reiniciar(Caso) :- retractall(descubierto(Caso, _)).

% caso1: dos contradicciones, como el caso 1 de docs/casos.md
declaracion(caso1, d1, paciente, fiebre, si, "Tengo fiebre").
declaracion(caso1, d2, paciente, erupcion, no, "No me ha salido erupcion").
declaracion(caso1, d3, paciente, uso_medicamento, ninguno, "No he tomado nada").
declaracion(caso1, d4, paciente, uso_medicamento, ibuprofeno, "Tome ibuprofeno").
declaracion(caso1, d5, familiar, zancudos, si, "Hay muchos zancudos").
evidencia(caso1, e1, signo, fiebre, si, "Fiebre de 39,2").
evidencia(caso1, e5, signo, erupcion, si, "Erupcion en tronco").
antecedente(caso1, a2, picaduras, si, "Picaduras de zancudo").

% caso2: tiene su propia contradiccion, para comprobar que no se mezclan casos
declaracion(caso2, d1, paciente, erupcion, si, "Tengo erupcion").
evidencia(caso2, e1, signo, erupcion, no, "Sin erupcion").
evidencia(caso2, e5, signo, erupcion, si, "Mismo id que e5 de caso1, otro caso").

% caso3: una declaracion contra un antecedente, como d4 con a3 del caso 3
declaracion(caso3, d4, paciente, viajes, si, "Viaje hace poco").
antecedente(caso3, a3, viajes, no, "Sin viajes recientes").
'''

pytestmark_swipl = pytest.mark.skipif(shutil.which("swipl") is None, reason="swipl no esta en el PATH")


def contradicciones(tmp_path, caso, reveladas=(), reiniciar_antes=False):
    """Carga la regla y los casos de ejemplo en un swipl aparte y devuelve las parejas (A, B)."""
    base = tmp_path / "base.pl"
    base.write_text(BASE, encoding="utf-8")
    pasos = [f"revelar({caso_id}, {id_})" for caso_id, id_ in reveladas]
    if reiniciar_antes:
        pasos.append(f"reiniciar({caso})")
    pasos = ", ".join(pasos) or "true"
    programa = tmp_path / "programa.pl"
    programa.write_text(
        f":- consult('{base.as_posix()}').\n"
        f":- consult('{REGLA.as_posix()}').\n"
        f":- {pasos}.\n"
        f":- forall(contradiccion({caso}, A, B), format('~w ~w~n', [A, B])).\n"
        ":- halt.\n",
        encoding="utf-8",
    )
    r = subprocess.run(
        ["swipl", "-q", programa.as_posix()], capture_output=True, text=True, timeout=60,
    )
    assert r.returncode == 0 and r.stderr.strip() == "", r.stderr
    return [tuple(linea.split()) for linea in r.stdout.splitlines()]


@pytestmark_swipl
def test_sin_nada_descubierto_no_hay_contradicciones(tmp_path):
    assert contradicciones(tmp_path, "caso1") == []


@pytestmark_swipl
def test_detecta_declaracion_contra_declaracion(tmp_path):
    reveladas = [("caso1", "d3"), ("caso1", "d4")]
    assert contradicciones(tmp_path, "caso1", reveladas) == [("d3", "d4")]


@pytestmark_swipl
def test_pareja_de_declaraciones_se_devuelve_una_sola_vez(tmp_path):
    reveladas = [("caso1", "d4"), ("caso1", "d3")]  # a proposito en otro orden
    assert len(contradicciones(tmp_path, "caso1", reveladas)) == 1


@pytestmark_swipl
def test_detecta_declaracion_contra_evidencia(tmp_path):
    reveladas = [("caso1", "d2"), ("caso1", "e5")]
    assert contradicciones(tmp_path, "caso1", reveladas) == [("d2", "e5")]


@pytestmark_swipl
def test_detecta_declaracion_contra_antecedente(tmp_path):
    reveladas = [("caso3", "d4"), ("caso3", "a3")]
    assert contradicciones(tmp_path, "caso3", reveladas) == [("d4", "a3")]


@pytestmark_swipl
def test_devuelve_las_dos_partes_y_la_primera_es_una_declaracion(tmp_path):
    reveladas = [("caso1", i) for i in ("d2", "e5", "d3", "d4")]
    parejas = contradicciones(tmp_path, "caso1", reveladas)
    assert sorted(parejas) == [("d2", "e5"), ("d3", "d4")]
    assert all(a.startswith("d") for a, _ in parejas)


@pytestmark_swipl
@pytest.mark.parametrize("reveladas", [
    [("caso1", "d2")],                     # falta la evidencia e5
    [("caso1", "e5")],                     # falta la declaracion d2
    [("caso1", "d3")],                     # falta la declaracion d4
])
def test_solo_cuenta_lo_que_ya_se_descubrio(tmp_path, reveladas):
    assert contradicciones(tmp_path, "caso1", reveladas) == []


@pytestmark_swipl
def test_mismo_valor_no_es_contradiccion(tmp_path):
    reveladas = [("caso1", "d1"), ("caso1", "e1")]  # ambos dicen fiebre = si
    assert contradicciones(tmp_path, "caso1", reveladas) == []


@pytestmark_swipl
def test_temas_distintos_no_son_contradiccion(tmp_path):
    reveladas = [("caso1", "d5"), ("caso1", "a2"), ("caso1", "e1")]
    assert contradicciones(tmp_path, "caso1", reveladas) == []


@pytestmark_swipl
def test_los_casos_no_se_mezclan(tmp_path):
    reveladas = [("caso2", "d1"), ("caso2", "e1"), ("caso1", "d2")]
    assert contradicciones(tmp_path, "caso1", reveladas) == []
    assert contradicciones(tmp_path, "caso2", reveladas) == [("d1", "e1")]


@pytestmark_swipl
def test_un_hallazgo_con_el_mismo_id_en_otro_caso_no_cuenta(tmp_path):
    # e5 existe en caso1 y en caso2 con valores distintos: solo debe usarse el del caso consultado.
    reveladas = [("caso1", "d2"), ("caso1", "e5")]
    assert contradicciones(tmp_path, "caso1", reveladas) == [("d2", "e5")]


@pytestmark_swipl
def test_reiniciar_el_caso_borra_las_contradicciones(tmp_path):
    reveladas = [("caso1", "d3"), ("caso1", "d4")]
    assert contradicciones(tmp_path, "caso1", reveladas, reiniciar_antes=True) == []


# ---------------------------------------------------------------------------
# Casos reales (docs/casos.md, regla R8). Se activan cuando existan los archivos.
# ---------------------------------------------------------------------------

ESPERADAS = {
    "caso1": {frozenset({"d2", "e5"}), frozenset({"d3", "d4"})},
    "caso2": {frozenset({"d3", "e4"}), frozenset({"d2", "d5"})},
    "caso3": {frozenset({"d1", "d2"}), frozenset({"d3", "e5"}), frozenset({"d4", "a3"})},
}


@pytest.fixture(scope="module")
def motor_real():
    motor = Motor()
    motor.cargar()
    return motor


@pytest.mark.parametrize("caso", sorted(ESPERADAS))
def test_contradicciones_del_caso_real(motor_real, caso):
    if not (PROLOG / "reglas.pl").is_file() or not (PROLOG / f"{caso}.pl").is_file():
        pytest.skip(f"todavia no existen prolog/reglas.pl y prolog/{caso}.pl")
    ids = []
    for hecho, argumentos in (("declaracion", "_, _, _, _"), ("evidencia", "_, _, _, _"), ("antecedente", "_, _, _")):
        filas = motor_real.consultar(f"{hecho}({caso}, Id, {argumentos})")
        ids += [fila["Id"] for fila in filas]
    motor_real.consultar(f"reiniciar({caso})")
    try:
        for id_ in ids:
            motor_real.consultar(f"revelar({caso}, {id_})")
        encontradas = {frozenset({f["A"], f["B"]}) for f in motor_real.consultar(f"contradiccion({caso}, A, B)")}
    finally:
        motor_real.consultar(f"reiniciar({caso})")
    assert encontradas == ESPERADAS[caso]
