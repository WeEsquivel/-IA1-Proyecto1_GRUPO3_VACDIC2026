# Manual técnico: Logic Detective, Diagnóstico y Farmacia
 
| | |
|---|---|
| **Curso** | Laboratorio de Inteligencia Artificial 1, Escuela de Vacaciones Diciembre 2026 |
| **Universidad** | Universidad de San Carlos de Guatemala, Facultad de Ingeniería |
| **Grupo** | Grupo #3 |
| **Tutor** | JorgeBa3 |
| **Repositorio** | https://github.com/WeEsquivel/-IA1-Proyecto1_GRUPO3_VACDIC2026 |
| **Tablero (GitHub Project)** | https://github.com/users/WeEsquivel/projects/1 |
| **Versión del documento** | 12/12/2026 |
 
> **Aviso.** El sistema tiene fines exclusivamente académicos. No sustituye el criterio de un profesional de la salud y no debe usarse con pacientes reales.
 
---
 
## Contenido
 
1. [Introducción](#1-introducción)
2. [Equipo y roles](#2-equipo-y-roles)
3. [Arquitectura del sistema](#3-arquitectura-del-sistema)
4. [Estructura del repositorio](#4-estructura-del-repositorio)
5. [Tecnologías y versiones](#5-tecnologías-y-versiones)
6. [Guía de instalación](#6-guía-de-instalación)
7. [Base de conocimiento en Prolog](#7-base-de-conocimiento-en-prolog)
8. [Motor de inferencia: reglas y predicados](#8-motor-de-inferencia-reglas-y-predicados)
9. [Los tres casos clínicos](#9-los-tres-casos-clínicos)
10. [Catálogo de medicamentos](#10-catálogo-de-medicamentos)
11. [Integración Python y Prolog](#11-integración-python-y-prolog)
12. [API REST y rutas web](#12-api-rest-y-rutas-web)
13. [Flujo de la consulta](#13-flujo-de-la-consulta)
14. [Módulo administrativo](#14-módulo-administrativo)
15. [Bitácora de consulta](#15-bitácora-de-consulta)
16. [Pruebas automatizadas](#16-pruebas-automatizadas)
17. [CI/CD y flujo de trabajo en GitHub](#17-cicd-y-flujo-de-trabajo-en-github)
18. [Contenedorización y despliegue en la nube](#18-contenedorización-y-despliegue-en-la-nube)
19. [Gestión del proyecto: milestones y tablero kanban](#19-gestión-del-proyecto-milestones-y-tablero-kanban)
20. [Fuentes médicas consultadas](#20-fuentes-médicas-consultadas)
21. [Cumplimiento del enunciado](#21-cumplimiento-del-enunciado)
22. [Limitaciones conocidas](#22-limitaciones-conocidas)
23. [Solución de problemas](#23-solución-de-problemas)
24. [Documentos relacionados](#24-documentos-relacionados)
 
---
 
## 1. Introducción
 
### 1.1 Propósito
 
Logic Detective es un **sistema experto de diagnóstico y farmacia** basado en lógica simbólica. El usuario asume el papel de un médico investigador: interroga al paciente, examina síntomas, solicita pruebas y detecta contradicciones. Con lo que va descubriendo, un motor de reglas en **Prolog** calcula qué enfermedades son compatibles, cuáles se descartan, cuál es el diagnóstico más probable y qué medicamentos son seguros para ese paciente, explicando cada conclusión con las reglas que la sustentan.
 
### 1.2 Principio de diseño
 
> **Toda deducción clínica se hace en Prolog.** Python solo carga los archivos, lanza consultas, convierte el resultado a JSON y lo presenta. No existe ningún diagnóstico programado con `if` en Python.
 
Este principio es un requisito del enunciado y se refleja en todo el código: los módulos de `app/` solo construyen metas de Prolog (por ejemplo `diagnostico_probable(caso1, E)`) y dan formato a las respuestas.
 
### 1.3 Objetivo y alcance
 
Según el enunciado, el sistema debe incluir como mínimo:
 
| Requisito | Meta del enunciado | Estado |
|---|---|---|
| Casos clínicos | 3 | 3 (`caso1`, `caso2`, `caso3`) |
| Enfermedades candidatas por caso | 4 | 4 |
| Evidencias por caso | 10 | 10 |
| Antecedentes por caso | 5 | 5 |
| Declaraciones por caso | 5 | 5 |
| Reglas de inferencia por caso | 10 | 10 (R1 a R10) |
| Medicamentos en el catálogo | 15 | 15 |
| Exactitud en las consultas evaluadas | ≥ 80 % | ver [sección 16](#16-pruebas-automatizadas) |
 
---
 
## 2. Equipo y roles
 
| Rol | Integrante | GitHub | Responsabilidad |
|---|---|---|---|
| Product Owner (capitán) | Sebastián Gómez Lavarreda | @sebastian201602929 | Visión, backlog, milestones, coordinación, informe de participación y presentación |
| Ingeniero(a) de conocimiento | Ángel Enrique Alvarado Ruíz | @alvarado-angel | Investigación médica, casos clínicos, catálogo, hechos y reglas en Prolog |
| Desarrollador(a) de aplicación | César Augusto Francisco Vicente | @CessarFr | Interfaz, API en Python, integración con PySwip, bitácora e informe final |
| DevOps y QA | Wylson Enrique Esquivel Cuy | @WeEsquivel | Docker, GitHub Actions, protección de `main`, despliegue y pruebas |
 
Todos los integrantes programan y revisan pull requests de sus compañeros. El detalle de actividades y el porcentaje de participación están en [`informe_participacion.md`](informe_participacion.md) (22 %, 22 %, 28 % y 28 %, suma 100 %).
 
---
 
## 3. Arquitectura del sistema
 
### 3.1 Vista general
 
```mermaid
flowchart LR
    N[Navegador] -->|HTTP| F
    subgraph VM[Máquina virtual en AWS]
      subgraph C[Contenedor Docker: logic-detective]
        F[FastAPI + Jinja2<br/>app/main.py] --> S[Servicio de integración<br/>app/motor.py · PySwip]
        S --> P[SWI-Prolog]
        P --> K[(Base de conocimiento<br/>prolog/*.pl)]
        A[Módulo administrativo] -->|reescribe y recarga| K
      end
    end
```
 
Las imágenes oficiales de los diagramas están en `docs/Imgs/Diagramas/`:
 
![Arquitectura del sistema](Imgs/Diagramas/arquitectura.png)
 
![Flujo de la consulta](Imgs/Diagramas/flujo-consulta.png)
 
### 3.2 Componentes
 
| Componente | Archivos | Función |
|---|---|---|
| **Motor de inferencia** | `prolog/reglas.pl`, `prolog/contradicciones.pl` | Reglas generales que sirven a los 3 casos |
| **Base de conocimiento** | `prolog/caso1.pl`, `caso2.pl`, `caso3.pl`, `medicamentos.pl` | Hechos de cada caso y catálogo farmacológico |
| **Integración** | `app/motor.py`, `app/prolog_io.py` | Carga de archivos, ejecución de consultas, escritura segura de `.pl` |
| **API y vistas** | `app/main.py`, `api.py`, `consulta.py`, `analisis.py` | Rutas REST y páginas HTML |
| **Módulo administrativo** | `app/administracion.py`, `administracion_casos.py`, `catalogo.py`, `casos.py` | CRUD de medicamentos y casos, visor de conocimiento |
| **Bitácora** | `app/bitacora.py` | Registro de acciones del usuario (middleware ASGI) |
| **Interfaz** | `app/templates/`, `app/static/` | Plantillas Jinja2, CSS y JavaScript |
| **Infraestructura** | `Dockerfile`, `docker-compose.yml`, `despliegue/` | Contenedor y despliegue en VM |
 
### 3.3 Estado compartido
 
Existe **una sola instancia de SWI-Prolog por proceso**, creada al arrancar la aplicación (`lifespan` de FastAPI en `app/main.py`) y guardada en `app.state.motor`. Esto tiene tres consecuencias de diseño:
 
- Las consultas se serializan con un cerrojo (`threading.Lock`) dentro de `Motor.consultar`, porque la instancia de Prolog no es segura entre hilos.
- Lo que el usuario ha descubierto vive en el hecho dinámico `descubierto/2` dentro de esa instancia. Es un estado **global por caso**, no por usuario ni por sesión.
- La bitácora también se guarda en memoria y se borra al reiniciar el caso.
 
---
 
## 4. Estructura del repositorio
 
```
Proyecto_1/
├── app/                      # API y interfaz web en Python
│   ├── main.py               # Aplicación FastAPI, ciclo de vida y /salud
│   ├── motor.py              # Clase Motor (PySwip)
│   ├── prolog_io.py          # Escritura segura de archivos .pl
│   ├── api.py                # Rutas /api/casos/{caso}/...
│   ├── consulta.py           # Páginas y rutas del módulo de consulta
│   ├── analisis.py           # Criterios, contradicciones, probabilidad, pista
│   ├── bitacora.py           # Bitácora y middleware
│   ├── administracion.py     # Admin: medicamentos y visor de conocimiento
│   ├── administracion_casos.py  # Admin: casos clínicos
│   ├── catalogo.py           # Edición línea por línea de medicamentos.pl
│   ├── casos.py              # Modelos y escritura de caso*.pl
│   ├── poc_pyswip.py         # Prueba de concepto inicial
│   ├── requirements.txt
│   ├── static/               # CSS y JS
│   └── templates/            # HTML (Jinja2)
├── prolog/                   # Base de conocimiento
│   ├── reglas.pl             # Motor general
│   ├── contradicciones.pl    # Regla R8
│   ├── medicamentos.pl       # Catálogo
│   ├── caso1.pl  caso2.pl  caso3.pl
│   └── prueba.pl             # Base mínima de la prueba de concepto
├── tests/                    # pytest y plunit
├── despliegue/               # desplegar.sh y cloud-init.yaml
├── docs/                     # Manuales, diagramas, contrato, casos, informes
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
├── requirements-dev.txt
└── README.md
```
 
---
 
## 5. Tecnologías y versiones
 
| Tecnología | Versión | Uso |
|---|---|---|
| Python | 3.12 o superior | Backend |
| FastAPI | 0.136.0 | API REST y rutas HTML |
| Uvicorn | 0.44.0 | Servidor ASGI |
| Jinja2 | 3.1.6 | Plantillas HTML |
| PySwip | 0.3.3 | Puente Python–Prolog |
| SWI-Prolog | 9.2.9 (contenedor) · 11.0.1 (Windows, desarrollo) | Motor de inferencia |
| pytest | 8.3.4 | Pruebas |
| httpx | 0.28.1 | Cliente de pruebas de la API |
| plunit | incluido en SWI-Prolog | Pruebas unitarias de reglas |
| Docker y Docker Compose | cualquier versión reciente | Contenedorización |
| GitHub Actions | n/a | Integración continua |
| AWS EC2 (Ubuntu 22.04 o 24.04) | n/a | Despliegue |
 
Dependencias de ejecución (`app/requirements.txt`): `fastapi`, `uvicorn`, `jinja2`, `pyswip`. Dependencias solo de pruebas (`requirements-dev.txt`): `pytest`, `httpx`.
 
---
 
## 6. Guía de instalación
 
### 6.1 Opción A: Docker (recomendada)
 
Solo requiere Docker con Docker Compose. No hace falta instalar Python ni SWI-Prolog.
 
```bash
git clone https://github.com/WeEsquivel/-IA1-Proyecto1_GRUPO3_VACDIC2026.git
cd -IA1-Proyecto1_GRUPO3_VACDIC2026/Proyecto_1
docker compose up --build
```
 
La aplicación queda en http://localhost:8000.
 
| Dirección | Contenido |
|---|---|
| `http://localhost:8000/` | Pantalla de inicio |
| `http://localhost:8000/salud` | Comprobación de estado (`{"estado": "ok"}`) |
| `http://localhost:8000/docs` | Documentación interactiva de la API (Swagger de FastAPI) |
 
| Acción | Comando |
|---|---|
| Levantar en segundo plano | `docker compose up -d --build` |
| Ver registros | `docker compose logs -f` |
| Ver estado (`healthy` cuando está lista) | `docker compose ps` |
| Detener y quitar el contenedor | `docker compose down` |
| Reconstruir tras cambiar código o reglas | `docker compose up --build` |
 
Para usar otro puerto, `docker-compose.yml` lee la variable `PUERTO` (por defecto 8000):
 
```bash
PUERTO=8080 docker compose up --build
```
 
### 6.2 Opción B: ejecución local
 
Requisitos: Python 3.12+ y SWI-Prolog de **64 bits** con la misma arquitectura que Python.
 
**Windows**
 
1. Instalar SWI-Prolog 64 bits desde https://www.swi-prolog.org/Download.html y marcar la opción de agregarlo al `PATH`.
2. Verificar con `swipl --version`.
3. Crear el entorno e instalar dependencias:
 
```powershell
cd Proyecto_1
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r app/requirements.txt -r requirements-dev.txt
uvicorn app.main:app --reload
```
 
Si PowerShell bloquea la activación: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
 
**Linux (Debian o Ubuntu)**
 
```bash
sudo apt-get install -y swi-prolog-nox python3-venv
cd Proyecto_1
python3 -m venv .venv
source .venv/bin/activate
pip install -r app/requirements.txt -r requirements-dev.txt
uvicorn app.main:app --reload
```
 
La aplicación queda en http://127.0.0.1:8000.
 
### 6.3 Verificar la integración con PySwip
 
```bash
python app/poc_pyswip.py
```
 
Salida esperada:
 
```
Candidatas: ['dengue', 'influenza', 'covid19', 'faringitis']
Mejor: dengue
```
 
Más detalles de las versiones probadas en [`pyswip.md`](pyswip.md).
 
---
 
## 7. Base de conocimiento en Prolog
 
### 7.1 Archivos
 
| Archivo | Contenido |
|---|---|
| `reglas.pl` | Motor general: estado descubierto, compatibilidad, criterios mínimos, puntaje, ranking, evaluación farmacológica, alarmas, explicaciones y pistas |
| `contradicciones.pl` | Regla R8 (`contradiccion/3`, `contraria/5`). Se incluye desde `reglas.pl` |
| `medicamentos.pl` | 15 medicamentos con indicaciones, contraindicaciones, interacciones, dosis, alternativas y medicamentos que requieren valoración médica |
| `caso1.pl`, `caso2.pl`, `caso3.pl` | Hechos de cada caso clínico |
| `prueba.pl` | Base mínima de la prueba de concepto (no interviene en la aplicación) |
 
Todos los archivos declaran `:- encoding(utf8).`. Sin esa directiva los acentos se corrompen en contenedores con `LANG=C`.
 
### 7.2 Hechos que define cada caso
 
| Hecho | Qué guarda |
|---|---|
| `caso(Caso, Nombre, Motivo)` | Datos generales |
| `paciente(Caso, Nombre, Edad, PesoKg, Embarazo, Alergias, Cronicas, MedsActuales)` | `Embarazo` es `si` o `no`; los tres últimos son listas |
| `enfermedad(Caso, Enf, Nombre)` | Las 4 enfermedades candidatas |
| `evidencia(Caso, Id, Tipo, Tema, Valor, Texto)` | `Tipo` es `sintoma`, `signo` o `prueba` |
| `antecedente(Caso, Id, Tema, Valor, Texto)` | Factores de riesgo |
| `declaracion(Caso, Id, Quien, Tema, Valor, Texto)` | `Quien` es `paciente` o `familiar` |
| `criterio(Caso, Enf, Id)` | El hallazgo apoya a la enfermedad |
| `exclusion(Caso, Enf, Id)` | El hallazgo descarta a la enfermedad |
| `minimos(Caso, Enf, Obligatorios, Alternativos, N)` | Criterios mínimos de diagnóstico |
| `evolucion(Caso, Enf, MinDias, MaxDias)` | Rango de duración compatible |
| `inicio(Caso, Id, Dia)` | Día de aparición, para la línea temporal |
| `no_concluyente(Caso, Enf, Id, Texto)` | Hallazgo que no basta para descartar |
| `sintoma_alarma(Caso, Id)`, `umbral_alarma/3`, `alarma_con/3` | Síntomas de alarma |
| `asociada(Caso, Enf, Otra)` | Complicación o enfermedad asociada |
 
Los hechos que se reparten en varios archivos se declaran `multifile` desde Python al crear el motor (lista `HECHOS` de `app/motor.py`).
 
### 7.3 Tema y valor: la base de las contradicciones
 
Cada evidencia, antecedente y declaración guarda un **tema** y un **valor**. Dos elementos del mismo caso que hablan del mismo tema con valores distintos están en conflicto, y Prolog lo detecta por unificación.
 
```prolog
evidencia(caso1, e5, signo, erupcion, si, "Erupción en tronco y brazos desde el día 3").
declaracion(caso1, d2, paciente, erupcion, no, "No me ha salido ninguna erupción en la piel.").
```
 
Reglas de modelado: cada tema admite un solo valor posible (`erupcion`, `fiebre`, `uso_medicamento`, `duracion_dias`) y los valores son `si`, `no`, un número o un átomo como `ibuprofeno` o `ninguno`.
 
### 7.4 Información que se descubre progresivamente
 
El usuario no recibe todo el caso al inicio. Lo ya revelado se guarda en un hecho dinámico:
 
```prolog
:- dynamic descubierto/2.
 
revelar(Caso, Id) :- descubierto(Caso, Id), !.
revelar(Caso, Id) :- assertz(descubierto(Caso, Id)).
reiniciar(Caso)   :- retractall(descubierto(Caso, _)).
```
 
La compatibilidad, la probabilidad, las contradicciones y el diagnóstico se calculan **solo con lo ya descubierto**. Mientras no se revele nada, las consultas devuelven listas vacías.
 
---
 
## 8. Motor de inferencia: reglas y predicados
 
### 8.1 Las diez reglas de inferencia (R1 a R10)
 
Cada caso las instancia con sus propios hechos. Las definiciones generales están en `reglas.pl` y `contradicciones.pl`.
 
| Regla | Predicado | Qué infiere |
|---|---|---|
| **R1** | `compatible_sintomas/2` | Enfermedad compatible con los síntomas: al menos 3 síntomas o signos presentes que la apoyan |
| **R2** | `compatible_antecedentes/2` | Compatible con antecedentes: al menos 2 antecedentes presentes que la apoyan |
| **R3** | `compatible_evolucion/2` | Compatible con la evolución: la duración observada cae en el rango de `evolucion/4` |
| **R4** | `cumple_minimos/2` | Criterios mínimos: todos los obligatorios presentes y al menos N alternativos |
| **R5, R6** | `excluida/3` | Diagnóstico descartado: todos sus hallazgos de exclusión están descubiertos y ausentes |
| **R7** | `no_descartable/2` | Diagnóstico que no puede descartarse (compatible o con hallazgo no concluyente) |
| **R8** | `contradiccion/3` | Declaración que contradice otra declaración, una evidencia o un antecedente |
| **R9** | `alarma/2`, `referir_medico/2` | Síntoma de alarma que obliga a referir al paciente |
| **R10** | `med_seguro/2`, `med_descartado/3`, `alternativa/3` | Seguridad del tratamiento según alergia, embarazo, edad, enfermedad crónica, diagnóstico e interacción |
 
### 8.2 Predicados que consulta Python (contrato)
 
Este es el contrato entre Prolog y Python, definido en [`contrato.md`](contrato.md).
 
| Predicado | Qué devuelve |
|---|---|
| `candidata(Caso, Enf)` | Enfermedades candidatas |
| `compatible(Caso, Enf, Evidencias)` | Enfermedad compatible y los hallazgos que la apoyan |
| `cumple_minimos(Caso, Enf)` | Éxito si cumple los criterios mínimos |
| `excluida(Caso, Enf, Motivo)` | Enfermedad descartada y su motivo |
| `no_descartable(Caso, Enf)` | Diagnósticos que no pueden descartarse |
| `alarma(Caso, Id)` | Hallazgos de alarma presentes |
| `referir_medico(Caso, Motivo)` | Éxito si hay que referir al médico, con el motivo |
| `contradiccion(Caso, A, B)` | Las dos partes en conflicto (`A` siempre es una declaración) |
| `probabilidad(Caso, Enf, Nivel)` | `alta`, `media` o `baja` |
| `diagnostico_probable(Caso, Enf)` | La enfermedad más probable |
| `complicacion(Caso, Enf, Otra)` | Enfermedades asociadas |
| `med_seguro(Caso, Med)` | Medicamentos seguros para el paciente |
| `med_descartado(Caso, Med, Motivo)` | Medicamento descartado y por qué |
| `alternativa(Caso, Descartado, Alterno)` | Otro principio activo, o `referir_medico` |
| `explicacion(Caso, Conclusion, Reglas)` | Reglas que llevaron a la conclusión |
| `pista(Caso, Texto)` | Pista según lo ya descubierto |
| `revelar(Caso, Id)` / `reiniciar(Caso)` | Marcar un hallazgo como descubierto / limpiar el caso |
 
### 8.3 Cómo se calcula el diagnóstico más probable
 
1. **Puntaje.** `puntaje/3` cuenta cuántos criterios de la enfermedad (`criterio/3`) ya fueron descubiertos.
2. **Ranking.** `ranking/2` incluye las enfermedades candidatas, compatibles por al menos una vía (R1, R2 o R3) y no excluidas. Las ordena de mayor a menor puntaje con `sort(0, @>=, ...)`. En caso de empate gana la que aparece primero en `enfermedad/3`.
3. **Diagnóstico.** `diagnostico_probable/2` toma la primera del ranking y usa un corte (`!`) para no retroceder a las inferiores.
4. **Nivel de probabilidad** (`probabilidad/3`, solo si ya se descubrió algo):
 
| Nivel | Condición |
|---|---|
| `baja` | Está excluida, o no es compatible |
| `alta` | Es el diagnóstico más probable **y** cumple los criterios mínimos |
| `media` | Es compatible pero no cumple lo anterior |
 
### 8.4 Cómo se decide la seguridad de un medicamento
 
`med_candidato/2` toma los medicamentos indicados (`indicado/2`) para el diagnóstico probable, sin duplicados (`setof/3`). Un candidato queda **descartado** si existe al menos una `razon_descarte/3`, y **seguro** si no existe ninguna (negación por fallo).
 
| Origen de la razón | Ejemplo de motivo generado |
|---|---|
| `alergia(Sustancia)` o sustancia plana en la lista de alergias | "Alergia a penicilina" |
| `embarazo` | "Contraindicado en el embarazo" |
| `edad_menor(Limite)` | "No recomendado en menores de N años" |
| `cronica(Enfermedad)` o enfermedad plana en la lista de crónicas | "Contraindicado con hipertension arterial" |
| `diagnostico(Enf)` o enfermedad igual al diagnóstico probable | "Contraindicado en Dengue" |
| Interacción con un medicamento que el paciente ya toma | "Interacción con enalapril" |
| `requiere_medico(Med)` | "Requiere valoración médica" |
 
Si un medicamento descartado tiene `alternativa_de/2` y esa alternativa es segura, `alternativa/3` la devuelve; si no, devuelve `referir_medico`. Cuando ningún candidato es seguro, `referir_medico/2` se activa con "No hay un medicamento seguro para este diagnóstico".
 
### 8.5 Conceptos de Prolog demostrados
 
| Concepto | Dónde se usa |
|---|---|
| **Hechos** | `caso*.pl`, `medicamentos.pl` |
| **Reglas y consultas** | `compatible/3`, `excluida/3`, `med_seguro/2` |
| **Variables y unificación** | `contradiccion/3` unifica el `Tema` entre dos hallazgos; `razon_contra/3` unifica términos como `alergia(S)` o `edad_menor(L)` |
| **Predicados** | Más de 40 predicados entre `reglas.pl` y `contradicciones.pl` |
| **Listas** | `paciente/8` (alergias, crónicas, actuales), `minimos/5`, `findall/3`, `setof/3`, `member/2`, `memberchk/2`, `sort/4` |
| **Recursividad** | `contar_criterios/3`, `todos_presentes/2`, `contar_descubiertos/3`, `todos_ausentes/2` (caso base `[]` y paso `[Id\|Resto]`) |
| **Negación** | `\+` en `presente/2`, `med_seguro/2`, `ranking/2`, `todos_ausentes/2`, `referir_medico/2`, `pista/2` |
| **Cortes** | `revelar/2`, `duracion_observada/2`, `diagnostico_probable/2`; además `once/1` y el condicional suave `*->` en `alternativa/3` |
 
### 8.6 Explicación de las conclusiones
 
`explicacion(Caso, Conclusion, Reglas)` devuelve una lista de términos `regla(Nombre, Texto)`. Las conclusiones explicables son `diagnostico(Enf)`, `descartada(Enf)`, `contradiccion(A, B)`, `medicamento_seguro(Med)` y `medicamento_descartado(Med)`.
 
```json
{
  "conclusion": "diagnostico(dengue)",
  "reglas": [
    {"nombre": "compatibilidad_sintomas", "texto": "Cumple fiebre, dolor retroocular y dolor muscular"},
    {"nombre": "criterios_minimos", "texto": "Fiebre, 2 síntomas más y exposición a zancudos"},
    {"nombre": "exclusion", "texto": "Ningún criterio de exclusión se cumple"}
  ]
}
```
 
Las reglas **no se editan desde la web**: viven en `prolog/reglas.pl` y se modifican por pull request.
 
---
 
## 9. Los tres casos clínicos
 
### 9.1 Caso 1: fiebre y dolor de cuerpo (`caso1.pl`)
 
| Dato | Valor |
|---|---|
| Paciente | Ana López, 32 años, 62 kg, sin embarazo, sin alergias, sin crónicas, sin medicamentos |
| Candidatas | dengue, influenza, covid19, faringitis |
| Diagnóstico esperado | **dengue** |
| Contradicciones | `d2` (niega erupción) contra `e5`; `d3` (niega medicamentos) contra `d4` (tomó ibuprofeno) |
| Descartadas | faringitis (sin exudado ni ganglios), influenza (antígeno negativo y sin tos) |
| No descartable | covid19 (un antígeno rápido negativo no basta) |
| Alarma | Plaquetas en 95 000 (menor que 100 000) con fiebre: referir al médico |
| Medicamentos | Descarta ibuprofeno, naproxeno y ácido acetilsalicílico (AINE); seguros: paracetamol y suero oral |
 
### 9.2 Caso 2: malestar digestivo (`caso2.pl`)
 
| Dato | Valor |
|---|---|
| Paciente | Marta Ruiz, 24 años, 58 kg, **embarazo de 10 semanas**, toma ácido fólico |
| Candidatas | intoxicación alimentaria, gastroenteritis viral, amebiasis, gastritis |
| Diagnóstico esperado | **intoxicación alimentaria** |
| Contradicciones | `d2` contra `d5` (comió o no fuera de casa); `d3` (niega fiebre) contra `e4` |
| Descartadas | amebiasis (sin trofozoítos, sangre ni moco, viaje) y gastritis (sin AINE ni ardor) |
| No descartable | gastroenteritis viral (rotavirus negativo no descarta otros virus) |
| Alarma | Deshidratación con vómitos repetidos en embarazada: referir al médico |
| Medicamentos | Descarta ibuprofeno, naproxeno y loperamida por embarazo; seguros: suero oral y paracetamol |
 
### 9.3 Caso 3: problema respiratorio (`caso3.pl`)
 
| Dato | Valor |
|---|---|
| Paciente | Roberto Castillo, 35 años, 78 kg, **alergia a penicilina**, hipertensión arterial, toma enalapril |
| Candidatas | sinusitis, resfriado común, rinitis alérgica, bronquitis |
| Diagnóstico esperado | **sinusitis** |
| Contradicciones | `d1` contra `d2` (12 contra 3 días); `d3` contra `e5` (fiebre); `d4` contra `a3` (alergia) |
| Descartadas | rinitis alérgica (sin estornudos ni picazón) y bronquitis (pulmones limpios) |
| No descartable | resfriado común (la sinusitis suele iniciar como cuadro viral) |
| Alarma | Sin signos de alarma al inicio |
| Medicamentos | Descarta amoxicilina (alergia; su alternativa azitromicina requiere valoración médica, por lo que se refiere), ibuprofeno (interacción con enalapril) y pseudoefedrina (hipertensión e interacción); seguro: paracetamol |
 
El detalle completo de evidencias (`e1` a `e10`), antecedentes (`a1` a `a5`) y declaraciones (`d1` a `d5`) de cada caso está en [`casos.md`](casos.md) y en [`base_conocimiento.md`](base_conocimiento.md).
 
---
 
## 10. Catálogo de medicamentos
 
`medicamento(Id, Principio, Indicaciones, Contraindicaciones, Interacciones, Dosis)`, con hechos auxiliares `indicado/2`, `alternativa_de/2` y `requiere_medico/1`.
 
Los 15 medicamentos del catálogo son:
 
| Grupo | Medicamentos |
|---|---|
| Analgésicos y antipiréticos | paracetamol |
| AINE | ibuprofeno, naproxeno, ácido acetilsalicílico |
| Antibióticos | amoxicilina, azitromicina, metronidazol |
| Antialérgicos | loratadina, cetirizina |
| Respiratorios | pseudoefedrina, dextrometorfano |
| Digestivos | omeprazol, hidróxido de aluminio y magnesio, loperamida |
| Hidratación | suero de rehidratación oral |
 
En las contraindicaciones se mezclan términos compuestos (`alergia(Sustancia)`, `edad_menor(Anios)`, `cronica(Enfermedad)`, `diagnostico(Enfermedad)`) y átomos planos (`embarazo`, `dengue`, `penicilina`). En interacciones va la lista de medicamentos que el paciente no debe tomar a la vez.
 
El catálogo se administra desde la web (ver [sección 14](#14-módulo-administrativo)). Cada hecho `medicamento/6`, `indicado/2`, `alternativa_de/2` y `requiere_medico/1` debe estar **en una sola línea** del archivo, porque `catalogo.py` lo edita línea por línea.
 
---
 
## 11. Integración Python y Prolog
 
### 11.1 Clase `Motor` (`app/motor.py`)
 
| Método | Función |
|---|---|
| `__init__` | Crea la instancia de `Prolog` y declara `multifile` para los hechos compartidos entre archivos |
| `cargar()` | Hace `consult` de `reglas.pl`, `medicamentos.pl` y todos los `caso*.pl` (en orden alfabético). Devuelve la lista de archivos cargados |
| `consultar(meta)` | Ejecuta una meta bajo el cerrojo y devuelve una lista de diccionarios (una fila por solución). Lanza `ErrorMotor` si Prolog falla |
 
La función `a_json` convierte los valores de Prolog: átomos y cadenas a texto, listas a arreglos y cualquier otro término a su representación en texto (`f(a, b)` pasa a `"f(a, b)"`). Si una consulta no tiene soluciones, el resultado es una lista vacía.
 
### 11.2 Seguridad al construir consultas
 
Como las metas de Prolog se construyen como texto, hay tres barreras contra la inyección de código:
 
1. **Rutas HTTP validadas con expresiones regulares.** `CASO = ^caso[0-9]+$` y `ID = ^[a-z][a-z0-9_]*$`. Valores como `e1);halt(` se rechazan con 422 antes de llegar a Prolog.
2. **Validación al escribir archivos `.pl`** (`prolog_io.py`): `atomo()` exige `^[a-z][a-z0-9_]{0,59}$`, `cadena()` escapa `\` y `"` y rechaza caracteres de control, saltos de línea y separadores Unicode de línea.
3. **Esquemas Pydantic** en los endpoints de administración.
 
### 11.3 Escritura atómica de la base de conocimiento (`prolog_io.py`)
 
Cuando el administrador crea o edita algo, `escribir_y_recargar` sigue estos pasos bajo un cerrojo global de archivos (`CERROJO_ARCHIVOS`):
 
1. Guarda el texto nuevo en un archivo temporal `.tmp`.
2. Comprueba que sea Prolog válido leyéndolo con `read_term/3`.
3. Reemplaza el original con `os.replace`.
4. Recarga con `consult/1`. Si falla, **restaura el archivo anterior** y lo vuelve a cargar.
 
`crear_y_cargar` hace lo mismo para archivos nuevos y, si algo falla, no deja nada escrito.
 
---
 
## 12. API REST y rutas web
 
La documentación interactiva se genera automáticamente en `/docs`. Los errores del motor responden **503**; un caso o hallazgo con formato inválido responde **422**; un caso inexistente responde **404**.
 
### 12.1 Páginas HTML
 
| Ruta | Plantilla | Función |
|---|---|---|
| `GET /` | `inicio.html` | Inicio |
| `GET /consulta` | `consulta.html` | Lista de casos |
| `GET /consulta/{caso}` | `caso.html` | Sala de consulta |
| `GET /medicamentos` | `medicamentos.html` | Archivo farmacológico |
| `GET /administracion` | `administracion.html` | Módulo administrativo |
| `GET /salud` | (JSON) | Comprobación de estado |
 
### 12.2 Módulo de consulta
 
| Método y ruta | Predicados de Prolog | Descripción |
|---|---|---|
| `GET /api/casos` | `caso/3`, `descubierto/2` | Lista de casos con estado (`sin_iniciar` o `en_investigacion`) |
| `GET /api/casos/{caso}` | `caso/3`, `paciente/8`, `candidata/2` | Motivo, datos del paciente y candidatas |
| `GET /api/casos/{caso}/enfermedades` | `candidata/2`, `compatible/3` | Candidatas y compatibles |
| `GET /api/casos/{caso}/interrogatorio` | `declaracion/6`, `antecedente/5`, `descubierto/2` | Lo revelado y cuánto queda pendiente |
| `POST /api/casos/{caso}/interrogar/{tipo}` | `revelar/2` | Revela la siguiente declaración (`paciente`, `familiar`) o antecedente (`antecedentes`) |
| `GET /api/casos/{caso}/examen` | `evidencia/6` | Hallazgos de examen y pruebas, revelados y pendientes |
| `POST /api/casos/{caso}/examinar/{tipo}` | `revelar/2` | Revela un síntoma o signo (`examen`) o una prueba (`pruebas`) |
| `GET /api/casos/{caso}/linea-temporal` | `inicio/3` | Línea temporal de los síntomas |
| `GET /api/casos/{caso}/evidencias` | `evidencia/6`, `descubierto/2` | Evidencias descubiertas |
| `POST /api/casos/{caso}/revelar/{hallazgo}` | `revelar/2` | Revela un hallazgo concreto |
| `POST /api/casos/{caso}/reiniciar` | `reiniciar/1` | Olvida lo descubierto |
| `GET /api/casos/{caso}/contradicciones` | `contradiccion/3` | Contradicciones detectadas |
| `GET /api/casos/{caso}/diagnostico` | `diagnostico_probable/2`, `probabilidad/3` | Diagnóstico y probabilidades |
| `GET /api/casos/{caso}/medicamentos` | `med_seguro/2`, `med_descartado/3`, `alternativa/3` | Seguros, descartados y alternativas |
| `POST /api/casos/{caso}/diagnosticar` | `candidata/2`, `diagnostico_probable/2` | Cuerpo `{"enfermedad": "dengue"}`; responde si coincide con el sistema |
| `GET /api/casos/{caso}/resultado` | varios, más `explicacion/3` | Informe final: diagnóstico, reglas, probabilidades, tratamiento, descartados y referencia al médico |
 
### 12.3 Análisis del caso (`/api/casos/{caso}/analisis`)
 
| Ruta | Descripción |
|---|---|
| `GET /criterios` | Por cada candidata: compatibilidad, criterios mínimos, exclusión, no descartable y hallazgos que la apoyan |
| `GET /contradicciones` | Contradicciones con el texto de cada parte |
| `GET /probabilidad` | Nivel de probabilidad por enfermedad |
| `GET /pista` | Una pista según lo ya descubierto (`pista/2`) |
 
### 12.4 Bitácora
 
| Ruta | Descripción |
|---|---|
| `GET /api/casos/{caso}/bitacora` | Devuelve `{caso, total, entradas}` |
 
### 12.5 Administración
 
| Ruta | Descripción |
|---|---|
| `GET /api/admin/medicamentos` | Lista de medicamentos |
| `POST /api/admin/medicamentos` | Crea (201) |
| `PUT /api/admin/medicamentos/{id}` | Actualiza |
| `DELETE /api/admin/medicamentos/{id}` | Elimina |
| `GET /api/admin/conocimiento` | Archivos cargados y total de hechos por predicado |
| `GET /api/admin/conocimiento/hechos/{predicado}` | Filas de un predicado |
| `GET /api/admin/conocimiento/reglas` | Contenido de `reglas.pl` (solo lectura) |
| `GET /api/admin/casos` | Lista de casos |
| `GET /api/admin/casos/{caso}` | Detalle completo de un caso |
| `POST /api/admin/casos` | Crea un caso (201) |
| `PUT /api/admin/casos/{caso}` | Actualiza un caso |
 
---
 
## 13. Flujo de la consulta
 
```mermaid
flowchart TD
    A[Inicio: elegir caso] --> B[Leer motivo y datos del paciente]
    B --> C{¿Información suficiente?}
    C -- No --> D[Interrogar paciente / familiar / antecedentes]
    D --> E[Examinar síntomas y solicitar pruebas]
    E --> F[Analizar: criterios, contradicciones, probabilidad, pista]
    F --> C
    C -- Sí --> G[Elegir enfermedad candidata]
    G --> H[POST /diagnosticar: Prolog calcula diagnostico_probable]
    H --> I[Informe final: diagnóstico, tratamiento, descartados, reglas]
    I --> J[Reiniciar caso]
```
 
Cada acción que descubre información (`interrogar`, `examinar`) llama a `revelar/2`, lo que amplía el conjunto `descubierto/2`. Todas las consultas de análisis se recalculan sobre ese conjunto.
 
---
 
## 14. Módulo administrativo
 
### 14.1 Casos clínicos (`administracion_casos.py`, `casos.py`)
 
- El administrador crea o edita un caso completo desde el formulario web: paciente, enfermedades, evidencias, antecedentes y declaraciones.
- Los modelos Pydantic (`Paciente`, `Enfermedad`, `Evidencia`, `Antecedente`, `Declaracion`, `CasoEntrada`, `CasoNuevo`) validan los datos.
- `validar_referencias` comprueba que no haya identificadores repetidos y que las referencias entre hechos existan.
- Al guardar se reescriben los bloques del archivo `caso*.pl` correspondiente y se recarga. Un caso nuevo crea un archivo nuevo con el siguiente número.
 
### 14.2 Medicamentos (`administracion.py`, `catalogo.py`)
 
- `Catalogo` edita `medicamentos.pl` **línea por línea**, tocando solo las líneas del medicamento afectado y conservando el formato (incluidos los saltos de línea `\r\n` o `\n`).
- `validar_referencias` evita, por ejemplo, borrar un medicamento que es alternativa de otro.
- Los medicamentos agregados desde la web quedan al final del archivo bajo el comentario `% Agregado desde el módulo administrativo`.
 
### 14.3 Visor de la base de conocimiento
 
Muestra los archivos cargados, el total de hechos por predicado, las filas de cada uno (con límite de filas) y el contenido de `reglas.pl` en solo lectura.
 
### 14.4 Persistencia de los cambios
 
Los cambios hechos desde la pantalla de administración se guardan **dentro del contenedor**. Se pierden al ejecutar `docker compose down` (que elimina el contenedor), y los archivos de `prolog/` del repositorio no se modifican. Para conservarlos habría que montar `prolog/` como volumen o confirmar los archivos en Git.
 
> El módulo administrativo no tiene autenticación en la versión actual (ver [limitaciones](#22-limitaciones-conocidas)).
 
---
 
## 15. Bitácora de consulta
 
`app/bitacora.py` registra **cada acción del usuario** con número, fecha y hora (UTC), categoría y descripción.
 
- Se implementa como un **middleware ASGI** (`RegistroDeAcciones`) que observa las respuestas de las rutas de acción. Si la respuesta fue exitosa (2xx), anota una frase. Así no se modifica cada endpoint.
- Para registrar una acción nueva basta con agregar una fila a la tabla `ACCIONES` con su método, patrón de ruta y manejador.
- Se guarda en memoria, por caso, con un máximo de 500 entradas (`deque`), protegida por un cerrojo.
- Se borra al reiniciar el caso, igual que lo descubierto en Prolog.
- Un fallo al anotar nunca rompe la acción del usuario: se registra en el log y se continúa.
- Se consulta con `GET /api/casos/{caso}/bitacora`.
 
---
 
## 16. Pruebas automatizadas
 
### 16.1 Resumen
 
| Capa | Herramienta | Qué verifica |
|---|---|---|
| Reglas de Prolog | plunit (`tests/prolog/reglas_test.pl`) | 85 pruebas en 5 grupos (`compatibilidad`, `exclusion`, `diagnostico`, `contradicciones`, `medicamentos`) sobre los 3 casos |
| Integración y API | pytest | Motor, rutas, contrato, administración, bitácora, análisis |
| Exactitud del sistema | pytest (`test_validacion.py`) | 13 escenarios con diagnóstico y tratamiento esperados; mínimo 80 % |
 
El último resultado documentado en `base_conocimiento.md` es de **225 pruebas aprobadas, 29 omitidas y 0 fallidas** en 5,28 s. El total cambia cada vez que se agregan pruebas. Las omitidas corresponden a pruebas que necesitan `swipl` directo en el `PATH`.
 
### 16.2 Archivos de prueba
 
| Archivo | Qué verifica |
|---|---|
| `test_motor.py`, `test_prolog.py`, `test_poc.py` | Clase `Motor`, carga UTF-8, aislamiento por caso y prueba de concepto |
| `test_api.py`, `test_api_rutas.py` | `/salud`, rutas de `api.py` con motor simulado, errores 422 y 503, rechazo de valores peligrosos |
| `test_contrato.py` | Existencia y aridad de los 18 predicados del contrato y cantidad de hechos por caso |
| `test_consulta.py`, `test_analisis.py` | Revelación progresiva, criterios, probabilidad y pistas |
| `test_contradicciones.py` | Detección entre declaraciones, evidencias y antecedentes |
| `test_explicacion.py` | Reglas activadas para diagnóstico, descarte, contradicción y medicamentos |
| `test_caso2.py`, `test_caso3.py` | Diagnóstico, exclusiones, alarmas y descarte de medicamentos de cada caso |
| `test_bitacora.py` | Registro de acciones y límite de entradas |
| `test_administracion.py`, `test_administracion_casos.py` | CRUD, prevención de inyección de código Prolog, recarga atómica y restauración |
| `test_validacion.py` + `casos_validacion.py` | Exactitud global: 3 casos reales y 10 variantes clínicas (alergias, hepatopatía, nefropatía, embarazo, interacción con warfarina o enalapril, sin hallazgos) |
| `test_plunit.py` | Ejecuta plunit desde pytest |
 
### 16.3 Cómo ejecutarlas
 
Desde `Proyecto_1/`, con el entorno virtual activado:
 
```bash
pytest                     # todas las pruebas (lo mismo que ejecuta el CI)
pytest -v                  # con el detalle de cada prueba
pytest -rs                 # explica por qué se omitió cada prueba
pytest tests/test_validacion.py -v      # exactitud del sistema
swipl -f none -g ejecutar -t halt tests/prolog/reglas_test.pl   # plunit directo
```
 
Un punto (`.`) es una prueba aprobada, `F` fallida, `E` error de preparación y `s` omitida. El código de salida es 0 solo si todo pasó. El aviso `Failed to stop Prolog threads` al terminar es normal.
 
### 16.4 Pruebas `fixme`
 
Una prueba marcada `fixme(...)` documenta una diferencia conocida entre el motor y `docs/casos.md`; se reporta pero no hace fallar el CI. Hay 3: probabilidad media del resfriado común en el caso 3, metronidazol descartado en el caso 2 y azitromicina como alternativa en el caso 3.
 
### 16.5 Cómo agregar un caso de validación
 
Se suma un diccionario a la lista `CASOS` de `tests/casos_validacion.py` con el caso base (`base`), los datos del paciente que cambian (`paciente`, opcional) y lo esperado (`diagnostico`, `seguros`, `descartados`, `referir`). Lo esperado debe salir del catálogo y de `docs/casos.md`, **no** de copiar lo que responde el motor. Más detalle en [`../tests/README.md`](../tests/README.md).
 
---
 
## 17. CI/CD y flujo de trabajo en GitHub
 
### 17.1 Integración continua
 
Según `tests/README.md`, el flujo está en `.github/workflows/ci.yml` (raíz del repositorio):
 
- Se dispara en cada pull request hacia `main`, en cada push a `main` y manualmente desde la pestaña Actions.
- El job `pruebas` instala SWI-Prolog y Python 3.12, instala dependencias y ejecuta primero plunit y luego `pytest`, dentro de `Proyecto_1/`.
- El resumen del job muestra la tabla de exactitud del sistema (consultas correctas por caso y porcentaje total).

 
### 17.2 Protección de la rama principal
 
`main` tiene reglas de protección: no se permiten push directos; todo cambio entra por pull request con **al menos una aprobación de un integrante distinto del autor** y con el check `pruebas` en verde.
 
### 17.3 Flujo de contribución
 
1. Elegir un issue del tablero y asignárselo.
2. Actualizar `main` y crear una rama con prefijo según el tipo: `prolog/`, `python/`, `devops/`, `docs/` o `fix/` (por ejemplo `prolog/12-reglas-dengue`).
3. Hacer commits descriptivos, en español y en imperativo (por ejemplo "Agrega regla de descarte de dengue por prueba NS1 negativa").
4. Subir la rama y abrir un pull request con `Closes #N` en la descripción.
5. Pedir revisión a otro integrante. Nadie aprueba su propio PR.
6. Integrar cuando esté aprobado y el CI pase. Borrar la rama.
 
Etiquetas de issues: `prolog`, `python`, `devops`, `docs`, `bug`. No se suben contraseñas, tokens ni archivos `.env`.
 
---
 
## 18. Contenedorización y despliegue en la nube
 
### 18.1 Dockerfile
 
| Paso | Detalle |
|---|---|
| Imagen base | `python:3.12-slim` |
| Variables | `PYTHONDONTWRITEBYTECODE=1`, `PYTHONUNBUFFERED=1`, `PIP_NO_CACHE_DIR=1` |
| SWI-Prolog | `apt-get install swi-prolog-nox` (versión 9.2.9 en esa imagen) |
| Dependencias | Se copia primero `app/requirements.txt` para aprovechar la caché de capas |
| Código | Se copian `app/` y `prolog/` |
| Usuario | `detective` (uid 1000), sin privilegios, con permiso de escritura sobre `/srv` porque la administración reescribe los `.pl` |
| Puerto | 8000 |
| Healthcheck | Cada 10 s consulta `/salud` (inicio de gracia de 15 s, 5 reintentos) |
| Comando | `uvicorn app.main:app --host 0.0.0.0 --port 8000` |
 
`.dockerignore` excluye `.venv`, cachés, `tests/`, `docs/`, `.git/`, archivos `.env`, `*.md` y los archivos de Docker.
 
### 18.2 docker-compose.yml
 
```yaml
services:
  app:
    build: .
    image: logic-detective:latest
    container_name: logic-detective
    ports:
      - "${PUERTO:-8000}:8000"
    restart: unless-stopped
```
 
### 18.3 Despliegue en AWS EC2
 
El despliegue está automatizado en `despliegue/desplegar.sh`, pensado para una VM **Ubuntu 22.04 o 24.04**.
 
**Opción 1: script manual (por SSH)**
 
```bash
git clone https://github.com/WeEsquivel/-IA1-Proyecto1_GRUPO3_VACDIC2026.git /opt/logic-detective
sudo bash /opt/logic-detective/Proyecto_1/despliegue/desplegar.sh
```
 
**Opción 2: User data de EC2** (`despliegue/cloud-init.yaml`). Se pega en el campo *User data* al crear la instancia; en el primer arranque instala git, clona el repositorio y ejecuta el script. El registro queda en `/var/log/despliegue.log` y `/var/log/cloud-init-output.log`.
 
> Atención: `cloud-init.yaml` clona la rama `devops/issue-33-Despliegue-en-AWS` (variable `RAMA`). Antes de la entrega final conviene cambiarla a `main` una vez integrada.
 
**Qué hace el script** (es idempotente: puede ejecutarse de nuevo para actualizar):
 
1. Crea 2 GB de swap si la VM tiene menos de 2 GB de RAM (construir la imagen con 1 GB puede agotar la memoria).
2. Instala `docker.io`, `docker-compose-v2`, `git` y `curl` si faltan, y habilita Docker.
3. Clona o actualiza el repositorio en la rama indicada.
4. Escribe `PUERTO` en `.env` para que Compose lo lea.
5. Ejecuta `docker compose up -d --build`.
6. Espera hasta 40 intentos (cada 3 s) a que el contenedor esté `healthy`; si no lo logra, muestra los últimos 40 renglones del log y termina con error.
7. Comprueba `/salud` e imprime la URL pública usando `checkip.amazonaws.com`.
 
| Variable | Por defecto | Descripción |
|---|---|---|
| `RAMA` | `main` | Rama a desplegar |
| `PUERTO` | `80` | Puerto público |
| `DESTINO` | `/opt/logic-detective` | Carpeta de clonación |
| `REPO_URL` | repositorio del grupo | Dirección del repositorio |
 
**Requisitos en AWS**
 
- Instancia EC2 con Ubuntu 22.04 o 24.04.
- Grupo de seguridad con entrada **TCP 80** abierta (y **22** para SSH).
- Acceso a Internet saliente para instalar paquetes y clonar el repositorio.
 
**Actualizar una versión desplegada**
 
```bash
sudo RAMA=main bash /opt/logic-detective/Proyecto_1/despliegue/desplegar.sh
```
 
**Datos del despliegue** `[COMPLETAR]`
 
| Dato | Valor |
|---|---|
| URL pública | `http://13.184.5.43/` |
| Región y tipo de instancia | `Ohio us-east-2`, `T2.micro Ubuntu` |
| Fecha del despliegue | |
 
> El issue #33 (despliegue en VM) figuraba como abierto en el informe de participación con fecha de corte 12/12/2026; actualizar este apartado cuando quede cerrado.
 
---
 
## 19. Gestión del proyecto: milestones y tablero kanban
 
El trabajo se planificó y registró en GitHub: backlog de issues con historias de usuario y criterios de aceptación, milestones, GitHub Projects y pull requests con revisión cruzada.
 
### 19.1 Milestones
 
| Milestone | Objetivo | Issues | Fechas límite |
|---|---|---|---|
| **M1 Fundamentos** | Repositorio, protección de `main`, CI, visión, investigación médica, contrato Prolog–Python, esqueleto de la app y prueba de concepto | #1 a #9 | 05/12 |
| **M2 Núcleo funcional** | Caso 1 completo, reglas de inferencia, catálogo, explicación, servicio de integración, pantalla de inicio y Docker | #10 a #20 | 07/12 |
| **M3 Sistema completo** | Casos 2 y 3, módulo de consulta completo, bitácora, informe final, módulo administrativo y pruebas automatizadas | #21 a #32 | 09/12 |
| **M4 Despliegue y documentación** | Despliegue en AWS, manual técnico, manual de usuario, diagramas y documentación de la base de conocimiento | #33 a #37 y #73 | 10/12 |
| **M5 Cierre** | Capturas del tablero, informe de participación, presentación y entrega en UEDI | #38 a #41 | 11/12 |
 
### 19.2 Evolución del tablero kanban
 
El tablero usa las columnas **Backlog, Por hacer, En progreso, En revisión y Hecho**. La entrega exige una captura al cierre de cada milestone.
 
| Milestone | Captura del tablero |
|---|---|
| M1 Fundamentos | ![Milestone 1](./img/milestone1.png) |
| M2 Núcleo funcional | ![Milestone 2](./img/milestone2.png) |
| M3 Sistema completo | ![Milestone 3](./img/milestone3.png) |
| M4 Despliegue y documentación | ![Milestone 4](./img/milestone4.png) |
| M5 Cierre | ![Milestone 5](./img/milestone5.png) |
 
> El repositorio incluye `docs/img/milestone1.png`, que puede corresponder a la captura de M1; verificar antes de enlazarla.
 
### 19.3 Distribución del trabajo
 
Resumen del informe de participación (fecha de corte 12/12/2026), generado con `docs/participacion.py` a partir de issues, pull requests y revisiones:
 
| Integrante | Rol | Issues entregados | PRs ajenos revisados | Participación |
|---|---|---:|---:|---:|
| César Francisco | Desarrollador de aplicación | 10 | 1 | 22 % |
| Wylson Esquivel | DevOps y QA | 9 | 9 | 22 % |
| Ángel Alvarado | Ingeniero de conocimiento | 11 | 0 | 28 % |
| Sebastián Gómez | Product Owner | 11 | 26 | 28 % |
| **Total** | | | | **100 %** |
 
---
 
## 20. Fuentes médicas consultadas
 
| Ámbito | Fuente | Enlace | Información utilizada |
|---|---|---|---|
| Caso 1 | OMS: Dengue and severe dengue | https://www.who.int/news-room/fact-sheets/detail/dengue-and-severe-dengue | Cuadro clínico, duración de la fiebre, signos de alarma y trombocitopenia |
| Caso 1 | CDC: Dengue | https://www.cdc.gov/dengue/ | Criterios diagnósticos, prueba NS1 y contraindicación de aspirina y AINE |
| Caso 1 | CDC: Influenza | https://www.cdc.gov/flu/ | Síntomas cardinales, pruebas rápidas y complicaciones |
| Caso 1 | CDC: COVID-19 | https://www.cdc.gov/covid/ | Presentación clínica y sensibilidad limitada de las pruebas rápidas |
| Caso 1 | CDC: Group A Strep | https://www.cdc.gov/group-a-strep/ | Criterios clínicos de faringitis bacteriana |
| Caso 2 | MedlinePlus en español | https://medlineplus.gov/spanish/ | Gastroenteritis, intoxicación alimentaria, gastritis y deshidratación |
| Caso 2 | CDC: Amebiasis | https://www.cdc.gov/parasites/amebiasis/ | Diagnóstico coproparasitoscópico y criterios de descarte |
| Caso 2 | CDC: Food Safety | https://www.cdc.gov/food-safety/ | Periodo de incubación de intoxicaciones alimentarias |
| Caso 3 | CDC: Sinus Infection | https://www.cdc.gov/antibiotic-use/sinus-infection.html | Sinusitis aguda (más de 10 días y doble empeoramiento) |
| Caso 3 | CDC: Common Cold | https://www.cdc.gov/common-cold/ | Síntomas y evolución del resfriado común |
| Todos | Mayo Clinic | https://www.mayoclinic.org/es | Contraindicaciones e interacciones |
| Todos | MSPAS de Guatemala | https://www.mspas.gob.gt/ | Contexto epidemiológico local y vigilancia de dengue |
| Catálogo | DailyMed (NLM/NIH) | https://dailymed.nlm.nih.gov/ | Fichas de paracetamol y ácido acetilsalicílico |
| Catálogo | MedlinePlus DrugInfo (NIH) | https://medlineplus.gov/spanish/ | Monografías de ibuprofeno, naproxeno, amoxicilina, azitromicina, loratadina, cetirizina, pseudoefedrina, dextrometorfano, omeprazol, hidróxido de aluminio y magnesio, metronidazol y loperamida |
 
Lectura de referencia sobre sistemas expertos basados en reglas: Buchanan y Shortliffe (1984), *Rule-Based Expert Systems* (MYCIN).
 
---
 
## 21. Cumplimiento del enunciado
 
| Requisito del enunciado | Dónde se cumple |
|---|---|
| Interfaz funcional web en Python | FastAPI + Jinja2 (`app/`) |
| Toda la lógica de inferencia en Prolog | `prolog/reglas.pl`, `contradicciones.pl`; `app/` solo consulta (sección 1.2) |
| 3 casos clínicos con 4 candidatas, 10 evidencias, 5 antecedentes, 5 declaraciones y 10 reglas | `caso1.pl`, `caso2.pl`, `caso3.pl` (sección 9); verificado por `test_contrato.py` |
| Catálogo de 15 medicamentos | `medicamentos.pl` (sección 10) |
| Consultas sobre enfermedades, evidencias, exclusión, riesgo, diagnósticos y medicamentos | Sección 8.2 |
| Detectar contradicciones | `contradiccion/3` (R8) |
| Recomendar un medicamento seguro o referir al médico | `med_seguro/2`, `referir_medico/2` |
| Justificar cada conclusión con las reglas activadas | `explicacion/3` |
| Informe final del caso | `GET /api/casos/{caso}/resultado` |
| Bitácora de acciones | `app/bitacora.py` |
| Módulo administrativo que se refleja en los hechos de Prolog | `administracion*.py` + recarga con `consult/1` |
| Listas, recursividad, unificación, negación y cortes | Sección 8.5 |
| Docker y Docker Compose | `Dockerfile`, `docker-compose.yml` |
| Pruebas automatizadas, mínimo 10 casos y 80 % | 13 escenarios de validación + 85 pruebas plunit + suite pytest |
| CI/CD básico | GitHub Actions (sección 17) |
| Despliegue en VM en la nube | AWS EC2 con `despliegue/desplegar.sh` (sección 18) |
| Backlog, milestones, kanban, PRs con revisión cruzada | Sección 19 |
| Informe de participación | `docs/informe_participacion.md` |
| Diagramas de flujo y arquitectura | `docs/Imgs/Diagramas/` y sección 3 y 13 |
 
---
 
## 22. Limitaciones conocidas
 
1. **Estado global por caso.** `descubierto/2` y la bitácora son únicos por proceso: dos usuarios que resuelvan el mismo caso a la vez comparten el progreso. Una mejora sería indexar el estado por sesión.
2. **Sin autenticación.** El módulo administrativo está accesible sin inicio de sesión. Para un entorno público conviene protegerlo (por ejemplo con un proxy inverso con autenticación o un token).
3. **Cambios del administrador no persistentes en Docker.** Se pierden al recrear el contenedor (sección 14.4).
4. **Un solo proceso.** La instancia de Prolog no es segura entre hilos, por lo que las consultas se serializan; no conviene lanzar varios workers de Uvicorn sin rediseñar el estado compartido.
5. **Tres diferencias conocidas** con `casos.md` marcadas como `fixme` en plunit (sección 16.4).
6. **Formato del catálogo.** `catalogo.py` supone que cada hecho de medicamento está en una sola línea.
7. **Fines académicos.** Los datos clínicos son simplificaciones didácticas, no guías de práctica clínica.
 
---
 
## 23. Solución de problemas
 
| Síntoma | Causa probable | Solución |
|---|---|---|
| `swipl` no se reconoce | SWI-Prolog no está en el `PATH` | Reinstalar marcando la opción de agregarlo al `PATH` y abrir una terminal nueva |
| Error al cargar la librería de SWI-Prolog | Python y SWI-Prolog de distinta arquitectura | Instalar ambos de 64 bits |
| `ModuleNotFoundError: No module named 'app'` | Se ejecutó fuera de `Proyecto_1` | `cd Proyecto_1` y repetir |
| `ModuleNotFoundError` de `fastapi`, `pyswip` o `httpx` | Entorno virtual sin activar o dependencias sin instalar | Activar `.venv` y ejecutar `pip install -r app/requirements.txt -r requirements-dev.txt` |
| Acentos corruptos al editar `.pl` en Docker | Falta `:- encoding(utf8).` | `catalogo.py` la agrega automáticamente; verificar que todo `.pl` nuevo la incluya |
| Puerto 8000 ocupado | Otro proceso lo usa | `PUERTO=8080 docker compose up --build` |
| El contenedor no llega a `healthy` | Error al cargar la base de conocimiento | `docker compose logs -f` y revisar la sintaxis del `.pl` modificado |
| Respuestas 503 de la API | Prolog no pudo resolver la consulta | Revisar el log; probablemente un `.pl` mal formado o un predicado inexistente |
| Respuestas 422 | Identificador de caso o hallazgo con formato inválido | Usar `caso1`, `caso2`... y ids en minúscula (`e5`, `d3`) |
| El despliegue falla por memoria | VM con 1 GB de RAM | El script crea swap de 2 GB; verificar que se ejecutó con `sudo` |
| No se puede abrir la app en la VM | Grupo de seguridad cerrado | Abrir TCP 80 (o el valor de `PUERTO`) en el grupo de seguridad |
| `test_plunit.py` aparece como omitida | `swipl` no está en el `PATH` | Agregarlo al `PATH` y abrir una terminal nueva |
| plunit termina con código 1 | Falló una regla o cambió un caso | Leer el `ERROR` con el nombre de la prueba y comparar esperado contra obtenido |
 
---
 
## 24. Documentos relacionados
 
| Documento | Contenido |
|---|---|
| [`../README.md`](../README.md) | Visión general, ejecución y cómo contribuir |
| [`manual_usuario.md`](manual_usuario.md) | Manual de usuario con capturas |
| [`vision.md`](vision.md) | Problema, usuario objetivo y propuesta de valor |
| [`casos.md`](casos.md) | Investigación médica y detalle de los 3 casos |
| [`base_conocimiento.md`](base_conocimiento.md) | Hechos, reglas, construcciones de Prolog y resultados de pruebas |
| [`contrato.md`](contrato.md) | Contrato entre Prolog y Python |
| [`pyswip.md`](pyswip.md) | Prueba de concepto e instalación de PySwip |
| [`diagramas.md`](diagramas.md) | Diagramas de flujo y arquitectura |
| [`informe_participacion.md`](informe_participacion.md) | Distribución del trabajo grupal |
| [`../tests/README.md`](../tests/README.md) | Guía completa de pruebas |
 