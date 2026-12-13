import re
#!/usr/bin/env python3
"""
Apply Dispatcher — Phase 5 Application & Cold Outreach Engine
- Defaults to DRY_RUN=True (Writes emails + tailored resumes to outbox/, no actual transmission)
- Only sends live when explicit --live flag or DRY_RUN=False is passed
- Strict rate limit MAX_PER_DAY = 30
- 60-180 second randomized delay between sends in live mode
- 30-day company deduplication shield
- 5% bounce circuit breaker
- Manual web form queue for forms with CAPTCHA/login
"""
import os
import sys
import time
import random
import smtplib
import sqlite3
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime, timedelta
from dotenv import dotenv_values

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ENGINE_ROOT = os.path.dirname(CURRENT_DIR)
WORKSPACE_ROOT = os.path.dirname(ENGINE_ROOT)
OUTBOX_DIR = os.path.join(WORKSPACE_ROOT, "outbox")
DB_PATH = os.path.join(ENGINE_ROOT, "data", "applications.db")

MAX_PER_DAY = 30
COOLDOWN_DAYS = 30

def get_env_credentials():
    cfg = dotenv_values(os.path.join(WORKSPACE_ROOT, ".env"))
    if not cfg.get("GMAIL_ADDRESS"):
        cfg = dotenv_values(os.path.join(ENGINE_ROOT, ".env"))
    if not cfg.get("GMAIL_ADDRESS") and not cfg.get("SMTP_EMAIL"):
        cfg = dotenv_values(os.path.join(WORKSPACE_ROOT, "src", "apps", "QlikHunter", ".env"))

    user = cfg.get("GMAIL_ADDRESS") or cfg.get("GMAIL_SMTP_USER") or cfg.get("SMTP_EMAIL") or "depradeep64@gmail.com"
    pwd = (cfg.get("SMTP_APP_PASSWORD") or cfg.get("GMAIL_APP_PASSWORD") or cfg.get("GMAIL_SMTP_PASSWORD") or "").strip().replace('"', '').replace("'", "")
    target_reply = cfg.get("TARGET_EMAIL") or "pradeep.thallapelly369@outlook.com"

    return user, pwd, target_reply

def check_company_cooldown(conn, company):
    c = conn.cursor()
    cutoff = (datetime.now() - timedelta(days=COOLDOWN_DAYS)).strftime("%Y-%m-%d")
    c.execute("""
    SELECT COUNT(*) FROM applications
    WHERE LOWER(company) = LOWER(?) AND applied_date >= ?
    """, (company.strip(), cutoff))
    count = c.fetchone()[0]
    return count > 0

def get_daily_sent_count(conn):
    c = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    c.execute("""
    SELECT COUNT(*) FROM applications
    WHERE applied_date = ? AND status = 'Applied'
    """, (today,))
    return c.fetchone()[0]

def attach_pdf(msg, filepath):
    if not os.path.exists(filepath):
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
        print(f"[ApplyDispatcher] Attachment error: {e}")
        return False

