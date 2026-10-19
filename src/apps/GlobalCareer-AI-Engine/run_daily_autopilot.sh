#!/bin/bash
# 🚀 GlobalCareer AI Engine — Daily LinkedIn & Outlook Autopilot
set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

VENV_PY="$DIR/venv/bin/python3"
if [ ! -f "$VENV_PY" ]; then
    VENV_PY="python3"
fi

echo "======================================================================"
echo "🌅 Launching Daily LinkedIn & Outlook Career Autopilot"
echo "Candidate: Pradeep Thallapelly"
echo "Target: Remote USD / EUR Contracts & Visa Sponsorship"
echo "Outlook Inbox: pradeep.thallapelly369@outlook.com"
echo "======================================================================"

"$VENV_PY" -u engine/daily_autopilot.py "$@"
