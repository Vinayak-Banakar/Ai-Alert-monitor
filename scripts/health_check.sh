#!/usr/bin/env bash
set -euo pipefail

HEALTH_URL="${1:-http://localhost:8000/health}"
MAX_RETRIES=12
SLEEP_SECONDS=5

echo "[health_check.sh] Checking ${HEALTH_URL} (max $((MAX_RETRIES * SLEEP_SECONDS))s)..."

for i in $(seq 1 "${MAX_RETRIES}"); do
  HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "${HEALTH_URL}" || true)
  if [ "${HTTP_CODE}" = "200" ]; then
    echo "[health_check.sh] SUCCESS: Service is healthy (HTTP 200) on attempt ${i}/${MAX_RETRIES}."
    exit 0
  fi
  echo "[health_check.sh] Attempt ${i}/${MAX_RETRIES} returned HTTP ${HTTP_CODE}. Retrying in ${SLEEP_SECONDS}s..."
  sleep "${SLEEP_SECONDS}"
done

echo "[health_check.sh] ERROR: Service failed health check after ${MAX_RETRIES} attempts."
docker compose logs --tail=30 app || true
exit 1
