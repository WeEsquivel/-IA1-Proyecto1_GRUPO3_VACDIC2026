# Investigación médica y elección de los 3 casos

*Logic Detective: Diagnóstico y Farmacia · Issue #6 · Laboratorio de Inteligencia Artificial 1 · Escuela de Vacaciones Diciembre 2026*

> **Aviso:** sistema con fines exclusivamente académicos. La información médica es general, no sustituye el criterio de un profesional de la salud y no debe usarse con pacientes reales.

## 1. Casos elegidos

Se eligen los **3 casos propuestos en el enunciado**, con sus enfermedades candidatas. No se solicita sustitución al tutor.

| Caso | Tema | Enfermedades candidatas | Diagnóstico esperado | Restricción de medicamentos |
| --- | --- | --- | --- | --- |
| 1 | Fiebre y dolor de cuerpo | Dengue, influenza, COVID-19, faringitis bacteriana | Dengue | AINE descartados por riesgo de sangrado en dengue |
| 2 | Malestar digestivo | Gastroenteritis viral, intoxicación alimentaria, amebiasis, gastritis | Intoxicación alimentaria | Paciente embarazada |
| 3 | Problema respiratorio | Resfriado común, rinitis alérgica, sinusitis, bronquitis | Sinusitis | Alergia a la penicilina y tratamiento para la presión |

Cada caso incluye: paciente completo, 4 enfermedades, 10 evidencias, 5 antecedentes, 5 declaraciones y 10 reglas de inferencia.

## 2. Medicamentos que usan los casos

