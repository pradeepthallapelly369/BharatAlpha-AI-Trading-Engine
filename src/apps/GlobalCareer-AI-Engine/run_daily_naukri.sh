#!/bin/bash
set -e
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

VENV_PY="$DIR/venv/bin/python3"
if [ ! -f "$VENV_PY" ]; then
    VENV_PY="python3"
fi

# Run inside an invisible virtual framebuffer (xvfb-run) so zero GUI windows
# pop up on the user's desktop while still avoiding Naukri's HeadlessChrome block.
if command -v xvfb-run >/dev/null 2>&1; then
    PYTHONUNBUFFERED=1 xvfb-run -a "$VENV_PY" -u engine/naukri_daily_activity.py "$@"
else
    export DISPLAY="${DISPLAY:-:0}"
    export XAUTHORITY="${XAUTHORITY:-/home/upc/.Xauthority}"
    PYTHONUNBUFFERED=1 "$VENV_PY" -u engine/naukri_daily_activity.py "$@"
fi
