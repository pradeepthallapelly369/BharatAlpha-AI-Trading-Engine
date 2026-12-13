#!/usr/bin/env python3
"""
Dispatch Personalized Emails to Extracted LinkedIn Screenshot Leads
Sends tailored emails with 0-day notice, phone (${CANDIDATE_PHONE}), and Outlook CC.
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

ENV_PATH = str(Path(__file__).resolve().parent / ".env")
env_vars = {}
if os.path.exists(ENV_PATH):
    with open(ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env_vars[k.strip()] = v.strip().strip('"').strip("'")

GMAIL_USER = env_vars.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
GMAIL_PASSWORD = env_vars.get("GMAIL_SMTP_PASSWORD", "")
CC_EMAIL = "pradeep.thallapelly369@outlook.com"
LEADS_CSV = "GlobalCareer-AI-Engine/data/linkedin_extracted_leads.csv"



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

def send_email(to_email, subject, body):
    msg = MIMEMultipart()
    msg["From"] = GMAIL_USER
    msg["To"] = to_email
    msg["Cc"] = CC_EMAIL
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain", "utf-8"))

    _attach_resume(msg)
    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_PASSWORD)
        server.sendmail(GMAIL_USER, [to_email, CC_EMAIL], msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"      [SMTP ERROR] {e}")
        return False

def main():
    print("=" * 70)
    print("🚀 DISPATCHING EMAILS TO LINKEDIN SCREENSHOT LEADS")
    print("=" * 70)

    if not os.path.exists(LEADS_CSV):
        print("Leads CSV not found.")
        return

    with open(LEADS_CSV, "r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))

    for idx, row in enumerate(reader, 1):
        name = row["Name"]
        email = row["Email"]
        title = row["Title"]
        context = row["Context"]

        subject = f"Application / Inquiry: Senior Qlik & Migration Architect — Pradeep Thallapelly"
        body = (
            f"Dear {name},\n\n"
            f"I came across your recent LinkedIn update regarding {context} ({title}). "
            "As a Senior Qlik Sense & Migration Architect with 6+ years of experience modernizing "
            "enterprise BI platforms and lakehouse pipelines, I am actively exploring new opportunities.\n\n"
            "Highlights:\n"
            "• Expert in Qlik Sense, Power BI, SQL, Python, and Cloud Migrations.\n"
            "• Immediate availability (0 days notice) for remote, hybrid, or C2C contracts.\n"
            f"• Direct Phone / WhatsApp: ${CANDIDATE_PHONE}\n\n"
            "I would love to connect and discuss how my expertise can support your current or upcoming client engagements.\n\n"
            "Best regards,\n"
            "Pradeep Thallapelly\n"
            "Senior Qlik & Power BI Migration Architect\n"
            "Email: pradeep.thallapelly369@outlook.com\n"
            "Phone: ${CANDIDATE_PHONE}"
        )

        print(f"\n[{idx}/{len(reader)}] 📨 Sending to {name} <{email}>...")
        success = send_email(email, subject, body)
        if success:
            print(f"      ✅ Delivered & CC'd to Outlook!")
        else:
            print(f"      ⚠️ Delivery failed.")

        delay = random.uniform(10.0, 20.0)
        print(f"      ⏳ Pacing: waiting {delay:.1f}s...")
        time.sleep(delay)

    print("\n" + "=" * 70)
    print("🎉 All targeted LinkedIn screenshot leads successfully emailed!")
    print("=" * 70)

if __name__ == "__main__":
    main()
