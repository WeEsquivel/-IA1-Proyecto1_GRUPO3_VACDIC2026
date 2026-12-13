# Manual de usuario: Logic Detective, Diagnóstico y Farmacia
 
| | |
|---|---|
| **Versión** | 1.0 |
| **Fecha** | 10 de diciembre de 2026 |
| **Equipo** | Grupo 3 |
| **Dirección de la aplicación** | `http://13.184.5.43` |
 
---
 
## Contenido
 
1. [Introducción](#1-introducción)
2. [Antes de empezar](#2-antes-de-empezar)
3. [Recorrido por la interfaz](#3-recorrido-por-la-interfaz)
4. [Guía rápida](#4-guía-rápida)
5. [Módulo de consulta](#5-módulo-de-consulta)
6. [Archivo farmacológico](#6-archivo-farmacológico)
7. [Módulo administrativo](#7-módulo-administrativo)
8. [Resolución de problemas](#8-resolución-de-problemas)
9. [Glosario](#9-glosario)
- [Anexo A: lista de capturas](#anexo-a-lista-de-capturas)
 
---
 
## 1. Introducción
 
**Logic Detective: Diagnóstico y Farmacia** es una aplicación web para practicar el razonamiento clínico. Tú haces de médico investigador: interrogas al paciente, lo examinas, pides pruebas, detectas contradicciones y emites un diagnóstico. Un motor de reglas, escrito en Prolog, analiza cada paso y te explica por qué llega a sus conclusiones, incluyendo qué medicamentos son seguros para ese paciente y cuáles se descartan.
 
**¿Para quién es?**
 
| Perfil | Qué hace |
|---|---|
| **Usuario** (estudiante, docente) | Resuelve casos clínicos en el módulo de consulta. |
| **Administrador** | Agrega y edita casos y medicamentos en el módulo administrativo. |
 
> **Aviso importante.** Este sistema es un proyecto académico. No sustituye la consulta con un profesional de la salud y no debe usarse para diagnosticar ni tratar a personas reales. Los pacientes de los casos son ficticios.
 
Esta aplicación está pensada para facilitar el proceso de aprendizaje en el área de salud médica de manera interactiva.
 
---
 
## 2. Antes de empezar
 
- **Qué necesitas:** un navegador actualizado (Chrome, Firefox, Edge o Safari) y conexión a internet. También puede que tu organización haya comprado el software y se esté ejecutando en un servidor local de la red de la organización. En este caso, no necesitarás la conexión a internet.
- **Cómo entrar:** abre `http://13.184.5.43` URL en tu navegador. No hace falta instalar nada ni crear una cuenta.
- **Ten en cuenta:** la aplicación no tiene cuentas de usuario. El avance de cada caso es **compartido por todas las personas que usan la aplicación al mismo tiempo**, y se borra si el servidor se reinicia. Si abres un caso y ya aparece iniciado, puedes empezar de nuevo con «Reiniciar caso» (ver el apartado 5.10).
- **Dispositivos:** la interfaz se adapta a pantallas pequeñas. En un teléfono, el menú se abre con el botón «Menú».
 
---
 
## 3. Recorrido por la interfaz
 
![Pantalla de inicio](./img/01-inicio.png)
 
### 3.1 Menú principal
 
El menú lateral (a la izquierda) tiene cuatro opciones:
 
| Opción | Para qué sirve |
|---|---|
| **Inicio** | Presentación del sistema y casos disponibles. |
| **Casos clínicos** | Lista de casos para consultar. |
| **Archivo farmacológico** | Catálogo de medicamentos. |
| **Administración** | Gestión de casos, medicamentos y vista de la base de conocimiento. |
 
Cuando tienes un caso empezado, en la parte baja del menú aparece el recuadro **«Caso en curso»**, con el nombre del caso y un enlace «Continuar» para volver a él.
 
### 3.2 Pantalla de inicio
 
La pantalla de inicio presenta el sistema y te lleva a los casos:
 
- **Título y descripción:** «Logic Detective: Diagnóstico y Farmacia», con el texto «Analiza síntomas, signos, pruebas, antecedentes y declaraciones mediante reglas lógicas para llegar a un diagnóstico probable y revisar qué medicamentos son seguros para el paciente.»
- **Dos botones:** «Ver casos clínicos» (lleva a la lista de casos) y «Administración».
- **Recuadro de resumen** (a la derecha): al principio dice «Elige un caso para comenzar» y muestra dos cifras, «Casos disponibles» y «En investigación».
- **Casos clínicos disponibles:** hasta tres tarjetas de casos, con el enlace «Ver todos» para ir a la lista completa.
 
**Cuando ya empezaste un caso**, el recuadro cambia a «Caso en curso» y muestra su nombre y motivo, y el botón principal pasa a decir **«Continuar caso»**: te lleva directo a ese caso. Si hay varios casos en investigación, muestra el primero.
 
### 3.3 Avisos de la aplicación
 
- Un aviso rojo en la parte superior derecha, **«Sin conexión con el servidor»**, indica que se perdió la conexión (ver el apartado 8).
- Un recuadro rojo dentro de la página indica un error de la acción que acabas de hacer.
 
---
 
## 4. Guía rápida
 
Para resolver un caso por primera vez:
 
1. Entra a **Casos clínicos** y elige un caso (botón «Abrir caso»).
2. Lee los datos del paciente en el panel de la izquierda.
3. En **Interrogatorio**, pregunta al paciente, a un familiar y revisa los antecedentes.
4. En **Examen y pruebas**, examina al paciente y solicita pruebas.
5. Usa **Análisis del caso** para revisar criterios, contradicciones, probabilidades o pedir una pista.
6. En **Diagnóstico final**, elige una enfermedad y pulsa «Emitir diagnóstico».
7. Revisa el tratamiento recomendado, los medicamentos descartados y la explicación del sistema.
 
---
 
## 5. Módulo de consulta
 
### 5.1 Elegir un caso
 
1. En el menú, entra a **Casos clínicos**.
2. Cada caso aparece en una tarjeta con su nombre, el motivo de consulta y su estado.

![Lista de casos](./img/02-lista-casos.png)
 
| Estado | Significado | Botón |
|---|---|---|
| **Sin iniciar** | Todavía no has descubierto nada de este caso. | «Abrir caso» |
| **En investigación** | Ya hay información descubierta. | «Continuar caso» |
| **Resuelto** | Ya se ha resuelto el caso. | «Ver caso» |
 
3. Pulsa el botón de la tarjeta para entrar a la **sala de consulta**.
 
### 5.2 La sala de consulta

![Sala de consulta](./img/03-sala-consulta.png)

La pantalla tiene un panel lateral y varias secciones:

| Zona | Qué contiene |
|---|---|
| **Paciente** (panel izquierdo) | Nombre, edad, peso, embarazo, alergias, enfermedades crónicas y medicamentos actuales. Las alergias aparecen en rojo. Incluye el botón «Reiniciar caso». |
| **Interrogatorio** | Preguntas al paciente y a un familiar, y revisión de antecedentes. |
| **Examen y pruebas** | Exploración física y pruebas de laboratorio o imagen. |
| **Línea temporal** | Orden en que aparecieron los hallazgos. |
| **Bitácora** | Registro de todo lo que has hecho. |
| **Enfermedades candidatas** | Las enfermedades entre las que debes decidir. |
| **Análisis del caso** | Herramientas para razonar con lo descubierto. |
| **Diagnóstico final** | Donde eliges y emites tu diagnóstico. |
 
Al principio casi todo está vacío: **la información se va revelando según la pides**. Los datos del paciente y el motivo de consulta son lo único que ves desde el inicio.
 
### 5.3 Interrogar

![Sección Interrogatorio](./img/04-interrogatorio.png)

En la sección **Interrogatorio** hay tres botones:
 
| Botón | Qué revela |
|---|---|
| «Preguntar al paciente» | Una declaración del paciente. |
| «Preguntar a un familiar» | Una declaración de un familiar. |
| «Revisar antecedentes» | Un antecedente o factor de riesgo. |
 
- **Cada pulsación revela una sola pieza de información.** Para saber más, vuelve a pulsar.
- Las respuestas se muestran en la lista de abajo, con la etiqueta «Paciente», «Familiar» o «Antecedente».
- Cuando ya no queda nada por revelar en un botón, este se desactiva.
 
> **Consejo.** Lo que dicen las personas no siempre coincide con lo que registran los exámenes. Compara las declaraciones con lo que vayas descubriendo.
 
### 5.4 Examinar y solicitar pruebas

![Sección Examen y pruebas](./img/05-examen-pruebas.png)

| Botón | Qué revela |
|---|---|
| «Examinar síntomas y signos» | Un síntoma o signo del paciente. |
| «Solicitar una prueba» | El resultado de una prueba. |
 
Cada hallazgo aparece con la etiqueta «Síntoma», «Signo» o «Prueba». Igual que en el interrogatorio, cada pulsación revela un solo elemento y el botón se desactiva cuando ya no queda nada.
 
### 5.5 Línea temporal
 
La sección **Línea temporal** ordena por día de evolución («Día 1», «Día 3»...) los hallazgos que ya descubriste y que tienen una fecha asociada. Sirve para ver cómo evolucionó el cuadro. Al principio aparece vacía: «Los hallazgos con fecha aparecerán aquí.»
 
### 5.6 Bitácora

![Sección Bitácora](./img/06-bitacora.png)

La **Bitácora** anota cada acción que haces en la consulta, con la hora (en tu zona horaria) y una frase, por ejemplo:
 
- `Interrogó al paciente: «Tengo fiebre desde hace tres días.»`
- `Solicitó una prueba: «Plaquetas en 95 000 por µL.»`
- `Revisó las contradicciones: encontró 2.`
- `Emitió su diagnóstico: Dengue. Coincide con el del sistema.`
 
Registra las preguntas, los exámenes, las pruebas, las consultas del apartado de análisis y el diagnóstico. **Se borra al reiniciar el caso.**
 
### 5.7 Enfermedades candidatas
 
Esta sección lista las enfermedades entre las que tienes que decidir. Son las mismas opciones que verás al emitir tu diagnóstico.
 
### 5.8 Análisis del caso

![Sección Análisis del caso](./img/07-analisis-botones.png)

Estas herramientas le preguntan al sistema qué se desprende de lo que ya descubriste. **Ninguna te dice cuál es el diagnóstico.** Cada consulta queda en la bitácora.
 
> **Importante.** El resultado corresponde al momento en que pulsaste el botón. Si descubres algo nuevo, vuelve a pulsarlo para actualizarlo.
 
#### Analizar criterios

![Analizar criterios](./img/08-analisis-criterios.png)

Muestra, para cada enfermedad candidata:
 
| Fila | Qué significa |
|---|---|
| **Compatibilidad** | Si lo descubierto es compatible con la enfermedad. |
| **Criterios mínimos** | Si ya se cumplen los criterios mínimos para diagnosticarla. |
| **Exclusión** | Si está descartada (en rojo, con el motivo), si no se puede descartar todavía, o si aún no hay criterios de exclusión cumplidos. |
| **Hallazgos que la apoyan** | Lo que ya descubriste y respalda esa enfermedad. |
 
#### Detectar contradicciones

![Detectar contradicciones](./img/09-analisis-contradicciones.png)

Muestra los pares de hallazgos que se contradicen, con sus textos. Por ejemplo: *El paciente dijo: «No me ha salido ninguna erupción en la piel.», pero la evidencia clínica registra: «Erupción en tronco y brazos desde el día 3».*
 
Una contradicción solo aparece cuando **ya descubriste las dos partes**. Si dice «Contradicciones detectadas (0)», puede que todavía no hayas descubierto la otra mitad.
 
#### Consultar probabilidad
 
Muestra el nivel de probabilidad de cada enfermedad: **alta** (en verde), **media** o **baja** (en rojo). Mientras no hayas descubierto nada, el sistema indica que no hay información suficiente.
 
#### Pedir una pista
 
El sistema sugiere por dónde seguir investigando según lo que falta por descubrir. **Una pista orienta, pero no es una respuesta**: puede señalar síntomas compartidos por varias enfermedades, así que contrástala con el resto de la información.
 
### 5.9 Emitir el diagnóstico final

![Sección Diagnóstico final](./img/10-diagnostico-final.png)

1. En **Diagnóstico final**, marca la enfermedad que crees que tiene el paciente.
2. Pulsa **«Emitir diagnóstico»**.
3. El sistema compara tu diagnóstico con el suyo y muestra un mensaje:
   - **«Tu diagnóstico coincide con el del sistema.»** (en verde)
   - **«Tu diagnóstico no coincide con el del sistema.»** (en rojo)
 
   Junto a él aparecen tu diagnóstico y el del sistema.

![Veredicto](./img/11-veredicto.png)

Después aparecen tres secciones nuevas:

| Sección | Qué muestra |
|---|---|
| **Tratamiento recomendado** | Medicamentos seguros para este paciente, con la razón. Si hay un signo de alarma o ninguna opción segura, aparece un aviso «Referir al médico». |
| **Medicamentos descartados** | Medicamentos que no son seguros para el paciente, el motivo (alergia, embarazo, interacción con lo que ya toma, contraindicación...) y una alternativa si existe. |
| **Explicación lógica** | Las reglas que activó el sistema para cada conclusión. |

![Tratamiento, medicamentos descartados y explicación lógica](./img/12-tratamiento-explicacion.png)

### 5.10 Reiniciar un caso
 
El botón **«Reiniciar caso»**, en el panel del paciente, borra todo lo descubierto: respuestas, hallazgos, resultados del análisis, el veredicto y la bitácora. El caso vuelve a quedar «Sin iniciar». Úsalo para repetir un caso o cuando entras a uno que alguien más dejó empezado.
 
---
 
## 6. Archivo farmacológico

![Archivo farmacológico](./img/13-archivo-farmacologico.png)

Es la consulta de **solo lectura** del catálogo de medicamentos: «Principio activo, indicaciones, contraindicaciones, interacciones y dosis de referencia para adultos.» Desde aquí no se puede modificar nada; para eso está **Administración, pestaña Medicamentos** (apartado 7.2).
 
Arriba aparece un contador («15 medicamentos») y, debajo, **una ficha por medicamento, en orden alfabético**. Cada ficha muestra:
 
| Dato | Qué significa |
|---|---|
| **Nombre y código** | El principio activo y, en gris, su identificador interno. |
| **Requiere valoración médica** | Marca azul. Aparece solo en los medicamentos que el sistema no recomienda sin un médico (por ejemplo, los antibióticos). |
| **Indicaciones** | Para qué sirve. |
| **Indicado para** | Enfermedades para las que el sistema considera este medicamento. |
| **Contraindicaciones** | Condiciones, alergias o enfermedades en las que no debe usarse. |
| **Interacciones** | Medicamentos con los que choca. |
| **Dosis de referencia (adultos)** | Dosis habitual de un adulto. |
| **Alternativas** | Medicamento que lo reemplaza si se descarta. Solo aparece si tiene alguna. |
 
> **Ojo.** Que un medicamento esté «indicado» para una enfermedad no significa que sea seguro para cualquier paciente. En la consulta, el sistema lo descarta si hay alergias, embarazo, interacciones con lo que el paciente ya toma o contraindicaciones.
 
### Buscar un medicamento
 
Escribe en el cuadro **«Buscar»** (nombre, indicación o enfermedad). La lista se filtra mientras escribes y el contador cambia a, por ejemplo, «5 de 15 medicamentos». La búsqueda no distingue mayúsculas ni acentos. Si nada coincide, aparece «Ningún medicamento coincide con tu búsqueda.»; para ver todo otra vez, borra el texto.
 
> Las dosis son de referencia para **adultos** y tienen fines académicos.
 
---
 
## 7. Módulo administrativo
 
Se abre desde **Administración** en el menú. La página la presenta así: «Gestiona los casos clínicos, los medicamentos y la base de conocimiento.» Tiene tres pestañas: **Casos clínicos**, **Medicamentos** y **Base de conocimiento**. Se cambia de una a otra pulsando su nombre.

![Pantalla de administración](./img/14-administracion.png)

### 7.1 Casos clínicos
 
La pestaña indica que gestiona: «Paciente, enfermedades, evidencias, antecedentes y declaraciones de cada caso.»

![Pestaña Casos clínicos](./img/15-admin-casos.png)

La tabla muestra, de cada caso, su nombre, su id (por ejemplo `caso1`) y el motivo de consulta, con un contador arriba («3 casos»). Cada fila tiene un botón **«Editar»**. **Desde esta pantalla no se pueden eliminar casos.**
 
> **Qué se puede y qué no.** Esta pestaña maneja los *datos básicos* del caso: paciente, enfermedades, hallazgos y declaraciones. Los *criterios* que relacionan cada enfermedad con los hallazgos, las exclusiones y los signos de alarma **no se editan aquí**: están en el archivo del caso y los mantiene el equipo de conocimiento.
>
> Por eso, **un caso creado solo desde esta pantalla no tiene con qué razonar el sistema**: se puede interrogar, examinar y pedir pistas, pero las enfermedades salen sin compatibilidad, todas con probabilidad baja, sin diagnóstico propio y sin medicamentos recomendados. Para que un caso nuevo funcione completo, el equipo de conocimiento debe agregar sus criterios en el archivo del caso. Coordina con ese equipo antes de crear uno.
 
#### Crear un caso
 
1. Pulsa **«Nuevo caso»**.
2. Completa el formulario. Los campos están agrupados:
 
| Grupo | Qué se pide |
|---|---|
| **Datos del caso** | **Id del caso**: la palabra `caso` seguida de un número, por ejemplo `caso4` (no se puede cambiar después). **Nombre del caso**. **Motivo de consulta**: lo que el paciente cuenta al llegar (hasta 400 caracteres). |
| **Paciente** | Nombre, embarazo (No o Sí), edad (0 a 120), peso en kg (1 a 400), alergias, enfermedades crónicas y medicamentos actuales. Las tres últimas se escriben separadas por comas (por ejemplo, `penicilina, latex`) y se convierten al formato interno: minúsculas, sin acentos, con guion bajo. |
| **Enfermedades candidatas** | 4 filas, solo con el nombre. |
| **Evidencias** | 10 filas: síntomas, signos y pruebas. |
| **Antecedentes** | 5 filas. |
| **Declaraciones** | 5 filas: lo que dicen el paciente o un familiar. |
 
> **Todas las filas son obligatorias.** Un caso debe tener exactamente **4 enfermedades, 10 evidencias, 5 antecedentes y 5 declaraciones**, además de la edad y el peso del paciente. Si falta algo, el sistema pide revisar los campos y no guarda nada.

![Formulario crear caso](./img/16-admin-caso-formulario.png)

3. Cada fila de **evidencias**, **antecedentes** y **declaraciones** tiene estas columnas:
 
| Columna | Qué escribir |
|---|---|
| **Tipo** (evidencias) | Síntoma, Signo o Prueba. |
| **Quién** (declaraciones) | Paciente o Familiar. |
| **Tema** | De qué trata el dato, en pocas palabras (por ejemplo, «dolor muscular»). Se convierte a formato interno (`dolor_muscular`). |
| **Valor** | `si`, `no`, un número (por ejemplo, `95000`) o una palabra (por ejemplo, `positivo`). |
| **Texto** | La frase que verá el usuario en la consulta (hasta 400 caracteres). |
| **Día** (evidencias) | Opcional. Número de día de evolución (0 a 365) en que apareció el hallazgo; lo coloca en la línea temporal. |
 
> **Tema y valor son importantes.** El sistema detecta contradicciones comparando hallazgos del mismo tema con valores distintos. Si una declaración dice «No tengo fiebre» (tema `fiebre`, valor `no`) y una evidencia registra «Fiebre de 39 grados» (tema `fiebre`, valor `si`), se marcarán como contradictorias. Por eso el tema debe escribirse igual en todos los hallazgos que hablen de lo mismo.
 
4. Pulsa **«Crear caso»**. Verás el aviso «Caso creado.»
 
#### Editar un caso
 
1. Pulsa **«Editar»** en la fila del caso. El formulario se abre con los datos actuales.
2. Cambia lo necesario. El id no se puede modificar.
3. Pulsa **«Guardar cambios»**. Verás: «Cambios guardados. El avance de la consulta de este caso se reinició.»
 
> **Atención.** Al guardar un caso, se borra lo que cualquier persona hubiera descubierto en él (también su bitácora). Evita editar un caso mientras alguien lo está consultando.
 
Al guardar, el sistema también comprueba que los criterios, exclusiones y signos de alarma del caso sigan apuntando a enfermedades y hallazgos que existen. Si no es así, el cambio se rechaza y se indica cuál es el problema (ver el apartado 8).
 
### 7.2 Medicamentos
 
Permite mantener el catálogo que usa el sistema para recomendar o descartar medicamentos.

![Pestaña Medicamentos](./img/17-admin-medicamentos.png)

La tabla muestra, para cada medicamento, su nombre, el id, para qué enfermedades está indicado y si requiere valoración médica.
 
#### Crear un medicamento
 
1. Pulsa **«Nuevo medicamento»**.
2. Completa el formulario:
 
| Campo | Qué escribir |
|---|---|
| **Id** | Identificador corto, en minúsculas, sin acentos ni espacios (por ejemplo, `ibuprofeno`). No se puede cambiar después. |
| **Principio activo** | Nombre del medicamento. |
| **Indicaciones** | Para qué sirve, una por línea. |
| **Dosis de referencia (adultos)** | Dosis habitual de un adulto. |
| **Contraindicaciones** | Condiciones en las que no debe usarse, separadas por comas. Se convierten al formato interno (por ejemplo, «Hipertensión arterial» pasa a `hipertension_arterial`). |
| **Interacciones** | Medicamentos con los que choca, separados por comas (por ejemplo, `enalapril, warfarina`). |
| **Indicado para** | Marca las enfermedades para las que se considera este medicamento. |
| **Alternativas** | Ids de otros medicamentos del catálogo que lo reemplazan si se descarta. |
| **Solo se recomienda con valoración médica** | Márcalo en los que no deben recomendarse sin un médico (por ejemplo, los antibióticos). |

![Formulario crear medicamento](./img/18-admin-medicamento-formulario.png)

3. Pulsa **«Crear medicamento»**. Verás el aviso «Medicamento creado.»
 
#### Editar un medicamento
 
Pulsa **«Editar»** en su fila, cambia lo necesario y pulsa **«Guardar cambios»**. El id no se puede modificar.
 
#### Eliminar un medicamento
 
Pulsa **«Eliminar»** y confirma. Si el medicamento es alternativa de otro, no se elimina y aparece un mensaje como «No se puede eliminar: es alternativa de amoxicilina»; primero quita esa alternativa del otro medicamento.
 
> **Los cambios son inmediatos.** Se escriben en la base de conocimiento y el sistema los usa de inmediato en las consultas.
 
### 7.3 Base de conocimiento

![Pestaña Base de conocimiento](./img/19-admin-conocimiento.png)

Es una vista **de solo lectura** de lo que el sistema tiene cargado:
 
- **Archivos cargados:** la lista de archivos de la base (reglas, medicamentos y un archivo por caso).
- **Botones de hechos:** uno por cada tipo de información (caso, paciente, enfermedad, evidencia, medicamento...), con el número de registros entre paréntesis. Al pulsar uno se muestra su tabla.
- **Reglas (reglas.pl):** un apartado desplegable con las reglas generales que usa el sistema para razonar.
 
---
 
## 8. Resolución de problemas
 
| Qué ves | Causa probable | Qué hacer |
|---|---|---|
| «La base de conocimiento no está disponible.» | El motor de reglas no pudo responder. | Recarga la página. Si sigue igual, avisa al administrador técnico para que revise o reinicie el servicio. |
| «Sin conexión con el servidor» (arriba a la derecha) | Se perdió la conexión con la aplicación. | Revisa tu internet y la dirección, y recarga la página. |
| «No se pudo completar la solicitud.» | La acción falló. | Inténtalo de nuevo. Si se repite, recarga la página. |
| Un botón del interrogatorio, del examen o de las pruebas aparece gris | Ya revelaste todo lo de ese tipo. | Es normal. Usa las otras fuentes de información. |
| Un caso aparece «En investigación» y tú no lo empezaste | El avance es compartido por todas las personas que usan la aplicación. | Entra al caso y pulsa «Reiniciar caso» para empezar de cero. |
| Perdiste tu avance | El servidor se reinició. El avance no se guarda de forma permanente. | Vuelve a empezar el caso. |
| El análisis dice «Todavía no hay información suficiente» | No has descubierto nada, o muy poco. | Interroga o examina primero y vuelve a consultar. |
| «Contradicciones detectadas (0)» | Todavía no descubriste las dos partes de ninguna contradicción. | Sigue interrogando y examinando, y vuelve a consultar. |
| Los resultados del análisis parecen viejos | Muestran la última consulta que hiciste. | Pulsa de nuevo el botón correspondiente. |
| No puedo emitir el diagnóstico | No marcaste ninguna enfermedad. | Marca una opción en «Diagnóstico final». |
| La página se ve con otra letra | La fuente se descarga de internet y no estaba disponible. | No afecta el funcionamiento. |
| **Administración:** «Ya existe un medicamento con ese id» | Ese id ya está en el catálogo. | Usa otro id. |
| **Administración:** «Revisa estos campos: ...» | Algún campo tiene un formato no válido. | Revisa los campos indicados: los ids, sin acentos ni espacios; los textos, sin saltos de línea. |
| **Administración:** «Completa: ...» | Falta un dato obligatorio. | Llena los campos indicados. |
| **Administración:** «No se puede eliminar: es alternativa de ...» | Otro medicamento lo usa como alternativa. | Edita ese medicamento y quita la alternativa. |
| **Administración:** «El archivo resultante no es Prolog válido; no se guardó nada» | El cambio generó un archivo inválido. No se modificó nada. | Avisa al equipo técnico con los datos que intentaste guardar. |
| **Administración, casos:** «El id del caso debe ser caso seguido de un número, por ejemplo caso4.» | El id no tiene el formato correcto. | Escribe `caso` y un número, sin espacios (por ejemplo, `caso4`). |
| **Administración, casos:** «Ya existe un caso con ese id» | Ese número de caso ya está en uso. | Usa otro número. |
| **Administración, casos:** un mensaje que dice que una enfermedad o un hallazgo «tiene criterios» o «lo usan» los criterios del caso | Al guardar, algo que los criterios, exclusiones o alarmas del caso necesitan dejó de existir. | Restaura esa enfermedad o ese hallazgo, o pide al equipo de conocimiento que actualice los criterios del archivo del caso. |
| **Administración, casos:** perdiste el avance de un caso | Guardar cambios de un caso reinicia su consulta. | Es lo esperado. Empieza el caso de nuevo. |
| **Administración, casos:** un mensaje que pide revisar los campos al crear o guardar un caso | Falta alguna fila obligatoria (son 4 enfermedades, 10 evidencias, 5 antecedentes y 5 declaraciones), la edad o el peso, o un dato no tiene el formato válido. | Completa todas las filas y revisa que el valor sea `si`, `no`, un número o una palabra sin espacios. |
| Un caso nuevo se puede consultar, pero el sistema no da diagnóstico ni medicamentos | Un caso creado desde la web no trae criterios. | Pide al equipo de conocimiento que los agregue en el archivo del caso. |
 
---
 
## 9. Glosario
 
| Término | Significado |
|---|---|
| **Caso clínico** | Una situación de un paciente ficticio que debes resolver. |
| **Hallazgo** | Cualquier dato que descubres: una declaración, un síntoma, un signo, una prueba o un antecedente. |
| **Declaración** | Lo que dice el paciente o un familiar. |
| **Evidencia** | Un síntoma, signo o resultado de prueba. |
| **Antecedente** | Dato previo del paciente o factor de riesgo. |
| **Enfermedad candidata** | Una de las enfermedades entre las que debes decidir. |
| **Criterios mínimos** | Condiciones que deben cumplirse para diagnosticar una enfermedad. |
| **Criterio de exclusión** | Hallazgo que, si se confirma ausente, permite descartar una enfermedad. |
| **Contradicción** | Dos hallazgos que hablan del mismo tema pero dicen cosas distintas. |
| **Probabilidad** | Qué tan probable es una enfermedad con lo descubierto: alta, media o baja. |
| **Contraindicación** | Condición del paciente por la que un medicamento no debe usarse. |
| **Interacción** | Efecto no deseado al combinar dos medicamentos. |
| **Principio activo** | Sustancia que hace efecto en un medicamento. |
| **Signo de alarma** | Hallazgo que obliga a referir al paciente a un médico. |
