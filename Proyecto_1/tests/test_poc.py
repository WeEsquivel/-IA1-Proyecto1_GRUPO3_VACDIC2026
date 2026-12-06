"""Prueba de la prueba de concepto de PySwip (app/poc_pyswip.py)."""

from app import poc_pyswip


def test_poc_imprime_candidatas_y_mejor_diagnostico(capsys):
    poc_pyswip.main()
    salida = capsys.readouterr().out
    assert "Candidatas: ['dengue', 'influenza', 'covid19', 'faringitis']" in salida
    assert "Mejor: dengue" in salida
