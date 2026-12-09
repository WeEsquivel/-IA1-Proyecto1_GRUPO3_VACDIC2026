% Caso 2: Malestar digestivo

:- encoding(utf8).

:- multifile caso/3, paciente/8, enfermedad/3, evidencia/6, antecedente/5,
             declaracion/6, inicio/3, criterio/3, evolucion/4, minimos/5,
             exclusion/3, no_concluyente/4, sintoma_alarma/2, umbral_alarma/3,
             alarma_con/3, asociada/3.
:- discontiguous caso/3, paciente/8, enfermedad/3, evidencia/6, antecedente/5,
                 declaracion/6, inicio/3, criterio/3, evolucion/4, minimos/5,
                 exclusion/3, no_concluyente/4, sintoma_alarma/2, umbral_alarma/3,
                 alarma_con/3, asociada/3.

% Caso y paciente
caso(caso2,
     "Malestar digestivo",
     "Desde anoche tengo vómitos, diarrea y dolor de estómago.").

% Embarazo de 10 semanas, sin alergias ni crónicas, toma ácido fólico.
paciente(caso2, "Marta Ruiz", 24, 58, si, [], [], [acido_folico]).

% Enfermedades candidatas (4)
% enfermedad(Caso, Enf, Nombre)
enfermedad(caso2, intoxicacion_alimentaria, "Intoxicación alimentaria").
enfermedad(caso2, gastroenteritis_viral,    "Gastroenteritis viral").
enfermedad(caso2, amebiasis,                "Amebiasis").
enfermedad(caso2, gastritis,                 "Gastritis").

% Evidencias (10)
% Tipo: sintoma | signo | prueba
evidencia(caso2, e1,  sintoma, vomitos,                si,       "Vómitos repetidos (5 en 6 horas)").
evidencia(caso2, e2,  sintoma, diarrea_acuosa,         si,       "Diarrea acuosa, 6 veces al día").
evidencia(caso2, e3,  sintoma, colicos_abdominales,    si,       "Cólicos abdominales").
evidencia(caso2, e4,  signo,   fiebre,                 si,       "Fiebre baja de 37,8 °C").
evidencia(caso2, e5,  sintoma, sangre_moco_heces,      no,       "Sin sangre ni moco en las heces").
evidencia(caso2, e6,  signo,   deshidratacion,         si,       "Boca seca y mareo al ponerse de pie (deshidratación leve)").
evidencia(caso2, e7,  signo,   dolor_abdominal_difuso, si,       "Abdomen blando, doloroso de forma difusa").
evidencia(caso2, e8,  prueba,  trofozoitos_heces,      negativo, "Examen de heces sin trofozoítos").
evidencia(caso2, e9,  prueba,  prueba_rotavirus,       negativo, "Prueba rápida de rotavirus negativa").
evidencia(caso2, e10, sintoma, ardor_epigastrico,      no,       "Sin ardor en la boca del estómago ni relación con las comidas").

% Antecedentes y factores de riesgo (5)
% antecedente(Caso, Id, Tema, Valor, Texto)
antecedente(caso2, a1, alimento_riesgo,       si, "Cenó pollo con mayonesa en la fiesta de un salón de eventos").
antecedente(caso2, a2, brote_familiar_social, si, "Otras 3 personas que comieron lo mismo también están enfermas").
antecedente(caso2, a3, agua_purificada,       si, "Toma agua purificada de garrafón").
antecedente(caso2, a4, uso_aines_alcohol,     no, "No toma antiinflamatorios ni alcohol").
antecedente(caso2, a5, viaje_reciente,        no, "Sin viajes recientes").

% Declaraciones (5)
% declaracion(Caso, Id, Quien, Tema, Valor, Texto)    Quien: paciente | familiar
% Contradicciones esperadas (mismo tema, distinto valor):
%   d3 con e4  (fiebre: no / si)
%   d2 con d5  (comida_fuera_casa: si / no)
declaracion(caso2, d1, paciente, duracion_dias,         0.2, "Los vómitos empezaron anoche, unas 5 horas después de cenar.").
declaracion(caso2, d2, paciente, comida_fuera_casa,     si,  "Cené pollo con mayonesa en la fiesta del salón de eventos.").
declaracion(caso2, d3, paciente, fiebre,                no,  "No tengo fiebre.").
declaracion(caso2, d4, familiar, brote_familiar_social, si,  "Mi prima y mi tío comieron lo mismo y también tienen vómitos.").
declaracion(caso2, d5, paciente, comida_fuera_casa,     no,  "Esta semana no he comido nada fuera de casa.").

