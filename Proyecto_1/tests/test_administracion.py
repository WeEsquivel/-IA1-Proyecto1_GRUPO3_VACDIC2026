"""Pruebas del módulo administrativo.

Usan el motor de Prolog real sobre una copia temporal de un catálogo pequeño.
"""
import pytest

pytest.importorskip("pyswip")

from fastapi import FastAPI
from pyswip import Prolog
from fastapi.testclient import TestClient

from app.administracion import router
from app.api import obtener_motor
from app.catalogo import Catalogo
from app.motor import ErrorMotor, Motor
from app.prolog_io import ErrorEscritura, cadena, escribir_y_recargar, ruta_prolog

CATALOGO = """% Catalogo de pruebas

% ---- 1. Analgesicos ----

% https://ejemplo.org/paracetamol
medicamento(paracetamol, "Paracetamol", ["Fiebre"], [enfermedad_hepatica], [warfarina], "500 mg cada 8 horas").

% https://ejemplo.org/ibuprofeno
medicamento(ibuprofeno, "Ibuprofeno", ["Dolor"], [dengue], [], "200 mg cada 8 horas").

% ---- 2. Antibioticos ----

% https://ejemplo.org/amoxicilina
medicamento(amoxicilina, "Amoxicilina", ["Infecciones"], [penicilina], [], "500 mg cada 8 horas").

% https://ejemplo.org/azitromicina
medicamento(azitromicina, "Azitromicina", ["Infecciones"], [macrolidos], [], "500 mg el primer dia").

indicado(dengue, paracetamol).
indicado(dengue, ibuprofeno).

indicado(sinusitis, amoxicilina).

alternativa_de(amoxicilina, azitromicina).

requiere_medico(amoxicilina).
requiere_medico(azitromicina).
"""

CASO = """enfermedad(caso1, dengue, "Dengue").
enfermedad(caso3, sinusitis, "Sinusitis").
"""

NUEVO = {
    "id": "loratadina",
    "principio": "Loratadina",
    "indicaciones": ["Alergia"],
    "contraindicaciones": ["loratadina"],
    "interacciones": [],
    "dosis": "10 mg una vez al día",
    "indicado_para": ["sinusitis"],
    "alternativas": [],
    "requiere_medico": False,
}


@pytest.fixture(scope="module")
def carpeta(tmp_path_factory):
    # pyswip usa un solo motor Prolog por proceso, así que se reutiliza siempre la
    # misma ruta: volver a cargar un archivo reemplaza sus cláusulas anteriores.
    from pyswip import Prolog

    ruta = tmp_path_factory.mktemp("prolog")
    (ruta / "caso1.pl").write_text(CASO, encoding="utf-8")
    yield ruta

    # Prolog es uno solo por proceso: sin esto, los hechos de prueba se quedan
    # cargados y se suman a los de prolog/caso1.pl en las pruebas siguientes.
    prolog = Prolog()
    for archivo in ("caso1.pl", "caso2.pl", "caso3.pl", "medicamentos.pl"):
        objetivo = ruta / archivo
        if objetivo.is_file():
            list(prolog.query(f"unload_file('{objetivo.as_posix()}')"))

@pytest.fixture
def entorno(carpeta):
    def escribir(texto):
        with open(carpeta / "medicamentos.pl", "w", encoding="utf-8", newline="") as f:
            f.write(texto)

    escribir(CATALOGO)
    motor = Motor(carpeta=carpeta)
    motor.cargar()
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[obtener_motor] = lambda: motor
    with TestClient(app) as cliente:
        yield cliente, motor, carpeta, escribir


def leer(carpeta):
    with open(carpeta / "medicamentos.pl", encoding="utf-8", newline="") as f:
        return f.read()


def ids(cliente):
    return [m["id"] for m in cliente.get("/api/admin/medicamentos").json()["medicamentos"]]


# ---------------------------------------------------------------- lectura

def test_lista_lo_que_prolog_tiene_cargado(entorno):
    cliente, *_ = entorno
    datos = cliente.get("/api/admin/medicamentos").json()
    assert [m["id"] for m in datos["medicamentos"]] == ["paracetamol", "ibuprofeno", "amoxicilina", "azitromicina"]
    amoxicilina = next(m for m in datos["medicamentos"] if m["id"] == "amoxicilina")
    assert amoxicilina["requiere_medico"] is True
    assert amoxicilina["alternativas"] == ["azitromicina"]
    assert amoxicilina["indicado_para"] == ["sinusitis"]
    assert {e["id"] for e in datos["enfermedades"]} == {"dengue", "sinusitis"}


# ---------------------------------------------------------------- crear

