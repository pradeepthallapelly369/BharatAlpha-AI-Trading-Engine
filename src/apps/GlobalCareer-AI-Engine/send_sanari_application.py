#!/usr/bin/env multi-line script
"""
Send human-written application email to Vikram at Sanari Technologies
for the Senior Data Engineer / Data Platform role.
"""

import os
from pathlib import Path
import smtplib
import csv
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# Load credentials from .env
ENV_PATH = str(Path(__file__).resolve().parent / ".env")
env_vars = {}
if os.path.exists(ENV_PATH):
    with open(ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env_vars[k.strip()] = v.strip().strip('"').strip("'")

SMTP_SERVER = env_vars.get("GMAIL_SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = 587
SENDER_EMAIL = env_vars.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
SMTP_PASS = env_vars.get("GMAIL_SMTP_PASSWORD", "sfzv yhnq vqgb nhvk")
OUTLOOK_CC = "pradeep.thallapelly369@outlook.com"

RECIPIENT_EMAIL = "vikram@sanaritech.com"
RECIPIENT_NAME = "Vikram"
COMPANY = "Sanari Technologies"
ROLE = "Data Engineer / Lakehouse & SQL Server Migration"

SUBJECT = "Data Engineer – 6+ Years | Databricks, Fabric, Snowflake & SQL Server Migration (Pradeep Thallapelly)"

BODY = """Hi Vikram,

I hope you're having a great week.

I came across Sanari Technologies' opening for the global enterprise data platform initiative and wanted to apply directly. With over 6 years of hands-on experience building enterprise data pipelines, lakehouse architectures, and managing SQL Server and cloud estates (AWS, Azure, and on-prem), I am excited about the opportunity to contribute to your client's modernization journey.

Here is how my background aligns with your requirements:
- **Pipeline Engineering & CDC:** Extensive experience building robust data pipelines, working with CDC replication, SQL Server architectures, SaaS APIs, and modern data platforms (Databricks, Microsoft Fabric, and Snowflake).
- **SQL Server & Database Estates:** Strong background in SQL Server management, query optimization, replication, and migration paths across hybrid cloud and on-prem environments.
- **Analytics & BI Integration:** Strong integration background connecting complex data sources to Power BI semantic models, RLS, and performance tuning.
- **Immediate Availability:** I am currently on a **0-day notice period**, ready to join immediately and jump straight into architectural and implementation sprints.

You can reach me directly at **${CANDIDATE_PHONE}** or via email at `depradeep64@gmail.com`.

I have attached my resume and portfolio details for your review. Please let me know when we can connect for an introductory chat.

Best regards,

Pradeep Thallapelly
Senior Data & Lakehouse Engineer
Phone: ${CANDIDATE_PHONE}
Email: depradeep64@gmail.com
LinkedIn: https://linkedin.com/in/pradeep-thallapelly
"""

def log_application():
    master_log = "GlobalCareer-AI-Engine/data/new_outreach_log.csv"
    today = datetime.now().strftime("%Y-%m-%d")
    d7 = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    d14 = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")

    row = [
        today, COMPANY, ROLE, "Direct Email", RECIPIENT_EMAIL,
        "Applied / Dispatched", SUBJECT, d7, d14, "No", "No",
        "Direct outreach to Vikram @ Sanari Technologies for global enterprise data platform."
    ]

    file_exists = os.path.exists(master_log)
    with open(master_log, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Date", "Company", "Role", "Channel", "Recruiter_Email", "Status", "Sent_Subject", "Follow_Up_Date_7d", "Follow_Up_Date_14d", "Response_Received", "Interview_Scheduled", "Notes"])
        writer.writerow(row)
    print("✅ Sanari Technologies application successfully logged in new_outreach_log.csv!")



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

def send_email():
    print(f"Connecting to SMTP server ({SMTP_SERVER}) to send application to {RECIPIENT_EMAIL}...")
    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECIPIENT_EMAIL
    msg['Cc'] = OUTLOOK_CC
    msg['Subject'] = SUBJECT

    msg.attach(MIMEText(BODY, 'plain'))

    _attach_resume(msg)
    recipients = [RECIPIENT_EMAIL, OUTLOOK_CC]

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SMTP_PASS)
        server.sendmail(SENDER_EMAIL, recipients, msg.as_string())
        server.quit()
        print("✅ Email sent successfully to Vikram at Sanari Technologies with CC to Outlook!")
        log_application()
    except Exception as e:
        print(f"❌ Failed to send email: {e}")

if __name__ == "__main__":
    send_email()
