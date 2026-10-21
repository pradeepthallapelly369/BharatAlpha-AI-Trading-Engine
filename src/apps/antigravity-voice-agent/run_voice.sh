#!/usr/bin/env bash
# Antigravity Voice Agent Launcher
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check audio utilities
if ! command -v arecord >/dev/null 2>&1 || ! command -v aplay >/dev/null 2>&1; then
    echo "Error: 'arecord' or 'aplay' not found. Please install alsa-utils (sudo apt install alsa-utils)"
    exit 1
fi

# Locate Python environment
if [ -d "$SCRIPT_DIR/.venv" ]; then
    source "$SCRIPT_DIR/.venv/bin/activate"
elif [ -d "/home/upc/ai-shorts-automation/.venv" ]; then
    source "/home/upc/ai-shorts-automation/.venv/bin/activate"
fi

# Add parent directory of voice_agent or current script dir to PYTHONPATH
PARENT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
export PYTHONPATH="$PARENT_DIR:$SCRIPT_DIR:$PYTHONPATH"

# Run voice agent
exec python3 -u "$SCRIPT_DIR/agent.py" "$@"
