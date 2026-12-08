% Caso 3: Problema respiratorio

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
caso(caso3,
     "Problema respiratorio",
     "Hace casi dos semanas tengo la nariz tapada, me duele la cara y tengo tos.").

% Alergia a la penicilina, hipertensión arterial y tratamiento actual con enalapril.
paciente(caso3, "Roberto Castillo", 35, 78, no, [penicilina], [hipertension_arterial], [enalapril]).

% Enfermedades candidatas (4)
% enfermedad(Caso, Enf, Nombre)
enfermedad(caso3, sinusitis,        "Sinusitis").
enfermedad(caso3, resfriado_comun,  "Resfriado común").
enfermedad(caso3, rinitis_alergica, "Rinitis alérgica").
enfermedad(caso3, bronquitis,       "Bronquitis").

% Evidencias (10)
% Tipo: sintoma | signo | prueba
evidencia(caso3, e1,  sintoma, congestion_nasal,        si,       "Congestión nasal").
evidencia(caso3, e2,  signo,   secrecion_espesa,        si,       "Secreción nasal espesa amarillo-verdosa").
evidencia(caso3, e3,  sintoma, dolor_facial,            si,       "Dolor y presión en mejillas y frente").
evidencia(caso3, e4,  sintoma, empeora_inclinar_cabeza, si,       "Más dolor al inclinar la cabeza hacia adelante").
evidencia(caso3, e5,  signo,   fiebre,                  si,       "Fiebre de 38,1 °C").
evidencia(caso3, e6,  sintoma, tos_leve_nocturna,       si,       "Tos leve, sobre todo de noche, sin flema").
evidencia(caso3, e7,  sintoma, estornudos_picazon,      no,       "Sin estornudos ni picazón de nariz u ojos").
evidencia(caso3, e8,  signo,   ruidos_pulmonares,       no,       "Pulmones limpios al auscultar").
evidencia(caso3, e9,  signo,   dolor_presion_senos,     si,       "Dolor al presionar sobre los senos de las mejillas").
evidencia(caso3, e10, prueba,  radiografia_senos,       positivo, "Radiografía de senos con velamiento del seno maxilar").

% Antecedentes y factores de riesgo (5)
% antecedente(Caso, Id, Tema, Valor, Texto)
antecedente(caso3, a1, resfriado_previo,                 si,         "Tuvo un resfriado hace unas dos semanas").
antecedente(caso3, a2, hipertension_arterial,            si,         "Hipertensión arterial en tratamiento con enalapril").
antecedente(caso3, a3, alergia_medicamento,              penicilina, "Alergia a la penicilina (urticaria en la infancia)").
antecedente(caso3, a4, tabaquismo,                       no,         "No fuma").
antecedente(caso3, a5, antecedente_alergia_respiratoria, no,         "Sin antecedentes de rinitis alérgica ni de asma").

% Declaraciones (5)
% declaracion(Caso, Id, Quien, Tema, Valor, Texto)    Quien: paciente | familiar
% Contradicciones esperadas (mismo tema, distinto valor):
%   d1 con d2  (duracion_dias: 12 / 3)
%   d3 con e5  (fiebre: no / si)
%   d4 con a3  (alergia_medicamento: ninguno / penicilina)
declaracion(caso3, d1, paciente, duracion_dias,       12,      "Llevo 12 días con la nariz tapada y dolor en la cara.").
declaracion(caso3, d2, paciente, duracion_dias,       3,       "Solo llevo 3 días enfermo.").
declaracion(caso3, d3, paciente, fiebre,              no,      "Nunca tengo fiebre.").
declaracion(caso3, d4, paciente, alergia_medicamento, ninguno, "No soy alérgico a ningún medicamento.").
declaracion(caso3, d5, familiar, resfriado_previo,    si,      "Empezó con gripe hace dos semanas y desde entonces se queja de la cara.").

% Línea temporal
% inicio(Caso, Id, Dia)    Día en que apareció el hallazgo (día 1 = inicio; empeoramiento en día 7)
inicio(caso3, e1,  1).
inicio(caso3, e6,  2).
inicio(caso3, e2,  7).
inicio(caso3, e3,  7).
inicio(caso3, e5,  8).
inicio(caso3, e10, 12).

% Criterios de diagnóstico (R1, R2)
% criterio(Caso, Enf, Id): el hallazgo Id (evidencia o antecedente) apoya a la enfermedad.
criterio(caso3, sinusitis,        e1).
criterio(caso3, resfriado_comun,  e1).
criterio(caso3, rinitis_alergica, e1).
criterio(caso3, sinusitis,        e2).
criterio(caso3, sinusitis,        e3).
criterio(caso3, sinusitis,        e4).
criterio(caso3, sinusitis,        e5).
criterio(caso3, bronquitis,       e5).
criterio(caso3, sinusitis,        e6).
criterio(caso3, resfriado_comun,  e6).
criterio(caso3, sinusitis,        e7).
criterio(caso3, sinusitis,        e8).
criterio(caso3, sinusitis,        e9).
criterio(caso3, sinusitis,        e10).
criterio(caso3, sinusitis,        a1).
criterio(caso3, resfriado_comun,  a1).
criterio(caso3, bronquitis,       a1).

% evolucion(Caso, Enf, MinDias, MaxDias): duración compatible con la enfermedad.
% R3: sinusitis dura más de 10 días (o presenta doble empeoramiento); resfriado común <= 10 días.
evolucion(caso3, sinusitis,       10, 30).
evolucion(caso3, resfriado_comun,  1, 10).

% minimos(Caso, Enf, Obligatorios, Alternativos, N): criterios mínimos (R4).
% Obligatorios: resfriado previo con doble empeoramiento (a1) y evolución prolongada (d1).
% Alternativos: síntomas mayores (e1, e2, e3, e9); se piden al menos 2.
minimos(caso3, sinusitis, [a1, d1], [e1, e2, e3, e9], 2).

% Exclusión, no descartables y alarma (R5, R6, R7, R9)
% R5: rinitis alérgica se descarta si no hay estornudos ni picazón (e7).
% R6: bronquitis se descarta si los pulmones están limpios sin ruidos (e8).
% Sinusitis se descartaría sin dolor facial (e3) ni velamiento en radiografía (e10).
exclusion(caso3, rinitis_alergica, e7).
exclusion(caso3, bronquitis,       e8).
exclusion(caso3, sinusitis,        e3).
exclusion(caso3, sinusitis,        e10).

% no_concluyente(Caso, Enf, Id, Motivo): el hallazgo Id no basta para descartar la enfermedad.
% R7: el resfriado común no se descarta del todo porque la sinusitis suele iniciar como resfriado.
no_concluyente(caso3, resfriado_comun, a1, "La sinusitis suele empezar como resfriado común, por lo que no se descarta del todo").

% R9: no hay síntomas de alarma presentes al inicio (hinchazón periocular, cambios visuales o rigidez de nuca).

% Complicaciones por enfermedad
% asociada(Caso, Enf, Otra): complicación o enfermedad que suele acompañar a Enf.
asociada(caso3, sinusitis,        celulitis_orbitaria).
asociada(caso3, sinusitis,        meningitis).
asociada(caso3, resfriado_comun,  sinusitis).
asociada(caso3, resfriado_comun,  otitis).
asociada(caso3, rinitis_alergica, asma).
asociada(caso3, rinitis_alergica, sinusitis).
asociada(caso3, bronquitis,       neumonia).