#!/usr/bin/env bash
# Antigravity Voice Agent Launcher
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Verify audio commands
if ! command -v arecord >/dev/null 2>&1 || ! command -v aplay >/dev/null 2>&1; then
    echo "Error: 'arecord' or 'aplay' not found. Please install alsa-utils (sudo apt install alsa-utils)"
    exit 1
fi

# Activate local self-contained virtualenv
if [ -d "$SCRIPT_DIR/.venv" ]; then
    source "$SCRIPT_DIR/.venv/bin/activate"
fi

export PYTHONPATH="$SCRIPT_DIR:$PYTHONPATH"

# Run voice agent
exec python3 -u "$SCRIPT_DIR/agent.py" "$@"
