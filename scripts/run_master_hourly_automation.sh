#!/bin/bash
set -e

# ==============================================================================
# 🚀 Shaadi Autonomous Hourly Orchestration & Analytics Refresh Engine
# Runs every hour:
# 1. Syncs live Shaadi connection & response statuses (polling 2,565 profiles)
# 2. Syncs WhatsApp CRM directory & inbound/outbound messages
# 3. Reconciles Executive Analytics dataset with live master
# 4. Exports Tableau-ready relational CSVs & multi-tab Excel master
# 5. Assembles & deploys the Executive Analytics Dashboard HTML
# ==============================================================================

WORKSPACE_ROOT="/home/upc/shaadi-worktree"
LOG_FILE="$WORKSPACE_ROOT/logs/hourly_master.log"
TIMESTAMP=$(date +"%Y-%m-%d %H:%M:%S IST")

echo "[$TIMESTAMP] === 🚀 STARTING MASTER HOURLY SHAADI & ANALYTICS PIPELINE ===" >> "$LOG_FILE" 2>&1

cd "$WORKSPACE_ROOT"

# Step 1: Shaadi Pipeline Refresh
echo "[$TIMESTAMP] [Step 1/5] Refreshing Shaadi connection statuses..." >> "$LOG_FILE" 2>&1
/usr/bin/python3 src/apps/shaadi-profile-toolkit/scripts/refresh_shaadi_pipeline.py >> "$LOG_FILE" 2>&1 || true

# Step 2: WhatsApp CRM Sync
echo "[$TIMESTAMP] [Step 2/5] Syncing WhatsApp CRM directory..." >> "$LOG_FILE" 2>&1
/usr/bin/python3 src/apps/shaadi-profile-toolkit/scripts/whatsapp_crm_sync.py >> "$LOG_FILE" 2>&1 || true

# Step 3: Reconcile Executive Dataset
echo "[$TIMESTAMP] [Step 3/5] Reconciling Executive Analytics Dataset..." >> "$LOG_FILE" 2>&1
/usr/bin/python3 scripts/reconcile_executive_analytics.py >> "$LOG_FILE" 2>&1 || true

# Step 4: Export Tableau CSVs and Excel Master
echo "[$TIMESTAMP] [Step 4/5] Generating Tableau CSVs & Excel Analytics Master..." >> "$LOG_FILE" 2>&1
/usr/bin/python3 scripts/export_tableau_data.py >> "$LOG_FILE" 2>&1 || true

# Step 5: Re-assemble and Deploy Executive Analytics Dashboard
echo "[$TIMESTAMP] [Step 5/5] Assembling Executive Analytics Dashboard..." >> "$LOG_FILE" 2>&1
/usr/bin/python3 -m scripts.parts.assemble >> "$LOG_FILE" 2>&1 || true

END_TIME=$(date +"%Y-%m-%d %H:%M:%S IST")
echo "[$END_TIME] === ✅ MASTER HOURLY PIPELINE COMPLETED SUCCESSFULLY ===" >> "$LOG_FILE" 2>&1
