#!/bin/bash
# Daily Qlik contract outreach — sender half.
# The leads CSV (data/qlik_contract_14d_leads.csv) must be refreshed every
# morning by the agent (last-14-days LinkedIn/job board scan). This script
# only sends + logs. Cron: 0 9 * * * (09:00 IST) — install with:
#   crontab -e  ->  0 9 * * * /bin/bash /home/upc/pradeep-workspace/.claude/worktrees/globalcareer-engine/GlobalCareer-AI-Engine/run_daily_qlik.sh >> /home/upc/pradeep-workspace/.claude/worktrees/globalcareer-engine/GlobalCareer-AI-Engine/logs/daily_qlik_cron.log 2>&1
set -u
cd "$(dirname "$0")" || exit 1
mkdir -p logs data
echo "===== Daily Qlik outreach $(date '+%Y-%m-%d %H:%M:%S %Z') ====="
python3 daily_qlik_outreach.py --limit 12
