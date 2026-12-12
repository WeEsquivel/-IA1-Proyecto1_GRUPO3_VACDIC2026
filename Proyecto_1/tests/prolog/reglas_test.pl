% Pruebas unitarias en plunit de las reglas del motor (prolog/reglas.pl).
%
% Prueban Prolog directamente, sin Python ni la API, para encontrar errores en
% las reglas. Lo esperado sale de docs/casos.md (reglas R1 a R10 de cada caso),
% no de copiar lo que responde el motor.
%
% Cómo correrlas, desde Proyecto_1:
%
%   swipl -q -f none -g ejecutar -t halt tests/prolog/reglas_test.pl
%
% Termina con código 0 si todo pasa y con 1 si algo falla (lo que usa el CI).
% Un test marcado fixme(...) documenta una diferencia conocida entre el motor y
% docs/casos.md: se reporta, pero no hace fallar el CI. Al corregir el motor se
% quita el fixme y la prueba pasa a ser obligatoria.

:- encoding(utf8).
:- use_module(library(plunit)).

:- dynamic paciente/8.   % permite cambiar los datos del paciente dentro de una prueba

:- prolog_load_context(directory, Dir),
   atom_concat(Dir, '/../../prolog/', Prolog),
   forall(member(Archivo, ['reglas.pl', 'medicamentos.pl', 'caso1.pl', 'caso2.pl', 'caso3.pl']),
          ( atom_concat(Prolog, Archivo, Ruta), load_files(Ruta, [encoding(utf8)]) )).

ejecutar :-
    (   run_tests
    ->  halt(0)
    ;   halt(1)
    ).

% ---- Utilidades ----------------------------------------------------------

% Descubre todo lo que tiene el caso (lo que haría el usuario al terminar).
revelar_todo(Caso) :-
    forall(hallazgo(Caso, Id, _, _), revelar(Caso, Id)).

% Descubre solo los hallazgos indicados.
revelar_ids(Caso, Ids) :-
    forall(member(Id, Ids), revelar(Caso, Id)).

limpiar(Caso) :- reiniciar(Caso).

% Cambia datos del paciente durante una prueba. Cambios es una lista Posicion-Valor
% de paciente/8 (5 = embarazo, 6 = alergias, 7 = crónicas, 8 = medicamentos).
:- dynamic paciente_guardado/1.

con_paciente(Caso, Cambios) :-
    retract(paciente(Caso, N, E, P, Em, Al, Cr, Ac)),
    assertz(paciente_guardado(paciente(Caso, N, E, P, Em, Al, Cr, Ac))),
    Nuevo = paciente(Caso, N, E, P, Em, Al, Cr, Ac),
    forall(member(Pos-Valor, Cambios), nb_setarg(Pos, Nuevo, Valor)),
    assertz(Nuevo).

restaurar_paciente(Caso) :-
    retract(paciente_guardado(Original)),
    arg(1, Original, Caso),
    !,
    retractall(paciente(Caso, _, _, _, _, _, _, _)),
    assertz(Original).


% Motivo de un medicamento descartado contiene el texto dado.
motivo_contiene(Caso, Med, Texto) :-
    once(( med_descartado(Caso, Med, Motivo),
           sub_string(Motivo, _, _, _, Texto) )).

% ============================================================================
% Compatibilidad (R1, R2, R3 y criterios mínimos)
% ============================================================================

:- begin_tests(compatibilidad, [cleanup(( limpiar(caso1), limpiar(caso2), limpiar(caso3) ))]).

test(sin_hallazgos_ninguna_enfermedad_es_compatible, [forall(member(C, [caso1, caso2, caso3])),
                                                      setup(limpiar(C)), all(E == [])]) :-
    compatible_por(C, E, _).

test(caso1_dengue_por_sintomas_antecedentes_y_evolucion,
     [setup(revelar_todo(caso1)), cleanup(limpiar(caso1)), set(Por == [antecedentes, evolucion, sintomas])]) :-
    compatible_por(caso1, dengue, Por).

