# Contrato Prolog y Python

Logic Detective: Diagnóstico y Farmacia. Issue #7.

Este documento fija cómo se hablan Prolog y Python: qué hechos existen, qué predicados puede consultar la aplicación y en qué formato vuelven las respuestas. Con esto, quien trabaja en Prolog y quien trabaja en la app pueden avanzar al mismo tiempo sin esperarse.

## 1. Acuerdos generales

Toda la inferencia clínica se hace en Prolog. Python solo carga los archivos, lanza las consultas, pasa el resultado a JSON y lo muestra. No se programa ningún diagnóstico con `if` en Python.

Otros acuerdos:

- El primer argumento casi siempre es el caso: `caso1`, `caso2` o `caso3`.
- Los identificadores son átomos en minúscula (`dengue`, `e5`, `d3`).
- Los textos que ve el usuario son cadenas con comillas dobles.
- Los conjuntos son listas de Prolog.
- Si una consulta no tiene respuesta, Python devuelve una lista vacía.

## 2. Tema y valor, para detectar contradicciones

Para que Prolog encuentre contradicciones por unificación, cada evidencia, antecedente y declaración guarda un tema y un valor. Si dos elementos del mismo caso hablan del mismo tema pero con valores distintos, hay una contradicción.

Por eso los temas deben tener un solo valor posible (`erupcion`, `fiebre`, `uso_medicamento`, `duracion_dias`). Los valores son `si`, `no`, un número o un átomo como `ibuprofeno` o `ninguno`.

Ejemplo del caso 1:

```prolog
evidencia(caso1, e5, signo, erupcion, si, "Erupción en tronco y brazos desde el día 3").
declaracion(caso1, d2, paciente, erupcion, no, "No me ha salido ninguna erupción en la piel.").
```

Los dos hablan de `erupcion` y no coinciden, así que el sistema los marca en conflicto.

## 3. Hechos

Cada caso tiene su archivo: `prolog/caso1.pl`, `prolog/caso2.pl` y `prolog/caso3.pl`. Los medicamentos están en `prolog/medicamentos.pl`.

| Hecho | Qué guarda |
| --- | --- |
| `caso(Caso, Nombre, Motivo)` | Datos generales del caso |
| `paciente(Caso, Nombre, Edad, PesoKg, Embarazo, Alergias, Cronicas, MedsActuales)` | `Embarazo` es `si` o `no`. Los tres últimos son listas |
| `enfermedad(Caso, Enf, Nombre)` | Las 4 enfermedades candidatas |
| `evidencia(Caso, Id, Tipo, Tema, Valor, Texto)` | `Tipo` es `sintoma`, `signo` o `prueba`. Son 10 por caso |
| `antecedente(Caso, Id, Tema, Valor, Texto)` | 5 por caso |
| `declaracion(Caso, Id, Quien, Tema, Valor, Texto)` | `Quien` es `paciente` o `familiar`. Son 5 por caso |
| `criterio(Caso, Enf, Id)` | El hallazgo `Id` apoya a la enfermedad |
| `exclusion(Caso, Enf, Id)` | El hallazgo `Id` descarta a la enfermedad |
| `inicio(Caso, Id, Dia)` | Día en que apareció el hallazgo, para la línea temporal |
| `sintoma_alarma(Caso, Id)` | Hallazgo que obliga a referir al médico |
| `asociada(Caso, Enf, Otra)` | Enfermedad asociada o complicación |
| `medicamento(Id, Principio, Indicaciones, Contraindicaciones, Interacciones, Dosis)` | Catálogo. Los campos múltiples son listas |
| `indicado(Enf, Med)` | Medicamento indicado para una enfermedad |
| `alternativa_de(Descartado, Alterno)` | Otro principio activo que reemplaza al descartado. Si un descartado no tiene alternativa_de, alternativa/3 devuelve referir_medico. |
| `requiere_medico(Med)` | Medicamento que el sistema solo recomienda con valoración médica. |

## 4. Predicados que consulta Python

