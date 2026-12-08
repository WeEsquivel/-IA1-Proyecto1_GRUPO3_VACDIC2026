:- encoding(utf8).

% Reglas generales del motor (sirven para los 3 casos)
% Issue #11: compatibilidad y criterios mínimos.

% Hallazgos que el usuario ya descubrió. Las reglas solo usan estos.
:- dynamic descubierto/2.

% Marca un hallazgo como descubierto, sin duplicarlo.
revelar(Caso, Id) :- descubierto(Caso, Id), !.
revelar(Caso, Id) :- assertz(descubierto(Caso, Id)).

% Olvida todo lo descubierto en el caso.
reiniciar(Caso) :- retractall(descubierto(Caso, _)).

% Enfermedades candidatas del caso.
candidata(Caso, Enf) :- enfermedad(Caso, Enf, _).

% Evidencia, antecedente o declaración, con su tema y valor.
hallazgo(Caso, Id, Tema, Valor) :- evidencia(Caso, Id, _, Tema, Valor, _).
hallazgo(Caso, Id, Tema, Valor) :- antecedente(Caso, Id, Tema, Valor, _).
hallazgo(Caso, Id, Tema, Valor) :- declaracion(Caso, Id, _, Tema, Valor, _).

% El hallazgo está descubierto y afirma algo (su valor no es no, negativo ni ninguno).
presente(Caso, Id) :-
    descubierto(Caso, Id),
    hallazgo(Caso, Id, _, Valor),
    \+ memberchk(Valor, [no, negativo, ninguno]).

% Cuenta cuántos hallazgos de la lista están presentes (recursivo).
contar_criterios(_, [], 0).
contar_criterios(Caso, [Id|Resto], N) :-
    contar_criterios(Caso, Resto, N0),
    (   presente(Caso, Id)
    ->  N is N0 + 1
    ;   N = N0
    ).

% Todos los hallazgos de la lista están presentes (recursivo).
todos_presentes(_, []).
todos_presentes(Caso, [Id|Resto]) :-
    presente(Caso, Id),
    todos_presentes(Caso, Resto).

% Hallazgos descubiertos que apoyan a la enfermedad (criterio/3).
evidencias_relacionadas(Caso, Enf, Ids) :-
    findall(Id, (criterio(Caso, Enf, Id), descubierto(Caso, Id)), Ids).

% Compatible por síntomas (R1): al menos 3 síntomas o signos presentes que la apoyan.
compatible_sintomas(Caso, Enf) :-
    candidata(Caso, Enf),
    findall(Id,
            ( criterio(Caso, Enf, Id),
              evidencia(Caso, Id, Tipo, _, _, _),
              memberchk(Tipo, [sintoma, signo]) ),
            Ids),
    contar_criterios(Caso, Ids, N),
    N >= 3.

% Compatible por antecedentes (R2): al menos 2 antecedentes presentes que la apoyan.
compatible_antecedentes(Caso, Enf) :-
    candidata(Caso, Enf),
    findall(Id,
            ( criterio(Caso, Enf, Id),
              antecedente(Caso, Id, _, _, _) ),
            Ids),
    contar_criterios(Caso, Ids, N),
    N >= 2.

% Compatible por evolución (R3): la duración observada está dentro de evolucion/4.
compatible_evolucion(Caso, Enf) :-
    evolucion(Caso, Enf, Min, Max),
    duracion_observada(Caso, Dias),
    Dias >= Min,
    Dias =< Max.

% Primera duración (tema duracion_dias) que el usuario descubrió.
duracion_observada(Caso, Dias) :-
    descubierto(Caso, Id),
    hallazgo(Caso, Id, duracion_dias, Dias),
    !.

% Vía por la que una enfermedad es compatible.
compatible_por(Caso, Enf, sintomas)     :- compatible_sintomas(Caso, Enf).
compatible_por(Caso, Enf, antecedentes) :- compatible_antecedentes(Caso, Enf).
compatible_por(Caso, Enf, evolucion)    :- compatible_evolucion(Caso, Enf).

% Enfermedad compatible por al menos una vía, con los hallazgos que la apoyan.
compatible(Caso, Enf, Evidencias) :-
    candidata(Caso, Enf),
    once(compatible_por(Caso, Enf, _)),
    evidencias_relacionadas(Caso, Enf, Evidencias).

% Criterios mínimos (R4): todos los obligatorios presentes y al menos N alternativos.
cumple_minimos(Caso, Enf) :-
    minimos(Caso, Enf, Obligatorios, Alternativos, N),
    todos_presentes(Caso, Obligatorios),
    contar_criterios(Caso, Alternativos, Cuenta),
    Cuenta >= N.

% Cuenta cuántos hallazgos de la lista ya se descubrieron (recursivo).
contar_descubiertos(_, [], 0).
contar_descubiertos(Caso, [Id|Resto], N) :-
    contar_descubiertos(Caso, Resto, N0),
    (   descubierto(Caso, Id)
    ->  N is N0 + 1
    ;   N = N0
    ).

