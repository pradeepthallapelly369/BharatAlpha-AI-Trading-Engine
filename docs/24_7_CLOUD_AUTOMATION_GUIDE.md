# 🌐 24/7 Autonomous Matrimony & WhatsApp Cloud Automation Guide

> **Authoritative Technical Blueprint**  
> How to run Shaadi.com scouting, status refreshes, and WhatsApp Web CRM automation **24 hours a day, 7 days a week, 365 days a year**—even when your personal laptop is completely powered off, asleep, or disconnected.

---

## 1. Hardware & Compute Reality: Why a Laptop Cannot Run When Off

Before setting up cloud infrastructure, it is essential to understand the physical constraint:
* **Power & CPU Cycles:** When a laptop is shut down or in system sleep (`S3`/Suspend-to-RAM), the operating system suspends execution, the CPU halts instruction cycles, and the Wi-Fi/Ethernet controllers power down.
* **Network Sockets:** WhatsApp Web and Shaadi API connections require active, open TCP/WebSocket connections. A powered-off machine cannot maintain or open network sockets.
* **The Solution:** To achieve 100% continuous automation without leaving your personal laptop awake on your desk, you run your engine on a **Cloud VPS (Virtual Private Server)** in a Tier-3 datacenter (AWS, Oracle Cloud, Google Cloud, or DigitalOcean). The cloud instance runs uninterrupted 24/7.

---

## 2. Recommended Cloud Providers (100% Free Forever Tier)

| Provider | Instance Type | Specifications | Cost | Best For |
| :--- | :--- | :--- | :--- | :--- |
| **Oracle Cloud** | Ampere A1 (ARM64) | 4 OCPUs, 24 GB RAM, 200 GB SSD | **Free Forever ($0)** | **Recommended (Extremely powerful)** |
| **AWS Free Tier** | EC2 `t4g.micro` or `t2.micro` | 1 vCPU, 1 GB RAM, 30 GB SSD | **Free for 12 Months ($0)** | Industry standard AWS ecosystem |
| **Google Cloud** | Compute Engine `e2-micro` | 2 vCPUs, 1 GB RAM, 30 GB SSD | **Free Forever ($0)** | High stability in US regions |
| **DigitalOcean / Hetzner**| Basic Droplet | 1 vCPU, 2 GB RAM, 40 GB SSD | ~$4 to $5 / month | Instant 1-click deployment |

---

## 3. Turnkey 1-Command Cloud Deployment

Once you launch any Ubuntu 22.04 or 24.04 LTS instance, run the following automated deployment script:

```bash
# 1. Clone your private engine repository to the cloud VPS
git clone <YOUR_GIT_REPO_URL> ~/shaadi-engine
cd ~/shaadi-engine

# 2. Run the turnkey deployment installer
chmod +x scripts/cloud/deploy_to_cloud_vps.sh
./scripts/cloud/deploy_to_cloud_vps.sh
```

### What this script automatically installs and configures:
1. **Google Chrome Stable:** Headless browser for WhatsApp Web rendering.
2. **Node.js 22 LTS:** Engine for `whatsapp-web.js` autonomous daemon.
3. **Python 3.12 + Analytics Suite:** Pandas, OpenPyXL, and PyArrow for Tableau exports.
4. **Systemd Services (Auto-healing daemons):**
   - `whatsapp-bridge.service` (stays connected to WhatsApp Web)
   - `shaadi-inbound.service` (auto-responder & inbound lead sync)
   - `shaadi-portal.service` (Executive dashboard server on port 8090)
5. **System Lingering:** Configures `loginctl enable-linger` so services never die when you disconnect SSH.
6. **Hourly Crontab:** Automatically triggers `./run_master_hourly_automation.sh` every hour on the hour (`0 * * * *`).

---

## 4. WhatsApp Web QR Code Authentication (Done Only ONCE)

WhatsApp Web requires a one-time cryptographic pairing with your phone:

1. On the cloud server, check the service log:
   ```bash
   journalctl --user -u whatsapp-bridge -f
   ```
2. A QR code will be printed directly in your terminal using ASCII characters (or saved to `status.json`).
3. Open WhatsApp on your phone → **Settings** → **Linked Devices** → **Link a Device**.
4. Scan the QR code from your terminal.
5. **That is all.** The session tokens are encrypted and permanently saved to `src/services/whatsapp-bridge/.wwebjs_auth/`.
6. **From that second on, the cloud server stays connected to WhatsApp 24/7.** Even if your phone enters airplane mode or your laptop is completely powered off in your bag, the cloud bridge maintains message delivery and CRM logging.

---

## 5. Monitoring & Dashboard Access from Anywhere

To view your Executive Analytics Dashboard hosted on your 24/7 cloud server:
* Open your browser and navigate to: `http://<CLOUD_SERVER_PUBLIC_IP>:8090/partner_search_executive_dashboard.html`
* Or access it securely via SSH Tunnel:
  ```bash
  ssh -L 8090:localhost:8090 ubuntu@<CLOUD_SERVER_PUBLIC_IP>
  ```
  Then open `http://localhost:8090/partner_search_executive_dashboard.html` on your laptop!

---

## 6. Local Status (While Laptop is ON)

On your current machine (`UbuntuPC`), all services are already active:
- `shaadi-inbound.service`: **Active & Running**
- `whatsapp-bridge.service`: **Active & Running**
- `shaadi-portal.service`: **Active & Running**
- **Hourly Cron:** Configured and verified via `run_master_hourly_automation.sh`.
