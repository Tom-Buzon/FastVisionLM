#!/usr/bin/env bash
set -euo pipefail
mkdir -p "${DATA_DIR:-/app/data}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8000}"
exec uvicorn app.main:app --host "${HOST}" --port "${PORT}"
