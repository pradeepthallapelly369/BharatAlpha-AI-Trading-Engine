import os
import time
import random
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", "QlikHunter", ".env"))

import lead_store

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 465
SMTP_USER = os.environ.get("SMTP_EMAIL", "depradeep64@gmail.com")
SMTP_PASS = os.environ.get("SMTP_APP_PASSWORD")
SENDER_NAME = "Pradeep Thallapelly"
REPLY_TO = os.environ.get("TARGET_EMAIL", "pradeep.thallapelly369@outlook.com")
CC_EMAIL = os.environ.get("TARGET_EMAIL", "pradeep.thallapelly369@outlook.com")

RESUME_DOCX = "/home/upc/Downloads/Pradeep_Thallapelly_Resume_DE.docx"
RESUME_PDF = "/home/upc/Downloads/Pradeep_Thallapelly_ATS_Resume.pdf"

def generate_cold_pitch(lead):
    recruiter_name = lead.get("recruiter_name") or "Hiring Manager"
    if " " in recruiter_name:
        first_name = recruiter_name.split()[0]
    else:
        first_name = recruiter_name
        
    job_title = lead.get("job_title") or "Senior Data Engineer"
    required_skills = lead.get("required_skills") or "dbt, Snowflake, Databricks, SQL"
    rate_comp = lead.get("rate_comp") or "Market Rate"

    subject = f"Application: {job_title} (Remote C2C | 6.4+ Yrs - dbt, Snowflake, Databricks) - Pradeep Thallapelly"

    body_html = f"""<!DOCTYPE html>
<html>
<body style="font-family:'Segoe UI', Arial, sans-serif; font-size:14px; line-height:1.6; color:#1e293b;">
<p>Hi {first_name},</p>

<p>I came across your urgent requirement for the <strong>{job_title}</strong> role ({rate_comp}) and wanted to reach out directly with my profile.</p>

<p>I am a <strong>Senior Data Engineer & Technical Lead</strong> with <strong>6.4 years of enterprise experience</strong> delivering end-to-end data pipelines, modern data stack migrations, and high-performance analytics:</p>

<ul>
  <li><strong>Modern Data Stack & Transformations:</strong> Extensive hands-on experience building and deploying modular <strong>dbt Core / dbt Cloud</strong> models, data quality schema tests, and CI/CD pipelines with GitHub Actions.</li>
  <li><strong>Data Warehouses & Cloud Platforms:</strong> Production expertise across <strong>Snowflake, Databricks (Databricks SQL / PySpark), and Google BigQuery</strong> for enterprise banking and insurance clients.</li>
  <li><strong>Data Integration & ETL/ELT:</strong> Led end-to-end migrations converting legacy ETL into high-throughput SQL and dbt models with automated AI-agent data reconciliation.</li>
  <li><strong>BI & Analytics Foundation:</strong> 100+ production dashboards delivered across Qlik Sense, Qlik Cloud, and Power BI/Microsoft Fabric.</li>
</ul>

<p><strong>Availability & Engagement:</strong><br>
I am immediately available for remote contract engagements (C2C / W2 / Fixed-Term) and can comfortably overlap with US / EST / European business hours.</p>

<p>I have attached my detailed resume (<strong>Pradeep_Thallapelly_Resume_DE.docx</strong>) for your review. I would welcome the opportunity for a quick conversation this week to discuss how I can immediately add value to your client.</p>

<p>Best regards,<br>
<strong>Pradeep Thallapelly</strong><br>
Senior Data Engineer | Technical Lead<br>
📱 +91-8886551138<br>
✉️ <a href="mailto:{REPLY_TO}">{REPLY_TO}</a><br>
🔗 <a href="https://linkedin.com/in/pradeep-thallapelly-890b17312">linkedin.com/in/pradeep-thallapelly-890b17312</a><br>
📍 Open to Remote — Global / US & EU Overlap
</p>
</body>
</html>
"""

    body_plain = f"""Hi {first_name},

I came across your urgent requirement for the {job_title} role ({rate_comp}) and wanted to reach out directly with my profile.

I am a Senior Data Engineer & Technical Lead with 6.4 years of enterprise experience delivering end-to-end data pipelines, modern data stack migrations, and high-performance analytics:
- Modern Data Stack: Hands-on experience building and deploying modular dbt Core/dbt Cloud models, data quality tests, and CI/CD pipelines.
- Data Warehouses & Cloud Platforms: Production expertise across Snowflake, Databricks (Databricks SQL / PySpark), and Google BigQuery.
- Data Integration & ETL/ELT: Led end-to-end migrations with automated AI-agent data reconciliation.
- BI & Analytics: 100+ production dashboards delivered across Qlik Sense, Qlik Cloud, and Power BI/Fabric.

Availability & Engagement:
I am immediately available for remote contract engagements (C2C / W2) with full overlap across US / EST / EU business hours.

My detailed resume is attached (Pradeep_Thallapelly_Resume_DE.docx). I look forward to connecting with you.

Best regards,
Pradeep Thallapelly
Senior Data Engineer | Technical Lead
Phone: +91-8886551138
Email: {REPLY_TO}
LinkedIn: https://linkedin.com/in/pradeep-thallapelly-890b17312
"""
    return subject, body_html, body_plain

