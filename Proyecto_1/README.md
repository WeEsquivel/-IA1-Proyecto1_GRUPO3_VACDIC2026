# Logic Detective: Diagnóstico y Farmacia

Sistema experto académico que analiza casos clínicos con lógica e inferencia: identifica enfermedades compatibles, descarta diagnósticos, detecta contradicciones entre lo que declara el paciente y la evidencia, y recomienda medicamentos seguros justificando cada conclusión.

* **Motor de inferencia:** SWI-Prolog (`prolog/`)
* **API e interfaz web:** Python + PySwip (`app/`)
* **Infraestructura:** Docker, Docker Compose, GitHub Actions, VM en la nube (AWS)

Laboratorio de Inteligencia Artificial 1 · Escuela de Vacaciones Diciembre 2026 · USAC · Grupo 3
Tutor: [@JorgeBa3](https://github.com/JorgeBa3)

## Equipo

| Rol | Integrante | GitHub |
|---|---|---|
| Product Owner | Sebastián Gómez Lavarreda | @sebastian201602929 |
| Ingeniero(a) de conocimiento | Ángel Enrique Alvarado Ruíz | @alvarado-angel |
| Desarrollador(a) de aplicación | César Augusto Francisco Vicente | @CessarFr |
| DevOps y QA | Wylson Enrique Esquivel Cuy | @WeEsquivel |

## Estructura del repositorio

```
.
├── app/        # API y interfaz web en Python, integración con PySwip
├── prolog/     # Base de conocimiento y reglas de inferencia en Prolog
├── tests/      # Pruebas automatizadas
├── docs/       # Manuales, diagramas y capturas del tablero kanban
├── README.md
└── .gitignore
```

## Ejecución local

Requisitos: Python 3.12 o superior y SWI-Prolog de 64 bits (ver [`docs/pyswip.md`](docs/pyswip.md)).

```bash
cd Proyecto_1
python -m venv .venv
.venv/Scripts/activate
pip install -r app/requirements.txt
uvicorn app.main:app --reload
```

La aplicación queda en http://127.0.0.1:8000, la comprobación de estado en http://127.0.0.1:8000/salud y la documentación de la API en http://127.0.0.1:8000/docs.

## Ejecución con Docker

Es la forma recomendada para correr el sistema igual en cualquier máquina. Solo se necesita [Docker](https://docs.docker.com/get-docker/) con Docker Compose; no hace falta instalar Python ni SWI-Prolog.

```bash
cd Proyecto_1
docker compose up --build
```

Con ese único comando se construye la imagen y se levanta la aplicación en http://localhost:8000. La comprobación de estado queda en http://localhost:8000/salud y la documentación de la API en http://localhost:8000/docs.

| Acción | Comando |
|---|---|
| Levantar en segundo plano | `docker compose up -d --build` |
| Ver los registros | `docker compose logs -f` |
| Ver el estado (`healthy` cuando está lista) | `docker compose ps` |
| Detener y quitar el contenedor | `docker compose down` |
| Reconstruir tras cambiar código o reglas | `docker compose up --build` |

Notas:

* El puerto 8000 debe estar libre. Para usar otro, definir la variable `PUERTO`: en PowerShell `$env:PUERTO=8080; docker compose up --build`, en Linux `PUERTO=8080 docker compose up --build`, o una línea `PUERTO=8080` en un archivo `.env` junto a `docker-compose.yml`.
* Los cambios que se hagan desde la pantalla de administración se guardan dentro del contenedor y se pierden al ejecutar `docker compose down`. Los archivos de `prolog/` del repositorio no se modifican.
* Las pruebas automatizadas no corren en el contenedor, sino con `pytest` (ver [`tests/README.md`](tests/README.md)).

## Despliegue en la nube

El sistema se despliega en una VM de AWS (EC2, Ubuntu 24.04) con Docker Compose y queda accesible por una IP pública en el puerto 80. La guía completa, con la configuración de la instancia, el grupo de seguridad, la prueba por otro integrante y la operación, está en [`docs/despliegue.md`](docs/despliegue.md).

Resumen: al crear la instancia se pega [`despliegue/cloud-init.yaml`](despliegue/cloud-init.yaml) como *User data* y, en unos minutos, la aplicación queda arriba. Para actualizarla, dentro de la VM: `sudo bash /opt/logic-detective/Proyecto_1/despliegue/desplegar.sh`.

## Cómo clonar el repositorio

```bash
git clone https://github.com/WeEsquivel/-IA1-Proyecto1_GRUPO3_VACDIC2026.git
cd Proyecto_1
```

> Si la URL cambia, copiarla desde el botón \*\*Code\*\* del repositorio.

## Cómo contribuir

La rama `main` está protegida: **no se permiten push directos**. Todo cambio entra por pull request.

1. **Elige un issue** del tablero (GitHub Projects) y asígnatelo. Todo trabajo debe tener un issue.
2. **Actualiza tu copia local:**

```bash
   git checkout main
   git pull origin main
   ```

3. **Crea una rama** desde `main`, con el tipo y el número del issue:

```bash
   git checkout -b prolog/12-reglas-dengue
   ```

   Prefijos sugeridos: `prolog/`, `python/`, `devops/`, `docs/`, `fix/`.

4. **Haz commits descriptivos**, en español y en imperativo:

```
   Agrega regla de descarte de dengue por prueba NS1 negativa
   ```

   Evita mensajes como `cambios`, `fix` o `arreglos`.

5. **Sube la rama y abre un pull request:**

```bash
   git push -u origin prolog/12-reglas-dengue
   ```

   En la descripción incluye `Closes #12` para que el issue se cierre al integrar.

6. **Pide revisión a otro integrante.** Un PR necesita al menos **una aprobación de alguien distinto al autor** y que el **CI termine en verde**.
7. **Integra el PR** cuando esté aprobado y el CI pase. Después borra la rama.

### Etiquetas de issues

`prolog` · `python` · `devops` · `docs` · `bug`

### Reglas del equipo

* Cada issue se cierra únicamente mediante un pull request.
* Nadie aprueba su propio pull request.
* Cada pull request debe pasar el CI antes de integrarse.
* No subir contraseñas, tokens ni archivos `.env`.

## Documentación

Los manuales (técnico y de usuario), diagramas y capturas del tablero kanban están en [`docs/`](docs/).

