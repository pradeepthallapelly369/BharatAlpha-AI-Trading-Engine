#!/usr/bin/env python3
"""
Send human-written application email to Selvaganesh S at Lorven Technologies
for the Power BI Engineer role using config from .env
"""

import os
from pathlib import Path
import smtplib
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

RECIPIENT_EMAIL = "selva.s@lorventech.com"
RECIPIENT_NAME = "Selvaganesh S"

SUBJECT = "Application: Senior Power BI & Microsoft Fabric Engineer — 0 Days Notice (Pradeep Thallapelly)"

BODY = """Hi Selvaganesh,

I hope you're having a great week.

I came across your requirement for the Power BI Engineer position at Lorven Technologies and wanted to apply directly. With over 6 years of experience in enterprise analytics, advanced DAX, data modeling, and Microsoft Fabric / Power BI ecosystem development, I am confident I would be a great fit for your client's needs.

Here is a quick overview of how my background matches the role requirements:
- **Power BI & Fabric Expertise:** Extensive hands-on experience designing scalable analytics data models, paginated reports, advanced DAX, Power Query, incremental refresh, and row-level security (RLS).
- **Stakeholder Collaboration & Demos:** 3+ years directly engaging business and IT stakeholders, conducting client demos, and translating complex business requirements into robust reporting solutions.
- **Migration Experience:** Strong background in migrating legacy BI platforms to Power BI and Microsoft Fabric, plus secondary expertise in Qlik and healthcare data domains.
- **Availability:** I am currently on a **0-day notice period**, fully available for full-time remote opportunities starting immediately.

You can reach me directly at **${CANDIDATE_PHONE}** or via email at `depradeep64@gmail.com`.

I have attached my resume and portfolio details for your review. Please let me know when would be a good time for a quick introductory chat this week.

Best regards,

Pradeep Thallapelly
Senior Data & Analytics Engineer / Power BI & Fabric Lead
Phone: ${CANDIDATE_PHONE}
Email: depradeep64@gmail.com
LinkedIn: https://linkedin.com/in/pradeep-thallapelly
"""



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
        print("✅ Email sent successfully to Selvaganesh S with CC to Outlook!")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")

if __name__ == "__main__":
    send_email()
