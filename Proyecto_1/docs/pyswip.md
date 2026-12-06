# Prueba de concepto de PySwip

Issue #9. Comprueba que Python carga un archivo Prolog y ejecuta consultas.

## Versiones probadas

| Entorno | Python | SWI-Prolog | PySwip |
| --- | --- | --- | --- |
| Windows 11 de 64 bits | 3.14 | 11.0.1 | 0.3.3 |
| Contenedor Linux (python:3.12-slim) | 3.12 | 9.2.9 | 0.3.3 |

Python y SWI-Prolog deben tener la misma arquitectura. Con 64 bits en ambos funciona sin configuración extra.

## Instalación en Windows

1. Instalar SWI-Prolog de 64 bits desde https://www.swi-prolog.org/Download.html y marcar la opción de agregarlo al PATH.
2. Crear el entorno e instalar PySwip:

```bash
cd Proyecto_1
python -m venv .venv
.venv/Scripts/activate
pip install pyswip==0.3.3
```

## Instalación en Linux o contenedor

```bash
apt-get install -y swi-prolog-nox
pip install pyswip==0.3.3
```

## Ejecución

```bash
python app/poc_pyswip.py
```

Salida esperada:

```
Candidatas: ['dengue', 'influenza', 'covid19', 'faringitis']
Mejor: dengue
```

## Archivos

- `prolog/prueba.pl`: hechos y una regla de ejemplo.
- `app/poc_pyswip.py`: carga el archivo y lanza dos consultas.

## Contenedor

La prueba corrió dentro de una imagen con `python:3.12-slim`, el paquete `swi-prolog-nox` y `pyswip==0.3.3`, con el mismo resultado. Esa receta sirve de base para el Dockerfile del issue #20.
