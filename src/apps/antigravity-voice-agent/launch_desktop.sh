#!/usr/bin/env bash
# Desktop 1-Click Launcher for Antigravity Hands-Free Voice Agent
set -e

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODE="${1:-}"

# Check if DISPLAY is set
export DISPLAY="${DISPLAY:-:0}"

if command -v gnome-terminal >/dev/null 2>&1; then
    exec gnome-terminal \
        --title="🎙️ Antigravity Hands-Free Voice Controller" \
        --geometry=110x32+100+100 \
        -- bash -c "cd '$APP_DIR' && ./run_voice.sh $MODE; echo; echo 'Session paused. Press Enter to exit...'; read"
elif command -v xterm >/dev/null 2>&1; then
    exec xterm \
        -title "🎙️ Antigravity Hands-Free Voice Controller" \
        -geometry 110x32+100+100 \
        -e "cd '$APP_DIR' && ./run_voice.sh $MODE; echo; echo 'Session paused. Press Enter to exit...'; read"
else
    cd "$APP_DIR" && exec ./run_voice.sh $MODE
fi
