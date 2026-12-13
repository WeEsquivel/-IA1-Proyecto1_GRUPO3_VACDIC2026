# Base de conocimiento en Prolog, fuentes médicas y pruebas

## 1. Arquitectura de la base de conocimiento (carpeta prolog)

El motor lógico se organiza en siete archivos `.pl` cargados dentro de una instancia compartida de SWI-Prolog mediante PySwip:

| Archivo | Función principal | Predicados clave |
| --- | --- | --- |
| `reglas.pl` | Motor general de inferencia para los 3 casos: estado descubierto, compatibilidad, criterios mínimos, puntaje, ranking, evaluación farmacológica, alarmas, explicaciones y pistas. | `descubierto/2`, `revelar/2`, `reiniciar/1`, `candidata/2`, `compatible/3`, `cumple_minimos/2`, `puntaje/3`, `ranking/2`, `diagnostico_probable/2`, `probabilidad/3`, `complicacion/3`, `med_seguro/2`, `med_descartado/3`, `alternativa/3`, `excluida/3`, `no_descartable/2`, `alarma/2`, `referir_medico/2`, `explicacion/3`, `pista/2` |
| `contradicciones.pl` | Detección de contradicciones (regla R8) entre una declaración descubierta y otra declaración, evidencia o antecedente del mismo caso. Se incluye desde `reglas.pl`. | `contradiccion/3`, `contraria/5` |
| `medicamentos.pl` | Catálogo farmacológico con 15 principios activos, indicaciones terapéuticas, contraindicaciones, interacciones, dosis de referencia, alternativas y medicamentos sujetos a valoración médica. | `medicamento/6`, `indicado/2`, `alternativa_de/2`, `requiere_medico/1` |
| `caso1.pl` | Caso 1: Fiebre y dolor de cuerpo (Ana López con un diagnóstico esperado de: `dengue`). | `caso/3`, `paciente/8`, `enfermedad/3`, `evidencia/6`, `antecedente/5`, `declaracion/6`, `inicio/3`, `criterio/3`, `evolucion/4`, `minimos/5`, `exclusion/3`, `no_concluyente/4`, `sintoma_alarma/2`, `umbral_alarma/3`, `alarma_con/3`, `asociada/3` |
| `caso2.pl` | Caso 2: Malestar digestivo (Marta Ruiz, embarazo de 10 semanas con un diagnóstico esperado de: `intoxicacion_alimentaria`). | Mismos predicados de caso (`caso2`) |
| `caso3.pl` | Caso 3: Problema respiratorio (Roberto Castillo, alergia a penicilina e hipertensión arterial con un diagnóstico esperado de: `sinusitis`). | Mismos predicados de caso (`caso3`) |
| `prueba.pl` | Base mínima utilizada en la prueba de concepto inicial con PySwip. | `enfermedad/2`, `puntaje/3`, `mejor/2` |

---

## 2. Hechos y 10 reglas de inferencia por caso clínico

Cada caso modela 1 paciente (`paciente/8`), 4 enfermedades candidatas (`enfermedad/3`), 10 evidencias (`evidencia/6`), 5 antecedentes (`antecedente/5`), 5 declaraciones (`declaracion/6`), línea temporal (`inicio/3`) y las 10 reglas de inferencia (R1–R10) evaluadas dinámicamente conforme el usuario descubre hallazgos con `revelar/2`.

### 2.1. Caso 1: Fiebre y dolor de cuerpo (`prolog/caso1.pl`)

* **Paciente:** Ana López, 32 años, 62 kg, embarazo `no`, alergias ninguna `[]`, enfermedades crónicas ninguna `[]`, medicamentos actuales ninguno `[]`.
* **Enfermedades candidatas (`enfermedad/3`):** dengue, influenza, covid19, faringitis.
* **Evidencias (10):**
  - `e1` fiebre de 39,2 °C (`si`)
  - `e2` dolor muscular y articular (`si`)
  - `e3` dolor retroocular (`si`)
  - `e4` cefalea intensa (`si`)
  - `e5` erupción desde el día 3 (`si`)
  - `e6` sin tos ni congestión (`no`)
  - `e7` garganta sin exudado ni ganglios (`no`)
  - `e8` plaquetas en `95000` por microlitro
  - `e9` prueba NS1 `positivo`
  - `e10` antígeno rápido de influenza y COVID-19 `negativo`
* **Antecedentes (5):**
  - `a1` zona con casos de dengue (`si`)
  - `a2` picaduras de zancudo (`si`)
  - `a3` viaje reciente (`no`)
  - `a4` contacto con enfermos respiratorios (`no`)
  - `a5` vacuna de influenza (`no`)
