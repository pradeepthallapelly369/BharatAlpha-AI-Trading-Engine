#!/usr/bin/env bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NODE_BIN=$(command -v node || echo "/home/upc/.nvm/versions/node/v24.14.1/bin/node")

if command -v systemctl >/dev/null 2>&1; then
  systemctl --user start ceo-monitor.service 2>/dev/null
  if systemctl --user is-active --quiet ceo-monitor.service; then
    PID=$(systemctl --user show --property MainPID --value ceo-monitor.service)
    echo "CEO Monitor live server started via systemd (PID: $PID) on http://localhost:5173"
    exit 0
  fi
fi

PID=$(pgrep -f "ceo_monitor/server/live.js")
if [ -n "$PID" ]; then
  echo "CEO Monitor live server is already running (PID: $PID)"
  exit 0
fi

nohup "$NODE_BIN" "$SCRIPT_DIR/server/live.js" >> "$SCRIPT_DIR/server/live.log" 2>&1 &
disown
sleep 1
PID=$(pgrep -f "ceo_monitor/server/live.js")
if [ -n "$PID" ]; then
  echo "CEO Monitor live server started successfully (PID: $PID) on http://localhost:5173"
else
  echo "Failed to start CEO Monitor live server. Check $SCRIPT_DIR/server/live.log"
fi
