#!/usr/bin/env bash
if command -v systemctl >/dev/null 2>&1; then
    systemctl --user stop auravoice-telemetry.service 2>/dev/null || true
fi
PORT=3030
PID=$(lsof -ti tcp:$PORT 2>/dev/null || true)
if [ -n "$PID" ]; then
    kill -9 $PID 2>/dev/null || true
    echo "AuraVoice server stopped (PID: $PID)."
else
    echo "AuraVoice server stopped."
fi
