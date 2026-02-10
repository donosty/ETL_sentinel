#!/usr/bin/env bash

# Responsabilidad: orquestar el arranque del servicio.
#   1. Validar que las variables de entorno existan
#   2. Esperar a que la BD esté disponible
#   3. Ejecutar el pipeline
───────────────────────────────────────
set -e

: "${DB_HOST:?Variable DB_HOST no definida}"
: "${DB_PORT:?Variable DB_PORT no definida}"

echo "============================================"
echo "  Atlas Sentinel - ETL Pipeline"
echo "============================================"

bash scripts/wait-for-db.sh "${DB_HOST}" "${DB_PORT}" 30

echo "[Sentinel] Iniciando Pipeline ETL..."
exec python main.py
