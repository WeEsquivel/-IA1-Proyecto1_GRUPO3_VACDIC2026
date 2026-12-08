"""Pruebas de la administración de casos.

Usan el motor de Prolog real sobre una copia temporal del caso 1 con otro id (caso9),
para no mezclarse con los casos que otras pruebas cargan en el mismo proceso.
"""
import copy
import re
from pathlib import Path

import pytest

pytest.importorskip("pyswip")

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.administracion_casos import router
from app.api import obtener_motor
from app.casos import ArchivoCaso, clausulas
from app.motor import Motor
from app.prolog_io import ruta_prolog

ORIGINAL = (Path(__file__).resolve().parent.parent / "prolog" / "caso1.pl").read_text(encoding="utf-8")
TEXTO = ORIGINAL.replace("caso1", "caso9")


@pytest.fixture(scope="module")
def carpeta(tmp_path_factory):
    return tmp_path_factory.mktemp("casos")


def descargar(motor, carpeta):
    # El motor de Prolog es uno solo por proceso: se sacan los casos de la prueba anterior.
    for nombre in ("caso8.pl", "caso9.pl"):
        motor.consultar(f"unload_file({ruta_prolog(carpeta / nombre)})")


@pytest.fixture
def entorno(carpeta):
    descargar(Motor(carpeta=carpeta), carpeta)
    for archivo in carpeta.glob("*.pl"):
        archivo.unlink()
    (carpeta / "caso9.pl").write_text(TEXTO, encoding="utf-8", newline="")
    motor = Motor(carpeta=carpeta)
    motor.cargar()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[obtener_motor] = lambda: motor
    with TestClient(app) as cliente:
        yield cliente, motor, carpeta
    descargar(motor, carpeta)


def leer(carpeta, nombre="caso9.pl"):
    return (carpeta / nombre).read_text(encoding="utf-8")


def cuerpo(cliente):
    datos = cliente.get("/api/admin/casos/caso9").json()
    datos.pop("id")
    return datos


def nuevo_caso(id_="caso8"):
    return {
        "id": id_,
        "nombre": "Tos persistente",
        "motivo": "Tengo tos desde hace dos semanas.",
        "paciente": {
            "nombre": "Luis Pérez", "edad": 40, "peso_kg": 70.5, "embarazo": "no",
            "alergias": ["penicilina"], "cronicas": [], "medicamentos_actuales": [],
        },
        "enfermedades": [{"id": f"enf{i}", "nombre": f"Enfermedad {i}"} for i in range(1, 5)],
        "evidencias": [
            {"id": f"e{i}", "tipo": "prueba" if i > 8 else "sintoma", "tema": f"tema_e{i}",
             "valor": "si" if i < 9 else "12.5", "texto": f"Hallazgo {i}", "dia": i if i < 3 else None}
            for i in range(1, 11)
        ],
        "antecedentes": [
            {"id": f"a{i}", "tema": f"tema_a{i}", "valor": "no", "texto": f"Antecedente {i}"} for i in range(1, 6)
        ],
        "declaraciones": [
            {"id": f"d{i}", "quien": "paciente" if i < 4 else "familiar", "tema": f"tema_d{i}",
             "valor": "si", "texto": f"Dijo \"{i}\" con comillas"} for i in range(1, 6)
        ],
    }


# ---------------------------------------------------------------- lectura

def test_lista_y_detalle_salen_de_prolog(entorno):
    cliente, *_ = entorno
    assert "caso9" in [c["id"] for c in cliente.get("/api/admin/casos").json()["casos"]]
    d = cliente.get("/api/admin/casos/caso9").json()
    assert d["nombre"] == "Fiebre y dolor de cuerpo"
    assert d["paciente"]["nombre"] == "Ana López" and d["paciente"]["alergias"] == []
    assert len(d["enfermedades"]) == 4 and len(d["evidencias"]) == 10
    assert len(d["antecedentes"]) == 5 and len(d["declaraciones"]) == 5
    e8 = next(e for e in d["evidencias"] if e["id"] == "e8")
    assert e8["valor"] == "95000" and e8["dia"] is None
    assert next(e for e in d["evidencias"] if e["id"] == "e5")["dia"] == 3


