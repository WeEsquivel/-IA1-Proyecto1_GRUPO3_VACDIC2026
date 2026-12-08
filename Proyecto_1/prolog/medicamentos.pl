% Catalogo de medicamentos
%
% AVISO: Las dosis son de referencia para ADULTOS.
%
% Fuentes (anotar la consulta exacta por medicamento al revisar):
%  - MedlinePlus: https://medlineplus.gov/spanish/
%  - Mayo Clinic: https://www.mayoclinic.org/es
%  - DailyMed: https://dailymed.nlm.nih.gov/
%  - Casos clinicos: casos.md
%
% ============================================================
% HECHOS
%
%  medicamento(Id, Principio, Indicaciones, Contraindicaciones, Interacciones, Dosis)
%    - Id: atomo
%    - Principio: cadena con el nombre del principio activo
%    - Indicaciones: lista de cadenas
%    - Contraindicaciones: lista de atomos
%    - Interacciones: lista de atomos, medicamentos con los que choca
%    - Dosis: cadena con la dosis de referencia de adulto
%
%  indicado(Enf, Med)
%    El medicamento se considera para esa enfermedad
%
%  alternativa_de(Descartado, Alterno) otro principio activo de reemplazo
%  requiere_medico(Med)  solo se recomienda con valoracion medica
%
% VOCABULARIO DE CONTRAINDICACIONES (se compara con los datos del paciente)
%  - Alergenos: mismo atomo que en la lista de alergias del paciente (ej. penicilina, aine, macrolidos, nitroimidazoles).
%  - Condiciones: mismo atomo que en la lista de cronicas del paciente (ej. hipertension_arterial, enfermedad_hepatica, ulcera_gastrica).
%  - embarazo: se cumple si el campo Embarazo del paciente es "si".
%  - Enfermedad diagnosticada: id de la enfermedad (ej. dengue).
%  - Hallazgos del caso: tema de una evidencia (ej. diarrea_con_fiebre, sangre_en_heces).
%
% INTERACCIONES: ids de medicamentos del catalogo o principios activos externos (ej. enalapril, warfarina). Se comparan con los medicamentos que el paciente toma ahora.
%    Una lista vacía [] significa que no se registran interacciones relevantes.
% ============================================================

% ------------------------------------------------------------
%  1. Analgesicos y antipireticos
% ------------------------------------------------------------

% https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=bf001b70-6164-1ec9-e053-2a95a90a1274
medicamento(paracetamol, "Paracetamol", ["Fiebre", "Dolor leve a moderado"], [enfermedad_hepatica, paracetamol], [warfarina], "500 a 1000 mg cada 6 a 8 horas; maximo 3g al dia sin supervision medica").

% https://medlineplus.gov/spanish/druginfo/meds/a682159-es.html
medicamento(ibuprofeno, "Ibuprofeno", ["Fiebre", "Dolor", "Inflamacion (AINE)"], [dengue, embarazo, ulcera_gastrica, enfermedad_renal, aine], [enalapril, captopril, lisinopril, losartan, warfarina, naproxeno, acido_acetilsalicilico], "200 a 400 mg cada 6 a 8 horas con alimentos; máximo 1200 mg al día sin supervisión médica").

% https://medlineplus.gov/spanish/druginfo/meds/a681029-es.html
medicamento(naproxeno, "Naproxeno", ["Dolor", "Inflamación (AINE)"], [dengue, embarazo, ulcera_gastrica, enfermedad_renal, aine], [enalapril, captopril, lisinopril, losartan, warfarina, ibuprofeno, acido_acetilsalicilico], "220 mg cada 8 a 12 horas con alimentos; máximo 660 mg al día sin supervisión médica").

% https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=f783afa1-e1aa-c686-e053-6294a90a3354
medicamento(acido_acetilsalicilico, "Ácido acetilsalicílico", ["Fiebre", "Dolor (AINE)"], [dengue, embarazo, ulcera_gastrica, aine, salicilatos], [enalapril, captopril, lisinopril, warfarina, ibuprofeno, naproxeno], "325 a 650 mg cada 4 a 6 horas; máximo 4 g al día").

% ------------------------------------------------------------
%  2. Antibióticos
% ------------------------------------------------------------

% https://medlineplus.gov/spanish/druginfo/meds/a685001-es.html
medicamento(amoxicilina, "Amoxicilina", ["Infecciones bacterianas (familia de la penicilina)"], [penicilina, amoxicilina, mononucleosis], [warfarina, metotrexato], "500 mg cada 8 horas u 875 mg cada 12 horas durante 5 a 10 días; solo con indicación médica").

% https://medlineplus.gov/spanish/druginfo/meds/a697037-es.html
medicamento(azitromicina, "Azitromicina", ["Infecciones bacterianas (macrólido)"], [macrolidos, azitromicina, enfermedad_hepatica], [warfarina, hidroxido_aluminio_magnesio], "500 mg el primer día y 250 mg del día 2 al 5; solo con indicación médica").

% ------------------------------------------------------------
%  3. Antialérgicos y descongestionantes
% ------------------------------------------------------------

% https://medlineplus.gov/spanish/druginfo/meds/a697038-es.html
medicamento(loratadina, "Loratadina", ["Alergia", "Rinitis alérgica"], [loratadina], [], "10 mg una vez al día").

% https://medlineplus.gov/spanish/druginfo/meds/a623043-es.html
medicamento(cetirizina, "Cetirizina", ["Alergia", "Rinitis alérgica"], [cetirizina, hidroxizina], [], "10 mg una vez al día").

