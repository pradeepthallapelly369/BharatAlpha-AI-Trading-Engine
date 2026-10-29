#!/usr/bin/env python3
"""
Direct Recruiter Dispatcher
Sends high-converting, tailored C2C / Remote Contract pitches directly
to verified human technical recruiters with resume attached.
"""
import os
import sys
import time
import random
import sqlite3
import smtplib
import ssl
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import dotenv_values

WORKSPACE_ROOT = "/home/upc/every_thing_claude"
ENGINE_ROOT = os.path.join(WORKSPACE_ROOT, "src", "apps", "GlobalCareer-AI-Engine")
DB_PATH = os.path.join(ENGINE_ROOT, "data", "applications.db")
RESUME_PDF_PATH = "/home/upc/Downloads/Pradeep_Thallapelly_Resume_Senior_DE.pdf"

# Credentials
cfg = dotenv_values(os.path.join(ENGINE_ROOT, ".env"))
GMAIL_USER = cfg.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
GMAIL_PASS = (cfg.get("SMTP_APP_PASSWORD") or cfg.get("GMAIL_SMTP_PASSWORD") or "").strip().replace(' ', '').replace('"', '').replace("'", "")
TARGET_CC = cfg.get("TARGET_EMAIL", "pradeep.thallapelly369@outlook.com")

RECRUITERS = [
    {
        "name": "Avinash J.",
        "company": "Blue Swan Technologies",
        "email": "ajayaram@blueswantech.com",
        "role": "Senior Data Engineer (dbt, Snowflake, Databricks)",
        "rate": "$55/hr C2C"
    },
    {
        "name": "Venkat R.",
        "company": "BV Teck",
        "email": "venkat.r@bvteck.com",
        "role": "Lead Data Platform Architect / Data Engineer",
        "rate": "$65 - $75/hr C2C"
    },
    {
        "name": "Gayam Venkat",
        "company": "Siri InfoSolutions Inc.",
        "email": "venkat.g@siriinfoinc.com",
        "role": "Senior Data Engineer / Data Platform Specialist",
        "rate": "$51 - $60/hr C2C"
    },
    {
        "name": "Technical Recruiting Lead",
        "company": "Revstar Consulting",
        "email": "hr@revstarconsulting.com",
        "role": "Data & AI Engineer (Databricks / PySpark / Cloud ETL)",
        "rate": "$55 - $65/hr C2C"
    },
    {
        "name": "Executive Talent Sourcing",
        "company": "Radiology Partners",
        "email": "talent@radpartners.com",
        "role": "Lead Data Strategy & Enterprise BI Engineer",
        "rate": "Competitive USD Contract"
    },
    {
        "name": "Talent Operations Team",
        "company": "LendingTree",
        "email": "humanresources@lendingtree.com",
        "role": "Data & Analytics Platform Specialist",
        "rate": "Market Rate Contract"
    },
    {
        "name": "Talent Acquisition Operations",
        "company": "iRhythm Technologies",
        "email": "taops@irhythmtech.com",
        "role": "Global Data Infrastructure & Analytics Engineer",
        "rate": "Market Rate Contract"
    },
    {
        "name": "Contract Staffing Team",
        "company": "Vertex Pharmaceuticals",
        "email": "tempstaffing@vrtx.com",
        "role": "Data Warehousing & BI Analytics Specialist",
        "rate": "Market Rate Contract"
    },
    {
        "name": "Executive Talent Team",
        "company": "Harman International",
        "email": "harmancareers@harman.com",
        "role": "Principal Data Engineering & Cloud Architecture",
        "rate": "Market Rate Contract"
    },
    {
        "name": "Talent Acquisition Team",
        "company": "Fiserv",
        "email": "askhr.us@fiserv.com",
        "role": "Senior Data Analyst / Data Engineer",
        "rate": "Competitive USD Contract"
    }
]

def attach_pdf(msg, filepath):
    if not os.path.exists(filepath):
        print(f"❌ Resume attachment not found: {filepath}")
        return False
    try:
        with open(filepath, "rb") as f:
            part = MIMEBase("application", "pdf")
            part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition", f'attachment; filename="{os.path.basename(filepath)}"')
        msg.attach(part)
        return True
    except Exception as e:
        print(f"❌ Attachment error: {e}")
        return False

