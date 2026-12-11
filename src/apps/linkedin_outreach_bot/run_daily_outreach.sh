#!/bin/bash
# ==============================================================================
# LinkedIn Daily B2B / Freelance Recruiter Outreach Runner
# Target: 50 invites/day (2 batches of 25) x 10 days = 500 connections (Headless by default)
# ==============================================================================

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [ ! -d "venv" ]; then
    echo "📦 Initializing virtual environment..."
    python3 -m venv venv
    venv/bin/pip install playwright
    venv/bin/python -m playwright install chromium
fi

echo "🧹 Cleaning up any orphaned browser processes..."
pkill -f "chrome_data" || true
pkill -f "chromium" || true
sleep 1

# Execute campaign engine in continuous daily mode (25-30/day across 2 batches)
venv/bin/python outreach_campaign.py --continuous --limit 30 --batch-limit 15 "$@"
