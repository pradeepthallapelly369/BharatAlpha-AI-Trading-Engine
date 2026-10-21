#!/usr/bin/env bash
# Desktop 1-Click Launcher for Antigravity Voice Agent
set -e

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODE="${1:-}"

if command -v gnome-terminal >/dev/null 2>&1; then
    exec gnome-terminal \
        --title="Antigravity Live Voice Agent" \
        --geometry=105x30 \
        -- bash -c "cd '$APP_DIR' && ./run_voice.sh $MODE; echo; echo 'Session ended. Press Enter to close window...'; read"
elif command -v xterm >/dev/null 2>&1; then
    exec xterm \
        -title "Antigravity Live Voice Agent" \
        -geometry 105x30 \
        -e "cd '$APP_DIR' && ./run_voice.sh $MODE; echo; echo 'Session ended. Press Enter to close window...'; read"
else
    cd "$APP_DIR" && exec ./run_voice.sh $MODE
fi
