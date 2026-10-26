#!/usr/bin/env bash
# Autonomous 300 Cold Email Outreach Dispatcher
# Candidate: Pradeep Thallapelly
# Target: Worldwide Remote / High-Paying Contracts & Roles

WORKSPACE="/home/upc/every_thing_claude"
ENGINE="$WORKSPACE/src/apps/GlobalCareer-AI-Engine"
LOG="$WORKSPACE/logs/cold_outreach_300.log"
PYTHON="/home/upc/every_thing_claude/src/apps/GlobalCareer-AI-Engine/venv/bin/python3"

if [ ! -f "$PYTHON" ]; then
    PYTHON="python3"
fi

echo "==========================================================================="
echo "🚀 AUTONOMOUS 300 COLD OUTREACH RUNNER"
echo "Starting dispatch at: $(date)"
echo "Log file: $LOG"
echo "==========================================================================="

mkdir -p "$WORKSPACE/logs"

# Run with batch limit 300, pacing 14-18s per email (~15s)
$PYTHON "$ENGINE/engine/autonomous_300_cold_outreach.py" --limit 300 --min-delay 14.0 --max-delay 18.0 >> "$LOG" 2>&1 &

PID=$!
echo "✅ Outreach Engine is running in the background with PID: $PID"
echo "To monitor live logs in real time, run:"
echo "  tail -f $LOG"
echo "To view live visual status dashboard, open in browser:"
echo "  /home/upc/Downloads/Outreach_300_Live_Status.html"
echo "==========================================================================="
