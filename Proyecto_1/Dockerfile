# Imagen de Logic Detective: Python + SWI-Prolog + la app FastAPI.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# SWI-Prolog es lo que usa PySwip para cargar las reglas.
RUN apt-get update \
    && apt-get install -y --no-install-recommends swi-prolog-nox \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /srv

# Primero las dependencias, para aprovechar la caché de capas al cambiar solo código.
COPY app/requirements.txt app/requirements.txt
RUN pip install -r app/requirements.txt

COPY app app
COPY prolog prolog

# El usuario sin privilegios necesita escribir en prolog/ (la pantalla de administración edita los .pl).
RUN useradd --create-home --uid 1000 detective \
    && chown -R detective:detective /srv
USER detective

EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --start-period=15s --retries=5 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/salud', timeout=2)" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
