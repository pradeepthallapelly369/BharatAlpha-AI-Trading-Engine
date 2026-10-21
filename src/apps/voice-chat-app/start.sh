#!/usr/bin/env bash
set -e
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

PORT=3030
URL="http://127.0.0.1:$PORT"

if curl -s --max-time 1 "$URL/api/config" >/dev/null 2>&1; then
    echo "AuraVoice backend is already running on $URL"
    exit 0
fi

if command -v systemctl >/dev/null 2>&1; then
    systemctl --user start auravoice-telemetry.service 2>/dev/null || true
    sleep 1
    if curl -s --max-time 1 "$URL/api/config" >/dev/null 2>&1; then
        echo "AuraVoice started successfully via systemd on $URL."
        exit 0
    fi
fi

# Load NVM environment if available
if [ -s "$HOME/.nvm/nvm.sh" ]; then
    export NVM_DIR="$HOME/.nvm"
    [ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
fi

# Locate the appropriate Node.js binary
NODE_BIN=""
if command -v node >/dev/null 2>&1; then
    NODE_BIN="$(command -v node)"
elif [ -x "$HOME/.nvm/versions/node/v24.14.1/bin/node" ]; then
    NODE_BIN="$HOME/.nvm/versions/node/v24.14.1/bin/node"
else
    NODE_BIN="$(which node 2>/dev/null || echo "/usr/bin/node")"
fi

echo "Starting AuraVoice server on $URL using $NODE_BIN..."
mkdir -p "$DIR/logs"
setsid nohup "$NODE_BIN" "$DIR/server.js" >> "$DIR/logs/server.log" 2>&1 < /dev/null &
PID=$!

for i in {1..20}; do
    if curl -s --max-time 1 "$URL/api/config" >/dev/null 2>&1; then
        echo "AuraVoice started successfully (PID: $PID) on $URL."
        exit 0
    fi
    sleep 0.25
done

echo "AuraVoice server launched with PID $PID. Logs at $DIR/logs/server.log"
