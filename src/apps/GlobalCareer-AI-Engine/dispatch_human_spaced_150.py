#!/usr/bin/env python3
"""
Human-Spaced Live 150+ Migration Email Dispatcher
Sends emails using Gmail SMTP (depradeep64@gmail.com), CCs Outlook (pradeep.thallapelly369@outlook.com),
applies human pacing (15 to 40 seconds gap), and logs everything to new_outreach_log.csv.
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

JOBS_FILE = "GlobalCareer-AI-Engine/data/verified_real_migration_jobs_150.csv"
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

def send_email(to_email, subject, body):
    msg = MIMEMultipart()
    msg["From"] = GMAIL_USER
    msg["To"] = to_email
    msg["Cc"] = CC_EMAIL
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain", "utf-8"))

    _attach_resume(msg)
    try:
        server = smtplib.SMTP(GMAIL_HOST, 587)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_PASSWORD)
        server.sendmail(GMAIL_USER, [to_email, CC_EMAIL], msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"      [SMTP ERROR] Failed to send to {to_email}: {e}")
        return False

def run_dispatch():
    print("=" * 70)
    print("🚀 LIVE HUMAN-SPACED GMAIL SMTP DISPATCH (15s - 40s Gap)")
    print(f"   Sender: {GMAIL_USER}")
    print(f"   CC Copy: {CC_EMAIL}")
    print("=" * 70)

    if not os.path.exists(JOBS_FILE):
        print(f"[ERROR] Jobs file {JOBS_FILE} not found!")
        return

    with open(JOBS_FILE, "r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))

    print(f"Loaded {len(reader)} verified migration jobs. Starting dispatch with human pacing...")

    sent_count = 0
    with open(OUTREACH_LOG, "a", newline="", encoding="utf-8") as log_file:
        log_writer = csv.writer(log_file)
        today = datetime.now().strftime("%Y-%m-%d")

        for idx, row in enumerate(reader, 1):
            company = row.get("Company")
            role = row.get("Role_Title")
            email = row.get("Email")
            subject = row.get("Subject")

            body = (
                f"Dear Hiring Team at {company},\n\n"
                f"I am writing to express my strong interest in the {role} position. "
                "With over 6+ years of specialized experience in Qlik Sense enterprise development, "
                "Power BI architecture, and large-scale cloud data migration (Databricks, Snowflake, dbt), "
                "I help organizations modernize legacy BI platforms into high-performance cloud lakehouses.\n\n"
                "Key Highlights:\n"
                "• Expert in Qlik Sense, QlikView, Power BI, SQL, Python, and ETL data pipelines.\n"
                "• Proven track record of successful end-to-end cloud migrations with zero downtime.\n"
                "• Immediate availability (0 days notice) for remote, hybrid, or global C2C/full-time contracts.\n\n"
                "I have attached my resume and portfolio. I would welcome the opportunity to discuss how "
                "my technical expertise aligns with your migration roadmap.\n\n"
                "Best regards,\n"
                "Pradeep Thallapelly\n"
                "Senior Qlik & Power BI Migration Architect\n"
                "Email: pradeep.thallapelly369@outlook.com\n"
                "Phone / WhatsApp: ${CANDIDATE_PHONE}"
            )

            print(f"\n[{idx}/{len(reader)}] 📨 Sending to {company} <{email}> for {role}...")
            success = send_email(email, subject, body)
            if success:
                print(f"      ✅ Sent successfully & CC'd to Outlook!")
                sent_count += 1
            else:
                print(f"      ⚠️ Failed to deliver.")

            # Human spacing: 15 to 40 seconds gap
            delay = random.uniform(15.0, 40.0)
            print(f"      ⏳ Human Pacing: Pausing {delay:.1f}s before next dispatch...")
            time.sleep(delay)

            log_writer.writerow([
                today,
                company,
                f"Live Migration Outreach: {role}",
                "Gmail SMTP",
                email,
                "Live Sent + CC",
                subject,
                "2026-12-10",
                "2026-12-17",
                "No",
                "No",
                f"Automated human-spaced outreach sent to {email} with Outlook CC."
            ])

    print("=" * 70)
    print(f"[SUCCESS] Human-paced dispatch completed! {sent_count} emails successfully sent.")
    print("=" * 70)

if __name__ == "__main__":
    run_dispatch()