def test_crear_escribe_el_archivo_y_prolog_lo_ve(entorno):
    cliente, motor, carpeta, _ = entorno
    respuesta = cliente.post("/api/admin/medicamentos", json=NUEVO)
    assert respuesta.status_code == 201
    assert respuesta.json()["principio"] == "Loratadina"

    texto = leer(carpeta)
    assert 'medicamento(loratadina, "Loratadina", ["Alergia"], [loratadina], [], "10 mg una vez al día").' in texto
    assert "indicado(sinusitis, loratadina)." in texto
    # Lo que ya había se conserva igual, solo se agregan líneas.
    original = CATALOGO.splitlines()
    nuevas = texto.splitlines()
    assert all(linea in nuevas for linea in original)
    assert [l for l in original if l] == [l for l in nuevas if l in original and l]
    # Y Prolog lo ve.
    assert motor.consultar("medicamento(loratadina, P, _, _, _, _)")[0]["P"] == "Loratadina"
    assert {"E": "sinusitis"} in motor.consultar("indicado(E, loratadina)")


def test_id_repetido_da_409(entorno):
    cliente, *_ = entorno
    assert cliente.post("/api/admin/medicamentos", json={**NUEVO, "id": "paracetamol"}).status_code == 409


@pytest.mark.parametrize("cambio", [
    {"id": "Paracetamol2"},
    {"id": "dos palabras"},
    {"id": "1abc"},
    {"principio": ""},
    {"principio": "Dos\nlíneas"},
    {"dosis": "con\ttabulador"},
    {"indicaciones": []},
    {"contraindicaciones": ["Con Mayúscula"]},
    {"interacciones": ["con espacio"]},
    {"extra": "campo no permitido"},
])
def test_datos_invalidos_se_rechazan_y_no_tocan_el_archivo(entorno, cambio):
    cliente, _, carpeta, _ = entorno
    respuesta = cliente.post("/api/admin/medicamentos", json={**NUEVO, **cambio})
    assert respuesta.status_code == 422
    assert leer(carpeta) == CATALOGO


def test_referencias_inexistentes_se_rechazan(entorno):
    cliente, *_ = entorno
    assert cliente.post("/api/admin/medicamentos", json={**NUEVO, "alternativas": ["no_existe"]}).status_code == 422
    assert cliente.post("/api/admin/medicamentos", json={**NUEVO, "indicado_para": ["no_existe"]}).status_code == 422


def test_un_texto_no_puede_inyectar_codigo_prolog(entorno):
    cliente, motor, carpeta, _ = entorno
    malicioso = 'Rara", [], [], [], "x"). hackeado(si). medicamento(otro, "y'
    respuesta = cliente.post("/api/admin/medicamentos", json={**NUEVO, "id": "trampa", "principio": malicioso})
    assert respuesta.status_code == 201
    assert respuesta.json()["principio"] == malicioso          # se guardó como texto, tal cual
    assert ids(cliente).count("otro") == 0 and ids(cliente).count("trampa") == 1
    assert motor.consultar("catch(hackeado(X), _, fail)") == []
    assert len(ids(cliente)) == 5


def test_comillas_y_barras_inversas_se_guardan_y_se_leen_igual(entorno):
    cliente, *_ = entorno
    principio = 'Ácido "X" \\ prueba'
    cliente.post("/api/admin/medicamentos", json={**NUEVO, "id": "acido_x", "principio": principio})
    leidos = {m["id"]: m for m in cliente.get("/api/admin/medicamentos").json()["medicamentos"]}
    assert leidos["acido_x"]["principio"] == principio


# ---------------------------------------------------------------- actualizar

def test_editar_solo_cambia_su_linea_y_conserva_la_fuente(entorno):
    cliente, motor, carpeta, _ = entorno
    cambios = {k: v for k, v in NUEVO.items() if k != "id"}
    cambios.update(principio="Paracetamol Plus", dosis="1 g cada 8 horas", indicado_para=["dengue"])
    respuesta = cliente.put("/api/admin/medicamentos/paracetamol", json=cambios)
    assert respuesta.status_code == 200

    antes, despues = CATALOGO.splitlines(), leer(carpeta).splitlines()
    diferentes = [l for l in despues if l not in antes]
    # Solo cambian la línea del medicamento y la directiva de codificación que se agrega.
    assert len(diferentes) == 2
    assert "% https://ejemplo.org/paracetamol" in despues
    assert any(l.startswith('medicamento(paracetamol, "Paracetamol Plus"') for l in despues)
    assert motor.consultar("medicamento(paracetamol, P, _, _, _, D)")[0]["D"] == "1 g cada 8 horas"


def test_editar_sincroniza_hechos_relacionados(entorno):
    cliente, motor, *_ = entorno
    cambios = {k: v for k, v in NUEVO.items() if k != "id"}
    cambios.update(indicado_para=["dengue", "sinusitis"], requiere_medico=True, alternativas=["azitromicina"])
    cliente.put("/api/admin/medicamentos/ibuprofeno", json=cambios)
    assert sorted(f["E"] for f in motor.consultar("indicado(E, ibuprofeno)")) == ["dengue", "sinusitis"]
    assert motor.consultar("requiere_medico(ibuprofeno)") != []
    assert motor.consultar("alternativa_de(ibuprofeno, A)") == [{"A": "azitromicina"}]

    cambios.update(indicado_para=[], requiere_medico=False, alternativas=[])
    cliente.put("/api/admin/medicamentos/ibuprofeno", json=cambios)
    assert motor.consultar("indicado(E, ibuprofeno)") == []
    assert motor.consultar("requiere_medico(ibuprofeno)") == []
    assert motor.consultar("alternativa_de(ibuprofeno, A)") == []