* **Declaraciones (5) y contradicciones:**
  - `d1` duración de `3` días
  - `d2` niega erupción (`erupcion = no`, contradice `e5`)
  - `d3` niega uso de medicamentos (`uso_medicamento = ninguno`, contradice `d4`)
  - `d4` afirma haber tomado `ibuprofeno` (`uso_medicamento = ibuprofeno`)
  - `d5` declaración familiar sobre zancudos y vecinos con dengue (`zona_con_casos = si`).

| Regla | Implementación en Prolog (`caso1.pl` + `reglas.pl`) | Resultado en el caso |
| --- | --- | --- |
| **R1** | `compatible_sintomas(caso1, Enf)` cuenta criterios `sintoma`/`signo` presentes (`N >= 3`). | `dengue` e `influenza` alcanzan al menos 3 hallazgos clínicos compatibles. |
| **R2** | `compatible_antecedentes(caso1, Enf)` cuenta antecedentes presentes (`N >= 2`). | `dengue` cumple compatibilidad epidemiológica con `a1` y `a2`. |
| **R3** | `compatible_evolucion(caso1, dengue)` evalúa `evolucion(caso1, dengue, 2, 7)` frente a `duracion_dias = 3`. | 3 días se encuentra dentro del rango esperado de 2 a 7 días. |
| **R4** | `cumple_minimos(caso1, dengue)` valida `minimos(caso1, dengue, [e1, a2], [e2, e3, e4, e5], 2)`. | Cumple los obligatorios (`e1`, `a2`) y los 4 criterios alternativos (`>= 2`). |
| **R5** | `excluida(caso1, faringitis, Motivo)` evalúa `exclusion(caso1, faringitis, e7)` con `todos_ausentes/2`. | `faringitis` se descarta al no haber inflamación ni exudado faríngeo (`e7`). |
| **R6** | `excluida(caso1, influenza, Motivo)` evalúa `exclusion(caso1, influenza, e10)` y `e6`. | `influenza` se descarta por antígeno negativo (`e10`) y ausencia de tos (`e6`). |
| **R7** | `no_descartable(caso1, covid19)` utiliza `no_concluyente(caso1, covid19, e10, ...)`. | Un antígeno rápido negativo no basta para descartar `covid19`. |
| **R8** | `contradiccion(caso1, A, B)` detecta diferencias de valor sobre el mismo tema. | Reporta `(d2, e5)` y `(d3, d4)`. |
| **R9** | `alarma(caso1, e8)` verifica `umbral_alarma(caso1, e8, 100000)` y `alarma_con(caso1, e8, [e1])`. | Plaquetas en 95 000 (< 100 000) con fiebre (`e1`) activan `referir_medico/2`. |
| **R10** | `med_seguro/2` y `med_descartado/3` evalúan contraindicaciones por diagnóstico (`dengue`). | Descarta `ibuprofeno`, `naproxeno` y `acido_acetilsalicilico` (AINE); mantiene seguros `paracetamol` y `suero_oral`. |

---

### 2.2. Caso 2: Malestar digestivo (`prolog/caso2.pl`)

* **Paciente:** Marta Ruiz, 24 años, 58 kg, embarazo `si` (10 semanas), alergias ninguna `[]`, enfermedades crónicas ninguna `[]`, medicamentos actuales `[acido_folico]`.
* **Enfermedades candidatas (`enfermedad/3`):** intoxicacion_alimentaria, gastroenteritis_viral, amebiasis, gastritis.
* **Evidencias (10):**
  - `e1` vómitos repetidos (`si`)
  - `e2` diarrea acuosa (`si`)
  - `e3` cólicos abdominales (`si`)
  - `e4` fiebre baja de 37,8 °C (`si`)
  - `e5` sin sangre ni moco en heces (`no`)
  - `e6` boca seca y mareo/deshidratación (`si`)
  - `e7` dolor abdominal difuso (`si`)
  - `e8` examen de heces sin trofozoítos (`negativo`)
  - `e9` prueba rápida de rotavirus (`negativo`)
  - `e10` sin ardor epigástrico (`no`)
* **Antecedentes (5):**
  - `a1` cenó pollo con mayonesa en evento (`si`)
  - `a2` otras 3 personas enfermas tras comer lo mismo (`si`)
  - `a3` consume agua purificada (`si`)
  - `a4` sin uso de AINE ni alcohol (`no`)
  - `a5` sin viajes recientes (`no`).
