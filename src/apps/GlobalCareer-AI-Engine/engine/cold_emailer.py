#!/usr/bin/env python3
"""
Autonomous Cold Email Engine
Auto-generates and sends personalized recruiter outreach emails to HRs & Talent Leads.
Features:
- Extracts HR/recruiter emails from job descriptions and company domains.
- Professional candidate identity with Reply-To set directly to Outlook (pradeep.thallapelly369@outlook.com).
- Sends via SMTP with HTML/plain alternative.
- Auto-logs all cold outreach in SQLite (applications.db).
"""

import os
import sys
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)
import re
import smtplib
import ssl
import logging
import sqlite3
import requests
import html as _html
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from typing import List, Dict, Any, Optional

from config.settings import SMTP_EMAIL, SMTP_APP_PASSWORD, TARGET_EMAIL, CANDIDATE, DB_PATH

# Sending account is Gmail (Outlook SMTP auth is unavailable). The candidate's
# Outlook address stays on Reply-To and on every CC so replies and copies of
# recruiter conversations land in his inbox.
GMAIL_SMTP_USER = os.environ.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
GMAIL_SMTP_HOST = os.environ.get("GMAIL_SMTP_HOST", "smtp.gmail.com")
GMAIL_SMTP_PASSWORD = os.environ.get("GMAIL_SMTP_PASSWORD", SMTP_APP_PASSWORD).replace(" ", "")

logger = logging.getLogger("GlobalCareer")

# ── Resume attachment (mandatory) ────────────────────────────────────────────
# Every application must carry the resume PDF. The file is hardlinked in two
# locations (repo-root src/apps/profile/... and the app's profile/ dir), so
# try both, plus an explicit $RESUME_PATH override.
def find_resume_path() -> Optional[str]:
    env_path = os.environ.get("RESUME_PATH")
    if env_path and os.path.isfile(env_path):
        return env_path
    here = os.path.dirname(os.path.abspath(__file__))  # engine/
    app_root = os.path.dirname(here)                    # GlobalCareer-AI-Engine/
    candidates = [
        os.path.join(app_root, "profile", "Pradeep_Thallapelly_Resume.pdf"),
        os.path.join(app_root, "..", "..", "profile", "Pradeep_Thallapelly_Resume.pdf"),
        os.path.join(app_root, "..", "..", "..", "profile", "Pradeep_Thallapelly_Resume.pdf"),
    ]
    for c in candidates:
        if os.path.isfile(c):
            return os.path.abspath(c)
    return None

RESUME_PATH = find_resume_path()

# ── Markdown-lite → safe HTML ────────────────────────────────────────────────
# Bodies are authored as plain text with light markdown (**bold**, - bullets,
# bare URLs/emails). Convert to HTML safely: escape first, then re-introduce
# only our own tags. Never interpolate raw body text into HTML unescaped.
_URL_RE = re.compile(r'https?://[^\s<>"\')]+')
_EMAIL_RE = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
_BOLD_RE = re.compile(r'\*\*(.+?)\*\*', re.DOTALL)
_BULLET_RE = re.compile(r'^[-•]\s+(.*)$')

def _inline_markup(text: str) -> str:
    """Escape HTML, then linkify URLs/emails and apply **bold**."""
    out = _html.escape(text, quote=False)
    out = _URL_RE.sub(
        lambda m: f'<a href="{m.group(0)}" style="color:#2563eb;text-decoration:none;">{m.group(0)}</a>',
        out)
    out = _EMAIL_RE.sub(
        lambda m: f'<a href="mailto:{m.group(0)}" style="color:#2563eb;text-decoration:none;">{m.group(0)}</a>',
        out)
    out = _BOLD_RE.sub(r'<strong>\1</strong>', out)
    return out

def body_to_html(body: str) -> str:
    """Convert a plain-text/markdown-lite email body into styled HTML.
    Paragraphs split on blank lines; consecutive '- '/•' lines become one <ul>;
    single newlines inside a paragraph become <br>."""
    blocks = re.split(r'\n\s*\n', body.strip())
    parts = []
    for block in blocks:
        lines = block.split('\n')
        # Render a block line-by-line so mixed blocks (heading + bullets,
        # the common cover-letter pattern) still get proper <ul>/<li> markup.
        buf = []       # pending plain lines
        bullet_buf = []  # pending bullet texts
        def flush_plain():
            if buf:
                parts.append('<br>'.join(_inline_markup(ln) for ln in buf))
                buf.clear()
        def flush_bullets():
            if bullet_buf:
                items = ''.join(
                    f'<li style="margin:4px 0;">{_inline_markup(t)}</li>'
                    for t in bullet_buf)
                parts.append(f'<ul style="margin:8px 0 8px 18px;padding:0;">{items}</ul>')
                bullet_buf.clear()
        for ln in lines:
            m = _BULLET_RE.match(ln.strip())
            if m:
                flush_plain()
                bullet_buf.append(m.group(1))
            else:
                flush_bullets()
                buf.append(ln)
        flush_plain()
        flush_bullets()
    inner = '<br><br>'.join(parts)
    return (
        '<div style="font-family:\'Segoe UI\',Helvetica,Arial,sans-serif;'
        'font-size:15px;color:#0f172a;line-height:1.65;max-width:650px;">'
        f'{inner}</div>'
    )