def test_caso_inexistente_da_404(entorno):
    cliente, *_ = entorno
    assert cliente.get("/api/admin/casos/caso77").status_code == 404
    assert cliente.put("/api/admin/casos/caso77", json=cuerpo(cliente)).status_code == 404


def test_id_con_formato_raro_se_rechaza(entorno):
    cliente, *_ = entorno
    assert cliente.get("/api/admin/casos/Caso_1").status_code == 422


# ---------------------------------------------------------------- editar

def test_guardar_sin_cambios_no_altera_los_hechos(entorno):
    cliente, motor, carpeta = entorno
    antes = cliente.get("/api/admin/casos/caso9").json()
    assert cliente.put("/api/admin/casos/caso9", json=cuerpo(cliente)).status_code == 200
    assert cliente.get("/api/admin/casos/caso9").json() == antes
    # Los criterios y las exclusiones del archivo siguen ahí.
    assert len(motor.consultar("criterio(caso9, E, Id)")) == 19
    assert len(motor.consultar("exclusion(caso9, E, Id)")) == 6


def test_editar_cambia_solo_lo_pedido_y_conserva_el_resto_del_archivo(entorno):
    cliente, motor, carpeta = entorno
    datos = cuerpo(cliente)
    datos["paciente"]["edad"] = 45
    datos["evidencias"][0]["texto"] = "Fiebre de 40 °C"
    datos["motivo"] = "Motivo nuevo"
    assert cliente.put("/api/admin/casos/caso9", json=datos).status_code == 200
    texto = leer(carpeta)
    assert 'paciente(caso9, "Ana López", 45, 62, no, [], [], [])' in texto
    assert '"Fiebre de 40 °C"' in texto
    assert motor.consultar("caso(caso9, _, M)")[0]["M"] == "Motivo nuevo"
    for fija in ("criterio(caso9, dengue,     e1).", "minimos(caso9, dengue, [e1, a2], [e2, e3, e4, e5], 2).",
                 "evolucion(caso9, dengue, 2, 7)."):
        assert fija in texto
    # El archivo sigue teniendo una sola cláusula por hecho.
    assert len([r for r in clausulas(texto) if texto[r[0]:r[1]].startswith("evidencia(")]) == 10


def test_editar_la_linea_temporal(entorno):
    cliente, motor, _ = entorno
    datos = cuerpo(cliente)
    for e in datos["evidencias"]:
        e["dia"] = {"e1": 2, "e4": 5}.get(e["id"])
    assert cliente.put("/api/admin/casos/caso9", json=datos).status_code == 200
    assert sorted((f["Id"], f["Dia"]) for f in motor.consultar("inicio(caso9, Id, Dia)")) == [("e1", 2), ("e4", 5)]


def test_no_se_puede_quitar_un_hallazgo_que_usan_los_criterios(entorno):
    cliente, _, carpeta = entorno
    datos = cuerpo(cliente)
    datos["evidencias"][0]["id"] = "e99"
    r = cliente.put("/api/admin/casos/caso9", json=datos)
    assert r.status_code == 422 and "e1" in r.json()["detail"]
    assert leer(carpeta) == TEXTO


def test_no_se_puede_quitar_una_enfermedad_con_criterios(entorno):
    cliente, *_ = entorno
    datos = cuerpo(cliente)
    datos["enfermedades"][0]["id"] = "otra"
    assert cliente.put("/api/admin/casos/caso9", json=datos).status_code == 422


def test_editar_reinicia_lo_descubierto(entorno):
    cliente, motor, _ = entorno
    # Sin reglas.pl no existen descubierto/2 ni reiniciar/1: se declaran aquí.
    motor.consultar("dynamic(descubierto/2)")
    motor.consultar("assertz((reiniciar(C) :- retractall(descubierto(C, _))))")
    motor.consultar("assertz(descubierto(caso9, e1))")
    cliente.put("/api/admin/casos/caso9", json=cuerpo(cliente))
    assert motor.consultar("descubierto(caso9, _)") == []


