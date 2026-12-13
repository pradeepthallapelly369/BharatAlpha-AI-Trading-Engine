#!/usr/bin/env python3
"""
Batch dispatch remaining global remote job applications across the outreach queue,
using Gmail SMTP, CCing Outlook, and including full professional links and ATS resume.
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

# Targets for batch global remote outreach
TARGETS = [
    {
        "company": "Avanade Global",
        "role": "Senior Data & Lakehouse Engineer (Remote)",
        "email": "careers@avanade.com",
        "subject": "Application: Senior Data & Lakehouse Engineer — 0 Days Notice (Pradeep Thallapelly)"
    },
    {
        "company": "Publicis Sapient",
        "role": "Senior Analytics & Data Platform Engineer",
        "email": "talent@publicissapient.com",
        "subject": "Application: Senior Analytics & Data Engineer — Databricks/Fabric/dbt (Pradeep Thallapelly)"
    },
    {
        "company": "Tiger Analytics",
        "role": "Principal Data Engineer / Lakehouse Specialist",
        "email": "careers@tigeranalytics.com",
        "subject": "Application: Principal Data Engineer — 6+ Years Exp (0 Days Notice — Pradeep Thallapelly)"
    },
    {
        "company": "LatentView Analytics",
        "role": "Senior Analytics Engineer (Snowflake / Databricks)",
        "email": "hr@latentview.com",
        "subject": "Application: Senior Analytics Engineer — Snowflake/Databricks/Python (Pradeep Thallapelly)"
    },
    {
        "company": "ExlService",
        "role": "Lead Data & BI Architect (Qlik / Power BI / Azure)",
        "email": "talent@exlservice.com",
        "subject": "Application: Lead Data & BI Architect — 0 Days Notice (Pradeep Thallapelly)"
    }
]

BODY_TEMPLATE = """Hi Hiring Team,

I hope you're having a great week.

I am writing to express my strong interest in the {role} position. With over 6 years of enterprise data engineering, cloud analytics, and modern lakehouse architecture experience (Databricks, Microsoft Fabric, Snowflake, dbt Core, Google BigQuery, Qlik Sense, and SQL Server), I am eager to contribute to your data initiatives.

Here is a brief overview of my qualifications:
- **Modern Lakehouse & Data Pipelines:** Extensive experience designing scalable ELT/ETL pipelines, CDC replication, Apache Spark/Databricks, Snowflake, and Microsoft Fabric estates.
- **BI & Advanced Analytics:** Certified Qlik Sense Data Architect & Business Analyst, advanced Power BI DAX modeling, RLS, and performance optimization.
- **Cloud & Database Engineering:** Hands-on expertise in AWS, Azure, Google Cloud, and high-performance SQL Server query optimization.
- **Availability:** Currently on a **0-day notice period**, fully available for remote engagement starting immediately.

You can reach me directly at **${CANDIDATE_PHONE}** or via email at `depradeep64@gmail.com`.

Please find my resume attached. You can also view my live professional profiles below:
- **LinkedIn:** https://linkedin.com/in/pradeep-thallapelly
- **GitHub:** https://github.com/pradeep-thallapelly

I look forward to discussing how my background aligns with your team's goals.

Best regards,

Pradeep Thallapelly
Senior Data & Lakehouse Engineer
Phone: ${CANDIDATE_PHONE}
Email: depradeep64@gmail.com
LinkedIn: https://linkedin.com/in/pradeep-thallapelly
GitHub: https://github.com/pradeep-thallapelly
"""

def log_application(company, role, email, subject):
    master_log = "GlobalCareer-AI-Engine/data/new_outreach_log.csv"
    today = datetime.now().strftime("%Y-%m-%d")
    d7 = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    d14 = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")

    row = [
        today, company, role, "Direct Email", email,
        "Applied / Dispatched", subject, d7, d14, "No", "No",
        "Automated global remote batch dispatch with full professional links & Outlook CC."
    ]

    file_exists = os.path.exists(master_log)
    with open(master_log, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Date", "Company", "Role", "Channel", "Recruiter_Email", "Status", "Sent_Subject", "Follow_Up_Date_7d", "Follow_Up_Date_14d", "Response_Received", "Interview_Scheduled", "Notes"])
        writer.writerow(row)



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

def dispatch_all():
    print(f"Connecting to SMTP server ({SMTP_SERVER}) for batch global remote outreach...")
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SMTP_PASS)

        for target in TARGETS:
            msg = MIMEMultipart()
            msg['From'] = SENDER_EMAIL
            msg['To'] = target['email']
            msg['Cc'] = OUTLOOK_CC
            msg['Subject'] = target['subject']

            body = BODY_TEMPLATE.format(role=target['role'])
            msg.attach(MIMEText(body, 'plain'))

            _attach_resume(msg)
            recipients = [target['email'], OUTLOOK_CC]
            server.sendmail(SENDER_EMAIL, recipients, msg.as_string())
            log_application(target['company'], target['role'], target['email'], target['subject'])
            print(f"✅ Sent application to {target['company']} ({target['email']}) for {target['role']}")

        server.quit()
        print("🎉 Successfully dispatched all batch global remote applications!")
    except Exception as e:
        print(f"❌ Batch dispatch failed: {e}")

if __name__ == "__main__":
    dispatch_all()