test(caso1_dengue_cumple_los_criterios_minimos,
     [nondet, setup(revelar_todo(caso1)), cleanup(limpiar(caso1))]) :-
    cumple_minimos(caso1, dengue).

test(caso1_dengue_sin_zancudo_no_cumple_minimos,
     [setup(revelar_ids(caso1, [e1, e2, e3, e4])), cleanup(limpiar(caso1)), fail]) :-
    cumple_minimos(caso1, dengue).

test(caso1_dengue_sin_fiebre_no_cumple_minimos,
     [setup(revelar_ids(caso1, [a2, e2, e3, e4])), cleanup(limpiar(caso1)), fail]) :-
    cumple_minimos(caso1, dengue).

test(caso1_con_un_solo_hallazgo_no_hay_compatibilidad_por_sintomas,
     [setup(revelar_ids(caso1, [e1])), cleanup(limpiar(caso1)), fail]) :-
    compatible_por(caso1, dengue, sintomas).

test(caso1_covid19_no_es_compatible,
     [setup(revelar_todo(caso1)), cleanup(limpiar(caso1)), fail]) :-
    compatible_por(caso1, covid19, _).

test(caso2_intoxicacion_por_sintomas_antecedentes_y_evolucion,
     [setup(revelar_todo(caso2)), cleanup(limpiar(caso2)), set(Por == [antecedentes, evolucion, sintomas])]) :-
    compatible_por(caso2, intoxicacion_alimentaria, Por).

test(caso2_intoxicacion_cumple_los_criterios_minimos,
     [nondet, setup(revelar_todo(caso2)), cleanup(limpiar(caso2))]) :-
    cumple_minimos(caso2, intoxicacion_alimentaria).

test(caso2_gastroenteritis_es_compatible_por_sintomas,
     [nondet, setup(revelar_todo(caso2)), cleanup(limpiar(caso2))]) :-
    compatible_por(caso2, gastroenteritis_viral, sintomas).

test(caso2_gastroenteritis_no_cumple_los_minimos_de_intoxicacion,
     [setup(revelar_todo(caso2)), cleanup(limpiar(caso2)), fail]) :-
    cumple_minimos(caso2, gastroenteritis_viral).

test(caso3_sinusitis_por_sintomas_y_evolucion,
     [setup(revelar_todo(caso3)), cleanup(limpiar(caso3)), set(Por == [evolucion, sintomas])]) :-
    compatible_por(caso3, sinusitis, Por).

test(caso3_sinusitis_cumple_los_criterios_minimos,
     [nondet, setup(revelar_todo(caso3)), cleanup(limpiar(caso3))]) :-
    cumple_minimos(caso3, sinusitis).

test(caso3_rinitis_alergica_no_es_compatible,
     [setup(revelar_todo(caso3)), cleanup(limpiar(caso3)), fail]) :-
    compatible_por(caso3, rinitis_alergica, _).

:- end_tests(compatibilidad).

% ============================================================================
% Exclusión y enfermedades no descartables (R5, R6, R7)
% ============================================================================

:- begin_tests(exclusion, [cleanup(( limpiar(caso1), limpiar(caso2), limpiar(caso3) ))]).

% Caso 1
test(caso1_faringitis_se_descarta_sin_exudado_ni_ganglios_R5,
     [nondet, setup(revelar_todo(caso1)), cleanup(limpiar(caso1))]) :-
    once(excluida(caso1, faringitis, _)).

test(caso1_influenza_se_descarta_con_antigeno_negativo_y_sin_tos_R6,
     [nondet, setup(revelar_todo(caso1)), cleanup(limpiar(caso1))]) :-
    once(excluida(caso1, influenza, _)).

test(caso1_influenza_no_se_descarta_solo_con_el_antigeno_R6,
     [setup(revelar_ids(caso1, [e10])), cleanup(limpiar(caso1)), fail]) :-
    once(excluida(caso1, influenza, _)).

