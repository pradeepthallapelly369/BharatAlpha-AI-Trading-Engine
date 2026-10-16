#!/bin/bash
# 🤝 Launch LinkedIn Decision-Maker Networker Agent
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

VENV_PY="$DIR/venv/bin/python3"
if [ ! -f "$VENV_PY" ]; then
    VENV_PY="python3"
fi

"$VENV_PY" -u engine/linkedin_networker.py "$@"