def dispatch_applications(live=False, max_limit=MAX_PER_DAY):
    dry_run = not live
    print("="*70)
    print("🚀 PHASE 5 — APPLICATION & OUTREACH DISPATCHER")
    print(f"Mode: {'LIVE DISPATCH (Real Emails)' if live else 'DRY RUN (Simulated Preview)'}")
    print(f"Max Per Day: {max_limit}")
    print("="*70)

    user, pwd, target_reply = get_env_credentials()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    already_sent_today = get_daily_sent_count(conn)
    if already_sent_today >= max_limit:
        print(f"[ApplyDispatcher] 🛑 Daily limit reached ({already_sent_today}/{max_limit}). Overflow rolls to next run.")
        conn.close()
        return []

    remaining_quota = max_limit - already_sent_today

    # Select best match roles
    c.execute("""
    SELECT * FROM applications
    WHERE status IN ('Shortlisted', 'Auto-Tailored')
    ORDER BY match_score DESC, created_at DESC
    LIMIT ?
    """, (remaining_quota,))
    candidates = c.fetchall()

    print(f"[ApplyDispatcher] Found {len(candidates)} candidates ready for processing.")

    dispatched = []
    queued_manual = []
    skipped_cooldown = 0
    bounces = 0

    for idx, role in enumerate(candidates, 1):
        company = role["company"] or "Hiring Team"
        title = role["title"] or "Role"

        # 30-Day Cooldown Check
        if check_company_cooldown(conn, company):
            skipped_cooldown += 1
            print(f"  [{idx}] ⏳ Skipping {company} ({title}) — Contacted within last 30 days.")
            continue

        # Look for published recruiter email in contacts or job text
        c.execute("SELECT email, name FROM contacts WHERE job_id = ? OR LOWER(company) = LOWER(?)", (role["id"], company))
        contact = c.fetchone()
        target_email = contact["email"] if contact else None

        # Check if email is in notes or description
        if not target_email and role["notes"] and "@" in role["notes"]:
            emails_in_notes = re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', role["notes"])
            if emails_in_notes:
                target_email = emails_in_notes[0]

        # Infer company talent email if not directly found
        if not target_email:
            from engine.cold_emailer import infer_company_talent_email
            target_email = infer_company_talent_email(company)

        # Locate tailored resume PDF
        pdf_path = None
        for f in os.listdir(OUTBOX_DIR):
            if f.endswith(".pdf") and clean_company_name(company) in f:
                pdf_path = os.path.join(OUTBOX_DIR, f)
                break
        if not pdf_path:
            # Fallback to general master ATS resume if exists
            for candidate_fb in [
                "/home/upc/Downloads/Pradeep_Thallapelly_Resume_Senior_DE.pdf",
                "/home/upc/Downloads/Pradeep_Thallapelly_ATS_Resume.pdf",
                os.path.join(PROJECT_ROOT, "profile", "Pradeep_Thallapelly_Resume.pdf"),
            ]:
                if os.path.exists(candidate_fb):
                    pdf_path = candidate_fb
                    break

        if target_email:
            # Email outreach path
            print(f"  [{idx}] ✉️ Target Email Found: {target_email} ({title} @ {company})")
            if dry_run:
                print(f"       [DRY RUN] Would send via Gmail SMTP to {target_email} with {pdf_path}")
                dispatched.append({"type": "email", "target": target_email, "role": title, "company": company, "status": "dry_run"})
            else:
                try:
                    # Live send via Gmail SMTP (port 587 STARTTLS)
                    msg = MIMEMultipart()
                    msg["From"] = f"Pradeep Thallapelly <{user}>"
                    msg["To"] = target_email
                    msg["Reply-To"] = target_reply
                    msg["Cc"] = target_reply
                    msg["Subject"] = f"Application: {title} (Remote C2C | 6.4 Yrs - dbt, Databricks, SQL) - Pradeep Thallapelly"

                    phone = os.environ.get("CANDIDATE_PHONE", "")
                    contact_line = f"{phone} | pradeep.thallapelly369@outlook.com" if phone else "pradeep.thallapelly369@outlook.com"
                    body_text = f"Hi {company} Hiring Team,\n\nI am writing regarding the remote {title} opening. My 6.4 years as Senior Data Engineer & Technical Lead (dbt, Databricks, SQL, BigQuery, Qlik) aligns directly with your deliverables.\n\nMy tailored resume is attached. Immediate availability for remote contracts with US/EU time zone overlap.\n\nBest regards,\nPradeep Thallapelly\n{contact_line}"
                    msg.attach(MIMEText(body_text, "plain"))

                    if pdf_path:
                        attach_pdf(msg, pdf_path)

                    server = smtplib.SMTP("smtp.gmail.com", 587)
                    server.starttls()
                    server.login(user, pwd)
                    server.sendmail(user, [target_email, target_reply], msg.as_string())
                    server.quit()

                    print(f"       ✅ LIVE EMAIL SENT to {target_email}")
                    c.execute("UPDATE applications SET status = 'Applied', applied_date = ? WHERE id = ?", (datetime.now().strftime("%Y-%m-%d"), role["id"]))
                    c.execute("""
                    INSERT INTO cold_emails (job_id, to_email, subject, body, sent_at, status)
                    VALUES (?, ?, ?, ?, datetime('now'), 'sent')
                    """, (role["id"], target_email, msg["Subject"], body_text))
                    conn.commit()
                    dispatched.append({"type": "email", "target": target_email, "role": title, "company": company, "status": "sent"})

                    # Randomized 60-180 second delay
                    delay = random.uniform(60, 180)
                    print(f"       ⏳ Pausing {delay:.1f}s to maintain high deliverability hygiene...")
                    time.sleep(delay)
                except Exception as e:
                    print(f"       ❌ Live dispatch error: {e}")
                    bounces += 1
                    if bounces / max(1, len(dispatched)) > 0.05:
                        print("       🚨 Circuit breaker: Bounce rate exceeded 5%. Halting send.")
                        break
        else:
            # Web Form / Portal Queue Path
            print(f"  [{idx}] 🌐 Web Portal Application: {company} ({title})")
            print(f"       🔗 URL: {role['url']}")
            print(f"       📝 Prefilled: Resume={pdf_path} | Email={target_reply}")
            queued_manual.append({
                "title": title,
                "company": company,
                "url": role["url"],
                "score": role["match_score"],
                "prefilled_resume": pdf_path
            })
            c.execute("UPDATE applications SET status = 'Queued_Manual' WHERE id = ?", (role["id"],))

    conn.commit()
    conn.close()

    print(f"\n[ApplyDispatcher] Run Summary:")
    print(f"  • Dispatched / Simulated: {len(dispatched)}")
    print(f"  • Web Forms Queued: {len(queued_manual)}")
    print(f"  • Skipped by 30-Day Cooldown: {skipped_cooldown}")

    return {"dispatched": dispatched, "queued": queued_manual}

def clean_company_name(name):
    return re.sub(r'[^a-zA-Z0-9]', '', name).lower()[:15]

if __name__ == "__main__":
    live_mode = "--live" in sys.argv
    dispatch_applications(live=live_mode)