* **Declaraciones (5) y contradicciones:**
  - `d1` inicio 5 horas después de cenar (`duracion_dias = 0.2`)
  - `d2` afirma haber cenado en el salón de eventos (`comida_fuera_casa = si`, contradice `d5`)
  - `d3` niega tener fiebre (`fiebre = no`, contradice `e4`)
  - `d4` familiar confirma más afectados (`brote_familiar_social = si`)
  - `d5` niega haber comido fuera de casa (`comida_fuera_casa = no`).

| Regla | Implementación en Prolog (`caso2.pl` + `reglas.pl`) | Resultado en el caso |
| --- | --- | --- |
| **R1** | `compatible_sintomas(caso2, Enf)` evalúa síntomas/signos presentes (`N >= 3`). | `intoxicacion_alimentaria` y `gastroenteritis_viral` son compatibles por síntomas. |
| **R2** | `compatible_antecedentes(caso2, intoxicacion_alimentaria)` cuenta antecedentes (`N >= 2`). | Cumple con `a1` (alimento de riesgo) y `a2` (brote asociado). |
| **R3** | `compatible_evolucion(caso2, intoxicacion_alimentaria)` evalúa `evolucion(caso2, intoxicacion_alimentaria, 0, 1)`. | Inicio agudo (`0.2` días) compatible con evolución menor o igual a 1 día. |
| **R4** | `cumple_minimos(caso2, intoxicacion_alimentaria)` valida `minimos(caso2, intoxicacion_alimentaria, [a1, d1], [e1, e2], 1)`. | Cumple obligatorios (`a1`, `d1`) y alternativos (`e1`, `e2`). |
| **R5** | `excluida(caso2, amebiasis, Motivo)` evalúa `exclusion` (`e8`, `e5`, `a5`). | `amebiasis` se descarta al no haber trofozoítos, sangre/moco ni viaje reciente. |
| **R6** | `excluida(caso2, gastritis, Motivo)` evalúa `exclusion` (`a4`, `e10`). | `gastritis` se descarta por ausencia de AINE/alcohol y de ardor epigástrico. |
| **R7** | `no_descartable(caso2, gastroenteritis_viral)` usa `no_concluyente(caso2, gastroenteritis_viral, e9, ...)`. | La prueba negativa de rotavirus no descarta otros agentes virales. |
| **R8** | `contradiccion(caso2, A, B)` detecta incoherencias temáticas. | Reporta `(d2, d5)` y `(d3, e4)`. |
| **R9** | `alarma(caso2, e6)` verifica `sintoma_alarma(caso2, e6)` y `alarma_con(caso2, e6, [e1])`. | Deshidratación (`e6`) con vómitos repetidos (`e1`) en paciente embarazada activa `referir_medico/2`. |
| **R10** | `med_seguro/2` y `med_descartado/3` aplican restricción por `embarazo` en `medicamentos.pl`. | Descarta `ibuprofeno`, `naproxeno` y `loperamida` (y `metronidazol` si se evalúa); mantiene seguros `suero_oral` y `paracetamol`. |

---

### 2.3. Caso 3: Problema respiratorio (`prolog/caso3.pl`)

* **Paciente:** Roberto Castillo, 35 años, 78 kg, embarazo `no`, alergias `[penicilina]`, enfermedades crónicas `[hipertension_arterial]`, medicamentos actuales `[enalapril]`.
* **Enfermedades candidatas (`enfermedad/3`):** sinusitis, resfriado_comun, rinitis_alergica, bronquitis.
* **Evidencias (10):**
  - `e1` congestión nasal (`si`)
  - `e2` secreción nasal espesa amarillo-verdosa (`si`)
  - `e3` dolor y presión facial (`si`)
  - `e4` empeora al inclinar la cabeza (`si`)
  - `e5` fiebre de 38,1 °C (`si`)
  - `e6` tos leve nocturna sin flema (`si`)
  - `e7` sin estornudos ni picazón (`no`)
  - `e8` pulmones limpios al auscultar (`no`)
  - `e9` dolor al presionar senos maxilares (`si`)
  - `e10` radiografía con velamiento del seno maxilar (`positivo`).
* **Antecedentes (5):**
  - `a1` resfriado previo hace dos semanas (`si`)
  - `a2` hipertensión arterial con enalapril (`si`)
  - `a3` alergia a penicilina (`penicilina`)
  - `a4` tabaquismo (`no`)
  - `a5` antecedente de alergia respiratoria o asma (`no`).
