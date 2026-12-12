"""Casos de validación del sistema (issue de pruebas de exactitud).

Cada caso parte de uno de los 3 casos reales (prolog/caso1.pl a caso3.pl) y, si
hace falta, cambia los datos del paciente (embarazo, alergias, enfermedades
crónicas, medicamentos que toma) o lo que el usuario ya descubrió. Lo esperado
sale del catálogo clínico (prolog/medicamentos.pl) y de docs/casos.md, no de la
salida del motor:

  diagnostico  enfermedad más probable (None si todavía no hay ninguna)
  seguros      medicamentos que el sistema debe recomendar
  descartados  medicamentos que debe descartar, con la razón en el comentario
  referir      si debe indicar que se refiera a un médico

Para agregar un caso basta con sumar un diccionario a CASOS.
"""

CASOS = [
    # ---- Los 3 casos reales de docs/casos.md ----
    dict(
        id="caso1_dengue",
        base="caso1",
        diagnostico="dengue",
        seguros={"paracetamol", "suero_oral"},
        descartados={"ibuprofeno", "naproxeno", "acido_acetilsalicilico"},  # AINE contraindicados en dengue
        referir=True,  # plaquetas por debajo de 100 000 con fiebre
    ),
    dict(
        id="caso2_intoxicacion_embarazo",
        base="caso2",
        diagnostico="intoxicacion_alimentaria",
        seguros={"paracetamol", "suero_oral"},
        descartados={"ibuprofeno", "naproxeno", "loperamida"},  # contraindicados en el embarazo
        referir=True,  # signos de deshidratación
    ),
    dict(
        id="caso3_sinusitis_alergia_e_interaccion",
        base="caso3",
        diagnostico="sinusitis",
        seguros={"paracetamol"},
        # amoxicilina: alergia a penicilina; ibuprofeno: interacción con enalapril;
        # pseudoefedrina: hipertensión y enalapril
        descartados={"amoxicilina", "ibuprofeno", "pseudoefedrina"},
        referir=False,
    ),
    # ---- Variantes del paciente: cambia el tratamiento, no el diagnóstico ----
    dict(
        id="caso1_alergia_a_paracetamol",
        base="caso1",
        paciente=dict(alergias=["paracetamol"]),
        diagnostico="dengue",
        seguros={"suero_oral"},
        descartados={"paracetamol", "ibuprofeno", "naproxeno", "acido_acetilsalicilico"},
        referir=True,
    ),
    dict(
        id="caso1_enfermedad_hepatica",
        base="caso1",
        paciente=dict(cronicas=["enfermedad_hepatica"]),
        diagnostico="dengue",
        seguros={"suero_oral"},
        descartados={"paracetamol", "ibuprofeno", "naproxeno", "acido_acetilsalicilico"},
        referir=True,
    ),
    dict(
        id="caso1_toma_warfarina",
        base="caso1",
        paciente=dict(actuales=["warfarina"]),
        diagnostico="dengue",
        seguros={"suero_oral"},  # paracetamol interactúa con warfarina
        descartados={"paracetamol", "ibuprofeno", "naproxeno", "acido_acetilsalicilico"},
        referir=True,
    ),
    dict(
        id="caso1_embarazada_no_cambia_el_tratamiento",
        base="caso1",
        paciente=dict(embarazo="si"),
        diagnostico="dengue",
        seguros={"paracetamol", "suero_oral"},
        descartados={"ibuprofeno", "naproxeno", "acido_acetilsalicilico"},
        referir=True,
    ),
    dict(
        id="caso2_sin_embarazo",
        base="caso2",
        paciente=dict(embarazo="no"),
        diagnostico="intoxicacion_alimentaria",
        seguros={"paracetamol", "suero_oral", "ibuprofeno", "naproxeno", "loperamida"},
        descartados=set(),
        referir=True,
    ),
    dict(
        id="caso2_embarazada_alergica_a_paracetamol",
        base="caso2",
        paciente=dict(alergias=["paracetamol"]),
        diagnostico="intoxicacion_alimentaria",
        seguros={"suero_oral"},
        descartados={"paracetamol", "ibuprofeno", "naproxeno", "loperamida"},
        referir=True,
    ),
    dict(
        id="caso3_sin_alergia_ni_interacciones",
        base="caso3",
        paciente=dict(alergias=[], actuales=[]),
        diagnostico="sinusitis",
        seguros={"paracetamol", "ibuprofeno"},
        # amoxicilina: antibiótico, solo con valoración médica; pseudoefedrina:
        # el antecedente a2 del caso registra hipertensión arterial
        descartados={"amoxicilina", "pseudoefedrina"},
        referir=False,
    ),
    dict(
        id="caso3_enfermedad_renal",
        base="caso3",
        paciente=dict(alergias=[], cronicas=["hipertension_arterial", "enfermedad_renal"], actuales=[]),
        diagnostico="sinusitis",
        seguros={"paracetamol"},
        descartados={"amoxicilina", "ibuprofeno", "pseudoefedrina"},  # ibuprofeno: enfermedad renal
        referir=False,
    ),
    dict(
        id="caso3_toma_warfarina_y_enalapril",
        base="caso3",
        paciente=dict(actuales=["enalapril", "warfarina"]),
        diagnostico="sinusitis",
        seguros=set(),  # paracetamol interactúa con warfarina: no queda ninguno seguro
        descartados={"paracetamol", "amoxicilina", "ibuprofeno", "pseudoefedrina"},
        referir=True,  # sin medicamento seguro se debe referir al médico
    ),
    # ---- Sin hallazgos descubiertos no se debe diagnosticar ni recetar ----
    dict(
        id="caso1_sin_descubrir_nada",
        base="caso1",
        reveladas=[],
        diagnostico=None,
        seguros=set(),
        descartados=set(),
        referir=False,
    ),
]
