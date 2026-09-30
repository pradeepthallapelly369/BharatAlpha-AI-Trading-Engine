#!/bin/bash
# 🎯 LinkedIn Contract & Freelance Hunter Launcher
set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

VENV_PY="$DIR/venv/bin/python3"
if [ ! -f "$VENV_PY" ]; then
    VENV_PY="python3"
fi

echo "=========================================================="
echo "🎯 Launching LinkedIn Contract & Freelance Hunter Engine"
echo "Profile: https://www.linkedin.com/in/pradeep-thallapelly-890b17312/"
echo "Target: Remote / Freelance / Contract (USD/EUR/INR)"
echo "Outlook: pradeep.thallapelly369@outlook.com"
echo "=========================================================="

"$VENV_PY" -u engine/linkedin_contract_hunter.py "$@"
