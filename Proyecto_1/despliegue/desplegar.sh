#!/usr/bin/env bash
# Despliega Logic Detective en una VM Ubuntu 22.04 o 24.04 con Docker Compose.
#
# Es idempotente: se puede correr de nuevo para actualizar a la última versión.
#
#   sudo bash Proyecto_1/despliegue/desplegar.sh
#
# Variables opcionales:
#   RAMA     rama del repositorio a desplegar        (por defecto: main)
#   PUERTO   puerto público de la aplicación          (por defecto: 80)
#   DESTINO  carpeta donde se clona el repositorio    (por defecto: /opt/logic-detective)
#   REPO_URL dirección del repositorio
set -euo pipefail

REPO_URL="${REPO_URL:-https://github.com/WeEsquivel/-IA1-Proyecto1_GRUPO3_VACDIC2026.git}"
RAMA="${RAMA:-main}"
PUERTO="${PUERTO:-80}"
DESTINO="${DESTINO:-/opt/logic-detective}"

if [ "$(id -u)" -ne 0 ]; then
    exec sudo -E bash "$0" "$@"
fi

paso() { printf '\n==> %s\n' "$*"; }

# 1. Memoria de intercambio: construir la imagen con 1 GB de RAM puede quedarse sin memoria.
paso "Memoria de intercambio"
memoria_mb=$(awk '/MemTotal/ {print int($2 / 1024)}' /proc/meminfo)
if [ "$memoria_mb" -lt 2048 ] && ! swapon --show | grep -q .; then
    fallocate -l 2G /swapfile
    chmod 600 /swapfile
    mkswap /swapfile
    swapon /swapfile
    grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
    echo "Se creó un swap de 2 GB (RAM: ${memoria_mb} MB)."
else
    echo "No hace falta (RAM: ${memoria_mb} MB)."
fi

# 2. Docker, Compose y git.
paso "Docker, Compose y git"
if ! command -v docker >/dev/null 2>&1 || ! docker compose version >/dev/null 2>&1 || ! command -v git >/dev/null 2>&1; then
    export DEBIAN_FRONTEND=noninteractive
    apt-get update
    apt-get install -y docker.io docker-compose-v2 git curl
fi
systemctl enable --now docker
docker --version
docker compose version

# 3. Código: se clona la primera vez y después se actualiza.
paso "Código (rama ${RAMA})"
if [ -d "${DESTINO}/.git" ]; then
    git -C "${DESTINO}" fetch --depth 1 origin "${RAMA}"
    git -C "${DESTINO}" checkout -B "${RAMA}" FETCH_HEAD
else
    git clone --depth 1 --branch "${RAMA}" "${REPO_URL}" "${DESTINO}"
fi
git -C "${DESTINO}" log -1 --format='Versión desplegada: %h %s'

# 4. Puerto público. docker-compose.yml lo lee de .env (variable PUERTO).
paso "Configuración"
cd "${DESTINO}/Proyecto_1"
echo "PUERTO=${PUERTO}" > .env
echo "La aplicación quedará en el puerto ${PUERTO}."

# 5. Construir y levantar.
paso "Construir y levantar con Docker Compose"
docker compose up -d --build

# 6. Esperar a que la aplicación responda como saludable.
paso "Esperar a que la aplicación esté lista"
estado="starting"
for _ in $(seq 1 40); do
    estado=$(docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}sin-healthcheck{{end}}' logic-detective 2>/dev/null || echo "no-existe")
    [ "$estado" = "healthy" ] && break
    sleep 3
done
echo "Estado del contenedor: ${estado}"
if [ "$estado" != "healthy" ]; then
    echo "La aplicación no quedó saludable. Últimas líneas del registro:" >&2
    docker compose logs --tail 40 >&2
    exit 1
fi

curl -fsS "http://127.0.0.1:${PUERTO}/salud"; echo

ip_publica=$(curl -fsS --max-time 5 https://checkip.amazonaws.com 2>/dev/null || true)
paso "Listo"
if [ -n "${ip_publica}" ]; then
    if [ "${PUERTO}" = "80" ]; then echo "Abrir: http://${ip_publica}"; else echo "Abrir: http://${ip_publica}:${PUERTO}"; fi
else
    echo "Abrir: http://<IP pública de la VM>:${PUERTO}"
fi
