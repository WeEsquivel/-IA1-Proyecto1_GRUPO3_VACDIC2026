% Deteccion de contradicciones (regla R8, issue #13).
%
%   contradiccion(+Caso, ?A, ?B)
%
% A es siempre una declaracion ya descubierta. B es otra declaracion, una
% evidencia o un antecedente del mismo caso, tambien ya descubierto.
% Hay contradiccion cuando A y B hablan del mismo tema con valores distintos
% (ver docs/contrato.md, seccion 2).
%
% Entre dos declaraciones la pareja se devuelve una sola vez, con A antes que B.
%
% Depende de descubierto/2 y de los hechos declaracion/6, evidencia/6 y
% antecedente/5, que se definen en reglas.pl y en los archivos de casos.

contradiccion(Caso, A, B) :-
    declaracion(Caso, A, _, Tema, Valor, _),
    descubierto(Caso, A),
    contraria(Caso, A, Tema, Valor, B).

% Otra declaracion
contraria(Caso, A, Tema, Valor, B) :-
    declaracion(Caso, B, _, Tema, Otro, _),
    A @< B,
    Valor \== Otro,
    descubierto(Caso, B).

% Una evidencia clinica
contraria(Caso, _, Tema, Valor, B) :-
    evidencia(Caso, B, _, Tema, Otro, _),
    Valor \== Otro,
    descubierto(Caso, B).

% Un antecedente
contraria(Caso, _, Tema, Valor, B) :-
    antecedente(Caso, B, Tema, Otro, _),
    Valor \== Otro,
    descubierto(Caso, B).
