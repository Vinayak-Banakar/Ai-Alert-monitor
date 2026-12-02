#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-/home/ubuntu/ai-alert-monitor}"
IMAGE_TAG="${1:?Usage: ./deploy.sh <docker_image_with_tag>}"

echo "[deploy.sh] Navigating to ${APP_DIR}..."
cd "${APP_DIR}"

if [ ! -f ".env" ]; then
  echo "[deploy.sh] ERROR: .env file not found in ${APP_DIR}"
  exit 1
fi

echo "[deploy.sh] Pulling image: ${IMAGE_TAG}"
docker pull "${IMAGE_TAG}"

if grep -q "^APP_IMAGE=" .env; then
  sed -i "s|^APP_IMAGE=.*|APP_IMAGE=${IMAGE_TAG}|" .env
else
  echo "APP_IMAGE=${IMAGE_TAG}" >> .env
fi

echo "[deploy.sh] Restarting services with docker compose..."
docker compose up -d --remove-orphans

echo "[deploy.sh] Cleaning up unused old images to protect Free Tier disk..."
docker image prune -f

echo "[deploy.sh] Deployment command finished."