% Puntaje de una enfermedad: cuántos de sus criterios (criterio/3) ya se descubrieron.
puntaje(Caso, Enf, Puntaje) :-
    findall(Id, criterio(Caso, Enf, Id), Ids),
    contar_descubiertos(Caso, Ids, Puntaje).

% Enfermedades compatibles y no excluidas, de mayor a menor puntaje.
% Si hay empate, gana la que aparece primero en enfermedad/3.
ranking(Caso, Ranking) :-
    findall(E, enfermedad(Caso, E, _), Orden),
    findall(P-NegPos-Enf,
            ( candidata(Caso, Enf),
              once(compatible_por(Caso, Enf, _)),
              \+ excluida(Caso, Enf, _),
              puntaje(Caso, Enf, P),
              nth1(Pos, Orden, Enf),
              NegPos is -Pos ),
            Pares),
    sort(0, @>=, Pares, Ranking).

% Diagnóstico más probable: la primera del ranking. El corte evita que
% Prolog siga con las demás.
diagnostico_probable(Caso, Enf) :-
    ranking(Caso, [_-_-Enf|_]),
    !.

% Nivel de probabilidad. Solo hay respuesta si ya se descubrió algo.
%   baja:  está excluida, o no es compatible
%   alta:  es el diagnóstico más probable y cumple los criterios mínimos
%   media: es compatible, pero no cumple lo anterior
probabilidad(Caso, Enf, Nivel) :-
    once(descubierto(Caso, _)),
    candidata(Caso, Enf),
    nivel(Caso, Enf, Nivel).

nivel(Caso, Enf, Nivel) :-
    (   excluida(Caso, Enf, _)
    ->  Nivel = baja
    ;   diagnostico_probable(Caso, Enf), cumple_minimos(Caso, Enf)
    ->  Nivel = alta
    ;   compatible_por(Caso, Enf, _)
    ->  Nivel = media
    ;   Nivel = baja
    ).

% Complicaciones posibles de una enfermedad que no está descartada.
complicacion(Caso, Enf, Otra) :-
    once(descubierto(Caso, _)),
    asociada(Caso, Enf, Otra),
    \+ excluida(Caso, Enf, _).