def has_resume_attachment(msg) -> bool:
    """True when the message carries at least one attachment part."""
    for part in msg.walk():
        if part.get_content_disposition() == 'attachment':
            return True
    return False

def extract_recruiter_email_from_text(text: str) -> Optional[str]:
    """Scans job description or text for recruiter contact emails."""
    if not text:
        return None
    # Filter out common file extensions or schema noise
    pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    matches = re.findall(pattern, text)
    ignored = {"example.com", "domain.com", "schema.org", "sentry.io", "github.com", "w3.org"}
    for m in matches:
        domain = m.split("@")[-1].lower()
        if not any(ig in domain for ig in ignored) and not m.endswith((".png", ".jpg", ".webp")):
            return m
    return None

def infer_company_talent_email(company_name: str, job_url: str = "") -> Optional[str]:
    """Generates likely careers/talent email from company name or URL."""
    clean_name = re.sub(r'[^a-zA-Z0-9]', '', company_name.lower())
    if clean_name and len(clean_name) >= 3:
        return f"careers@{clean_name}.com"
    return None

def generate_cold_email_content(job: Dict[str, Any]) -> Dict[str, str]:
    """Generates personalized 3-paragraph cold pitch for HR/Hiring Manager."""
    title = job.get("title", "Senior Data Engineer")
    company = job.get("company", "your company")
    location = job.get("location", "Remote")
    
    # Check if HR email exists
    jd_desc = job.get("description", "") or job.get("notes", "") or ""
    recruiter_email = job.get("recruiter_email") or extract_recruiter_email_from_text(jd_desc) or infer_company_talent_email(company)

    subject = f"Application: {title} — {CANDIDATE['name']} (Senior BI Developer & Data Engineer, 6+ YoE)"

    body = f"""Hi {company} Hiring Team,

I came across the {title} opening ({location}) and was immediately excited — my background in modern data architectures and enterprise analytics aligns directly with what you are scaling.

Quick highlights:
• 6+ years as Senior Data Engineer & BI Technical Lead delivering 100+ production models across banking and enterprise clients.
• Currently Technical Lead migrating legacy Qlik models to Databricks SQL & dbt Core, cutting query latency by 30% and using AI-agent validation to prevent schema drift.
• Certified Qlik Sense Data Architect & Databricks practitioner, with full UK/EU and 4-5 hours US Eastern overlap.
• Available for international remote B2B contracts (USD / EUR) or remote roles.

I would love to connect for a brief 10-minute chat to discuss how I can accelerate {company}'s data deliverables. My portfolio and verified credentials are at {CANDIDATE['portfolio']}.

Best regards,
{CANDIDATE['name']}
📱 {CANDIDATE['phone']} | 📧 {CANDIDATE['email']}
🔗 LinkedIn: {CANDIDATE['linkedin']}
🐙 GitHub: {CANDIDATE['github']}"""

    return {
        "subject": subject,
        "body": body,
        "to": recruiter_email or "",
        "company": company,
        "job_title": title,
        "job_id": job.get("id", f"job_{hash(title+company)}")
    }