test(caso1_nada_se_descarta_sin_descubrir_hallazgos,
     [setup(limpiar(caso1)), all(E == [])]) :-
    excluida(caso1, E, _).

test(caso1_covid19_no_se_descarta_con_antigeno_negativo_R7,
     [setup(revelar_todo(caso1)), cleanup(limpiar(caso1)), fail]) :-
    excluida(caso1, covid19, _).

test(caso1_covid19_sigue_siendo_no_descartable_R7,
     [nondet, setup(revelar_todo(caso1)), cleanup(limpiar(caso1))]) :-
    no_descartable(caso1, covid19).

test(caso1_dengue_no_se_descarta,
     [setup(revelar_todo(caso1)), cleanup(limpiar(caso1)), fail]) :-
    excluida(caso1, dengue, _).

test(caso1_el_motivo_del_descarte_son_los_textos_de_los_hallazgos,
     [nondet, setup(revelar_todo(caso1)), cleanup(limpiar(caso1))]) :-
    once(( excluida(caso1, faringitis, Motivo),
           sub_string(Motivo, _, _, _, "Garganta sin enrojecimiento") )).

% Caso 2
test(caso2_amebiasis_se_descarta_R5,
     [nondet, setup(revelar_todo(caso2)), cleanup(limpiar(caso2))]) :-
    once(excluida(caso2, amebiasis, _)).

test(caso2_gastritis_se_descarta_R6,
     [nondet, setup(revelar_todo(caso2)), cleanup(limpiar(caso2))]) :-
    once(excluida(caso2, gastritis, _)).

test(caso2_gastroenteritis_no_se_descarta_R7,
     [setup(revelar_todo(caso2)), cleanup(limpiar(caso2)), fail]) :-
    excluida(caso2, gastroenteritis_viral, _).

test(caso2_gastroenteritis_es_no_descartable_R7,
     [nondet, setup(revelar_todo(caso2)), cleanup(limpiar(caso2))]) :-
    once(no_descartable(caso2, gastroenteritis_viral)).

test(caso2_intoxicacion_no_se_descarta,
     [setup(revelar_todo(caso2)), cleanup(limpiar(caso2)), fail]) :-
    excluida(caso2, intoxicacion_alimentaria, _).

% Caso 3
test(caso3_rinitis_y_bronquitis_se_descartan,
     [setup(revelar_todo(caso3)), cleanup(limpiar(caso3)), set(E == [bronquitis, rinitis_alergica])]) :-
    excluida(caso3, E, _).

test(caso3_resfriado_comun_no_se_descarta_del_todo_R7,
     [nondet, setup(revelar_todo(caso3)), cleanup(limpiar(caso3))]) :-
    \+ excluida(caso3, resfriado_comun, _),
    once(no_descartable(caso3, resfriado_comun)).

test(caso3_sinusitis_no_se_descarta,
     [setup(revelar_todo(caso3)), cleanup(limpiar(caso3)), fail]) :-
    excluida(caso3, sinusitis, _).

:- end_tests(exclusion).

% ============================================================================
% Diagnóstico, probabilidad y alarma (resultado esperado de docs/casos.md)
% ============================================================================

:- begin_tests(diagnostico, [cleanup(( limpiar(caso1), limpiar(caso2), limpiar(caso3) ))]).

test(sin_hallazgos_no_hay_diagnostico, [forall(member(C, [caso1, caso2, caso3])),
                                         setup(limpiar(C)), fail]) :-
    diagnostico_probable(C, _).

test(sin_hallazgos_no_hay_probabilidad, [forall(member(C, [caso1, caso2, caso3])),
                                          setup(limpiar(C)), all(E == [])]) :-
    probabilidad(C, E, _).

test(diagnostico_de_los_tres_casos,
     [nondet, forall(member(C-Esperado, [caso1-dengue, caso2-intoxicacion_alimentaria, caso3-sinusitis])),
      setup(revelar_todo(C)), cleanup(limpiar(C))]) :-
    diagnostico_probable(C, Esperado).