% Medicamentos (issue #16)
% El catálogo vive en medicamentos.pl: medicamento/6 e indicado/2.
% En contraindicaciones se usan estos términos:
%   alergia(Sustancia), embarazo, edad_menor(Anios), cronica(Enfermedad),
%   diagnostico(Enfermedad)
% En interacciones va la lista de medicamentos que el paciente no debe tomar a la vez.
:- multifile medicamento/6, indicado/2.

% Medicamentos que se consideran para el diagnóstico más probable.
med_candidato(Caso, Med) :-
    diagnostico_probable(Caso, Enf),
    indicado(Enf, Med).

% Pasa un átomo como hipertension_arterial a texto legible.
legible(Atomo, Texto) :-
    atomic_list_concat(Partes, '_', Atomo),
    atomic_list_concat(Partes, ' ', Texto).

% razon_descarte(Caso, Med, Razon): una razón por la que el medicamento no sirve para el paciente.
razon_descarte(Caso, Med, Razon) :-
    medicamento(Med, _, _, Contraindicaciones, _, _),
    member(Contra, Contraindicaciones),
    razon_contra(Caso, Contra, Razon).
razon_descarte(Caso, Med, Razon) :-
    medicamento(Med, _, _, _, Interacciones, _),
    paciente(Caso, _, _, _, _, _, _, Actuales),
    member(Otro, Interacciones),
    memberchk(Otro, Actuales),
    legible(Otro, Texto),
    format(string(Razon), "Interacción con ~w", [Texto]).

razon_contra(Caso, alergia(Sustancia), Razon) :-
    paciente(Caso, _, _, _, _, Alergias, _, _),
    memberchk(Sustancia, Alergias),
    legible(Sustancia, Texto),
    format(string(Razon), "Alergia a ~w", [Texto]).
razon_contra(Caso, embarazo, "Contraindicado en el embarazo") :-
    paciente(Caso, _, _, _, si, _, _, _).
razon_contra(Caso, edad_menor(Limite), Razon) :-
    paciente(Caso, _, Edad, _, _, _, _, _),
    Edad < Limite,
    format(string(Razon), "No recomendado en menores de ~w años", [Limite]).
razon_contra(Caso, cronica(Enfermedad), Razon) :-
    paciente(Caso, _, _, _, _, _, Cronicas, _),
    memberchk(Enfermedad, Cronicas),
    legible(Enfermedad, Texto),
    format(string(Razon), "Contraindicado con ~w", [Texto]).
razon_contra(Caso, diagnostico(Enf), Razon) :-
    diagnostico_probable(Caso, Enf),
    enfermedad(Caso, Enf, Nombre),
    format(string(Razon), "Contraindicado en ~w", [Nombre]).

% Medicamento seguro: se considera para el diagnóstico y no tiene
% ninguna razón de descarte (negación).
med_seguro(Caso, Med) :-
    med_candidato(Caso, Med),
    \+ razon_descarte(Caso, Med, _).

% Medicamento descartado, con todas sus razones unidas en un texto.
med_descartado(Caso, Med, Motivo) :-
    med_candidato(Caso, Med),
    findall(R, razon_descarte(Caso, Med, R), Razones),
    Razones \== [],
    atomic_list_concat(Razones, '; ', Atomo),
    atom_string(Atomo, Motivo).

% Alternativa para un medicamento descartado: otro medicamento seguro con el
% mismo uso (indicaciones en común). Si no hay, la alternativa es referir_medico.
alternativa(Caso, Descartado, Alterno) :-
    med_descartado(Caso, Descartado, _),
    (   alterno(Caso, Descartado, Alterno0)
    *-> Alterno = Alterno0
    ;   Alterno = referir_medico
    ).

alterno(Caso, Descartado, Alterno) :-
    medicamento(Descartado, _, Usos, _, _, _),
    med_seguro(Caso, Alterno),
    Alterno \== Descartado,
    medicamento(Alterno, _, UsosAlterno, _, _, _),
    once(( member(Uso, Usos), memberchk(Uso, UsosAlterno) )).

% Texto de un hallazgo (evidencia, antecedente o declaración).
texto_hallazgo(Caso, Id, Texto) :- evidencia(Caso, Id, _, _, _, Texto).
texto_hallazgo(Caso, Id, Texto) :- antecedente(Caso, Id, _, _, Texto).
texto_hallazgo(Caso, Id, Texto) :- declaracion(Caso, Id, _, _, _, Texto).

% Todos los hallazgos de la lista ya se descubrieron y ninguno está presente (negación).
todos_ausentes(_, []).
todos_ausentes(Caso, [Id|Resto]) :-
    descubierto(Caso, Id),
    \+ presente(Caso, Id),
    todos_ausentes(Caso, Resto).

% Une los textos de una lista de hallazgos en una sola cadena.
motivo_de(Caso, Ids, Motivo) :-
    findall(T, (member(Id, Ids), texto_hallazgo(Caso, Id, T)), Textos),
    atomic_list_concat(Textos, '; ', Atomo),
    atom_string(Atomo, Motivo).

% Enfermedad descartada (R5, R6): todos sus hallazgos de exclusión están
% descubiertos y ausentes. El motivo son los textos de esos hallazgos.
excluida(Caso, Enf, Motivo) :-
    candidata(Caso, Enf),
    findall(Id, exclusion(Caso, Enf, Id), Ids),
    Ids \== [],
    todos_ausentes(Caso, Ids),
    motivo_de(Caso, Ids, Motivo).

% Enfermedad que no se puede descartar (R7): no está excluida y además es
% compatible, o tiene un hallazgo descubierto que no concluye (no_concluyente/4).
no_descartable(Caso, Enf) :-
    candidata(Caso, Enf),
    \+ excluida(Caso, Enf, _),
    once(( compatible_por(Caso, Enf, _)
         ; no_concluyente(Caso, Enf, Id, _), descubierto(Caso, Id) )).

% Hallazgo de alarma presente (R9). Si tiene umbral, su valor debe ser menor
% que el límite. Si tiene alarma_con/3, esos hallazgos también deben estar presentes.
alarma(Caso, Id) :-
    sintoma_alarma(Caso, Id),
    presente(Caso, Id),
    cumple_umbral(Caso, Id),
    cumple_acompanantes(Caso, Id).

cumple_umbral(Caso, Id) :-
    (   umbral_alarma(Caso, Id, Limite)
    ->  hallazgo(Caso, Id, _, Valor),
        number(Valor),
        Valor < Limite
    ;   true
    ).

cumple_acompanantes(Caso, Id) :-
    (   alarma_con(Caso, Id, Ids)
    ->  todos_presentes(Caso, Ids)
    ;   true
    ).

% Hay que referir al paciente a un médico por un síntoma de alarma.
referir_medico(Caso, Motivo) :-
    alarma(Caso, Id),
    texto_hallazgo(Caso, Id, Texto),
    string_concat("Síntoma de alarma: ", Texto, Motivo).
referir_medico(Caso, "No hay un medicamento seguro para este diagnóstico") :-
    diagnostico_probable(Caso, _),
    \+ med_seguro(Caso, _).

% Predicados del contrato que todavía no se implementan.
% Se declaran vacíos para que test_contrato.py los encuentre.
% Al implementar cada uno, borrarlo de esta lista.
<<<<<<< HEAD
%   #17: explicacion/3
=======
%   #13: contradiccion/3  pendiente de aprobacion
%   #17: explicacion/3    pendiente de implementacion
>>>>>>> 007a457 (feat(prolog): probabilidad, diagnóstico más probable y complicaciones del caso 1 (#14))
%   pista/2: sin issue de Prolog asignado todavía
:- dynamic explicacion/3, pista/2.

% Detección de contradicciones (#13): ver contradicciones.pl
:- include(contradicciones).
