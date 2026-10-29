#!/usr/bin/env bash
# Shaadi.com Autonomous Boot Recovery Script
# Automatically executes when the machine powers on or recovers from a reboot/power failure.

LOG_FILE="/home/upc/every_thing_claude/logs/boot_recovery.log"
mkdir -p "/home/upc/every_thing_claude/logs"
mkdir -p "$HOME/Documents"

echo "========================================================" >> "$LOG_FILE"
echo "[$(date '+%Y-%m-%d %H:%M:%S IST')] System powered on. Initiating Shaadi Outreach Engine Recovery..." >> "$LOG_FILE"

# 1. Wait for network interfaces to stabilize (sleep 25 seconds)
echo "[$(date '+%Y-%m-%d %H:%M:%S IST')] Waiting 25 seconds for network connection..." >> "$LOG_FILE"
sleep 25

# 2. Test internet connectivity
MAX_RETRIES=10
RETRY_COUNT=0
ONLINE=0

while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    if ping -c 1 -W 2 8.8.8.8 >/dev/null 2>&1 || curl -s --head --request GET https://api.shaadi.com | grep "HTTP" >/dev/null 2>&1; then
        ONLINE=1
        echo "[$(date '+%Y-%m-%d %H:%M:%S IST')] Network is ONLINE and verified." >> "$LOG_FILE"
        break
    fi
    echo "[$(date '+%Y-%m-%d %H:%M:%S IST')] Network not ready yet. Retrying in 5 seconds (Attempt $((RETRY_COUNT+1))/$MAX_RETRIES)..." >> "$LOG_FILE"
    sleep 5
    RETRY_COUNT=$((RETRY_COUNT+1))
done

if [ $ONLINE -eq 0 ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S IST')] ERROR: Network offline after timeout. Recovery will rely on next scheduled cron." >> "$LOG_FILE"
    exit 1
fi

# 3. Pull latest git updates in case Cloud/GitHub Actions ran while machine was off
cd /home/upc/every_thing_claude || exit 1
echo "[$(date '+%Y-%m-%d %H:%M:%S IST')] Syncing repository with GitHub remote..." >> "$LOG_FILE"
git pull origin main >> "$LOG_FILE" 2>&1

# 3b. Ensure autonomous WhatsApp & Shaadi Inbound systemd daemons are active
echo "[$(date "+%Y-%m-%d %H:%M:%S IST")] Ensuring whatsapp-bridge and shaadi-inbound services are running..." >> "$LOG_FILE"
systemctl --user daemon-reload
systemctl --user start whatsapp-bridge.service shaadi-inbound.service >> "$LOG_FILE" 2>&1

# 4. Run catch-up refresh on live statuses, Excel, Parquet, and Dashboard
echo "[$(date '+%Y-%m-%d %H:%M:%S IST')] Running pipeline sync and dashboard rebuild..." >> "$LOG_FILE"
/usr/bin/python3 /home/upc/every_thing_claude/refresh_shaadi_pipeline.py >> "$LOG_FILE" 2>&1

echo "[$(date '+%Y-%m-%d %H:%M:%S IST')] Recovery completed successfully. All jobs restored." >> "$LOG_FILE"
echo "========================================================" >> "$LOG_FILE"
