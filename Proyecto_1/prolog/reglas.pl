:- encoding(utf8).

% Reglas generales del motor (sirven para los 3 casos)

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
