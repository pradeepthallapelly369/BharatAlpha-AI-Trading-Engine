#!/usr/bin/env bash
# Antigravity Voice Agent Launcher - Hands-Free OS Controller
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Export X11 display environment for GUI automation
export DISPLAY="${DISPLAY:-:0}"
export XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}"

# Verify audio commands
if ! command -v arecord >/dev/null 2>&1 || ! command -v aplay >/dev/null 2>&1; then
    echo "Error: 'arecord' or 'aplay' not found."
    exit 1
fi

# Activate local self-contained virtualenv
if [ -d "$SCRIPT_DIR/.venv" ]; then
    source "$SCRIPT_DIR/.venv/bin/activate"
fi

export PYTHONPATH="$SCRIPT_DIR:$PYTHONPATH"

# Run voice agent
exec python3 -u "$SCRIPT_DIR/agent.py" "$@"
