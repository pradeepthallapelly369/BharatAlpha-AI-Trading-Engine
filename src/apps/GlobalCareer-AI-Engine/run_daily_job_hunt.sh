#!/bin/bash
# ==============================================================================
# Autonomous Job Hunter — Daily Automated Runner (Phase 7)
# Default Mode: LIVE (Switched on by user "go live" command)
# To run dry-run: ./run_daily_job_hunt.sh --dry-run OR DRY_RUN=true ./run_daily_job_hunt.sh
# ==============================================================================
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

WORKSPACE_ROOT="$(cd "$DIR/../../.." && pwd)"
LOG_DIR="$WORKSPACE_ROOT/logs"
mkdir -p "$LOG_DIR"
TIMESTAMP="$(date +'%Y-%m-%d_%H%M%S')"
LOG_FILE="$LOG_DIR/job_hunt_${TIMESTAMP}.log"

PYTHON_BIN="$DIR/venv/bin/python3"
if [ ! -f "$PYTHON_BIN" ]; then
    PYTHON_BIN="python3"
fi

DRY_RUN=${DRY_RUN:-false}

if [ "$1" == "--dry-run" ] || [ "$DRY_RUN" == "true" ]; then
    LIVE_FLAG=""
    echo "🛡️ [$(date '+%Y-%m-%d %H:%M:%S')] Starting DRY RUN job hunting cycle (Outbox preview only)..." | tee -a "$LOG_FILE"
else
    LIVE_FLAG="--live"
    echo "⚠️ [$(date '+%Y-%m-%d %H:%M:%S')] Starting LIVE job hunting cycle (Real applications enabled)..." | tee -a "$LOG_FILE"
fi

# Run Master Controller
PYTHONUNBUFFERED=1 "$PYTHON_BIN" job_hunter.py $LIVE_FLAG --limit 10 --min-match 40 2>&1 | tee -a "$LOG_FILE"

echo "✅ [$(date '+%Y-%m-%d %H:%M:%S')] Job hunt cycle completed. Log saved to: $LOG_FILE"

# Export latest dataset for Power BI
echo "📊 [$(date '+%Y-%m-%d %H:%M:%S')] Exporting latest dataset for Power BI..." | tee -a "$LOG_FILE"
PYTHONUNBUFFERED=1 "$PYTHON_BIN" export_to_powerbi.py 2>&1 | tee -a "$LOG_FILE"
