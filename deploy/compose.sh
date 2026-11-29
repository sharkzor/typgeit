#!/usr/bin/env bash
# Draait docker compose met de juiste configuratie voor typgeit.
#
# - deploy/typgeit.env     geheimen en app-instellingen (runtime, env_file van de container)
# - deploy/compose.env     NIET-geheime Compose-waarden: TYPGEIT_BIND, TYPGEIT_PORT,
#                          TYPGEIT_PROXY_NETWORK (alleen voor het ${...}-invullen van compose)
# Beide bestanden worden nooit als shell-script ingelezen.
#
# Gebruik: deploy/compose.sh up -d | ps | logs -f typgeit | down | ...
# Optionele omgeving: TYPGEIT_ENV_FILE, TYPGEIT_COMPOSE_ENV, TYPGEIT_COMPOSE_PROJECT,
#                     TYPGEIT_IMAGE
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG="${TYPGEIT_ENV_FILE:-$ROOT/deploy/typgeit.env}"
COMPOSE_ENV="${TYPGEIT_COMPOSE_ENV:-$ROOT/deploy/compose.env}"

files=(-f "$ROOT/docker-compose.yml")
env_args=()
if [ -f "$COMPOSE_ENV" ]; then
  env_args=(--env-file "$COMPOSE_ENV")
  network="$(grep -E '^TYPGEIT_PROXY_NETWORK=.+' "$COMPOSE_ENV" | tail -n 1 | cut -d= -f2- || true)"
  if [ -n "$network" ]; then
    files+=(-f "$ROOT/docker-compose.proxy-network.yml")
  fi
fi
project=()
if [ -n "${TYPGEIT_COMPOSE_PROJECT:-}" ]; then
  project=(-p "$TYPGEIT_COMPOSE_PROJECT")
fi

export TYPGEIT_ENV_FILE="$CONFIG"
exec docker compose ${env_args[@]+"${env_args[@]}"} "${files[@]}" ${project[@]+"${project[@]}"} "$@"
