#!/usr/bin/env bash
# Ensure the Docker volumes and network used by docker-compose.yml exist,
# then start the stack. Safe to re-run.
set -euo pipefail

VOLUMES=(prometheus-data grafana-data)
NETWORKS=(monitoring)
COMPOSE_FILE="${1:-docker-compose.yml}"

# Prefer the `docker compose` plugin, fall back to legacy `docker-compose`
if docker compose version >/dev/null 2>&1; then
  COMPOSE=(docker compose)
elif command -v docker-compose >/dev/null 2>&1; then
  COMPOSE=(docker-compose)
else
  echo "error: neither 'docker compose' nor 'docker-compose' is installed" >&2
  exit 1
fi

if ! docker info >/dev/null 2>&1; then
  echo "error: cannot reach the Docker daemon" >&2
  exit 1
fi

for vol in "${VOLUMES[@]}"; do
  if docker volume inspect "$vol" >/dev/null 2>&1; then
    echo "volume '$vol' already exists"
  else
    docker volume create "$vol" >/dev/null
    echo "volume '$vol' created"
  fi
done

for net in "${NETWORKS[@]}"; do
  if docker network inspect "$net" >/dev/null 2>&1; then
    echo "network '$net' already exists"
  else
    docker network create "$net" >/dev/null
    echo "network '$net' created"
  fi
done

"${COMPOSE[@]}" -f "$COMPOSE_FILE" up -d