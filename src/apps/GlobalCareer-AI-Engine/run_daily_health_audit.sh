#!/bin/bash
set -e
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

VENV_PY="$DIR/venv/bin/python3"
if [ ! -f "$VENV_PY" ]; then
    VENV_PY="python3"
fi

PYTHONUNBUFFERED=1 "$VENV_PY" -u engine/daily_health_audit.py "$@"