def send_cold_email(email_data: Dict[str, str], to_address: Optional[str] = None,
                    cc: Optional[List[str]] = None) -> bool:
    """Dispatches cold outreach email with candidate's Outlook reply-to.

    cc: extra addresses copied on every mail (the candidate's own Outlook, so a
    copy of every recruiter conversation lands in his inbox).
    """
    if not SMTP_EMAIL or not SMTP_APP_PASSWORD:
        logger.warning("SMTP credentials not configured — skipping cold email send.")
        return False

    recipient = to_address or email_data.get("to")
    if not recipient:
        logger.debug(f"No recipient email found for {email_data.get('company')}.")
        return False

    msg = MIMEMultipart("mixed")
    msg["Subject"] = email_data["subject"]
    # Sender displays Pradeep Thallapelly, replies route directly to his Outlook mail
    msg["From"] = f"Pradeep Thallapelly <{SMTP_EMAIL}>"
    msg["Reply-To"] = CANDIDATE["email"] # pradeep.thallapelly369@outlook.com
    msg["To"] = recipient
    cc_list = [a for a in (cc or []) if a and a.lower() != recipient.lower()]
    if cc_list:
        msg["Cc"] = ", ".join(cc_list)

    # Plain text + HTML alternative (HTML is markdown-aware & escaped)
    alt = MIMEMultipart("alternative")
    alt.attach(MIMEText(email_data["body"], "plain"))
    alt.attach(MIMEText(body_to_html(email_data["body"]), "html"))
    msg.attach(alt)

    # Resume attachment — MANDATORY. Refuse to send without it.
    resume = email_data.get("resume_path") or RESUME_PATH
    if not resume or not os.path.isfile(resume):
        logger.error(
            f"❌ Refusing to send to {recipient}: resume PDF not found "
            f"(looked at {resume!r}; set RESUME_PATH). Every application must "
            f"carry the attached resume."
        )
        return False
    with open(resume, "rb") as fh:
        part = MIMEBase("application", "pdf")
        part.set_payload(fh.read())
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", "attachment",
                    filename=os.path.basename(resume))
    msg.attach(part)
    if not has_resume_attachment(msg):
        logger.error(f"❌ Refusing to send to {recipient}: resume attachment missing from message.")
        return False

    # HR / recruiter cold email: Gmail SMTP (Outlook sending auth is unavailable —
    # Outlook stays as Reply-To and CC so every reply and copy lands in the inbox)
    try:
        with smtplib.SMTP(GMAIL_SMTP_HOST, 587, timeout=30) as smtp:
            smtp.starttls(context=ssl.create_default_context())
            smtp.login(GMAIL_SMTP_USER, GMAIL_SMTP_PASSWORD)
            smtp.send_message(msg)
        
        logger.info(f"📧 Cold email dispatched to HR ({recipient}) for {email_data.get('company')}!")
        
        # Record in SQLite
        record_cold_email_in_db(email_data.get("job_id", ""), recipient, email_data["subject"], email_data["body"])
        return True
    except Exception as e:
        logger.error(f"❌ Failed to dispatch cold email to {recipient}: {e}")
        return False

def record_cold_email_in_db(job_id: str, to_email: str, subject: str, body: str):
    """Logs sent cold email in applications.db."""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("""
            INSERT INTO cold_emails (job_id, to_email, subject, body, sent_at, status)
            VALUES (?, ?, ?, ?, ?, 'sent')
        """, (job_id, to_email, subject, body, datetime.now().isoformat()))
        if to_email and to_email.lower() != TARGET_EMAIL.lower():
            c.execute("""
                UPDATE applications 
                SET cold_email_sent = 1, recruiter_contact = ?, status = 'Applied', applied_date = strftime('%Y-%m-%d', 'now') 
                WHERE id = ?
            """, (to_email, job_id))
        else:
            c.execute("UPDATE applications SET cold_email_sent = 1, recruiter_contact = ? WHERE id = ?", (to_email, job_id))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.debug(f"DB log error: {e}")

def auto_send_cold_emails_for_matched_jobs(matched_jobs: List[Dict[str, Any]], max_emails: int = 10, dry_run: bool = False):
    """Automatically dispatches cold emails to HRs for top-matched remote roles."""
    sent_count = 0
    results = []

    for job in matched_jobs:
        if sent_count >= max_emails:
            break

        email_data = generate_cold_email_content(job)
        to_email = email_data.get("to")
        
        if not to_email:
            continue

        company = email_data.get("company", "Company")
        title = email_data.get("job_title", "Role")

        if dry_run:
            logger.info(f"🛡️ [DRY RUN] Would send cold email to {to_email} for {title} @ {company}")
            sent_count += 1
            results.append(email_data)
        else:
            success = send_cold_email(email_data, to_address=to_email)
            if success:
                sent_count += 1
                results.append(email_data)

    logger.info(f"🎉 Auto-Cold Emailer finished: Dispatched {sent_count} emails to HRs.")
    return results

def generate_cold_email(job: Dict[str, Any]) -> Dict[str, str]:
    """Alias for generate_cold_email_content for backwards compatibility."""
    return generate_cold_email_content(job)

def batch_generate_cold_emails(matched_jobs: List[Dict[str, Any]], max_emails: int = 10) -> List[Dict[str, str]]:
    """Generates cold email drafts for a list of matched jobs."""
    emails = []
    for job in matched_jobs[:max_emails]:
        emails.append(generate_cold_email_content(job))
    logger.info(f"📧 Generated {len(emails)} cold email drafts")
    return emails

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Auto Cold Emailer to HRs")
    parser.add_argument("--test", action="store_true", help="Send a test cold email to candidate's own Outlook")
    parser.add_argument("--dry-run", action="store_true", help="Preview cold emails without sending")
    args = parser.parse_args()

    if args.test:
        test_job = {
            "title": "Senior Data Engineer (Remote)",
            "company": "Enterprise Global Cloud",
            "location": "Worldwide Remote (USD/EUR)",
            "id": "test_job_001"
        }
        data = generate_cold_email_content(test_job)
        print("\n" + "="*70)
        print(f"📧 SENDING TEST COLD EMAIL TO: {TARGET_EMAIL}")
        print("="*70)
        send_cold_email(data, to_address=TARGET_EMAIL)
        print("✅ Check your Outlook inbox (pradeep.thallapelly369@outlook.com)!\n")
    else:
        print("Run with --test to verify, or let the Daily Autopilot trigger it automatically.")