def test_editar_inexistente_da_404(entorno):
    cliente, *_ = entorno
    cambios = {k: v for k, v in NUEVO.items() if k != "id"}
    assert cliente.put("/api/admin/medicamentos/no_existe", json=cambios).status_code == 404


# ---------------------------------------------------------------- eliminar

def test_eliminar_quita_medicamento_fuente_y_hechos_relacionados(entorno):
    cliente, motor, carpeta, _ = entorno
    assert cliente.delete("/api/admin/medicamentos/ibuprofeno").status_code == 200
    texto = leer(carpeta)
    assert "ibuprofeno" not in texto
    assert "https://ejemplo.org/ibuprofeno" not in texto
    assert "% ---- 1. Analgesicos ----" in texto            # los divisores se conservan
    assert ids(cliente) == ["paracetamol", "amoxicilina", "azitromicina"]
    assert motor.consultar("indicado(dengue, M)") == [{"M": "paracetamol"}]


def test_no_se_elimina_lo_que_es_alternativa_de_otro(entorno):
    cliente, _, carpeta, _ = entorno
    respuesta = cliente.delete("/api/admin/medicamentos/azitromicina")
    assert respuesta.status_code == 409 and "amoxicilina" in respuesta.json()["detail"]
    assert leer(carpeta) == CATALOGO


def test_eliminar_inexistente_da_404(entorno):
    cliente, *_ = entorno
    assert cliente.delete("/api/admin/medicamentos/no_existe").status_code == 404


# ---------------------------------------------------------------- formato del archivo

def test_conserva_los_saltos_de_linea_de_windows(entorno):
    cliente, _, carpeta, escribir = entorno
    escribir(CATALOGO.replace("\n", "\r\n"))
    Motor(carpeta=carpeta).cargar()
    assert cliente.post("/api/admin/medicamentos", json=NUEVO).status_code == 201
    texto = leer(carpeta)
    assert "\r\n" in texto and texto.count("\n") == texto.count("\r\n")


def test_agrega_la_codificacion_utf8_si_faltaba(entorno):
    cliente, _, carpeta, _ = entorno
    assert not leer(carpeta).startswith(":- encoding")
    cliente.post("/api/admin/medicamentos", json=NUEVO)
    assert leer(carpeta).startswith(":- encoding(utf8).")


def test_catalogo_sin_cambios_se_reconstruye_igual():
    for texto in (CATALOGO, CATALOGO.replace("\n", "\r\n"), CATALOGO.rstrip("\n")):
        sin_directiva = Catalogo(texto).a_texto().replace(":- encoding(utf8).\r\n", "").replace(":- encoding(utf8).\n", "")
        assert sin_directiva == texto


# ---------------------------------------------------------------- seguridad de escritura

def test_un_archivo_invalido_no_reemplaza_al_bueno(entorno):
    _, motor, carpeta, _ = entorno
    with pytest.raises(ErrorEscritura):
        escribir_y_recargar(motor, carpeta / "medicamentos.pl", "medicamento(roto, .\n")
    assert leer(carpeta) == CATALOGO
    assert not (carpeta / "medicamentos.pl.tmp").exists()
    assert len(motor.consultar("medicamento(Id, _, _, _, _, _)")) == 4


def test_cadena_rechaza_saltos_de_linea():
    assert cadena('a"b\\c') == '"a\\"b\\\\c"'
    with pytest.raises(ValueError):
        cadena("a\nb")


# ---------------------------------------------------------------- visor

def test_resumen_de_la_base_de_conocimiento(entorno):
    cliente, *_ = entorno
    datos = cliente.get("/api/admin/conocimiento").json()
    assert datos["archivos"] == ["medicamentos.pl", "caso1.pl"]
    totales = {h["predicado"]: h["total"] for h in datos["hechos"]}
    assert totales["medicamento"] == 4 and totales["indicado"] == 3 and totales["enfermedad"] == 2
    assert totales["paciente"] == 0          # sin cargar: cuenta 0, no falla


def test_visor_de_hechos(entorno):
    cliente, *_ = entorno
    datos = cliente.get("/api/admin/conocimiento/hechos/indicado").json()
    assert datos["columnas"] == ["Enfermedad", "Medicamento"]
    assert datos["filas"] == [["dengue", "paracetamol"], ["dengue", "ibuprofeno"], ["sinusitis", "amoxicilina"]]
    assert cliente.get("/api/admin/conocimiento/hechos/otro").status_code == 404


def test_reglas_ausentes_no_son_un_error(entorno):
    cliente, *_ = entorno
    assert cliente.get("/api/admin/conocimiento/reglas").json()["existe"] is False


def test_error_de_prolog_devuelve_503(entorno):
    cliente, motor, *_ = entorno

    def fallar(meta):
        raise ErrorMotor("fallo")

    motor.consultar = fallar
    assert cliente.get("/api/admin/medicamentos").status_code == 503
