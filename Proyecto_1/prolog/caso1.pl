% Caso 1: Fiebre y dolor de cuerpo

:- encoding(utf8).

:- multifile caso/3, paciente/8, enfermedad/3, evidencia/6, antecedente/5,
             declaracion/6, inicio/3.
:- discontiguous caso/3, paciente/8, enfermedad/3, evidencia/6, antecedente/5,
                 declaracion/6, inicio/3.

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