El catálogo (issue #15) debe incluir como mínimo estos 15 principios activos. Las dosis de referencia se completan en ese issue.

| N.º | Principio activo | Uso principal |
| --- | --- | --- |
| 1 | Paracetamol | Fiebre y dolor |
| 2 | Ibuprofeno | Fiebre, dolor e inflamación (AINE) |
| 3 | Naproxeno | Dolor e inflamación (AINE) |
| 4 | Ácido acetilsalicílico | Fiebre y dolor (AINE) |
| 5 | Amoxicilina | Antibiótico (familia de la penicilina) |
| 6 | Azitromicina | Antibiótico (macrólido) |
| 7 | Loratadina | Alergia |
| 8 | Cetirizina | Alergia |
| 9 | Omeprazol | Gastritis y acidez |
| 10 | Hidróxido de aluminio y magnesio | Antiácido |
| 11 | Suero de rehidratación oral | Deshidratación por diarrea o vómito |
| 12 | Metronidazol | Amebiasis |
| 13 | Loperamida | Diarrea |
| 14 | Pseudoefedrina | Congestión nasal |
| 15 | Dextrometorfano | Tos seca |

---

## 3. Caso 1: Fiebre y dolor de cuerpo

**Motivo de consulta:** "Tengo fiebre alta y me duele todo el cuerpo desde hace 3 días."

### Paciente

| Dato | Valor |
| --- | --- |
| Nombre | Ana López |
| Edad | 32 años |
| Peso | 62 kg |
| Embarazo | No |
| Alergias | Ninguna conocida |
| Enfermedades crónicas | Ninguna |
| Medicamentos que toma | Ninguno (según el expediente) |

### Enfermedades candidatas

| Enfermedad | Criterios de diagnóstico | Criterios de exclusión | Enfermedades asociadas o complicaciones |
| --- | --- | --- | --- |
| **Dengue** | Fiebre alta de 2 a 7 días, dolor detrás de los ojos, dolor muscular y articular, cefalea, erupción. Antecedente de zona con casos y picadura de zancudo. Plaquetas bajas y NS1 positiva | NS1 negativa en los primeros 5 días y sin exposición a zancudos o zona con casos | Dengue con signos de alarma, dengue grave |
| **Influenza** | Inicio brusco, fiebre, tos seca, dolor de garganta, dolor muscular, cefalea. Contacto con enfermos. Prueba rápida positiva | Prueba rápida negativa y sin tos ni congestión | Neumonía, sinusitis |
| **COVID-19** | Fiebre, tos, fatiga, dolor muscular, pérdida de olfato o gusto. Contacto con casos. Antígeno positivo | Antígeno negativo y además sin síntomas respiratorios ni contacto. Un antígeno negativo solo **no** la descarta | Neumonía viral, síntomas prolongados |
| **Faringitis bacteriana** | Dolor de garganta intenso, fiebre, exudado en amígdalas, ganglios del cuello inflamados, sin tos. Prueba de estreptococo positiva | Garganta sin enrojecimiento ni exudado y sin ganglios | Absceso de amígdalas, fiebre reumática |

### Evidencias (10)

| Id | Tipo | Evidencia | Apoya a | Va en contra de |
| --- | --- | --- | --- | --- |
| e1 | Signo | Fiebre de 39,2 °C | Dengue, influenza, COVID-19, faringitis | Ninguna |
| e2 | Síntoma | Dolor muscular y articular intenso | Dengue, influenza, COVID-19 | Ninguna |
| e3 | Síntoma | Dolor detrás de los ojos | Dengue | Ninguna |
| e4 | Síntoma | Dolor de cabeza intenso | Dengue, influenza | Ninguna |
| e5 | Signo | Erupción en tronco y brazos desde el día 3 | Dengue | Ninguna |
| e6 | Síntoma | Sin tos y sin congestión nasal | Dengue, faringitis | Influenza, COVID-19 |
| e7 | Signo | Garganta sin enrojecimiento ni exudado, sin ganglios inflamados | Dengue | Faringitis |
| e8 | Prueba | Plaquetas en 95 000 por µL | Dengue | Ninguna |
| e9 | Prueba | Prueba NS1 positiva | Dengue | Ninguna |
| e10 | Prueba | Antígeno rápido de influenza y COVID-19 negativo | Dengue | Influenza, COVID-19 (no concluyente) |

### Antecedentes y factores de riesgo (5)

| Id | Antecedente |
| --- | --- |
| a1 | Vive en una zona con casos de dengue reportados |
| a2 | Picaduras de zancudo durante la última semana |
| a3 | Sin viajes recientes |
| a4 | Sin contacto con personas con tos o gripe |
| a5 | No recibió la vacuna de influenza este año |

### Declaraciones (5)

| Id | Quién | Declaración | Contradice |
| --- | --- | --- | --- |
| d1 | Paciente | "Tengo fiebre y dolor de cuerpo desde hace 3 días." | Nada |
| d2 | Paciente | "No me ha salido ninguna erupción en la piel." | Evidencia e5 |
| d3 | Paciente | "No he tomado ningún medicamento." | Declaración d4 |
| d4 | Paciente | "Ayer tomé una pastilla de ibuprofeno para el dolor." | Declaración d3 |
| d5 | Familiar (esposo) | "En la casa hay muchos zancudos y varios vecinos tienen dengue." | Nada |

### Reglas de inferencia del caso (10)

| N.º | Regla |
| --- | --- |
| R1 | Una enfermedad es compatible por síntomas si cumple al menos 3 de sus síntomas cardinales presentes |
| R2 | Dengue es compatible por antecedentes si hay zona con casos y picadura de zancudo |
| R3 | Dengue es compatible por evolución si la fiebre dura entre 2 y 7 días |
| R4 | Criterios mínimos de dengue: fiebre, al menos 2 de dolor retroocular, dolor muscular, cefalea y erupción, y exposición |
| R5 | Faringitis bacteriana se descarta si **no** hay exudado ni ganglios inflamados (negación) |
| R6 | Influenza se descarta si la prueba rápida es negativa y **no** hay tos (negación) |
| R7 | COVID-19 no puede descartarse con un antígeno negativo único |
| R8 | Hay contradicción si una declaración afirma lo contrario de otra declaración o de una evidencia (d2 con e5, d3 con d4) |
| R9 | Síntoma de alarma: fiebre con plaquetas menores de 100 000 indica referir a un médico |
| R10 | Si el diagnóstico más probable es dengue, se descartan los AINE (ibuprofeno, naproxeno, ácido acetilsalicílico) |

Además se usan las reglas genéricas del motor: probabilidad, diagnóstico más probable y explicación.

### Resultado esperado

- **Probabilidad:** dengue alta; COVID-19, influenza y faringitis baja (COVID-19 sigue sin descartarse).
- **Diagnóstico más probable:** dengue.
- **Alarma:** sí, por plaquetas bajas. Referir a un médico para vigilancia.
- **Medicamentos seguros:** paracetamol y suero de rehidratación oral.
- **Medicamentos descartados:** ibuprofeno, naproxeno y ácido acetilsalicílico, por riesgo de sangrado en dengue.

---

## 4. Caso 2: Malestar digestivo

**Motivo de consulta:** "Desde anoche tengo vómitos, diarrea y dolor de estómago."

### Paciente

| Dato | Valor |
| --- | --- |
| Nombre | Marta Ruiz |
| Edad | 24 años |
| Peso | 58 kg |
| Embarazo | Sí, 10 semanas |
| Alergias | Ninguna conocida |
| Enfermedades crónicas | Ninguna |
| Medicamentos que toma | Ácido fólico (suplemento) |

### Enfermedades candidatas

| Enfermedad | Criterios de diagnóstico | Criterios de exclusión | Enfermedades asociadas o complicaciones |
| --- | --- | --- | --- |
| **Gastroenteritis viral** | Vómito y diarrea acuosa, fiebre baja, contacto con enfermos, evolución de 1 a 3 días | Sangre en las heces. Una prueba rápida de rotavirus negativa **no** la descarta | Deshidratación |
| **Intoxicación alimentaria** | Vómito, diarrea y cólicos de inicio rápido, de 1 a 6 horas después de comer un alimento de riesgo. Otras personas que comieron lo mismo también se enfermaron. Mejora en 24 a 48 horas | Sin alimento de riesgo y nadie más enfermo | Deshidratación, desequilibrio de electrolitos |
| **Amebiasis** | Diarrea con moco o sangre, evolución de varios días, agua o alimentos contaminados, viaje reciente. Trofozoítos en el examen de heces | Examen de heces negativo, sin sangre ni moco y evolución menor de 2 días | Absceso hepático, colitis |
| **Gastritis** | Ardor en la boca del estómago, náuseas, relación con comidas, alcohol o antiinflamatorios, sin diarrea ni fiebre | Diarrea acuosa con fiebre y sin uso de antiinflamatorios ni alcohol | Úlcera gástrica, sangrado digestivo |

### Evidencias (10)

| Id | Tipo | Evidencia | Apoya a | Va en contra de |
| --- | --- | --- | --- | --- |
| e1 | Síntoma | Vómitos repetidos (5 en 6 horas) | Intoxicación, gastroenteritis, gastritis | Ninguna |
| e2 | Síntoma | Diarrea acuosa, 6 veces al día | Intoxicación, gastroenteritis | Gastritis |
| e3 | Síntoma | Cólicos abdominales | Intoxicación, gastroenteritis, amebiasis | Ninguna |
| e4 | Signo | Fiebre baja de 37,8 °C | Gastroenteritis, intoxicación | Gastritis |
| e5 | Síntoma | Sin sangre ni moco en las heces | Intoxicación, gastroenteritis | Amebiasis |
| e6 | Signo | Boca seca y mareo al ponerse de pie (deshidratación leve) | Intoxicación, gastroenteritis | Ninguna |
| e7 | Signo | Abdomen blando, doloroso de forma difusa | Intoxicación, gastroenteritis | Ninguna |
| e8 | Prueba | Examen de heces sin trofozoítos | Intoxicación, gastroenteritis | Amebiasis |
| e9 | Prueba | Prueba rápida de rotavirus negativa | Intoxicación | Gastroenteritis (no concluyente) |
| e10 | Síntoma | Sin ardor en la boca del estómago ni relación con las comidas | Intoxicación, gastroenteritis | Gastritis |

### Antecedentes y factores de riesgo (5)

| Id | Antecedente |
| --- | --- |
| a1 | Cenó pollo con mayonesa en la fiesta de un salón de eventos |
| a2 | Otras 3 personas que comieron lo mismo también están enfermas |
| a3 | Toma agua purificada de garrafón |
| a4 | No toma antiinflamatorios ni alcohol |
| a5 | Sin viajes recientes |

### Línea temporal

El primer vómito apareció unas **5 horas después de la cena**. Lleva menos de 24 horas de evolución.

### Declaraciones (5)

| Id | Quién | Declaración | Contradice |
| --- | --- | --- | --- |
| d1 | Paciente | "Los vómitos empezaron anoche, unas 5 horas después de cenar." | Nada |
| d2 | Paciente | "Cené pollo con mayonesa en la fiesta del salón de eventos." | Declaración d5 |
| d3 | Paciente | "No tengo fiebre." | Evidencia e4 |
| d4 | Familiar (hermana) | "Mi prima y mi tío comieron lo mismo y también tienen vómitos." | Nada |
| d5 | Paciente | "Esta semana no he comido nada fuera de casa." | Declaración d2 |

### Reglas de inferencia del caso (10)

| N.º | Regla |
| --- | --- |
| R1 | Gastroenteritis e intoxicación son compatibles por síntomas si hay vómito, diarrea y cólicos |
| R2 | Intoxicación es compatible por antecedentes si hay alimento de riesgo y otras personas enfermas |
| R3 | Intoxicación es compatible por evolución si el inicio fue 6 horas o menos después de comer |
| R4 | Criterios mínimos de intoxicación: alimento sospechoso, inicio rápido y vómito o diarrea |
| R5 | Amebiasis se descarta si el examen de heces es negativo, **no** hay sangre ni moco y la evolución es menor de 2 días (negación) |
| R6 | Gastritis se descarta si hay diarrea acuosa y fiebre y **no** hay uso de antiinflamatorios ni alcohol (negación) |
| R7 | Gastroenteritis viral no puede descartarse: la prueba de rotavirus no cubre otros virus |
| R8 | Hay contradicción entre declaraciones y evidencias (d3 con e4, d5 con d2) |
| R9 | Síntoma de alarma: embarazo con deshidratación y vómitos repetidos indica referir a un médico |
| R10 | Con embarazo se descartan los AINE. Se descartan además metronidazol (no indicado y con embarazo) y loperamida (con fiebre y embarazo) |

Además se usan las reglas genéricas del motor: probabilidad, diagnóstico más probable y explicación.

### Resultado esperado

- **Probabilidad:** intoxicación alimentaria alta; gastroenteritis viral media; amebiasis y gastritis baja.
- **Diagnóstico más probable:** intoxicación alimentaria.
- **Alarma:** sí, por embarazo con deshidratación. Referir a un médico.
- **Medicamentos seguros:** suero de rehidratación oral y paracetamol.
- **Medicamentos descartados:** ibuprofeno y naproxeno (embarazo), metronidazol (no indicado y embarazo) y loperamida (fiebre y embarazo).

---

## 5. Caso 3: Problema respiratorio

**Motivo de consulta:** "Hace casi dos semanas tengo la nariz tapada, me duele la cara y tengo tos."

### Paciente

| Dato | Valor |
| --- | --- |
| Nombre | Roberto Castillo |
| Edad | 35 años |
| Peso | 78 kg |
| Embarazo | No |
| Alergias | Penicilina (urticaria) |
| Enfermedades crónicas | Hipertensión arterial |
| Medicamentos que toma | Enalapril |

### Enfermedades candidatas

| Enfermedad | Criterios de diagnóstico | Criterios de exclusión | Enfermedades asociadas o complicaciones |
| --- | --- | --- | --- |
| **Resfriado común** | Congestión, secreción nasal clara, estornudos, dolor de garganta leve, tos leve, mejora en 7 a 10 días | Más de 10 días sin mejoría, o fiebre con dolor facial. La sinusitis suele empezar como resfriado, por eso no se descarta del todo | Sinusitis, otitis |
| **Rinitis alérgica** | Estornudos en salva, picazón de nariz y ojos, secreción clara, sin fiebre, antecedente de alergias | Fiebre, secreción espesa de color y ausencia de estornudos o picazón | Asma, sinusitis |
| **Sinusitis** | Congestión, secreción espesa amarillo-verdosa, dolor o presión en la cara, fiebre, más de 10 días o empeoramiento después de mejorar. Imagen con seno velado | Menos de 7 días y sin dolor facial | Infección del ojo o la órbita, meningitis (poco frecuente) |
| **Bronquitis** | Tos con flema de más de 5 días, molestia en el pecho, ruidos al auscultar | Pulmones limpios y sin tos con flema | Neumonía |

### Evidencias (10)

| Id | Tipo | Evidencia | Apoya a | Va en contra de |
| --- | --- | --- | --- | --- |
| e1 | Síntoma | Congestión nasal | Sinusitis, resfriado, rinitis | Bronquitis |
| e2 | Signo | Secreción nasal espesa amarillo-verdosa | Sinusitis | Rinitis, resfriado |
| e3 | Síntoma | Dolor y presión en mejillas y frente | Sinusitis | Resfriado, rinitis, bronquitis |
| e4 | Síntoma | Más dolor al inclinar la cabeza hacia adelante | Sinusitis | Ninguna |
| e5 | Signo | Fiebre de 38,1 °C | Sinusitis, bronquitis | Rinitis |
| e6 | Síntoma | Tos leve, sobre todo de noche, sin flema | Sinusitis, resfriado | Bronquitis |
| e7 | Síntoma | Sin estornudos ni picazón de nariz u ojos | Sinusitis | Rinitis |
| e8 | Signo | Pulmones limpios al auscultar | Sinusitis | Bronquitis |
| e9 | Signo | Dolor al presionar sobre los senos de las mejillas | Sinusitis | Ninguna |
| e10 | Prueba | Radiografía de senos con velamiento del seno maxilar | Sinusitis | Resfriado, rinitis |

### Antecedentes y factores de riesgo (5)

| Id | Antecedente |
| --- | --- |
| a1 | Tuvo un resfriado hace unas dos semanas |
| a2 | Hipertensión arterial en tratamiento con enalapril |
| a3 | Alergia a la penicilina (urticaria en la infancia) |
| a4 | No fuma |
| a5 | Sin antecedentes de rinitis alérgica ni de asma |

### Línea temporal

Duración total de unos **12 días**. Mejoró hacia el día 5 y volvió a empeorar desde el día 7 (doble empeoramiento).

### Declaraciones (5)

| Id | Quién | Declaración | Contradice |
| --- | --- | --- | --- |
| d1 | Paciente | "Llevo 12 días con la nariz tapada y dolor en la cara." | Declaración d2 |
| d2 | Paciente | "Solo llevo 3 días enfermo." | Declaración d1 |
| d3 | Paciente | "Nunca tengo fiebre." | Evidencia e5 |
| d4 | Paciente | "No soy alérgico a ningún medicamento." | Antecedente a3 |
| d5 | Familiar (esposa) | "Empezó con gripe hace dos semanas y desde entonces se queja de la cara." | Nada |

### Reglas de inferencia del caso (10)

| N.º | Regla |
| --- | --- |
| R1 | Sinusitis es compatible por síntomas si hay congestión, secreción espesa y dolor facial |
| R2 | Sinusitis y bronquitis son compatibles por antecedentes si hubo un resfriado previo |
| R3 | Sinusitis es compatible por evolución si dura más de 10 días o hay doble empeoramiento. Resfriado, si dura 10 días o menos |
| R4 | Criterios mínimos de sinusitis: 2 síntomas mayores y evolución prolongada o doble empeoramiento |
| R5 | Rinitis alérgica se descarta si hay fiebre y secreción espesa y **no** hay estornudos ni picazón (negación) |
| R6 | Bronquitis se descarta si los pulmones están limpios y **no** hay tos con flema (negación) |
| R7 | Resfriado común no puede descartarse del todo, porque la sinusitis suele empezar como resfriado |
| R8 | Hay contradicción entre declaraciones y evidencias (d2 con d1, d3 con e5, d4 con a3) |
| R9 | Síntoma de alarma: hinchazón alrededor del ojo, cambios en la visión o rigidez de cuello indican referir a un médico |
| R10 | Se descartan amoxicilina (alergia a la penicilina), ibuprofeno (interacción con enalapril) y pseudoefedrina (hipertensión). Alternativa con otro principio activo o referir a un médico |

Además se usan las reglas genéricas del motor: probabilidad, diagnóstico más probable y explicación.

### Resultado esperado

- **Probabilidad:** sinusitis alta; resfriado común media; rinitis alérgica y bronquitis baja.
- **Diagnóstico más probable:** sinusitis.
- **Alarma:** no hay al inicio. Si aparecen señales de alarma, referir a un médico.
- **Medicamentos seguros:** paracetamol.
- **Medicamentos descartados:** amoxicilina (alergia), ibuprofeno (interacción con enalapril) y pseudoefedrina (hipertensión).
- **Alternativa:** azitromicina, otro principio activo. Al ser antibiótico, el sistema recomienda que lo valore un médico.

---

## 6. Fuentes médicas consultadas

Todas son páginas de organismos de salud reconocidos. Los datos se verifican en la sección de cada enfermedad.

| Caso | Fuente | Enlace | Qué se tomó |
| --- | --- | --- | --- |
| 1 | OMS: ficha de dengue | https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue | Síntomas, duración de la fiebre, signos de alarma, plaquetas bajas |
| 1 | CDC: dengue | https://www.cdc.gov/dengue/ | Criterios, pruebas NS1, evitar aspirina y AINE |
| 1 | CDC: influenza | https://www.cdc.gov/flu/ | Síntomas, pruebas rápidas, complicaciones |
| 1 | CDC: COVID-19 | https://www.cdc.gov/covid/ | Síntomas, pruebas de antígeno y su limitación |
| 1 | CDC: infección por estreptococo del grupo A | https://www.cdc.gov/group-a-strep/ | Faringitis bacteriana, exudado, prueba rápida, complicaciones |
| 2 | MedlinePlus en español | https://medlineplus.gov/spanish/ | Gastroenteritis, intoxicación alimentaria, gastritis, deshidratación |
| 2 | CDC: amebiasis | https://www.cdc.gov/parasites/amebiasis/ | Síntomas, examen de heces, tratamiento |
| 2 | CDC: seguridad alimentaria | https://www.cdc.gov/food-safety/ | Tiempo de inicio de la intoxicación alimentaria |
| 3 | CDC: sinusitis | https://www.cdc.gov/antibiotic-use/sinus-infection.html | Síntomas, duración y doble empeoramiento |
| 3 | CDC: resfriado común | https://www.cdc.gov/common-cold/ | Síntomas y duración |
| 3 | MedlinePlus en español | https://medlineplus.gov/spanish/ | Rinitis alérgica, bronquitis, alergia a la penicilina |
| Todos | Mayo Clinic | https://www.mayoclinic.org/es | Contraindicaciones e interacciones de los medicamentos |
| Todos | MSPAS de Guatemala | https://www.mspas.gob.gt/ | Contexto local de dengue y vigilancia epidemiológica |