% https://medlineplus.gov/spanish/druginfo/meds/a682619-es.html
medicamento(pseudoefedrina, "Pseudoefedrina", ["Congestión nasal"], [hipertension_arterial, enfermedad_cardiaca, hipertiroidismo, embarazo], [enalapril, captopril, lisinopril, losartan, fenelzina, tranilcipromina], "60 mg cada 4 a 6 horas; máximo 240 mg al día").

% https://medlineplus.gov/spanish/druginfo/meds/a682492-es.html
medicamento(dextrometorfano, "Dextrometorfano", ["Tos seca"], [asma, enfisema, dextrometorfano], [fenelzina, tranilcipromina, fluoxetina, sertralina, paroxetina], "10 a 20 mg cada 4 horas o 30 mg cada 6 a 8 horas; máximo 120 mg al día").

% ------------------------------------------------------------
%  4. Aparato digestivo
% ------------------------------------------------------------

% https://medlineplus.gov/spanish/druginfo/meds/a693050-es.html
medicamento(omeprazol, "Omeprazol", ["Gastritis", "Acidez y reflujo"], [omeprazol], [clopidogrel, metotrexato, warfarina], "20 mg una vez al día antes del desayuno durante 14 días; más tiempo solo con indicación médica").

% https://medlineplus.gov/spanish/druginfo/meds/a601013-es.html
medicamento(hidroxido_aluminio_magnesio, "Hidróxido de aluminio y magnesio", ["Antiácido", "Acidez y molestia gástrica"], [enfermedad_renal], [azitromicina, tetraciclina, ciprofloxacino], "Según la etiqueta del producto; por lo general 10 a 20 mL de suspensión después de las comidas y al acostarse").

% No hay una dosis estandar, depende de la marca.
medicamento(suero_oral, "Suero de rehidratación oral", ["Deshidratación por diarrea o vómito"], [obstruccion_intestinal], [], "Preparar según el sobre; en adultos, unos 200 a 400 mL a sorbos pequeños después de cada deposición líquida").

% https://medlineplus.gov/spanish/druginfo/meds/a689011-es.html
medicamento(metronidazol, "Metronidazol", ["Amebiasis", "Infecciones por protozoarios"], [embarazo, nitroimidazoles, enfermedad_hepatica], [warfarina, litio, alcohol], "500 a 750 mg cada 8 horas durante 7 a 10 días; solo con indicación médica").

% https://medlineplus.gov/spanish/druginfo/meds/a682280-es.html
medicamento(loperamida, "Loperamida", ["Diarrea"], [diarrea_con_fiebre, diarrea_con_sangre, embarazo], [], "4 mg al inicio y 2 mg después de cada deposición líquida; máximo 8 mg al día sin supervisión médica").

% ============================================================
%  Medicamentos considerados para cada enfermedad
%
%  Un medicamento puede estar indicado para una enfermedad y aun así ser descartado para un paciente concreto (ej. los AINE en dengue).
%  Eso lo deciden las reglas, no este catálogo:
%    - med_descartado/3 revisa los medicamentos indicados para CUALQUIER enfermedad candidata del caso (ej. metronidazol, indicado para amebiasis, se descarta por embarazo aunque amebiasis esté excluida).
%    - med_seguro/2 solo considera los indicados para el diagnóstico probable y que no estén descartados.
% ============================================================

% Caso 1
indicado(dengue, paracetamol).
indicado(dengue, suero_oral).
indicado(dengue, ibuprofeno).
indicado(dengue, naproxeno).
indicado(dengue, acido_acetilsalicilico).

indicado(influenza, paracetamol).
indicado(influenza, ibuprofeno).
indicado(influenza, dextrometorfano).

indicado(covid19, paracetamol).
indicado(covid19, ibuprofeno).
indicado(covid19, dextrometorfano).

indicado(faringitis_bacteriana, paracetamol).
indicado(faringitis_bacteriana, ibuprofeno).
indicado(faringitis_bacteriana, amoxicilina).

% Caso 2
indicado(gastroenteritis_viral, suero_oral).
indicado(gastroenteritis_viral, paracetamol).
indicado(gastroenteritis_viral, loperamida).

indicado(intoxicacion_alimentaria, suero_oral).
indicado(intoxicacion_alimentaria, paracetamol).
indicado(intoxicacion_alimentaria, ibuprofeno).
indicado(intoxicacion_alimentaria, naproxeno).
indicado(intoxicacion_alimentaria, loperamida).

indicado(amebiasis, metronidazol).
indicado(amebiasis, suero_oral).

indicado(gastritis, omeprazol).
indicado(gastritis, hidroxido_aluminio_magnesio).
indicado(gastritis, paracetamol).

% Caso 3
indicado(resfriado_comun, paracetamol).
indicado(resfriado_comun, pseudoefedrina).
indicado(resfriado_comun, dextrometorfano).

indicado(rinitis_alergica, loratadina).
indicado(rinitis_alergica, cetirizina).

indicado(sinusitis, paracetamol).
indicado(sinusitis, amoxicilina).
indicado(sinusitis, ibuprofeno).
indicado(sinusitis, pseudoefedrina).

indicado(bronquitis, dextrometorfano).
indicado(bronquitis, paracetamol).

% ============================================================
%  Hechos nuevos del contrato (aprobados por Conocimiento)
%
%  alternativa_de(Descartado, Alterno): otro principio activo que reemplaza al descartado. Si un descartado no tiene alternativa_de, alternativa/3 devuelve referir_medico.
%  requiere_medico(Med): medicamento que el sistema solo recomienda con valoracion medica (los antibioticos, segun el caso 3).
% ============================================================

alternativa_de(amoxicilina, azitromicina).

requiere_medico(amoxicilina).
requiere_medico(azitromicina).
requiere_medico(metronidazol).