def test_conserva_los_saltos_de_linea_de_windows(entorno):
    cliente, _, carpeta = entorno
    (carpeta / "caso9.pl").write_bytes(TEXTO.replace("\n", "\r\n").encode("utf-8"))
    motor = Motor(carpeta=carpeta)
    app = cliente.app
    app.dependency_overrides[obtener_motor] = lambda: motor
    motor.cargar()
    datos = cliente.get("/api/admin/casos/caso9").json()
    datos.pop("id")
    datos["nombre"] = "Otro nombre"
    assert cliente.put("/api/admin/casos/caso9", json=datos).status_code == 200
    crudo = (carpeta / "caso9.pl").read_bytes()
    assert b"\r\n" in crudo and b"\n" not in crudo.replace(b"\r\n", b"")


# ---------------------------------------------------------------- validaciones

@pytest.mark.parametrize("cambio", [
    lambda d: d["enfermedades"].pop(),
    lambda d: d["evidencias"].pop(),
    lambda d: d["antecedentes"].append(copy.deepcopy(d["antecedentes"][0])),
    lambda d: d["declaraciones"][0].update(id="e1"),
    lambda d: d["enfermedades"][1].update(id=d["enfermedades"][0]["id"]),
    lambda d: d["evidencias"][0].update(tipo="otro"),
    lambda d: d["evidencias"][0].update(tema="con espacios"),
    lambda d: d["evidencias"][0].update(valor="Con Mayúsculas"),
    lambda d: d["evidencias"][0].update(texto=""),
    lambda d: d["evidencias"][0].update(texto="línea\nnueva"),
    lambda d: d["paciente"].update(edad=-1),
    lambda d: d["paciente"].update(embarazo="tal vez"),
    lambda d: d["paciente"].update(alergias=["No Atomo"]),
    lambda d: d["declaraciones"][0].update(quien="vecino"),
    lambda d: d.update(nombre=" "),
    lambda d: d.update(extra=1),
])
def test_datos_invalidos_se_rechazan_y_no_tocan_el_archivo(entorno, cambio):
    cliente, _, carpeta = entorno
    datos = cuerpo(cliente)
    cambio(datos)
    assert cliente.put("/api/admin/casos/caso9", json=datos).status_code == 422
    assert leer(carpeta) == TEXTO


def test_un_texto_no_puede_inyectar_codigo_prolog(entorno):
    cliente, motor, carpeta = entorno
    datos = cuerpo(cliente)
    datos["motivo"] = 'x"). evil(1). foo("'
    assert cliente.put("/api/admin/casos/caso9", json=datos).status_code == 200
    assert motor.consultar("caso(caso9, _, M)")[0]["M"] == 'x"). evil(1). foo("'
    assert motor.consultar("catch(evil(_), _, fail)") == []


# ---------------------------------------------------------------- crear

def test_crear_escribe_un_archivo_nuevo_y_prolog_lo_ve(entorno):
    cliente, motor, carpeta = entorno
    r = cliente.post("/api/admin/casos", json=nuevo_caso())
    assert r.status_code == 201, r.text
    assert (carpeta / "caso8.pl").is_file()
    texto = leer(carpeta, "caso8.pl")
    assert texto.startswith("% Caso8: Tos persistente")
    assert ":- encoding(utf8)." in texto and ":- multifile" in texto
    assert 'paciente(caso8, "Luis Pérez", 40, 70.5, no, [penicilina], [], []).' in texto
    d = cliente.get("/api/admin/casos/caso8").json()
    assert d["nombre"] == "Tos persistente" and len(d["evidencias"]) == 10
    assert d["declaraciones"][0]["texto"] == 'Dijo "1" con comillas'
    assert next(e for e in d["evidencias"] if e["id"] == "e9")["valor"] == "12.5"
    assert sorted(f["Id"] for f in motor.consultar("inicio(caso8, Id, _)")) == ["e1", "e2"]
    # Lo que ya había no se toca.
    assert leer(carpeta) == TEXTO


