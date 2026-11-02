#!/bin/bash
set -e

# ==============================================================================
# 🌐 24/7 Cloud VPS Turnkey Deployment Script for Shaadi & WhatsApp Automation
# Compatible with: Ubuntu 22.04 / 24.04 LTS (AWS EC2, Oracle Cloud Free, GCP, DigitalOcean)
# Enables continuous operation even when your personal laptop is completely off.
# ==============================================================================

echo "=========================================================="
echo "🚀 Initializing 24/7 Matrimony Decision Engine Cloud Setup"
echo "=========================================================="

sudo apt-get update -y
sudo apt-get install -y curl wget git build-essential python3 python3-pip python3-venv xvfb libxi6 libgconf-2-4 libnss3 libxss1 libasound2 libatk-bridge2.0-0 libgtk-3-0

# 1. Install Google Chrome for Headless WhatsApp Web Bridge
if ! command -v google-chrome &> /dev/null; then
    echo "📦 Installing Google Chrome..."
    wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | sudo gpg --dearmor -o /usr/share/keyrings/google-chrome.gpg
    echo "deb [arch=amd64 signed-by=/usr/share/keyrings/google-chrome.gpg] http://dl.google.com/linux/chrome/deb/ stable main" | sudo tee /etc/apt/sources.list.d/google-chrome.list
    sudo apt-get update -y
    sudo apt-get install -y google-chrome-stable
fi

# 2. Install Node.js 22 LTS
if ! command -v node &> /dev/null; then
    echo "📦 Installing Node.js 22 LTS..."
    curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
    sudo apt-get install -y nodejs
fi

# 3. Install Python Dependencies
echo "🐍 Installing Python Data Analytics libraries..."
pip3 install --upgrade pip
pip3 install pandas openpyxl pyarrow

# 4. Install WhatsApp Bridge Node Modules
echo "📱 Setting up WhatsApp Web Bridge..."
CURRENT_DIR=$(pwd)
if [ -d "src/services/whatsapp-bridge" ]; then
    cd src/services/whatsapp-bridge
    npm install
    cd "$CURRENT_DIR"
fi

# 5. Set up Systemd User Services
echo "⚙️ Configuring Systemd 24/7 Daemons..."
mkdir -p ~/.config/systemd/user

# Setup shaadi-inbound
cat << SERVICE_EOF > ~/.config/systemd/user/shaadi-inbound.service
[Unit]
Description=Shaadi Inbound Auto-Responder & Lead Sync Daemon
After=network.target

[Service]
Type=simple
WorkingDirectory=$CURRENT_DIR
ExecStart=/usr/bin/python3 src/apps/shaadi-profile-toolkit/scripts/shaadi_inbound_auto_daemon.py
Restart=always
RestartSec=10

[Install]
WantedBy=default.target
SERVICE_EOF

# Setup whatsapp-bridge
cat << SERVICE_EOF > ~/.config/systemd/user/whatsapp-bridge.service
[Unit]
Description=WhatsApp Web Bridge Autonomous Daemon
After=network.target

[Service]
Type=simple
WorkingDirectory=$CURRENT_DIR/src/services/whatsapp-bridge
ExecStart=/usr/bin/node whatsapp_bridge.js
Restart=always
RestartSec=15
Environment=PUPPETEER_EXECUTABLE_PATH=/usr/bin/google-chrome

[Install]
WantedBy=default.target
SERVICE_EOF

# Setup shaadi-portal
cat << SERVICE_EOF > ~/.config/systemd/user/shaadi-portal.service
[Unit]
Description=Shaadi Suite Pro & WhatsApp CRM Server
After=network.target

[Service]
Type=simple
WorkingDirectory=$CURRENT_DIR
ExecStart=/usr/bin/python3 -m http.server 8090
Restart=always
RestartSec=10

[Install]
WantedBy=default.target
SERVICE_EOF

# Reload and Enable Services
systemctl --user daemon-reload
systemctl --user enable shaadi-inbound.service
systemctl --user enable whatsapp-bridge.service
systemctl --user enable shaadi-portal.service
systemctl --user restart shaadi-inbound.service
systemctl --user restart whatsapp-bridge.service
systemctl --user restart shaadi-portal.service

# Enable lingering so user services run even when SSH session is disconnected
loginctl enable-linger $(whoami)

# 6. Configure Crontab for Master Hourly Refresh
echo "⏰ Setting up Hourly Crontab..."
(crontab -l 2>/dev/null | grep -v "run_master_hourly_automation.sh" ; echo "0 * * * * $CURRENT_DIR/run_master_hourly_automation.sh >> $CURRENT_DIR/logs/hourly_master.log 2>&1") | crontab -

echo "=========================================================="
echo "🎉 24/7 CLOUD DEPLOYMENT COMPLETED SUCCESSFULLY!"
echo "   - WhatsApp Bridge: ACTIVE in background"
echo "   - Shaadi Inbound: ACTIVE in background"
echo "   - Hourly Analytics Refresh: ACTIVE via Cron"
echo "   - Executive Dashboard: Active on Port 8090"
echo "=========================================================="
echo "📲 TO LINK WHATSAPP: Run 'journalctl --user -u whatsapp-bridge -f' to scan QR code once."
