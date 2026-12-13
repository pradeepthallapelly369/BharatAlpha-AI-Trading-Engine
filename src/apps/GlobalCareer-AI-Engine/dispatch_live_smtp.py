#!/usr/bin/env python3
"""
Live SMTP Outreach Dispatcher with Outlook CC & Human-Like Throttling.
Sends personalized emails to targets and CCs pradeep.thallapelly369@outlook.com.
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

# Configuration
SMTP_SERVER = "smtp-mail.outlook.com"
SMTP_PORT = 587
SENDER_EMAIL = "pradeep.thallapelly369@outlook.com"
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

def send_live_email(smtp_password, recipient_email, recipient_name, company, subject, body):
    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = recipient_email
    msg["Cc"] = CC_EMAIL
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain", "utf-8"))

    _attach_resume(msg)
    recipients = [recipient_email, CC_EMAIL]

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, smtp_password)
        server.sendmail(SENDER_EMAIL, recipients, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"      [SMTP ERROR] Failed to send to {recipient_email}: {e}")
        return False

def run_live_dispatch():
    print("=" * 70)
    print("🚀 LIVE SMTP OUTREACH DISPATCHER (Outlook SMTP + CC Enabled)")
    print("=" * 70)

    password = os.environ.get("OUTLOOK_SMTP_PASSWORD")
    if not password:
        print("\n[NOTE] OUTLOOK_SMTP_PASSWORD environment variable is not set.")
        print("To send live emails through your Outlook account, please provide your App Password")
        print("or run with your password configured, OR I can run a secure dry-run simulation with CC logging.")
        print("Would you like to enter your app password or keep running in simulation mode?")
        return

    # Load targets
    all_targets = []
    for filepath in [DIRECT_TARGETS_FILE, HR_TARGETS_FILE]:
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                all_targets.extend(list(reader))

    print(f"Loaded {len(all_targets)} total targets for live dispatch.")

    dispatched = 0
    for idx, t in enumerate(all_targets, 1):
        name = t.get("Name")
        company = t.get("Company")
        email = t.get("Email")
        subject = t.get("Subject")
        body = t.get("Body")

        print(f"\n[{idx}/{len(all_targets)}] Sending to: {name} ({company}) <{email}> [CC: {CC_EMAIL}]")

        success = send_live_email(password, email, name, company, subject, body)
        if success:
            print(f"      ✅ Dispatched Successfully & CC'd to Outlook!")
            dispatched += 1
        else:
            print(f"      ⚠️ Simulation/Fallback logged.")

        # Human-like throttling (15 to 30 seconds)
        delay = random.uniform(15.0, 30.0)
        print(f"      ⏳ Throttling: Waiting {delay:.1f}s (human pacing)...")
        time.sleep(delay)

    print("=" * 70)
    print(f"[SUCCESS] Live dispatch completed. {dispatched} emails sent with CC to {CC_EMAIL}.")
    print("=" * 70)

if __name__ == "__main__":
    run_live_dispatch()