def test_crear_cumple_el_contrato_de_cantidades(entorno):
    cliente, motor, _ = entorno
    cliente.post("/api/admin/casos", json=nuevo_caso())
    cuentas = {
        "enfermedad": 4, "evidencia": 10, "antecedente": 5, "declaracion": 5,
    }
    for pred, n in cuentas.items():
        aridad = {"enfermedad": 3, "evidencia": 6, "antecedente": 5, "declaracion": 6}[pred]
        args = ", ".join(["caso8"] + [f"_{i}" for i in range(aridad - 1)])
        assert len(motor.consultar(f"{pred}({args})")) == n


def test_crear_con_id_repetido_da_409(entorno):
    cliente, *_ = entorno
    assert cliente.post("/api/admin/casos", json=nuevo_caso("caso9")).status_code == 409


def test_crear_rechaza_ids_y_cantidades_invalidos(entorno):
    cliente, _, carpeta = entorno
    for malo in ("caso", "casoX", "../caso1", "caso1; halt"):
        assert cliente.post("/api/admin/casos", json=nuevo_caso(malo)).status_code == 422
    incompleto = nuevo_caso()
    incompleto["evidencias"].pop()
    assert cliente.post("/api/admin/casos", json=incompleto).status_code == 422
    assert [p.name for p in carpeta.glob("*.pl")] == ["caso9.pl"]


def test_un_caso_nuevo_se_puede_editar(entorno):
    cliente, motor, carpeta = entorno
    cliente.post("/api/admin/casos", json=nuevo_caso())
    d = cliente.get("/api/admin/casos/caso8").json()
    d.pop("id")
    d["evidencias"][5]["dia"] = 4
    d["nombre"] = "Tos crónica"
    assert cliente.put("/api/admin/casos/caso8", json=d).status_code == 200
    assert {"Id": "e6", "Dia": 4} in motor.consultar("inicio(caso8, Id, Dia)")
    assert motor.consultar("caso(caso8, N, _)")[0]["N"] == "Tos crónica"


# ---------------------------------------------------------------- escritura del archivo

def test_clausulas_ignoran_puntos_en_cadenas_y_comentarios():
    texto = 'a("uno. dos", 1.5).\n% b(1).\nc(\'x.\').\n/* d(2). */\ne(3).\n'
    assert [texto[a:b] for a, b in clausulas(texto)] == ['a("uno. dos", 1.5).', "c('x.').", "e(3)."]


def test_reemplazar_agrega_al_final_si_el_hecho_no_existia():
    archivo = ArchivoCaso("caso(caso1, \"A\", \"B\").\n")
    archivo.reemplazar("inicio", "caso1", ["inicio(caso1, e1, 2)."])
    assert "inicio(caso1, e1, 2)." in archivo.texto
    assert re.search(r"Agregado desde el módulo administrativo", archivo.texto)


def test_editar_solo_reescribe_las_lineas_que_cambian(entorno):
    cliente, _, carpeta = entorno
    datos = cuerpo(cliente)
    datos["evidencias"][3]["texto"] = "Dolor de cabeza leve"
    assert cliente.put("/api/admin/casos/caso9", json=datos).status_code == 200
    antes, despues = TEXTO.splitlines(), leer(carpeta).splitlines()
    cambiadas = [l for l in despues if l not in antes]
    assert cambiadas == ['evidencia(caso9, e4, sintoma, cefalea, si, "Dolor de cabeza leve").']
    assert [l for l in antes if l not in despues] == [
        'evidencia(caso9, e4,  sintoma, cefalea,                si,       "Dolor de cabeza intenso").'
    ]


def test_compacto_ignora_el_formato_pero_no_el_contenido_de_las_cadenas():
    from app.casos import compacto
    assert compacto('a(x,   "dos  espacios",\n  1).') == 'a(x,"dos  espacios",1).'
    assert compacto('a("co\\"mi  lla")') == 'a("co\\"mi  lla")'
