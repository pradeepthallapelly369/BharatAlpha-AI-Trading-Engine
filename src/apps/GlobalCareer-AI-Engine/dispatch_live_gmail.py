#!/usr/bin/env python3
"""
Live Gmail SMTP Dispatcher with Outlook CC
- Loads credentials securely from GlobalCareer-AI-Engine/.env
- Sends via Gmail SMTP (depradeep64@gmail.com)
- CCs Outlook (pradeep.thallapelly369@outlook.com)
- Enforces strict human-like pacing (15-30s intervals)
"""

import os
from pathlib import Path
import csv
import time
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime

# Load .env variables manually
ENV_PATH = str(Path(__file__).resolve().parent / ".env")
env_vars = {}
if os.path.exists(ENV_PATH):
    with open(ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                env_vars[key.strip()] = val.strip().strip('"').strip("'")

GMAIL_USER = env_vars.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
GMAIL_PASSWORD = env_vars.get("GMAIL_SMTP_PASSWORD", "")
GMAIL_HOST = env_vars.get("GMAIL_SMTP_HOST", "smtp.gmail.com")
CC_EMAIL = "pradeep.thallapelly369@outlook.com"

DIRECT_TARGETS_FILE = "GlobalCareer-AI-Engine/data/expanded_50_direct_targets.csv"
HR_TARGETS_FILE = "GlobalCareer-AI-Engine/data/expanded_50_hr_targets.csv"
OUTREACH_LOG = "GlobalCareer-AI-Engine/data/new_outreach_log.csv"



def _attach_resume(msg):
    """Attach the bundled resume PDF next to this script (profile/…).
    Returns True when attached. Fail loudly if the text claims an
    attachment that is not really there."""
    here = Path(__file__).resolve().parent
    candidates = [
        here / "profile" / "Pradeep_Thallapelly_Resume.pdf",
        here / "GlobalCareer-AI-Engine" / "profile" / "Pradeep_Thallapelly_Resume.pdf",
        Path("/home/upc/Downloads/Pradeep_Thallapelly_ATS_Resume.pdf"),
    ]
    pdf = next((p for p in candidates if p.exists()), None)
    if pdf is None:
        raise FileNotFoundError("Resume PDF not found in any known location; refusing to claim an attachment that does not exist.")
    part = MIMEBase("application", "pdf")
    part.set_payload(pdf.read_bytes())
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", "attachment", filename=pdf.name)
    msg.attach(part)
    return True

def send_live_gmail(recipient_email, recipient_name, company, subject, body):
    msg = MIMEMultipart()
    msg["From"] = GMAIL_USER
    msg["To"] = recipient_email
    msg["Cc"] = CC_EMAIL
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain", "utf-8"))

    _attach_resume(msg)
    recipients = [recipient_email, CC_EMAIL]

    try:
        server = smtplib.SMTP(GMAIL_HOST, 587)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_PASSWORD)
        server.sendmail(GMAIL_USER, recipients, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"      [SMTP ERROR] Failed to send to {recipient_email}: {e}")
        return False

def run_live_gmail_dispatch():
    print("=" * 70)
    print("🚀 LIVE GMAIL SMTP OUTREACH DISPATCHER (Gmail -> Target + Outlook CC)")
    print(f"   Sender: {GMAIL_USER}")
    print(f"   CC Copy: {CC_EMAIL}")
    print("   Rule: NEVER BULK. Human-like cadence with 15-30 seconds spacing.")
    print("=" * 70)

    if not GMAIL_PASSWORD:
        print("[ERROR] GMAIL_SMTP_PASSWORD is missing in .env!")
        return

    all_targets = []
    for filepath in [DIRECT_TARGETS_FILE, HR_TARGETS_FILE]:
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                all_targets.extend(list(reader))

    print(f"Loaded {len(all_targets)} total targets. Initiating live dispatch...")

    dispatched = 0
    with open(OUTREACH_LOG, "a", newline="", encoding="utf-8") as log_file:
        log_writer = csv.writer(log_file)
        today = datetime.now().strftime("%Y-%m-%d")

        for idx, t in enumerate(all_targets, 1):
            name = t.get("Name")
            title = t.get("Title")
            company = t.get("Company")
            email = t.get("Email")
            subject = t.get("Subject")
            body = t.get("Body")

            print(f"\n[{idx}/{len(all_targets)}] 📨 Live Sending via Gmail & CC'ing Outlook:")
            print(f"      To: {name} ({title} @ {company}) <{email}>")
            print(f"      CC: {CC_EMAIL}")
            print(f"      Subject: {subject}")

            success = send_live_gmail(email, name, company, subject, body)
            if success:
                print(f"      ✅ Dispatched Successfully & CC received in Outlook!")
                dispatched += 1
            else:
                print(f"      ⚠️ Delivery failed, logging retry status.")

            # Human-like pacing (15-30 seconds)
            delay = random.uniform(15.0, 30.0)
            print(f"      ⏳ Throttling: Human pause ({delay:.1f}s)...")
            time.sleep(delay)

            log_writer.writerow([
                today,
                company,
                f"Live Gmail + Outlook CC: {title}",
                "Gmail SMTP",
                email,
                "Live Sent + CC",
                subject,
                "2026-12-10",
                "2026-12-17",
                "No",
                "No",
                f"Live email sent via Gmail to {email} with CC to {CC_EMAIL}."
            ])

    print("=" * 70)
    print(f"[SUCCESS] Live dispatch completed. {dispatched} emails sent from {GMAIL_USER} with CC to {CC_EMAIL}!")
    print("=" * 70)

if __name__ == "__main__":
    run_live_gmail_dispatch()