* **Declaraciones (5) y contradicciones:**
  - `d1` duración de `12` días (`duracion_dias = 12`, contradice `d2`)
  - `d2` afirma llevar `3` días (`duracion_dias = 3`)
  - `d3` niega tener fiebre (`fiebre = no`, contradice `e5`)
  - `d4` niega alergias a medicamentos (`alergia_medicamento = ninguno`, contradice `a3`)
  - `d5` familiar confirma inicio con gripe hace dos semanas (`resfriado_previo = si`).

| Regla | Implementación en Prolog (`caso3.pl` + `reglas.pl`) | Resultado en el caso |
| --- | --- | --- |
| **R1** | `compatible_sintomas(caso3, sinusitis)` evalúa criterios `sintoma`/`signo` presentes (`N >= 3`). | `sinusitis` cumple compatibilidad clínica por congestión, secreción espesa y dolor facial. |
| **R2** | `criterio(caso3, Enf, a1)` vincula `resfriado_previo` con `sinusitis`, `resfriado_comun` y `bronquitis`. | `a1` suma puntaje en `puntaje/3` y actúa como requisito obligatorio de `sinusitis`. |
| **R3** | `compatible_evolucion(caso3, sinusitis)` evalúa `evolucion(caso3, sinusitis, 10, 30)` frente a `d1` (`12`). | Evolución de 12 días (con doble empeoramiento al día 7) supera el umbral de 10 días. |
| **R4** | `cumple_minimos(caso3, sinusitis)` valida `minimos(caso3, sinusitis, [a1, d1], [e1, e2, e3, e9], 2)`. | Cumple obligatorios (`a1`, `d1`) y los 4 síntomas mayores alternativos (`>= 2`). |
| **R5** | `excluida(caso3, rinitis_alergica, Motivo)` evalúa `exclusion(caso3, rinitis_alergica, e7)`. | `rinitis_alergica` se descarta al no presentar estornudos ni picazón (`e7`). |
| **R6** | `excluida(caso3, bronquitis, Motivo)` evalúa `exclusion(caso3, bronquitis, e8)`. | `bronquitis` se descarta por auscultación pulmonar limpia (`e8`). |
| **R7** | `no_descartable(caso3, resfriado_comun)` usa `no_concluyente(caso3, resfriado_comun, a1, ...)`. | `resfriado_comun` permanece no descartable porque la sinusitis suele iniciar como cuadro viral. |
| **R8** | `contradiccion(caso3, A, B)` detecta tres discrepancias. | Reporta `(d1, d2)`, `(d3, e5)` y `(d4, a3)`. |
| **R9** | `alarma(caso3, Id)` verifica signos de alarma periocular o meníngea. | No hay signos de alarma presentes al inicio (`alarma/2` devuelve `[]`). |
| **R10** | `med_descartado/3` y `alternativa/3` evalúan alergias, crónicas e interacciones. | Descarta `amoxicilina` (alergia a `penicilina` y `requiere_medico`; su alternativa `azitromicina` también requiere valoración médica, por lo que `alternativa/3` devuelve `referir_medico`), `ibuprofeno` (interacción con `enalapril`) y `pseudoefedrina` (`hipertension_arterial` e interacción con `enalapril`). Mantiene seguro `paracetamol`. |

---

## 3. Construcciones de Prolog empleadas en el motor

El motor (`prolog/reglas.pl` y `prolog/contradicciones.pl`) implementa los cinco mecanismos lógicos requeridos:

### 3.1. Listas
* **Representación de hechos:** `paciente/8` almacena tres listas (`Alergias`, `Cronicas`, `Actuales`); `medicamento/6` almacena listas de indicaciones, contraindicaciones e interacciones; `minimos/5` define las listas `Obligatorios` y `Alternativos`.
* **Agregación y filtrado (`reglas.pl`):**
  * `findall/3` construye listas de hallazgos, puntajes y explicaciones en `evidencias_relacionadas/3`, `puntaje/3`, `ranking/2`, `med_descartado/3` y `explicacion/3`.
  * `setof/3` elimina duplicados en `med_candidato/2` (`setof(M, indicado(Enf, M), Meds)`).
  * `member/2` y `memberchk/2` recorren y verifican pertenencia en `presente/2`, `razon_descarte/3`, `razon_contra/3` y `motivo_de/3`.
  * `sort(0, @>=, Pares, Ranking)` ordena las enfermedades candidatas de mayor a menor puntaje.

