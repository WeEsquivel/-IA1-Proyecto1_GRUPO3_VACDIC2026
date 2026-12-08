% Caso 1: Fiebre y dolor de cuerpo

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
caso(caso1,
     "Fiebre y dolor de cuerpo",
     "Tengo fiebre alta y me duele todo el cuerpo desde hace 3 días.").

% Sin alergias, sin enfermedades crónicas y sin medicamentos en el expediente.
paciente(caso1, "Ana López", 32, 62, no, [], [], []).

% Enfermedades candidatas (4)
% enfermedad(Caso, Enf, Nombre)
enfermedad(caso1, dengue,     "Dengue").
enfermedad(caso1, influenza,  "Influenza").
enfermedad(caso1, covid19,    "COVID-19").
enfermedad(caso1, faringitis, "Faringitis bacteriana").

% Evidencias (10)
% Tipo: sintoma | signo | prueba
evidencia(caso1, e1,  signo,   fiebre,                 si,       "Fiebre de 39,2 °C").
evidencia(caso1, e2,  sintoma, dolor_muscular,         si,       "Dolor muscular y articular intenso").
evidencia(caso1, e3,  sintoma, dolor_retroocular,      si,       "Dolor detrás de los ojos").
evidencia(caso1, e4,  sintoma, cefalea,                si,       "Dolor de cabeza intenso").
evidencia(caso1, e5,  signo,   erupcion,               si,       "Erupción en tronco y brazos desde el día 3").
evidencia(caso1, e6,  sintoma, sintomas_respiratorios, no,       "Sin tos y sin congestión nasal").
evidencia(caso1, e7,  signo,   inflamacion_garganta,   no,       "Garganta sin enrojecimiento ni exudado, sin ganglios inflamados").
evidencia(caso1, e8,  prueba,  plaquetas,              95000,    "Plaquetas en 95 000 por µL").
evidencia(caso1, e9,  prueba,  ns1,                    positivo, "Prueba NS1 positiva").
evidencia(caso1, e10, prueba,  antigeno_rapido,        negativo, "Antígeno rápido de influenza y COVID-19 negativo").

% Antecedentes y factores de riesgo (5)
% antecedente(Caso, Id, Tema, Valor, Texto)
antecedente(caso1, a1, zona_con_casos,    si, "Vive en una zona con casos de dengue reportados").
antecedente(caso1, a2, picadura_zancudo,  si, "Picaduras de zancudo durante la última semana").
antecedente(caso1, a3, viaje_reciente,    no, "Sin viajes recientes").
antecedente(caso1, a4, contacto_enfermos, no, "Sin contacto con personas con tos o gripe").
antecedente(caso1, a5, vacuna_influenza,  no, "No recibió la vacuna de influenza este año").

% Declaraciones (5)
% declaracion(Caso, Id, Quien, Tema, Valor, Texto)    Quien: paciente | familiar
% Contradicciones esperadas (mismo tema, distinto valor):
%   d2 con e5  (erupcion: no / si)
%   d3 con d4  (uso_medicamento: ninguno / ibuprofeno)
declaracion(caso1, d1, paciente, duracion_dias,    3,         "Tengo fiebre y dolor de cuerpo desde hace 3 días.").
declaracion(caso1, d2, paciente, erupcion,         no,        "No me ha salido ninguna erupción en la piel.").
declaracion(caso1, d3, paciente, uso_medicamento,  ninguno,   "No he tomado ningún medicamento.").
declaracion(caso1, d4, paciente, uso_medicamento,  ibuprofeno,"Ayer tomé una pastilla de ibuprofeno para el dolor.").
declaracion(caso1, d5, familiar, zona_con_casos,   si,        "En la casa hay muchos zancudos y varios vecinos tienen dengue.").

% Línea temporal
% inicio(Caso, Id, Dia)    Día en que apareció el hallazgo (día 1 = inicio)
% Solo se registran los que casos.md indica: fiebre y dolor de cuerpo
% desde hace 3 días (día 1) y erupción desde el día 3.
inicio(caso1, e1, 1).
inicio(caso1, e2, 1).
inicio(caso1, e5, 3).

