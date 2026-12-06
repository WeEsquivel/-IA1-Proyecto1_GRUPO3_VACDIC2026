% Base minima para comprobar la integracion con PySwip.
enfermedad(caso1, dengue).
enfermedad(caso1, influenza).
enfermedad(caso1, covid19).
enfermedad(caso1, faringitis).

puntaje(caso1, dengue, 3).
puntaje(caso1, influenza, 2).

mejor(Caso, Enf) :- puntaje(Caso, Enf, P), \+ (puntaje(Caso, _, Q), Q > P).
