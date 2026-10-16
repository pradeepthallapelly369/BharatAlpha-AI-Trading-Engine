#!/bin/bash
# ⚡ GlobalCareer AI Engine — Daily 3-in-1 Career Triad
set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

VENV_PY="$DIR/venv/bin/python3"
if [ ! -f "$VENV_PY" ]; then
    VENV_PY="python3"
fi

"$VENV_PY" -u engine/daily_triad_runner.py "$@"