| Predicado | Qué devuelve | Ejemplo |
| --- | --- | --- |
| `candidata(Caso, Enf)` | Enfermedades candidatas | `candidata(caso1, E)` da `dengue` |
| `compatible(Caso, Enf, Evidencias)` | Enfermedad compatible y los hallazgos que la apoyan | `compatible(caso1, dengue, [e1,e2,e3])` |
| `cumple_minimos(Caso, Enf)` | Éxito si cumple los criterios mínimos | `cumple_minimos(caso1, dengue)` |
| `excluida(Caso, Enf, Motivo)` | Enfermedad descartada y por qué | `excluida(caso1, faringitis_bacteriana, "Sin exudado ni ganglios")` |
| `no_descartable(Caso, Enf)` | Diagnósticos que no se pueden descartar | `no_descartable(caso1, covid19)` |
| `alarma(Caso, Id)` | Hallazgos de alarma presentes | `alarma(caso1, e8)` |
| `referir_medico(Caso, Motivo)` | Éxito si hay que referir al paciente, con el motivo | `referir_medico(caso1, "Plaquetas bajas")` |
| `contradiccion(Caso, A, B)` | Las dos partes en conflicto | `contradiccion(caso1, d2, e5)` |
| `probabilidad(Caso, Enf, Nivel)` | `alta`, `media` o `baja` | `probabilidad(caso1, dengue, alta)` |
| `diagnostico_probable(Caso, Enf)` | La enfermedad más probable | `diagnostico_probable(caso1, dengue)` |
| `complicacion(Caso, Enf, Otra)` | Enfermedades asociadas | `complicacion(caso1, dengue, dengue_grave)` |
| `med_seguro(Caso, Med)` | Medicamentos seguros para el paciente | `med_seguro(caso1, paracetamol)` |
| `med_descartado(Caso, Med, Motivo)` | Medicamento descartado y por qué | `med_descartado(caso1, ibuprofeno, "Riesgo de sangrado en dengue")` |
| `alternativa(Caso, Descartado, Alterno)` | Otro principio activo, o `referir_medico` | `alternativa(caso3, amoxicilina, azitromicina)` |
| `explicacion(Caso, Conclusion, Reglas)` | Reglas que llevaron a la conclusión | Ver sección 5 |
| `pista(Caso, Texto)` | Una pista según lo ya descubierto | `pista(caso1, "Revisa las plaquetas")` |

En `contradiccion`, `A` siempre es una declaración. `B` puede ser otra declaración, una evidencia o un antecedente.

## 5. Formato de la explicación

`Reglas` es una lista de términos `regla(Nombre, Texto)`:

```prolog
explicacion(caso1, diagnostico(dengue),
  [regla(compatibilidad_sintomas, "Cumple fiebre, dolor retroocular y dolor muscular"),
   regla(criterios_minimos, "Fiebre, 2 síntomas más y exposición a zancudos"),
   regla(exclusion, "Ningún criterio de exclusión se cumple")]).
```

Python lo entrega así:

```json
{
  "conclusion": "diagnostico(dengue)",
  "reglas": [
    {"nombre": "compatibilidad_sintomas", "texto": "Cumple fiebre, dolor retroocular y dolor muscular"},
    {"nombre": "criterios_minimos", "texto": "Fiebre, 2 síntomas más y exposición a zancudos"},
    {"nombre": "exclusion", "texto": "Ningún criterio de exclusión se cumple"}
  ]
}
```

Las conclusiones que se pueden explicar son `diagnostico(Enf)`, `descartada(Enf)`, `contradiccion(A, B)`, `medicamento_seguro(Med)` y `medicamento_descartado(Med)`.

## 6. Cómo se convierte a JSON

- Un átomo o una cadena de Prolog pasa a cadena JSON.
- Una lista pasa a arreglo.
- Un término como `f(a, b)` pasa a la cadena `"f(a, b)"`.
- Si la consulta tiene varias soluciones, se devuelve un arreglo con un objeto por solución.

Ejemplos:

```json
{"caso": "caso1", "compatibles": [
  {"enfermedad": "dengue", "evidencias": ["e1", "e2", "e3"]}
]}
```

```json
{"caso": "caso1", "contradicciones": [
  {"a": "d2", "b": "e5"},
  {"a": "d3", "b": "d4"}
]}
```

