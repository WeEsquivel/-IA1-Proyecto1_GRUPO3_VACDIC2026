# Visión del producto: Logic Detective

## El problema

Razonar un diagnóstico clínico es difícil de aprender solo con apuntes: hay que comparar enfermedades parecidas, notar cuándo la información del paciente no cuadra y descartar tratamientos que no son seguros para esa persona. Estudiar casos en papel no deja practicar ese proceso paso a paso ni muestra por qué una conclusión es correcta o no.

## Usuario objetivo

- **Principal:** estudiantes de medicina o de ciencias de la computación que quieren practicar razonamiento diagnóstico con casos guiados.
- **Secundario:** docentes que quieran un caso interactivo para clase.
- **Administrador:** quien mantiene los casos y el catálogo de medicamentos.

## Propuesta de valor

Logic Detective convierte un caso clínico en una investigación interactiva. El usuario interroga al paciente, pide pruebas y detecta contradicciones, y un motor de reglas en Prolog analiza cada paso.

Frente a analizar un caso a mano:
- **Descubre la información de forma progresiva**, como en una consulta real.
- **Detecta contradicciones** entre lo que dice el paciente y la evidencia.
- **Explica cada conclusión** con las reglas que la sustentan, no solo da una respuesta.
- **Verifica la seguridad del tratamiento:** descarta medicamentos por alergia, edad, embarazo o interacciones.
- **Se puede ampliar** con nuevos casos y medicamentos sin tocar el código.

## Alcance y límites

Sistema con fines académicos. No reemplaza la consulta médica ni se usa para diagnosticar a personas reales. Cubre 3 casos clínicos y un catálogo de al menos 15 medicamentos.

## Cómo medimos el éxito

- Los 3 casos se pueden resolver de principio a fin.
- Al menos 80% de las pruebas automatizadas aciertan en diagnóstico y tratamiento.
- Cada conclusión viene con su explicación lógica.