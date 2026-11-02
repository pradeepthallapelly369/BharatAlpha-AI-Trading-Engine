#!/usr/bin/env bash
# God's Eye Autonomous OSINT & Intelligence Reconnaissance Portal Launcher
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR"

PORT=8090
echo "================================================================="
echo " 👁️  STARTING GOD'S EYE: UNIFIED INTELLIGENCE RECONNAISSANCE PORTAL"
echo " Port: http://localhost:$PORT"
echo " AI Model: OpenAI GPT-6 Astra (via OmniRoute :20128)"
echo " Signatures: 692 Platforms (WhatsMyName DB)"
echo "================================================================="

exec "$DIR/venv/bin/python" -m uvicorn backend.main:app --host 0.0.0.0 --port "$PORT" --reload