### 3.2. Recursividad
`prolog/reglas.pl` define cuatro predicados recursivos sobre listas con caso base `[]` y paso recursivo `[Id|Resto]`:
1. `contar_criterios/3`: recorre una lista de identificadores y acumula cuántos cumplen `presente/2`.
2. `todos_presentes/2`: verifica recursivamente que todos los elementos de una lista estén presentes (usado en `cumple_minimos/2` y `cumple_acompanantes/2`).
3. `contar_descubiertos/3`: cuenta cuántos criterios de una enfermedad ya fueron descubiertos (`descubierto/2`) para calcular `puntaje/3`.
4. `todos_ausentes/2`: comprueba que todos los hallazgos de exclusión hayan sido descubiertos y estén ausentes (`\+ presente(Caso, Id)`).

### 3.3. Unificación y términos compuestos
* **Estructuras compuestas:** `razon_contra/3` unifica patrones como `alergia(Sustancia)`, `edad_menor(Limite)`, `cronica(Enfermedad)` y `diagnostico(Enf)`; `explicacion/3` construye listas de términos `regla(Nombre, Texto)`; `ranking/2` y `diagnostico_probable/2` unifican pares ordenados `P-NegPos-Enf`.
* **Unificación por tema (`contradicciones.pl`):** `contradiccion/3` y `contraria/5` unifican la variable `Tema` entre una declaración descubierta y otra declaración, evidencia o antecedente, exigiendo `Valor \== Otro` y orden lexicográfico `A @< B` para no duplicar pares simétricos.

### 3.4. Negación por fallo (`\+`)
* `presente/2`: `\+ memberchk(Valor, [no, negativo, ninguno])` descarta hallazgos con valor negativo o nulo.
* `ranking/2`, `complicacion/3` y `no_descartable/2`: `\+ excluida(Caso, Enf, _)` filtra enfermedades ya descartadas.
* `med_seguro/2`: `\+ razon_descarte(Caso, Med, _)` garantiza que el medicamento no tenga contraindicaciones, interacciones ni restricción médica.
* `todos_ausentes/2`: `\+ presente(Caso, Id)` confirma la ausencia del hallazgo de exclusión.
* `referir_medico/2`: `\+ med_seguro(Caso, _)` dispara la referencia médica cuando ningún medicamento candidato resulta seguro.
* `pista/2`: `\+ descubierto(Caso, Id)` identifica hallazgos pendientes por investigar.

### 3.5. Cortes (`!`) y control de determinismo (`once/1`, `*->`)
* `revelar(Caso, Id) :- descubierto(Caso, Id), !.` evita insertar hechos `descubierto/2` duplicados mediante `assertz/1`.
* `duracion_observada/2` usa `!` para fijar la primera duración descubierta con tema `duracion_dias`.
* `diagnostico_probable/2` emplea `!` (`ranking(Caso, [_-_-Enf|_]), !`) para comprometerse con la enfermedad de mayor puntaje sin retroceder a candidatas inferiores.
* Se complementa con `once/1` (`compatible/3`, `probabilidad/3`, `complicacion/3`, `no_descartable/2`) y el condicional suave `*->` en `alternativa/3`.

---

## 4. Fuentes médicas consultadas

Todas las entidades clínicas, criterios diagnósticos, signos de alarma y fichas farmacológicas provienen de fuentes médicas oficiales documentadas en `docs/casos.md` y `prolog/medicamentos.pl`:

