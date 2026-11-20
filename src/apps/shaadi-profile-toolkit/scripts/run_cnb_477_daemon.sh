#!/usr/bin/env bash
PID_FILE="/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs/dispatch_cnb_477.pid"
LOG_FILE="/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs/dispatch_cnb_477.log"

if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if ps -p "$OLD_PID" > /dev/null 2>&1; then
        echo "🟢 Dispatch daemon already running with PID $OLD_PID"
        exit 0
    fi
fi

nohup /usr/bin/python3 -u /home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/scripts/dispatch_cnb_477.py </dev/null >> "$LOG_FILE" 2>&1 &
NEW_PID=$!
echo $NEW_PID > "$PID_FILE"
echo "🚀 Started dispatch_cnb_477 daemon with PID $NEW_PID"
