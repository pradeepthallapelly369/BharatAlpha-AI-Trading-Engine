#!/usr/bin/env bash
# ============================================================
# BharatAlpha Desktop App Launcher
# Ensures backend (port 8000) and frontend (port 5175) are running,
# then launches the Chrome Desktop Web App.
# ============================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$SCRIPT_DIR"
FRONTEND_DIR="${PROJECT_DIR}/frontend"
LOG_DIR="${PROJECT_DIR}/logs"
URL="http://localhost:5175"

mkdir -p "$LOG_DIR"

# Locate uvicorn dynamically
if [ -x "/home/upc/every_thing_claude/archive/dev_envs/venv_bt/bin/uvicorn" ]; then
    VENV_UVICORN="/home/upc/every_thing_claude/archive/dev_envs/venv_bt/bin/uvicorn"
elif [ -x "/home/upc/every_thing_claude/venv_bt/bin/uvicorn" ]; then
    VENV_UVICORN="/home/upc/every_thing_claude/venv_bt/bin/uvicorn"
elif command -v uvicorn >/dev/null 2>&1; then
    VENV_UVICORN="uvicorn"
else
    VENV_UVICORN="python3 -m uvicorn"
fi

# Check if backend (port 8000) is listening
if ! curl -s --max-time 1 http://127.0.0.1:8000/docs >/dev/null 2>&1 && ! nc -z 127.0.0.1 8000 >/dev/null 2>&1; then
    echo "Starting BharatAlpha backend (:8000)..."
    cd "$PROJECT_DIR"
    nohup env PYTHONPATH="$PROJECT_DIR" "$VENV_UVICORN" backend.main:app \
        --host 0.0.0.0 --port 8000 \
        > "$LOG_DIR/backend.log" 2>&1 &
    disown
fi

# Check if frontend (port 5175) is listening
if ! curl -s --max-time 1 "$URL" >/dev/null 2>&1 && ! nc -z 127.0.0.1 5175 >/dev/null 2>&1; then
    echo "Starting BharatAlpha frontend (:5175)..."
    cd "$FRONTEND_DIR"
    nohup npm run dev -- --host 0.0.0.0 --port 5175 > "$LOG_DIR/frontend.log" 2>&1 &
    disown

    # Wait up to 10 seconds for frontend to become ready
    for i in {1..20}; do
        if curl -s --max-time 1 "$URL" >/dev/null 2>&1 || nc -z 127.0.0.1 5175 >/dev/null 2>&1; then
            break
        fi
        sleep 0.5
    done
fi

# Launch in Chrome app mode
if command -v google-chrome >/dev/null 2>&1; then
    exec google-chrome --app="$URL" "$@"
elif command -v brave-browser >/dev/null 2>&1; then
    exec brave-browser --app="$URL" "$@"
else
    exec xdg-open "$URL"
fi