% Línea temporal
% inicio(Caso, Id, Dia)    Día en que apareció el hallazgo (día 1 = inicio, < 24 h)
inicio(caso2, e1, 1).
inicio(caso2, e2, 1).
inicio(caso2, e3, 1).
inicio(caso2, e4, 1).
inicio(caso2, e6, 1).

% Criterios de diagnóstico (R1, R2)
% criterio(Caso, Enf, Id): el hallazgo Id (evidencia o antecedente) apoya a la enfermedad.
criterio(caso2, intoxicacion_alimentaria, e1).
criterio(caso2, gastroenteritis_viral,    e1).
criterio(caso2, gastritis,                 e1).
criterio(caso2, intoxicacion_alimentaria, e2).
criterio(caso2, gastroenteritis_viral,    e2).
criterio(caso2, intoxicacion_alimentaria, e3).
criterio(caso2, gastroenteritis_viral,    e3).
criterio(caso2, amebiasis,                e3).
criterio(caso2, intoxicacion_alimentaria, e4).
criterio(caso2, gastroenteritis_viral,    e4).
criterio(caso2, intoxicacion_alimentaria, e5).
criterio(caso2, gastroenteritis_viral,    e5).
criterio(caso2, intoxicacion_alimentaria, e6).
criterio(caso2, gastroenteritis_viral,    e6).
criterio(caso2, intoxicacion_alimentaria, e7).
criterio(caso2, gastroenteritis_viral,    e7).
criterio(caso2, intoxicacion_alimentaria, e8).
criterio(caso2, gastroenteritis_viral,    e8).
criterio(caso2, intoxicacion_alimentaria, e9).
criterio(caso2, intoxicacion_alimentaria, e10).
criterio(caso2, gastroenteritis_viral,    e10).
criterio(caso2, intoxicacion_alimentaria, a1).
criterio(caso2, intoxicacion_alimentaria, a2).

% evolucion(Caso, Enf, MinDias, MaxDias): duración compatible con la enfermedad.
% R3: intoxicación alimentaria inicia en <= 6 h y evoluciona en <= 1 día (24 a 48 h).
% Gastroenteritis viral suele durar de 1 a 3 días.
evolucion(caso2, intoxicacion_alimentaria, 0, 1).
evolucion(caso2, gastroenteritis_viral,    1, 3).

% minimos(Caso, Enf, Obligatorios, Alternativos, N): criterios mínimos (R4).
% Obligatorios: alimento sospechoso (a1) e inicio rápido tras comer (d1).
% Alternativos: vómito (e1) o diarrea (e2); se pide al menos 1.
minimos(caso2, intoxicacion_alimentaria, [a1, d1], [e1, e2], 1).

% Exclusión, no descartables y alarma (R5, R6, R7, R9)
% R5: amebiasis se descarta si trofozoítos es negativo (e8), sin sangre/moco (e5) y sin viaje reciente (a5).
% R6: gastritis se descarta si no hay uso de AINE/alcohol (a4) ni ardor epigástrico (e10).
% Intoxicación alimentaria se descartaría sin alimento de riesgo (a1) ni otras personas enfermas (a2).
exclusion(caso2, amebiasis,                e8).
exclusion(caso2, amebiasis,                e5).
exclusion(caso2, amebiasis,                a5).
exclusion(caso2, gastritis,                 a4).
exclusion(caso2, gastritis,                 e10).
exclusion(caso2, intoxicacion_alimentaria, a1).
exclusion(caso2, intoxicacion_alimentaria, a2).

% no_concluyente(Caso, Enf, Id, Motivo): el hallazgo Id no basta para descartar la enfermedad.
% R7: una prueba rápida de rotavirus negativa (e9) no descarta otros virus.
no_concluyente(caso2, gastroenteritis_viral, e9, "La prueba rápida de rotavirus negativa no cubre otros virus").

% R9: embarazo con deshidratación (e6) y vómitos repetidos (e1) requiere referir a un médico.
sintoma_alarma(caso2, e6).
alarma_con(caso2, e6, [e1]).

% Complicaciones por enfermedad
% asociada(Caso, Enf, Otra): complicación o enfermedad que suele acompañar a Enf.
asociada(caso2, gastroenteritis_viral,    deshidratacion).
asociada(caso2, intoxicacion_alimentaria, deshidratacion).
asociada(caso2, intoxicacion_alimentaria, desequilibrio_electrolitos).
asociada(caso2, amebiasis,                absceso_hepatico).
asociada(caso2, amebiasis,                colitis).
asociada(caso2, gastritis,                 ulcera_gastrica).
asociada(caso2, gastritis,                 sangrado_digestivo).