```json
{"caso": "caso1",
 "seguros": ["paracetamol", "suero_oral"],
 "descartados": [{"medicamento": "ibuprofeno", "motivo": "Riesgo de sangrado en dengue"}]}
```

## 7. Información que se va descubriendo

El usuario no ve todo al inicio, así que Prolog guarda lo que ya se reveló en un hecho dinámico:

```prolog
:- dynamic descubierto/2.

revelar(Caso, Id) :- \+ descubierto(Caso, Id), assertz(descubierto(Caso, Id)).
revelar(_, _).
reiniciar(Caso) :- retractall(descubierto(Caso, _)).
```

La compatibilidad, la probabilidad, las contradicciones y el diagnóstico se calculan solo con lo que ya está descubierto. Mientras no se revele nada, Python devuelve una lista vacía y la pantalla muestra la información como pendiente.

## 8. Acciones de consulta y predicados

| Acción del usuario | Predicados |
| --- | --- |
| Seleccionar caso | `caso/3` |
| Ver motivo y datos del paciente | `caso/3`, `paciente/8` |
| Ver enfermedades candidatas | `candidata/2` |
| Interrogar al paciente y a familiares | `declaracion/6` y `revelar/2` |
| Revisar antecedentes y factores de riesgo | `antecedente/5` y `revelar/2` |
| Examinar síntomas y signos | `evidencia/6` (tipo `sintoma` o `signo`) y `revelar/2` |
| Solicitar pruebas y ver resultados | `evidencia/6` (tipo `prueba`) y `revelar/2` |
| Analizar criterios de cada enfermedad | `compatible/3`, `cumple_minimos/2` |
| Revisar criterios de exclusión | `excluida/3`, `no_descartable/2` |
| Ver la línea temporal | `inicio/3` |
| Detectar contradicciones | `contradiccion/3` |
| Pedir una pista | `pista/2` |
| Consultar la probabilidad | `probabilidad/3` |
| Emitir el diagnóstico final | `diagnostico_probable/2`, comparado con lo que eligió el usuario |
| Ver tratamiento y medicamentos descartados | `med_seguro/2`, `med_descartado/3`, `alternativa/3`, `referir_medico/2` |
| Ver la explicación lógica | `explicacion/3` |

La bitácora la lleva Python (issue #27), no Prolog.

## 9. Dónde se usa cada concepto de Prolog

| Concepto | Dónde |
| --- | --- |
| Hechos | Archivos de casos y catálogo |
| Reglas y consultas | `compatible/3`, `excluida/3`, `med_seguro/2` |
| Variables y unificación | `contradiccion/3`, que compara tema y valor |
| Listas | `paciente/8` (alergias y crónicas), `compatible/3`, `explicacion/3` |
| Recursividad | `contar_criterios/3`, que recorre la lista de criterios y cuenta los cumplidos para `probabilidad/3` |
| Negación | `excluida/3` y `med_seguro/2`, con `\+` |
| Cortes | `diagnostico_probable/2`, para quedarse solo con el de mayor puntaje |

## 10. Cambios desde el módulo administrativo

Los casos y el catálogo viven en archivos `.pl`. Cuando el administrador crea o edita algo, Python reescribe el archivo que corresponde y vuelve a cargarlo con `consult/1`.

Antes de escribir, Python valida los datos: ids que no se repitan, temas sin espacios, listas bien formadas y comillas escapadas en los textos.

Las reglas no se editan desde la web. Están en `prolog/reglas.pl` y sirven para los 3 casos.

```
prolog/
  reglas.pl          reglas generales del motor
  medicamentos.pl    catálogo de 15 o más medicamentos
  caso1.pl           hechos del caso 1
  caso2.pl           hechos del caso 2
  caso3.pl           hechos del caso 3
```

## 11. Ejemplo con PySwip

```python
from pyswip import Prolog

prolog = Prolog()
for archivo in ["prolog/reglas.pl", "prolog/medicamentos.pl", "prolog/caso1.pl"]:
    prolog.consult(archivo)

for r in prolog.query("diagnostico_probable(caso1, E)"):
    print(r["E"])
```