def dispatch():
    print("="*75)
    print("🚀 DIRECT HUMAN RECRUITER C2C OUTREACH ENGINE")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}")
    print(f"Sender: {GMAIL_USER} | CC / Reply-To: {TARGET_CC}")
    print(f"Total Targets: {len(RECRUITERS)}")
    print("="*75)

    if not GMAIL_PASS:
        print("❌ Gmail password missing!")
        return

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    success_count = 0

    for idx, rec in enumerate(RECRUITERS, 1):
        name = rec["name"]
        first_name = name.split()[0] if " " in name and not name.endswith("Team") and not name.endswith("Lead") else f"{rec['company']} Recruiting Team"
        comp = rec["company"]
        rec_email = rec["email"]
        role = rec["role"]
        rate = rec["rate"]

        print(f"\n[{idx}/{len(RECRUITERS)}] ✉️ Dispatching to {rec_email} ({name} @ {comp})...")
        print(f"       Target Role: {role} ({rate})")

        subject = f"C2C Senior Data Engineer (6.4+ Yrs - Databricks, dbt, SQL) for your open contract reqs — Pradeep Thallapelly"

        body_plain = f"""Hi {first_name},

I saw your open Senior Data Engineer / Data Platform contract requirements at {comp}.

I am a Senior Data Engineer & Technical Lead with 6.4+ years of enterprise experience (Databricks SQL, PySpark, dbt Core/Cloud, Snowflake, and Power BI/Fabric) across Tier-1 banking and analytics platforms.

Key Engagement & Availability Details:
• Availability: Immediately available for 100% remote C2C / B2B contracting.
• Legal & Payroll: Billed seamlessly via Wise Business or Deel (zero US visa or payroll tax friction for your client).
• Timezone: 4–5 hours daily overlap with US Eastern (EST) / full UK overlap.
• Target Rate: $60 – $65/hr USD C2C (flexible based on contract duration).

I have attached my resume (Pradeep_Thallapelly_Resume_Senior_DE.pdf) for your review. Are you free for a quick 10-minute introductory call tomorrow to discuss your client's deliverables?

Best regards,

Pradeep Thallapelly
Senior Data Engineer & Technical Lead
📱 +91-8886551138
📧 pradeep.thallapelly369@outlook.com
🔗 LinkedIn: https://linkedin.com/in/pradeep-thallapelly-890b17312
"""

        body_html = f"""<!DOCTYPE html>
<html>
<body style="font-family:-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; font-size:14px; line-height:1.6; color:#0f172a; margin:0; padding:15px; background-color:#f8fafc;">
  <div style="max-width:620px; background:#ffffff; border:1px solid #e2e8f0; border-radius:10px; padding:25px; box-shadow:0 2px 8px rgba(0,0,0,0.04);">
    <p style="margin-top:0;">Hi {first_name},</p>

    <p>I saw your open Senior Data Engineer / Data Platform contract requirements at <strong>{comp}</strong>.</p>

    <p>I am a <strong>Senior Data Engineer & Technical Lead</strong> with <strong>6.4+ years of enterprise experience</strong> (Databricks SQL, PySpark, dbt Core/Cloud, Snowflake, and Power BI/Fabric) across Tier-1 banking and analytics platforms.</p>

    <p style="margin-bottom:6px; font-weight:700; color:#1e293b;">Key Engagement & Availability Details:</p>
    <ul style="padding-left:20px; margin-top:4px; margin-bottom:18px;">
      <li style="margin-bottom:6px;"><strong>Availability:</strong> Immediately available for 100% remote C2C / B2B contracting.</li>
      <li style="margin-bottom:6px;"><strong>Legal & Payroll:</strong> Billed seamlessly via Wise Business or Deel (zero US visa or payroll tax friction for your client).</li>
      <li style="margin-bottom:6px;"><strong>Timezone Overlap:</strong> 4–5 hours daily overlap with US Eastern (EST) / full UK overlap.</li>
      <li style="margin-bottom:6px;"><strong>Target Rate:</strong> $60 – $65/hr USD C2C (flexible based on contract duration).</li>
    </ul>

    <p>I have attached my resume (<strong>Pradeep_Thallapelly_Resume_Senior_DE.pdf</strong>) for your review. Are you free for a quick 10-minute introductory call tomorrow to discuss your client's deliverables?</p>

    <div style="margin-top:25px; padding-top:18px; border-top:1px solid #e2e8f0;">
      <p style="margin:0; font-weight:700; color:#1e293b; font-size:15px;">Pradeep Thallapelly</p>
      <p style="margin:2px 0 6px 0; color:#64748b; font-size:13px;">Senior Data Engineer | Technical Lead</p>
      <p style="margin:0; font-size:13px; color:#334155;">
        📱 +91-8886551138 &nbsp;|&nbsp; 
        📧 <a href="mailto:pradeep.thallapelly369@outlook.com" style="color:#0284c7; text-decoration:none;">pradeep.thallapelly369@outlook.com</a><br>
        🔗 <a href="https://linkedin.com/in/pradeep-thallapelly-890b17312" style="color:#0284c7; text-decoration:none;">LinkedIn Profile</a>
      </p>
    </div>
  </div>
</body>
</html>
"""

        msg = MIMEMultipart("alternative")
        msg["From"] = f"Pradeep Thallapelly <{GMAIL_USER}>"
        msg["To"] = rec_email
        msg["Cc"] = TARGET_CC
        msg["Reply-To"] = TARGET_CC
        msg["Subject"] = subject

        msg.attach(MIMEText(body_plain, "plain"))
        msg.attach(MIMEText(body_html, "html"))

        if not attach_pdf(msg, RESUME_PDF_PATH):
            print("⚠️ Skipping email due to missing attachment.")
            continue

        all_recipients = [rec_email, TARGET_CC]

        try:
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
                server.starttls(context=ssl.create_default_context())
                server.login(GMAIL_USER, GMAIL_PASS)
                server.sendmail(GMAIL_USER, all_recipients, msg.as_string())
            print(f"       ✅ Successfully delivered to {rec_email} and CC'd to {TARGET_CC}!")
            success_count += 1

            # Log to DB
            now_iso = datetime.now().isoformat()
            try:
                c.execute('''
                INSERT INTO cold_emails (job_id, to_email, subject, body, sent_at, status)
                VALUES (?, ?, ?, ?, ?, 'sent')
                ''', (f"direct_{comp[:10]}", rec_email, subject, body_plain, now_iso))
                conn.commit()
            except Exception as e:
                print(f"⚠️ DB log warning: {e}")

            # Pacing delay between sends (8 - 12s)
            delay = random.uniform(8.0, 12.0)
            print(f"       ⏳ Pacing pause: {delay:.1f}s before next recruiter...")
            time.sleep(delay)

        except Exception as e:
            print(f"       ❌ Delivery error to {rec_email}: {e}")

    conn.close()
    print("\n" + "="*75)
    print(f"🎉 DIRECT RECRUITER DISPATCH COMPLETE: {success_count}/{len(RECRUITERS)} delivered successfully!")
    print("="*75)

if __name__ == "__main__":
    dispatch()