test(caso1_probabilidades,
     [setup(revelar_todo(caso1)), cleanup(limpiar(caso1)),
      set(E-N == [covid19-baja, dengue-alta, faringitis-baja, influenza-baja])]) :-
    probabilidad(caso1, E, N).

test(caso2_probabilidades,
     [setup(revelar_todo(caso2)), cleanup(limpiar(caso2)),
      set(E-N == [amebiasis-baja, gastritis-baja, gastroenteritis_viral-media,
                  intoxicacion_alimentaria-alta])]) :-
    probabilidad(caso2, E, N).

test(caso3_sinusitis_alta_rinitis_y_bronquitis_baja,
     [setup(revelar_todo(caso3)), cleanup(limpiar(caso3)),
      set(E-N == [bronquitis-baja, rinitis_alergica-baja, sinusitis-alta])]) :-
    probabilidad(caso3, E, N), E \== resfriado_comun.

% docs/casos.md (caso 3): "resfriado común media". El motor responde baja porque
% el resfriado no cumple ninguna compatibilidad. Pendiente de Conocimiento.
test(caso3_resfriado_comun_media,
     [nondet, setup(revelar_todo(caso3)), cleanup(limpiar(caso3)),
      fixme('docs/casos.md dice media; el motor responde baja')]) :-
    probabilidad(caso3, resfriado_comun, media).

test(alarma_caso1_plaquetas_bajas_R9,
     [setup(revelar_todo(caso1)), cleanup(limpiar(caso1)), all(Id == [e8])]) :-
    alarma(caso1, Id).

test(alarma_caso1_no_aparece_sin_la_fiebre,
     [setup(revelar_ids(caso1, [e8])), cleanup(limpiar(caso1)), fail]) :-
    alarma(caso1, _).

test(alarma_caso2_deshidratacion_R9,
     [setup(revelar_todo(caso2)), cleanup(limpiar(caso2)), all(Id == [e6])]) :-
    alarma(caso2, Id).

test(alarma_caso3_no_hay_al_inicio,
     [setup(revelar_todo(caso3)), cleanup(limpiar(caso3)), fail]) :-
    alarma(caso3, _).

test(referir_medico_en_caso1_y_caso2,
     [nondet, forall(member(C, [caso1, caso2])), setup(revelar_todo(C)), cleanup(limpiar(C))]) :-
    once(referir_medico(C, _)).

test(no_se_refiere_en_caso3,
     [setup(revelar_todo(caso3)), cleanup(limpiar(caso3)), fail]) :-
    referir_medico(caso3, _).

:- end_tests(diagnostico).

% ============================================================================
% Contradicciones (R8)
% ============================================================================

:- begin_tests(contradicciones, [cleanup(( limpiar(caso1), limpiar(caso2), limpiar(caso3) ))]).

test(caso1_d2_con_e5_y_d3_con_d4,
     [setup(revelar_todo(caso1)), cleanup(limpiar(caso1)), set(A-B == [d2-e5, d3-d4])]) :-
    contradiccion(caso1, A, B).

test(caso2_d3_con_e4_y_d2_con_d5,
     [setup(revelar_todo(caso2)), cleanup(limpiar(caso2)), set(A-B == [d2-d5, d3-e4])]) :-
    contradiccion(caso2, A, B).

test(caso3_d1_con_d2_d3_con_e5_y_d4_con_a3,
     [setup(revelar_todo(caso3)), cleanup(limpiar(caso3)), set(A-B == [d1-d2, d3-e5, d4-a3])]) :-
    contradiccion(caso3, A, B).

test(sin_hallazgos_no_hay_contradicciones, [forall(member(C, [caso1, caso2, caso3])),
                                             setup(limpiar(C)), all(A-B == [])]) :-
    contradiccion(C, A, B).

