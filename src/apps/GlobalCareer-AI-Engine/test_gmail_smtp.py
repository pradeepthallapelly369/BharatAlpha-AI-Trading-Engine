#!/usr/bin/env python3
"""
Test Live Gmail SMTP Dispatcher (Single Test Email)
Sends 1 test email from depradeep64@gmail.com and CCs pradeep.thallapelly369@outlook.com
to verify delivery directly in your Outlook inbox.
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

ENV_PATH = "GlobalCareer-AI-Engine/.env"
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

def send_test_email():
    print("=" * 60)
    print("🧪 SENDING LIVE TEST EMAIL VIA GMAIL -> OUTLOOK CC")
    print(f"   From: {GMAIL_USER}")
    print(f"   To: {CC_EMAIL} (Test Recipient & CC)")
    print("=" * 60)

    msg = MIMEMultipart()
    msg["From"] = GMAIL_USER
    msg["To"] = CC_EMAIL
    msg["Subject"] = "Test Outreach Dispatch: Gmail SMTP + Outlook CC Verification"

    body = (
        "Hi Pradeep,\n\n"
        "This is a live test email sent via Gmail SMTP (depradeep64@gmail.com) "
        "with CC configured to Outlook (pradeep.thallapelly369@outlook.com).\n\n"
        "If you see this in your Outlook inbox, your Gmail SMTP configuration "
        "and Outlook CC routing are fully working!\n\n"
        "Best regards,\n"
        "GlobalCareer AI Engine"
    )
    msg.attach(MIMEText(body, "plain", "utf-8"))

    try:
        server = smtplib.SMTP(GMAIL_HOST, 587)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_PASSWORD)
        server.sendmail(GMAIL_USER, [CC_EMAIL], msg.as_string())
        server.quit()
        print("✅ Test email sent successfully! Check your Outlook inbox.")
    except Exception as e:
        print(f"❌ Failed to send test email: {e}")

if __name__ == "__main__":
    send_test_email()
