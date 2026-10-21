#!/usr/bin/env bash
if command -v systemctl >/dev/null 2>&1; then
  systemctl --user stop ceo-monitor.service 2>/dev/null || true
fi
pkill -f "ceo_monitor/server/live.js" 2>/dev/null || true
echo "CEO Monitor live server stopped."