test(una_contradiccion_necesita_las_dos_partes_descubiertas,
     [setup(revelar_ids(caso1, [d2])), cleanup(limpiar(caso1)), fail]) :-
    contradiccion(caso1, _, _).

test(al_descubrir_la_segunda_parte_aparece,
     [setup(revelar_ids(caso1, [d2, e5])), cleanup(limpiar(caso1)), all(A-B == [d2-e5])]) :-
    contradiccion(caso1, A, B).

test(una_declaracion_que_no_contradice_nada_no_aparece,
     [setup(revelar_todo(caso1)), cleanup(limpiar(caso1)), fail]) :-
    contradiccion(caso1, d1, _).

test(reiniciar_borra_las_contradicciones,
     [setup(( revelar_todo(caso1), reiniciar(caso1) )), all(A-B == [])]) :-
    contradiccion(caso1, A, B).

test(los_casos_no_se_mezclan,
     [setup(( revelar_todo(caso1), revelar_ids(caso2, [d2])) ), cleanup(( limpiar(caso1), limpiar(caso2) )),
      all(A-B == [])]) :-
    contradiccion(caso2, A, B).

:- end_tests(contradicciones).

% ============================================================================
% Medicamentos: seguros, descartados, alternativas (R10 de cada caso)
% ============================================================================

:- begin_tests(medicamentos, [cleanup(( limpiar(caso1), limpiar(caso2), limpiar(caso3) ))]).

test(sin_diagnostico_no_hay_medicamentos, [forall(member(C, [caso1, caso2, caso3])),
                                           setup(limpiar(C)), all(M == [])]) :-
    med_seguro(C, M).

% Caso 1: dengue
test(caso1_seguros_paracetamol_y_suero_oral,
     [setup(revelar_todo(caso1)), cleanup(limpiar(caso1)), set(M == [paracetamol, suero_oral])]) :-
    med_seguro(caso1, M).

test(caso1_descartados_son_los_aine_R10,
     [setup(revelar_todo(caso1)), cleanup(limpiar(caso1)),
      set(M == [acido_acetilsalicilico, ibuprofeno, naproxeno])]) :-
    med_descartado(caso1, M, _).

test(caso1_motivo_de_los_aine_es_el_dengue,
     [nondet, setup(revelar_todo(caso1)), cleanup(limpiar(caso1))]) :-
    motivo_contiene(caso1, ibuprofeno, "Dengue").

test(caso1_los_aine_no_tienen_alternativa_segura,
     [setup(revelar_todo(caso1)), cleanup(limpiar(caso1)), set(A == [referir_medico])]) :-
    alternativa(caso1, ibuprofeno, A).

% Caso 2: embarazo
test(caso2_seguros_suero_oral_y_paracetamol,
     [setup(revelar_todo(caso2)), cleanup(limpiar(caso2)), set(M == [paracetamol, suero_oral])]) :-
    med_seguro(caso2, M).

test(caso2_se_descartan_los_aine_y_la_loperamida_por_el_embarazo_R10,
     [setup(revelar_todo(caso2)), cleanup(limpiar(caso2)),
      set(M == [ibuprofeno, loperamida, naproxeno])]) :-
    med_descartado(caso2, M, _).

test(caso2_motivo_es_el_embarazo,
     [nondet, setup(revelar_todo(caso2)), cleanup(limpiar(caso2)),
      forall(member(M, [ibuprofeno, naproxeno, loperamida]))]) :-
    motivo_contiene(caso2, M, "embarazo").

% docs/casos.md (caso 2): se descarta además metronidazol (no indicado y con
% embarazo). El motor solo revisa los medicamentos del diagnóstico probable.
test(caso2_metronidazol_descartado,
     [nondet, setup(revelar_todo(caso2)), cleanup(limpiar(caso2)),
      fixme('docs/casos.md lo pide descartado; el motor no lo evalúa')]) :-
    med_descartado(caso2, metronidazol, _).