def attach_file(msg, filepath):
    if not os.path.exists(filepath):
        print(f"[ColdEmailer Warning] Attachment file not found: {filepath}")
        return False
    try:
        filename = os.path.basename(filepath)
        with open(filepath, "rb") as f:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f'attachment; filename="{filename}"')
        msg.attach(part)
        return True
    except Exception as e:
        print(f"[ColdEmailer Error] Failed to attach {filepath}: {e}")
        return False

def send_cold_email(lead, test_mode=False, dry_run=False):
    target_recipient = REPLY_TO if test_mode else lead["email"]
    subject, html_body, plain_body = generate_cold_pitch(lead)

    if test_mode:
        subject = f"[TEST PREVIEW] {subject} (Intended for: {lead['email']})"

    print(f"\n[ColdEmailer] Preparing email to: {target_recipient}")
    print(f"  Subject: {subject}")
    print(f"  Role: {lead.get('job_title')} @ {lead.get('company')}")
    print(f"  Match Score: {lead.get('match_score')}%")

    if dry_run:
        print("  [DRY RUN] Email not sent.")
        return True

    if not SMTP_PASS:
        print("[ColdEmailer Error] Missing SMTP_APP_PASSWORD in .env")
        return False

    msg = MIMEMultipart("mixed")
    msg["Subject"] = subject
    msg["From"] = f"{SENDER_NAME} <{SMTP_USER}>"
    msg["To"] = target_recipient
    msg["Reply-To"] = REPLY_TO
    if not test_mode and CC_EMAIL and CC_EMAIL != target_recipient:
        msg["Cc"] = CC_EMAIL

    alt_part = MIMEMultipart("alternative")
    alt_part.attach(MIMEText(plain_body, "plain"))
    alt_part.attach(MIMEText(html_body, "html"))
    msg.attach(alt_part)

    attach_file(msg, RESUME_DOCX)
    if os.path.exists(RESUME_PDF):
        attach_file(msg, RESUME_PDF)

    try:
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT) as server:
            server.login(SMTP_USER, SMTP_PASS)
            recipients = [target_recipient]
            if not test_mode and CC_EMAIL and CC_EMAIL not in recipients:
                recipients.append(CC_EMAIL)
            server.sendmail(SMTP_USER, recipients, msg.as_string())
        
        print(f"[ColdEmailer] ✅ Email successfully sent to {target_recipient}")
        if not test_mode:
            lead_store.mark_lead_emailed(lead["email"], status="email_sent", notes="Cold email with resume dispatched")
        return True
    except Exception as e:
        print(f"[ColdEmailer Error] Dispatch failed to {target_recipient}: {e}")
        return False

def dispatch_pending_leads(test_mode=False, dry_run=False, min_match=40):
    leads = lead_store.get_pending_leads(min_match=min_match)
    print(f"[ColdEmailer] Found {len(leads)} pending leads with match >= {min_match}%")
    results = []
    for idx, lead in enumerate(leads, 1):
        success = send_cold_email(lead, test_mode=test_mode, dry_run=dry_run)
        results.append({"email": lead["email"], "success": success})
        if not dry_run and not test_mode and idx < len(leads):
            delay = random.uniform(3.5, 6.0)
            print(f"  [ColdEmailer] ⏳ Pausing {delay:.1f}s before next recipient to maintain SMTP hygiene...")
            time.sleep(delay)

    # Sync dashboards after dispatch
    if not dry_run:
        try:
            os.system(f"python3 {os.path.join(os.path.dirname(__file__), 'generate_leads_html.py')}")
        except Exception:
            pass

    return results

if __name__ == "__main__":
    import sys
    if "--test" in sys.argv:
        leads = lead_store.get_pending_leads(min_match=40)
        if leads:
            print("Sending test email preview to Pradeep's personal address...")
            send_cold_email(leads[0], test_mode=True)
        else:
            print("No pending leads found.")
    elif "--dry-run" in sys.argv:
        dispatch_pending_leads(dry_run=True)
    elif "--live" in sys.argv:
        dispatch_pending_leads(test_mode=False)
    else:
        print("Usage: python3 cold_emailer.py [--test | --dry-run | --live]")
