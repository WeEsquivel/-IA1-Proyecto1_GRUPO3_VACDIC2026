"""Pruebas de la clase Motor (integración Python y Prolog)."""

import pytest

from app.motor import ErrorMotor, Motor, a_json


@pytest.fixture(scope="module")
def motor(tmp_path_factory):
    # Un solo motor para todo el módulo: el intérprete de Prolog es único por proceso.
    carpeta = tmp_path_factory.mktemp("prolog")
    (carpeta / "reglas.pl").write_text("saludo_motor_prueba(hola).\n", encoding="utf-8")
    (carpeta / "caso2.pl").write_text("marca_caso2_prueba(si).\n", encoding="utf-8")
    (carpeta / "caso1.pl").write_text("marca_caso1_prueba(si).\n", encoding="utf-8")
    (carpeta / "otro.pl").write_text("no_debe_cargarse_prueba(x).\n", encoding="utf-8")
    m = Motor(carpeta)
    m.archivos_cargados = m.cargar()
    return m


def test_cargar_lee_reglas_y_casos_en_orden(motor):
    assert motor.archivos_cargados == ["reglas.pl", "caso1.pl", "caso2.pl"]


def test_cargar_ignora_archivos_que_no_son_casos(motor):
    with pytest.raises(ErrorMotor):
        motor.consultar("no_debe_cargarse_prueba(_)")


def test_consultar_devuelve_filas_como_diccionarios(motor):
    assert motor.consultar("saludo_motor_prueba(X)") == [{"X": "hola"}]
    assert motor.consultar("marca_caso1_prueba(X)") == [{"X": "si"}]
    assert motor.consultar("marca_caso2_prueba(X)") == [{"X": "si"}]


def test_consulta_sin_resultados_devuelve_lista_vacia(motor):
    assert motor.consultar("saludo_motor_prueba(adios)") == []


def test_predicado_inexistente_lanza_error_del_motor(motor):
    with pytest.raises(ErrorMotor):
        motor.consultar("predicado_que_no_existe_prueba(_)")


def test_a_json_convierte_tipos():
    assert a_json("texto") == "texto"
    assert a_json(3) == 3
    assert a_json(b"bytes") == "bytes"
    assert a_json(["a", 1]) == ["a", 1]
