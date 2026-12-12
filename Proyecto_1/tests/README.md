# tests/

Pruebas automatizadas del sistema, escritas con [pytest](https://docs.pytest.org/) y, para las reglas de Prolog, con [plunit](https://www.swi-prolog.org/pldoc/man?section=plunit). Las ejecuta el flujo de CI en cada pull request hacia `main`, y también se pueden correr en local.

**Responsable principal:** DevOps y QA.

## Qué se prueba

| Archivo | Pruebas | Qué verifica |
| --- | --- | --- |
| `test_prolog.py` | 3 | PySwip carga `prolog/prueba.pl`, devuelve las enfermedades candidatas del `caso1` y el mejor diagnóstico (`dengue`). Un caso inexistente no tiene diagnóstico. |
| `test_poc.py` | 1 | La prueba de concepto `app/poc_pyswip.py` imprime las candidatas y el mejor diagnóstico esperados. |
| `test_motor.py` | 6 | La clase `Motor` (`app/motor.py`): carga `reglas.pl` y los `caso*.pl` en orden, ignora otros archivos, devuelve las filas como diccionarios, devuelve lista vacía si no hay resultados y lanza `ErrorMotor` si el predicado no existe. También prueba `a_json`. |
| `test_api.py` | 8 | La aplicación (`app/main.py`): `/salud` y `/` responden 200, el motor queda cargado al arrancar, y un caso o un hallazgo con formato inválido se rechaza con 422. |
| `test_api_rutas.py` | 20 | Las rutas de `app/api.py` con un motor simulado: el JSON de cada ruta coincide con `docs/contrato.md`, la API pide a Prolog el predicado correcto, un error del motor responde 503 y los valores peligrosos (`e1);halt(`, `caso1;halt`) se rechazan con 422 antes de llegar a Prolog. |
| `test_contrato.py` | 30 | El contrato con Prolog (`docs/contrato.md`): que existan los 18 predicados que consulta Python y que cada caso tenga la cantidad de hechos acordada. **Se omiten (skipped) mientras no existan `reglas.pl` y `caso1.pl` a `caso3.pl`**, y se activan solas cuando se suban. |
| `test_contradicciones.py` | 17 | La detección de contradicciones (issue #13, regla R8, `prolog/contradicciones.pl`): detecta declaración contra declaración, declaración contra evidencia y declaración contra antecedente, devuelve las dos partes, no repite la pareja, solo cuenta lo ya descubierto y no mezcla casos. 14 corren siempre con casos de ejemplo en un proceso aparte de SWI-Prolog. **3 se omiten (skipped) hasta que existan `reglas.pl` y los casos reales**, y comprueban las contradicciones que fija `docs/casos.md` para cada caso. |
| `test_validacion.py` | 15 | **Exactitud del sistema** (`casos_validacion.py` define los casos). 13 casos con diagnóstico y tratamiento esperados: los 3 casos reales de `docs/casos.md` y 10 variantes (alergias, embarazo, enfermedades crónicas, medicamentos que toma el paciente, sin hallazgos descubiertos). Por cada caso se hacen 4 consultas: diagnóstico, medicamentos seguros, medicamentos descartados y si hay que referir al médico. Falla si algún caso se equivoca o si la exactitud global baja de 80 %. En el CI deja la tabla de resultados en el resumen del job. |
| `test_plunit.py` | 1 | Corre las pruebas unitarias en plunit de `tests/prolog/reglas_test.pl` y falla, mostrando la salida de plunit, si alguna falla. Así `pytest` también cubre las pruebas escritas en Prolog. |

Las pruebas de `test_motor.py`, `test_api.py` y `test_api_rutas.py` no dependen de las reglas reales. Usan archivos temporales, predicados de prueba o un motor simulado, para no romperse cuando cambie la base de conocimiento.

`test_prolog.py` y `test_poc.py` sí usan `prolog/prueba.pl` y esperan `dengue` como mejor diagnóstico. Si ese archivo se reemplaza o se borra, hay que actualizar esas pruebas en el mismo pull request.

`test_contrato.py` fija lo que el equipo acordó en `docs/contrato.md`. Las reglas se entregan por partes, así que un predicado que todavía no existe en `reglas.pl` aparece como pendiente (`xfailed`) y no rompe el CI. Los predicados de la lista `ENTREGADOS` del archivo sí se exigen siempre: al entregar uno nuevo, se agrega a esa lista en el mismo pull request. Si una prueba falla, hay dos opciones: corregir los archivos de Prolog para que cumplan el contrato, o actualizar el contrato y esta prueba juntos, avisando al equipo.

Para ver qué falta por entregar: `pytest tests/test_contrato.py -rx`. Para exigir el contrato completo antes de una entrega: `$env:CONTRATO_ESTRICTO=1; pytest` en PowerShell, o `CONTRATO_ESTRICTO=1 pytest` en Linux.

## Pruebas unitarias en Prolog (plunit)

`tests/prolog/reglas_test.pl` prueba las reglas de `prolog/reglas.pl` directamente en SWI-Prolog, sin Python ni la API. Tiene 85 pruebas en 5 grupos (`compatibilidad`, `exclusion`, `diagnostico`, `contradicciones` y `medicamentos`) que cubren los 3 casos. Lo esperado sale de las reglas R1 a R10 y del resultado esperado de `docs/casos.md`, no de copiar lo que responde el motor.

```powershell
cd Proyecto_1
swipl -f none -g ejecutar -t halt tests/prolog/reglas_test.pl
```

Termina con código 0 si todo pasa y con 1 si algo falla. Para correr un solo grupo: `swipl -f none -g "consult('tests/prolog/reglas_test.pl'),run_tests(medicamentos)" -t halt`.

El CI las ejecuta en un paso propio ("Pruebas unitarias en Prolog (plunit)") y también dentro de `pytest` mediante `test_plunit.py`.

Una prueba marcada `fixme(...)` documenta una diferencia conocida entre el motor y `docs/casos.md`: se reporta pero no hace fallar el CI. Hoy hay 3 (probabilidad media del resfriado común en el caso 3, metronidazol descartado en el caso 2 y azitromicina como alternativa en el caso 3). Cuando Conocimiento corrija el motor o el documento, se quita el `fixme` y la prueba pasa a ser obligatoria.

## Cómo agregar un caso de validación

Se suma un diccionario a la lista `CASOS` de `tests/casos_validacion.py`, con el caso real del que parte (`base`), los datos del paciente que cambian (`paciente`, opcional) y lo esperado: `diagnostico`, `seguros`, `descartados` y `referir`. Lo esperado debe salir del catálogo (`prolog/medicamentos.pl`) y de `docs/casos.md`, **no** de copiar lo que responde el motor: así la prueba detecta errores de las reglas. Si el caso cambia el paciente pero un hallazgo del caso dice otra cosa (por ejemplo el antecedente `a2` del caso 3 registra la hipertensión), el motor lo toma en cuenta.

## Requisitos

- Python 3.12 o superior.
- SWI-Prolog de 64 bits, agregado al PATH. Se comprueba con `swipl --version`.
- Python y SWI-Prolog con la misma arquitectura (ver [`docs/pyswip.md`](../docs/pyswip.md)).

## Preparar el entorno

Se hace una sola vez, desde la carpeta `Proyecto_1`:

```powershell
cd Proyecto_1
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r app/requirements.txt -r requirements-dev.txt
```

| Comando | Qué hace |
| --- | --- |
| `python -m venv .venv` | Crea un entorno virtual en `.venv/`, para no mezclar las librerías del proyecto con las del sistema. Esa carpeta no se sube al repositorio. |
| `.venv\Scripts\Activate.ps1` | Activa el entorno. Se repite cada vez que se abre una terminal nueva. En Linux o macOS es `source .venv/bin/activate`. |
| `python -m pip install --upgrade pip` | Actualiza pip. |
| `pip install -r app/requirements.txt` | Instala las dependencias de la aplicación (FastAPI, Uvicorn, Jinja2, PySwip). |
| `pip install -r requirements-dev.txt` | Instala las dependencias solo de pruebas (pytest y httpx). |

Si PowerShell no deja activar el entorno, se corre una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

## Ejecutar las pruebas

Siempre desde `Proyecto_1`, con el entorno activado:

| Comando | Qué hace |
| --- | --- |
| `pytest` | Corre todas las pruebas de `tests/`. Es lo mismo que ejecuta el CI. |
| `pytest -v` | Igual, pero muestra el nombre y el resultado de cada prueba. |
| `pytest tests/test_motor.py` | Corre solo un archivo. |
| `pytest tests/test_motor.py::test_a_json_convierte_tipos` | Corre una sola prueba. |
| `pytest -k motor` | Corre las pruebas cuyo nombre contenga la palabra indicada. |
| `pytest -x` | Se detiene en la primera prueba que falle. |
| `pytest --lf` | Vuelve a correr solo las que fallaron la vez anterior. |
| `pytest --tb=short` | Muestra los errores con menos detalle. |
| `pytest --collect-only` | Lista las pruebas que encuentra, sin ejecutarlas. |
| `pytest -rs` | Al final, explica por qué se omitió cada prueba marcada como skipped. |
| `pytest tests/test_validacion.py -v` | Corre solo la exactitud del sistema (13 casos, mínimo 80 %). |
| `pytest tests/test_plunit.py` | Corre las pruebas plunit desde pytest. |
| `swipl -f none -g ejecutar -t halt tests/prolog/reglas_test.pl` | Corre las pruebas plunit directamente, sin Python. Debe ejecutarse desde `Proyecto_1`. |

## Cómo leer el resultado

- Un punto (`.`) es una prueba que pasó. `F` es una que falló, `E` es un error al prepararla y `s` es una omitida.
- Al final aparece un resumen, por ejemplo `255 passed`. Si hay fallos, aparece `1 failed, 254 passed` y el detalle de cada uno con la línea que falló. El número total cambia cada vez que se agregan pruebas.
- Las pruebas omitidas (skipped) y las pendientes (`xfailed`) no cuentan como fallo. Algunas se omiten si falta un archivo de Prolog (un `caso*.pl`) o si `swipl` no está en el PATH. Para ver el motivo: `pytest -rs`.
- El código de salida es 0 solo si todo pasó. Con eso el CI marca el check en verde o en rojo.
- El aviso `Failed to stop Prolog threads` al terminar es normal y no indica un error.

## CI en GitHub Actions

El flujo está en `.github/workflows/ci.yml` (en la raíz del repositorio, no en esta carpeta).

- Se dispara en cada pull request hacia `main`, en cada push a `main` y de forma manual desde la pestaña Actions.
- El job se llama `pruebas`. Instala SWI-Prolog y Python 3.12, instala las dependencias y ejecuta dos pasos de pruebas dentro de `Proyecto_1/`: primero las unitarias en Prolog ("Pruebas unitarias en Prolog (plunit)") y luego `pytest`. Así un fallo de las reglas se ve en su propio paso.
- El resultado aparece en el pull request, en la sección Checks. `main` está protegida: el pull request no se puede integrar si `pruebas` está en rojo.
- Si falla, se abre el job en la pestaña Actions, se lee el paso que falló y se reproduce en local con los comandos de arriba.
- El paso de `pytest` deja en el resumen del job (pestaña Summary de la ejecución) la tabla de exactitud del sistema: consultas correctas por caso y el porcentaje total.

## Agregar pruebas nuevas

1. Crear un archivo `tests/test_<tema>.py`. Los archivos, funciones y clases de prueba deben empezar con `test`.
2. Escribir funciones `test_<que_verifica>()` con `assert`.
3. Correr `pytest -v` y comprobar que la prueba nueva aparece y pasa.
4. Comprobar también que falla cuando el comportamiento es incorrecto.
5. Incluirla en el mismo pull request que el cambio que prueba.

Para probar una regla de Prolog directamente, se agrega un `test(...)` al grupo que corresponda de `tests/prolog/reglas_test.pl` (ver la sección de plunit). Los valores esperados deben salir de `docs/casos.md` y del catálogo, no de copiar lo que responde el motor.

Para consultas a Prolog, usar nombres de predicados únicos en las pruebas. El intérprete de SWI-Prolog es uno solo por proceso, y dos archivos de prueba que definan el mismo predicado se pisan entre sí.

## Problemas comunes

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| `swipl` no se reconoce | SWI-Prolog no está en el PATH | Reinstalarlo marcando la opción de agregarlo al PATH y abrir una terminal nueva |
| `ModuleNotFoundError: No module named 'app'` | Se corrió `pytest` fuera de `Proyecto_1` | `cd Proyecto_1` y repetir |
| `ModuleNotFoundError` de `fastapi`, `pyswip` o `httpx` | El entorno no está activado o falta instalar | Activar `.venv` y repetir el `pip install` |
| Error al cargar la librería de SWI-Prolog | Python y SWI-Prolog tienen distinta arquitectura | Instalar ambos de 64 bits |
| `1 failed` en `test_mejor_diagnostico` | Cambió `prolog/prueba.pl` | Actualizar la prueba o el archivo, según el cambio sea intencional |
| `source_sink ... does not exist` al correr `swipl ... reglas_test.pl` | Se corrió fuera de `Proyecto_1` | `cd Proyecto_1` y repetir |
| `test_plunit.py` aparece como omitida | `swipl` no está en el PATH | Agregarlo al PATH (ver Requisitos) y abrir una terminal nueva |
| plunit termina con código 1 | Falló alguna regla o cambió un caso | Leer el `ERROR` que indica el nombre de la prueba y el valor esperado contra el obtenido |
| plunit dice `3 tests flagged FIXME failed` | Son las diferencias conocidas con `docs/casos.md` | Es normal y no falla el CI. Se quita el `fixme` cuando se corrija el motor |
