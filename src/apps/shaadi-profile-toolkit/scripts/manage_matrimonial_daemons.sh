#!/usr/bin/env bash
# ==============================================================================
# Autonomous Matrimonial Engine - Supervisor & Watchdog
# Manages:
#   1. Shaadi Inbound Auto-Responder Daemon (every 60s scan)
#   2. WhatsApp Autonomous Bridge Daemon (every 10s queue poller)
# ==============================================================================

NODE_BIN="/home/upc/.nvm/versions/node/v24.14.1/bin/node"
PYTHON_BIN="/usr/bin/python3"
BASE_DIR="/home/upc/every_thing_claude"
LOG_DIR="$BASE_DIR/logs"
WA_DIR="$BASE_DIR/src/services/whatsapp-bridge"
WA_SCRIPT="$WA_DIR/whatsapp_bridge.js"
INBOUND_SCRIPT="$BASE_DIR/shaadi_inbound_daemon.py"
WA_LOG="$WA_DIR/whatsapp_bridge.log"
INBOUND_LOG="$LOG_DIR/inbound_auto_daemon.log"
WATCHDOG_LOG="$LOG_DIR/daemon_watchdog.log"

mkdir -p "$LOG_DIR"
mkdir -p "$WA_DIR"

is_wa_running() {
    pgrep -f "whatsapp_bridge.js --daemon" > /dev/null 2>&1
}

is_inbound_running() {
    pgrep -f "shaadi_inbound_daemon.py" > /dev/null 2>&1
}

start_wa() {
    if is_wa_running; then
        local pid=$(pgrep -f "whatsapp_bridge.js --daemon" | head -n 1)
        echo "🟢 WhatsApp Bridge daemon is already running (PID: $pid)."
        return 0
    fi
    echo "🚀 Starting WhatsApp Bridge daemon..."
    pkill -9 -f "\.wwebjs_auth" >/dev/null 2>&1
    rm -f "$WA_DIR/.wwebjs_auth/session/SingletonLock" "$WA_DIR/.wwebjs_auth/session/SingletonCookie" "$WA_DIR/.wwebjs_auth/session/SingletonSocket" 2>/dev/null
    cd "$WA_DIR" || exit 1
    nohup "$NODE_BIN" "$WA_SCRIPT" --daemon </dev/null >> "$WA_LOG" 2>&1 &
    sleep 3
    if is_wa_running; then
        local pid=$(pgrep -f "whatsapp_bridge.js --daemon" | head -n 1)
        echo "✅ WhatsApp Bridge daemon started successfully (PID: $pid)."
    else
        echo "❌ Failed to start WhatsApp Bridge daemon. Check $WA_LOG"
    fi
}

start_inbound() {
    if is_inbound_running; then
        local pid=$(pgrep -f "shaadi_inbound_daemon.py" | head -n 1)
        echo "🟢 Shaadi Inbound Auto-Responder daemon is already running (PID: $pid)."
        return 0
    fi
    echo "🚀 Starting Shaadi Inbound Auto-Responder daemon (60s cycle)..."
    cd "$BASE_DIR" || exit 1
    nohup "$PYTHON_BIN" "$INBOUND_SCRIPT" --interval 60 </dev/null >> "$INBOUND_LOG" 2>&1 &
    sleep 2
    if is_inbound_running; then
        local pid=$(pgrep -f "shaadi_inbound_daemon.py" | head -n 1)
        echo "✅ Shaadi Inbound Auto-Responder daemon started successfully (PID: $pid)."
    else
        echo "❌ Failed to start Shaadi Inbound Auto-Responder daemon. Check $INBOUND_LOG"
    fi
}

stop_all() {
    echo "🛑 Stopping all matrimonial automation daemons..."
    pkill -f "shaadi_inbound_daemon.py" >/dev/null 2>&1
    pkill -f "whatsapp_bridge.js --daemon" >/dev/null 2>&1
    sleep 2
    pkill -9 -f "\.wwebjs_auth" >/dev/null 2>&1
    echo "✅ All daemons stopped."
}

status_all() {
    echo "========================================================"
    echo "📡 Matrimonial Autonomous Engine Daemon Status"
    echo "Timestamp: $(date '+%Y-%m-%d %H:%M:%S IST')"
    echo "========================================================"
    if is_inbound_running; then
        local pid=$(pgrep -f "shaadi_inbound_daemon.py" | head -n 1)
        echo "1. Shaadi Inbound Auto-Responder: 🟢 RUNNING (PID: $pid)"
    else
        echo "1. Shaadi Inbound Auto-Responder: 🔴 STOPPED"
    fi

    if is_wa_running; then
        local pid=$(pgrep -f "whatsapp_bridge.js --daemon" | head -n 1)
        echo "2. WhatsApp Autonomous Bridge:    🟢 RUNNING (PID: $pid)"
    else
        echo "2. WhatsApp Autonomous Bridge:    🔴 STOPPED"
    fi
    echo "--------------------------------------------------------"
    echo "Recent Inbound Activity (Last 3 lines):"
    tail -n 3 "$INBOUND_LOG" 2>/dev/null || echo "(No inbound logs)"
    echo "--------------------------------------------------------"
    echo "Recent WhatsApp Bridge Activity (Last 3 lines):"
    tail -n 3 "$WA_LOG" 2>/dev/null || echo "(No whatsapp bridge logs)"
    echo "========================================================"
}

check_and_heal() {
    local now=$(date '+%Y-%m-%d %H:%M:%S IST')
    local healed=0
    if ! is_inbound_running; then
        echo "[$now] [WATCHDOG ALERT] Shaadi Inbound daemon is down! Reviving now..." >> "$WATCHDOG_LOG"
        start_inbound >> "$WATCHDOG_LOG" 2>&1
        healed=1
    fi
    if ! is_wa_running; then
        echo "[$now] [WATCHDOG ALERT] WhatsApp Bridge daemon is down! Reviving now..." >> "$WATCHDOG_LOG"
        start_wa >> "$WATCHDOG_LOG" 2>&1
        healed=1
    fi
    if [ $healed -eq 0 ]; then
        # Quiet heartbeat (retain only last 50 lines to keep file small)
        echo "[$now] [HEALTHY] All matrimonial daemons operating normally." >> "$WATCHDOG_LOG"
        tail -n 100 "$WATCHDOG_LOG" > "$WATCHDOG_LOG.tmp" && mv "$WATCHDOG_LOG.tmp" "$WATCHDOG_LOG"
    fi
}

case "$1" in
    start)
        start_wa
        start_inbound
        ;;
    stop)
        stop_all
        ;;
    restart)
        stop_all
        start_wa
        start_inbound
        ;;
    status)
        status_all
        ;;
    check_and_heal)
        check_and_heal
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|check_and_heal}"
        exit 1
        ;;
esac