% Criterios de diagnóstico (issue #11)
% criterio(Caso, Enf, Id): el hallazgo Id (evidencia o antecedente) apoya a la enfermedad.
% Sale de la columna "Apoya a" de casos.md.
criterio(caso1, dengue,     e1).
criterio(caso1, influenza,  e1).
criterio(caso1, covid19,    e1).
criterio(caso1, faringitis, e1).
criterio(caso1, dengue,     e2).
criterio(caso1, influenza,  e2).
criterio(caso1, covid19,    e2).
criterio(caso1, dengue,     e3).
criterio(caso1, dengue,     e4).
criterio(caso1, influenza,  e4).
criterio(caso1, dengue,     e5).
criterio(caso1, dengue,     e6).
criterio(caso1, faringitis, e6).
criterio(caso1, dengue,     e7).
criterio(caso1, dengue,     e8).
criterio(caso1, dengue,     e9).
criterio(caso1, dengue,     e10).
criterio(caso1, dengue,     a1).
criterio(caso1, dengue,     a2).

% evolucion(Caso, Enf, MinDias, MaxDias): duración compatible con la enfermedad.
% R3: la fiebre del dengue dura de 2 a 7 días.
evolucion(caso1, dengue, 2, 7).

% minimos(Caso, Enf, Obligatorios, Alternativos, N): criterios mínimos (R4 del dengue).
% Obligatorios: fiebre (e1) y picadura de zancudo (a2).
% Alternativos: dolor muscular (e2), retroocular (e3), cefalea (e4) o erupción (e5); se piden al menos N.
minimos(caso1, dengue, [e1, a2], [e2, e3, e4, e5], 2).

% Exclusión, no descartables y alarma (issue #12)
% exclusion(Caso, Enf, Id): la enfermedad se descarta cuando TODOS sus hallazgos
% de exclusión ya se descubrieron y ninguno está presente (negación).
% R5: faringitis se descarta si no hay exudado ni ganglios (e7).
% R6: influenza se descarta si el antígeno es negativo (e10) y no hay tos (e6).
% Dengue se descartaría con NS1 no positiva (e9) y sin zona con casos (a1) ni zancudos (a2).
% COVID-19 no tiene exclusión: un antígeno negativo no la descarta (R7).
exclusion(caso1, faringitis, e7).
exclusion(caso1, influenza,  e10).
exclusion(caso1, influenza,  e6).
exclusion(caso1, dengue,     e9).
exclusion(caso1, dengue,     a1).
exclusion(caso1, dengue,     a2).

% no_concluyente(Caso, Enf, Id, Motivo): el hallazgo Id no alcanza para descartar la enfermedad.
% R7: un antígeno negativo (e10) no descarta COVID-19.
no_concluyente(caso1, covid19, e10, "Un antígeno negativo solo no descarta COVID-19").

% sintoma_alarma(Caso, Id): hallazgo que obliga a referir al médico.
% umbral_alarma(Caso, Id, Limite): solo es alarma si su valor es menor que Limite.
% alarma_con(Caso, Id, Ids): solo es alarma si esos otros hallazgos también están presentes.
% R9: fiebre (e1) con plaquetas (e8) menores de 100 000.
sintoma_alarma(caso1, e8).
umbral_alarma(caso1, e8, 100000).
alarma_con(caso1, e8, [e1]).

% Enfermedades asociadas o complicaciones (issue #14)
% asociada(Caso, Enf, Otra): complicación o enfermedad que suele acompañar a Enf.
asociada(caso1, dengue,     dengue_con_signos_de_alarma).
asociada(caso1, dengue,     dengue_grave).
asociada(caso1, influenza,  neumonia).
asociada(caso1, influenza,  sinusitis).
asociada(caso1, covid19,    neumonia_viral).
asociada(caso1, covid19,    sintomas_prolongados).
asociada(caso1, faringitis, absceso_amigdalas).
asociada(caso1, faringitis, fiebre_reumatica).