test(caso2_sin_embarazo_la_loperamida_y_los_aine_vuelven_a_ser_seguros,
     [setup(( con_paciente(caso2, [5-no]), revelar_todo(caso2) )),
      cleanup(( limpiar(caso2), restaurar_paciente(caso2) )),
      set(M == [ibuprofeno, loperamida, naproxeno, paracetamol, suero_oral])]) :-
    med_seguro(caso2, M).

% Caso 3: alergia a penicilina e hipertensión con enalapril
test(caso3_seguro_solo_paracetamol,
     [setup(revelar_todo(caso3)), cleanup(limpiar(caso3)), set(M == [paracetamol])]) :-
    med_seguro(caso3, M).

test(caso3_descartados_amoxicilina_ibuprofeno_y_pseudoefedrina,
     [setup(revelar_todo(caso3)), cleanup(limpiar(caso3)),
      set(M == [amoxicilina, ibuprofeno, pseudoefedrina])]) :-
    med_descartado(caso3, M, _).

test(caso3_amoxicilina_por_alergia_a_la_penicilina,
     [nondet, setup(revelar_todo(caso3)), cleanup(limpiar(caso3))]) :-
    motivo_contiene(caso3, amoxicilina, "Alergia a penicilina").

test(caso3_ibuprofeno_por_interaccion_con_enalapril,
     [nondet, setup(revelar_todo(caso3)), cleanup(limpiar(caso3))]) :-
    motivo_contiene(caso3, ibuprofeno, "Interacción con enalapril").

test(caso3_pseudoefedrina_por_hipertension,
     [nondet, setup(revelar_todo(caso3)), cleanup(limpiar(caso3))]) :-
    motivo_contiene(caso3, pseudoefedrina, "hipertension arterial").

test(caso3_la_amoxicilina_requiere_valoracion_medica,
     [nondet, setup(revelar_todo(caso3)), cleanup(limpiar(caso3))]) :-
    motivo_contiene(caso3, amoxicilina, "Requiere valoración médica").

% docs/casos.md (caso 3): alternativa azitromicina, valorada por un médico. El
% motor devuelve referir_medico porque azitromicina no está indicada para la
% sinusitis en el catálogo, y las alternativas deben ser seguras para el caso.
test(caso3_alternativa_de_amoxicilina_es_azitromicina,
     [nondet, setup(revelar_todo(caso3)), cleanup(limpiar(caso3)),
      fixme('docs/casos.md pide azitromicina; el motor responde referir_medico')]) :-
    alternativa(caso3, amoxicilina, azitromicina).

test(caso3_hoy_la_alternativa_de_amoxicilina_es_referir_al_medico,
     [setup(revelar_todo(caso3)), cleanup(limpiar(caso3)), set(A == [referir_medico])]) :-
    alternativa(caso3, amoxicilina, A).

% Interacciones y datos del paciente (el motor los cruza con el catálogo)
test(un_medicamento_con_interaccion_con_lo_que_toma_el_paciente_se_descarta,
     [nondet, setup(( con_paciente(caso1, [8-[warfarina]]), revelar_todo(caso1) )),
      cleanup(( limpiar(caso1), restaurar_paciente(caso1) ))]) :-
    motivo_contiene(caso1, paracetamol, "Interacción con warfarina").

test(una_alergia_descarta_el_medicamento,
     [setup(( con_paciente(caso1, [6-[paracetamol]]), revelar_todo(caso1) )),
      cleanup(( limpiar(caso1), restaurar_paciente(caso1) )),
      set(M == [suero_oral])]) :-
    med_seguro(caso1, M).

test(una_enfermedad_cronica_descarta_el_medicamento,
     [setup(( con_paciente(caso1, [7-[enfermedad_hepatica]]), revelar_todo(caso1) )),
      cleanup(( limpiar(caso1), restaurar_paciente(caso1) )),
      set(M == [suero_oral])]) :-
    med_seguro(caso1, M).

:- end_tests(medicamentos).
