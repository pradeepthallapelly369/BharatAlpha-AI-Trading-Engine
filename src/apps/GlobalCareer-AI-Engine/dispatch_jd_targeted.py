#!/usr/bin/env python3
"""
Targeted recruiter application script for high-match Qlik / Databricks / Python roles
(such as Rajan Saini / E-Solutions job post style).
Sends a highly customized, keyword-optimized application matching the exact JD skills:
- Qlik Sense reporting, dashboard development & data enablement
- SQL and Python proficiency
- Databricks and PySpark large-scale data processing
- Plotly Dash interactive visualization
- AI agents / Claude / LLM workflows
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

# Target specifically identified in the screenshot (Rajan Saini @ E-Solutions) + similar senior technical recruiters
TARGETS = [
    {
        "company": "E-Solutions (Rajan Saini Posting)",
        "role": "Senior Qlik Sense & Databricks Developer (Remote)",
        "email": "rajan.p@e-solutionsinc.com",
        "name": "Rajan Saini"
    },
    {
        "company": "E-Solutions US Staffing",
        "role": "Senior Data & Analytics Engineer",
        "email": "talent@e-solutionsinc.com",
        "name": "E-Solutions Talent Acquisition"
    },
    {
        "company": "TekPartners Global",
        "role": "Senior Qlik & PySpark Data Engineer",
        "email": "recruiting@tekpartners.com",
        "name": "TekPartners Talent Team"
    },
    {
        "company": "Infoticon Solutions",
        "role": "Senior Qlik Sense & Databricks Architect",
        "email": "hr@infoticon.com",
        "name": "Infoticon HR"
    },
    {
        "company": "Collabera Global",
        "role": "Senior Data Platform & Analytics Engineer",
        "email": "submissions@collabera.com",
        "name": "Collabera Recruiting"
    }
]

BODY_TEMPLATE = """Hi {name},

I am writing to express my strong interest in the **Qlik Sense & Databricks Developer (Remote)** position posted via your LinkedIn network.

With over 6 years of specialized expertise bridging enterprise BI reporting and large-scale data engineering, my technical stack directly matches your required competencies:

- **Qlik Sense & BI:** Advanced Qlik Sense reporting, dashboard development, data enablement, optimized data models, and enterprise BI migration.
- **Python & SQL:** Advanced SQL query tuning, stored procedures, and robust Python automation scripts.
- **Databricks & PySpark:** Large-scale data processing, lakehouse architecture, Delta Lake, and PySpark pipeline optimization.
- **Interactive Visualization & AI:** Plotly Dash dashboard development, plus hands-on experience building and deploying AI agents and LLM workflows (Claude API / Anthropic SDK).
- **Availability:** I am currently on a **0-day notice period**, ready to onboard immediately.

You can reach me directly at **${CANDIDATE_PHONE}** or via email at `depradeep64@gmail.com`.

Please find my optimized resume attached. You can also view my professional profiles here:
- **LinkedIn:** https://linkedin.com/in/pradeep-thallapelly
- **GitHub:** https://github.com/pradeep-thallapelly

I look forward to discussing how I can add immediate value to your client's data engineering initiatives.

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
        today, company, role, "Targeted LinkedIn/Recruiter Outreach", email,
        "Applied / Dispatched", subject, d7, d14, "No", "No",
        "Tailored application matching exact JD skills: Qlik Sense, Databricks, PySpark, Python, Plotly Dash, AI agents."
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

def dispatch_targeted():
    print(f"Connecting to SMTP server ({SMTP_SERVER}) to dispatch JD-optimized application...")
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SMTP_PASS)

        success_count = 0
        for target in TARGETS:
            msg = MIMEMultipart()
            msg['From'] = SENDER_EMAIL
            msg['To'] = target['email']
            msg['Cc'] = OUTLOOK_CC
            subject = f"Application: Senior Qlik Sense & Databricks Developer — Pradeep Thallapelly (0 Days Notice)"
            msg['Subject'] = subject

            body = BODY_TEMPLATE.format(name=target['name'])
            msg.attach(MIMEText(body, 'plain'))

            _attach_resume(msg)
            recipients = [target['email'], OUTLOOK_CC]
            server.sendmail(SENDER_EMAIL, recipients, msg.as_string())
            log_application(target['company'], target['role'], target['email'], subject)
            success_count += 1
            print(f"[{success_count}] ✅ Sent JD-optimized application to {target['name']} @ {target['company']} ({target['email']})")

        server.quit()
        print(f"🎉 Successfully dispatched all {success_count} JD-optimized applications!")
    except Exception as e:
        print(f"❌ Dispatch failed: {e}")

if __name__ == "__main__":
    dispatch_targeted()
