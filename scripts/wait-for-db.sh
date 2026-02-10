#!/usr/bin/env bash

# wait-for-db.sh — Espera a que un servicio TCP esté disponible
#
# Uso: ./wait-for-db.sh <host> <port> [max_intentos]
#
# Es un script GENÉRICO: no sabe nada del pipeline ni de la BD.
# Solo comprueba si un puerto TCP responde.
# Se puede reutilizar para cualquier servicio (Redis, API, etc.)

set -e

HOST="${1:?Error: se requiere el host como primer argumento}"
PORT="${2:?Error: se requiere el puerto como segundo argumento}"
MAX_RETRIES="${3:-30}"
RETRY_INTERVAL=2

attempt=1

echo "[wait-for-db] Esperando a ${HOST}:${PORT} (máx ${MAX_RETRIES} intentos)..."

until nc -z "${HOST}" "${PORT}" 2>/dev/null; do
    if [ "${attempt}" -ge "${MAX_RETRIES}" ]; then
        echo "[wait-for-db] ERROR: ${HOST}:${PORT} no respondió tras ${MAX_RETRIES} intentos. Abortando."
        exit 1
    fi

    echo "[wait-for-db] Intento ${attempt}/${MAX_RETRIES} - ${HOST}:${PORT} no disponible. Reintentando en ${RETRY_INTERVAL}s..."
    sleep "${RETRY_INTERVAL}"
    attempt=$((attempt + 1))
done

echo "[wait-for-db] ${HOST}:${PORT} está disponible tras ${attempt} intento(s)."