| Ámbito | Fuente | Enlace oficial | Información utilizada |
| --- | --- | --- | --- |
| Caso 1 | OMS — Dengue and severe dengue | https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue | Cuadro clínico, duración de la fiebre, signos de alarma y trombocitopenia |
| Caso 1 | CDC — Dengue | https://www.cdc.gov/dengue/ | Criterios diagnósticos, prueba NS1 y contraindicación de aspirina y AINE |
| Caso 1 | CDC — Influenza | https://www.cdc.gov/flu/ | Síntomas cardinales, pruebas rápidas y complicaciones |
| Caso 1 | CDC — COVID-19 | https://www.cdc.gov/covid/ | Presentación clínica y sensibilidad limitada de pruebas rápidas de antígeno |
| Caso 1 | CDC — Group A Strep | https://www.cdc.gov/group-a-strep/ | Criterios clínicos de faringitis bacteriana y complicaciones |
| Caso 2 | MedlinePlus en español | https://medlineplus.gov/spanish/ | Gastroenteritis viral, intoxicación alimentaria, gastritis y signos de deshidratación |
| Caso 2 | CDC — Amebiasis | https://www.cdc.gov/parasites/amebiasis/ | Diagnóstico coproparasitoscópico y criterios de descarte |
| Caso 2 | CDC — Food Safety | https://www.cdc.gov/food-safety/ | Periodo de incubación de intoxicaciones alimentarias |
| Caso 3 | CDC — Sinus Infection (Sinusitis) | https://www.cdc.gov/antibiotic-use/sinus-infection.html | Criterios de sinusitis aguda (> 10 días y doble empeoramiento) |
| Caso 3 | CDC — Common Cold | https://www.cdc.gov/common-cold/ | Síntomas y evolución habitual del resfriado común |
| Todos | Mayo Clinic | https://www.mayoclinic.org/es | Contraindicaciones e interacciones medicamentosas |
| Todos | MSPAS de Guatemala | https://www.mspas.gob.gt/ | Contexto epidemiológico local y vigilancia de dengue |
| Catálogo (`medicamentos.pl`) | DailyMed (NLM / NIH) | https://dailymed.nlm.nih.gov/ | Fichas de referencia: Paracetamol (`bf001b70-...`) y Ácido acetilsalicílico (`f783afa1-...`) |
| Catálogo (`medicamentos.pl`) | MedlinePlus DrugInfo (NIH) | https://medlineplus.gov/spanish/ | Monografías de Ibuprofeno (`a682159-es`), Naproxeno (`a681029-es`), Amoxicilina (`a685001-es`), Azitromicina (`a697037-es`), Loratadina (`a697038-es`), Cetirizina (`a623043-es`), Pseudoefedrina (`a682619-es`), Dextrometorfano (`a682492-es`), Omeprazol (`a693050-es`), Hidróxido de aluminio y magnesio (`a601013-es`), Metronidazol (`a689011-es`) y Loperamida (`a682280-es`) |

---

## 5. Resultados de pruebas y validación (`pytest`)

Al ejecutar la suite automatizada `pytest` sobre `main` en `Proyecto_1/`, se obtienen **225 pruebas aprobadas (`passed`)**, **29 omitidas (`skipped`)** y **0 fallidas (`failed`)** en 5,28 segundos:

| Suite de pruebas | Resultado | Cobertura verificada |
| --- | --- | --- |
| `tests/test_contrato.py` | `30 passed` | Existencia y aridad de los 18 predicados públicos del contrato y conteo exacto de hechos (`4` enfermedades, `10` evidencias, `5` antecedentes y `5` declaraciones) en `caso1`, `caso2` y `caso3`. |
| `tests/test_caso2.py` | `3 passed` | Diagnóstico probable (`intoxicacion_alimentaria`), exclusiones (`amebiasis`, `gastritis`), alarma por deshidratación en embarazo y descarte de AINE y loperamida. |
| `tests/test_caso3.py` | `3 passed` | Diagnóstico probable (`sinusitis`), exclusiones (`rinitis_alergica`, `bronquitis`), descarte por alergia a penicilina (`amoxicilina` -> `referir_medico`) e interacción con `enalapril` (`ibuprofeno`, `pseudoefedrina`). |
| `tests/test_contradicciones.py` | `3 passed` (`14 skipped` sin `swipl` directo en `PATH`) | Detección de todas las contradicciones reales esperadas en `caso1`, `caso2` y `caso3`. |
| `tests/test_explicacion.py` | `5 passed` | Generación de reglas activadas (`regla(Nombre, Texto)`) para diagnóstico, enfermedad descartada, contradicción, medicamento seguro y medicamento descartado. |
| `tests/test_motor.py`, `test_prolog.py`, `test_poc.py` | `10 passed` | Carga UTF-8 en SWI-Prolog, aislamiento de estado por caso y consultas desde Python. |
| `tests/test_administracion.py` y `test_administracion_casos.py` | `67 passed` | Gestión CRUD de medicamentos y casos clínicos, prevención de inyección de código Prolog y recarga atómica. |
| `tests/test_api.py`, `test_api_rutas.py`, `test_consulta.py`, `test_analisis.py`, `test_bitacora.py` | `104 passed` | Endpoints REST, revelación progresiva de hallazgos, pistas y bitácora de sesión. |
| `tests/casos_validacion.py` (`test_validacion.py`) | `13 escenarios definidos` | Valida los 3 casos base, 9 variantes clínicas de paciente (alergias, hepatopatía, nefropatía, embarazo, interacciones con warfarina/enalapril) y 1 escenario inicial sin hallazgos revelados. |