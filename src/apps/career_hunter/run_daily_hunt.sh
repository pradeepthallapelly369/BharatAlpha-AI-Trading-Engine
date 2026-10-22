#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE="/home/upc/every_thing_claude"
VENV="$WORKSPACE/src/apps/QlikHunter/venv"

echo "=== CareerHunter Daily Run: $(date) ==="
source "$VENV/bin/activate"

# Execute autopilot
python3 "$DIR/run_autopilot.py" "$@"

echo "=== Completed Successfully ==="
