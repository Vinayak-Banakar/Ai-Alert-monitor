#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-/home/ubuntu/ai-alert-monitor}"

echo "[cleanup.sh] Stopping containers in ${APP_DIR}..."
cd "${APP_DIR}"
docker compose down --remove-orphans

echo "[cleanup.sh] Pruning dangling Docker images and build cache..."
docker system prune -f

echo "[cleanup.sh] Current disk and memory status:"
df -h /
free -m
