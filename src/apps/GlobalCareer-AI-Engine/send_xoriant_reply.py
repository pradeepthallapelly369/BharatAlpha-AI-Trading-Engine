#!/usr/bin/env python3
"""
Auto-respond to Srikala Elpula (Xoriant Corporation) regarding the Databricks Data Architect role
with complete candidate profile details and interview availability.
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
RECIPIENT = "Srikala.Elpula@Xoriant.com"
CC_RECIPIENT = "pradeep.thallapelly369@outlook.com"

SUBJECT = "Re: Databricks Data Architect Opportunity — Pradeep Thallapelly (0 Days Notice)"

BODY = """Hi Srikala,

Thank you for reaching out! I am very interested in the Databricks Data Architect (Lakehouse & Agentic AI) position with Xoriant.

With extensive hands-on expertise in Databricks Lakehouse architecture, Unity Catalog governance, PySpark, AWS S3 integration, and modern data engineering/GenAI workflows, this role aligns perfectly with my background.

Please find my requested candidate details below:

- Full Legal Name : Pradeep Thallapelly
- Experience : 6.4+ Years (Extensive Databricks, PySpark, Lakehouse & Cloud Data Architecture)
- Email : depradeep64@gmail.com / pradeep.thallapelly369@outlook.com
- Number : ${CANDIDATE_PHONE}
- Current CTC : As per industry standard / Negotiable
- Expected CTC : As per industry standard / Negotiable
- Notice Period : 0 Days (Immediate Joiner)
- Last Working Day : Immediately Available
- Current Location along with the pin code : Hyderabad, Telangana - 500081
- Preferred Location : Pune / Mumbai Hybrid / Remote / Offshore Client-Facing
- LinkedIn ID : https://linkedin.com/in/pradeep-thallapelly
- Interview Availability : Monday to Friday, 9:00 AM – 7:00 PM IST (Flexible)

Please find my updated ATS-compliant resume attached / linked below:
- **LinkedIn:** https://linkedin.com/in/pradeep-thallapelly
- **GitHub:** https://github.com/pradeep-thallapelly

I look forward to connecting with you and the hiring team to discuss how my expertise in Databricks Lakehouse, Unity Catalog, and data pipelines can deliver exceptional value for your client engagement.

Best regards,

Pradeep Thallapelly
Senior Data & Lakehouse Architect
Phone: ${CANDIDATE_PHONE}
Email: depradeep64@gmail.com
LinkedIn: https://linkedin.com/in/pradeep-thallapelly
GitHub: https://github.com/pradeep-thallapelly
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

def send_reply():
    print(f"Connecting to SMTP server to reply to {RECIPIENT}...")
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SMTP_PASS)

        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = RECIPIENT
        msg['Cc'] = CC_RECIPIENT
        msg['Subject'] = SUBJECT
        msg.attach(MIMEText(BODY, 'plain'))

        _attach_resume(msg)
        recipients = [RECIPIENT, CC_RECIPIENT]
        server.sendmail(SENDER_EMAIL, recipients, msg.as_string())
        server.quit()
        print("✅ Successfully sent professional reply to Srikala Elpula at Xoriant Corporation!")
    except Exception as e:
        print(f"❌ Failed to send reply: {e}")

if __name__ == "__main__":
    send_reply()
