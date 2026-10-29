#!/usr/bin/env python3
"""
Autonomous 100 Direct HR & Recruiter Outreach Dispatcher
Sends tailored, high-converting C2C / Remote Contract pitches directly
to verified human HRs, technical recruiters, and hiring managers with resume attached.
"""
import os
import sys
import time
import random
import sqlite3
import smtplib
import ssl
import csv
import argparse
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
INPUT_CSV = "/home/upc/Downloads/HR_Direct_100_Final.csv"

# Credentials
cfg = dotenv_values(os.path.join(ENGINE_ROOT, ".env"))
GMAIL_USER = cfg.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
GMAIL_PASS = (cfg.get("SMTP_APP_PASSWORD") or cfg.get("GMAIL_SMTP_PASSWORD") or "").strip().replace(' ', '').replace('"', '').replace("'", "")
TARGET_CC = cfg.get("TARGET_EMAIL", "pradeep.thallapelly369@outlook.com")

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

def dispatch(limit=None, dry_run=False):
    print("="*80)
    print("🚀 DISPATCHING TAILORED PITCHES TO VERIFIED DIRECT HR & RECRUITER CONTACTS")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}")
    print(f"Sender: {GMAIL_USER} | CC / Reply-To: {TARGET_CC}")
    print(f"Attachment: {os.path.basename(RESUME_PDF_PATH)} ({os.path.getsize(RESUME_PDF_PATH)} bytes)")
    print(f"Dry Run: {dry_run} | Limit: {limit or 'ALL'}")
    print("="*80)

    if not GMAIL_PASS and not dry_run:
        print("❌ Gmail password missing!")
        return

    # Load leads
    with open(INPUT_CSV, mode='r', encoding='utf-8') as f:
        leads = list(csv.DictReader(f))

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Load already sent
    cur.execute("SELECT LOWER(to_email) FROM cold_emails WHERE to_email IS NOT NULL")
    already_contacted = set(r[0].strip().lower() for r in cur.fetchall() if r[0])

    pending_leads = [l for l in leads if l['email'].lower() not in already_contacted]
    print(f"Total leads in CSV: {len(leads)} | Already contacted: {len(leads) - len(pending_leads)} | Ready to send: {len(pending_leads)}")

    if limit:
        pending_leads = pending_leads[:limit]

    print(f"\nTargeting {len(pending_leads)} direct recruiters in this execution.\n")

    success_count = 0
    fail_count = 0

    for idx, rec in enumerate(pending_leads, 1):
        rec_email = rec["email"].strip()
        raw_name = rec["name"].strip()
        comp = rec["company"].strip()
        role = rec.get("role", "Senior Data Engineer / Data Platform Specialist").strip()

        # Currency and rate tuning
        is_eu = any(rec_email.endswith(tld) for tld in ['.de', '.fr', '.nl', '.eu', '.uk', '.es', '.it', '.at', '.ch'])
        if is_eu:
            rate_str = "€55 – €65/hr EUR Contract"
            overlap_str = "Full UK & European business hours overlap"
        else:
            rate_str = "$60 – $65/hr USD C2C"
            overlap_str = "4–5 hours daily overlap with US Eastern (EST) / CST"

        # Determine greeting name
        if " " in raw_name and not raw_name.endswith("Team") and not raw_name.endswith("Lead") and not raw_name.endswith("Recruiter"):
            first_name = raw_name.split()[0].capitalize()
        else:
            first_name = f"{comp} Hiring Team"

        subject = f"C2C Senior Data Engineer (6.4+ Yrs - Databricks, dbt, SQL) for your open contract reqs — Pradeep Thallapelly"

        body_plain = f"""Hi {first_name},

I noticed your open Senior Data Engineer / Data Platform contract requirements at {comp}.

I am a Senior Data Engineer & Technical Lead with 6.4+ years of enterprise experience (Databricks SQL, PySpark, dbt Core/Cloud, Snowflake, and Power BI/Fabric) across Tier-1 banking and analytics platforms.

Key Engagement & Availability Details:
• Availability: Immediately available for 100% remote C2C / B2B contracting.
• Legal & Payroll: Billed seamlessly via Wise Business or Deel (zero US visa or payroll tax friction for your client).
• Timezone: {overlap_str}.
• Target Rate: {rate_str} (flexible based on contract duration).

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

    <p>I noticed your open Senior Data Engineer / Data Platform contract requirements at <strong>{comp}</strong>.</p>

    <p>I am a <strong>Senior Data Engineer & Technical Lead</strong> with <strong>6.4+ years of enterprise experience</strong> (Databricks SQL, PySpark, dbt Core/Cloud, Snowflake, and Power BI/Fabric) across Tier-1 banking and analytics platforms.</p>

    <p style="margin-bottom:6px; font-weight:700; color:#1e293b;">Key Engagement & Availability Details:</p>
    <ul style="padding-left:20px; margin-top:4px; margin-bottom:18px;">
      <li style="margin-bottom:6px;"><strong>Availability:</strong> Immediately available for 100% remote C2C / B2B contracting.</li>
      <li style="margin-bottom:6px;"><strong>Legal & Payroll:</strong> Billed seamlessly via Wise Business or Deel (zero US/EU visa or payroll tax friction for your client).</li>
      <li style="margin-bottom:6px;"><strong>Timezone Overlap:</strong> {overlap_str}.</li>
      <li style="margin-bottom:6px;"><strong>Target Rate:</strong> {rate_str} (flexible based on contract duration).</li>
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

        print(f"[{idx}/{len(pending_leads)}] ✉️ Dispatching to {rec_email} ({first_name} @ {comp})...")

        if dry_run:
            print(f"   [DRY RUN] Would send to {rec_email}")
            success_count += 1
            continue

        msg = MIMEMultipart("alternative")
        msg["From"] = f"Pradeep Thallapelly <{GMAIL_USER}>"
        msg["To"] = rec_email
        msg["Cc"] = TARGET_CC
        msg["Reply-To"] = TARGET_CC
        msg["Subject"] = subject

        msg.attach(MIMEText(body_plain, "plain"))
        msg.attach(MIMEText(body_html, "html"))

        if not attach_pdf(msg, RESUME_PDF_PATH):
            print("   ⚠️ Skipping due to missing attachment.")
            fail_count += 1
            continue

        all_recipients = [rec_email, TARGET_CC]

        try:
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
                server.starttls(context=ssl.create_default_context())
                server.login(GMAIL_USER, GMAIL_PASS)
                server.sendmail(GMAIL_USER, all_recipients, msg.as_string())

            # Log to DB
            cur.execute("""
            INSERT INTO cold_emails (job_id, to_email, subject, body, sent_at, status)
            VALUES (?, ?, ?, ?, datetime('now'), 'sent')
            """, (
                f"direct_hr_{rec_email}",
                rec_email,
                subject,
                body_plain
            ))
            conn.commit()

            print(f"   ✅ Delivered to {rec_email} | CC: {TARGET_CC}")
            success_count += 1

            # Safe spacing delay
            if idx < len(pending_leads):
                delay = random.uniform(4.5, 7.5)
                time.sleep(delay)

        except Exception as e:
            print(f"   ❌ Delivery failed to {rec_email}: {e}")
            fail_count += 1
            time.sleep(5)

    conn.close()

    print("\n" + "="*80)
    print(f"🏁 DISPATCH COMPLETED: {success_count} Delivered | {fail_count} Failed")
    print("="*80)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None, help="Limit number of emails to send")
    parser.add_argument("--dry-run", action="store_true", help="Simulate send without hitting SMTP")
    args = parser.parse_args()
    dispatch(limit=args.limit, dry_run=args.dry_run)
