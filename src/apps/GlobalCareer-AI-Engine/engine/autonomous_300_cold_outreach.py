#!/usr/bin/env python3
"""
Autonomous 300 Cold Email Outreach Engine
Candidate: Pradeep Thallapelly (Senior Data Engineer & Technical Lead, 6.4+ YoE)
Targeting: Worldwide Remote, High-Paying Contracts / Freelance / Full-Time
Attachment: Pradeep_Thallapelly_Resume_Senior_DE.pdf
Always CC: pradeep.thallapelly369@outlook.com
Pacing: ~15 seconds randomized delay (14 - 18s) to protect Gmail deliverability and prevent spam flagging
"""

import os
import sys
import re
import time
import random
import sqlite3
import smtplib
import ssl
import csv
import json
import urllib.parse
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import dotenv_values

WORKSPACE_ROOT = "/home/upc/every_thing_claude"
ENGINE_ROOT = os.path.join(WORKSPACE_ROOT, "src", "apps", "GlobalCareer-AI-Engine")
DB_PATH = os.path.join(ENGINE_ROOT, "data", "applications.db")
LOG_PATH = os.path.join(WORKSPACE_ROOT, "logs", "cold_outreach_300.log")
CSV_QUEUE_PATH = "/home/upc/Downloads/Outreach_300_Target_Queue.csv"
HTML_DASHBOARD_PATH = "/home/upc/Downloads/Outreach_300_Live_Status.html"
RESUME_PDF_PATH = "/home/upc/Downloads/Pradeep_Thallapelly_Resume_Senior_DE.pdf"

# Credentials
cfg = dotenv_values(os.path.join(ENGINE_ROOT, ".env"))
GMAIL_USER = cfg.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
GMAIL_PASS = (cfg.get("SMTP_APP_PASSWORD") or cfg.get("GMAIL_SMTP_PASSWORD") or "").strip().replace(' ', '').replace('"', '').replace("'", "")
TARGET_CC = cfg.get("TARGET_EMAIL", "pradeep.thallapelly369@outlook.com")

CANDIDATE = {
    "name": "Pradeep Thallapelly",
    "phone": "+91-8886551138",
    "email": "pradeep.thallapelly369@outlook.com",
    "linkedin": "https://linkedin.com/in/pradeep-thallapelly-890b17312",
    "portfolio": "https://pradeepthallapelly369.github.io",
    "github": "https://github.com/pradeepthallapelly369"
}

JOB_BOARD_HOSTS = {
    'arbeitnow.com', 'arbeitnow.co.uk', 'remoteok.com', 'remoteok.io',
    'remotive.com', 'remotive.io', 'weworkremotely.com', 'himalayas.app',
    'jobicy.com', 'linkedin.com', 'indeed.com', 'glassdoor.com', 'ziprecruiter.com'
}

BLOCKED_DOMAINS = [
    "example.com", "domain.com", "w3.org", "schema.org", "github.com",
    "sentry", "cloudflare", "noreply", "no-reply", "donotreply", "postmaster",
    "abuse", "privacy", "support", "help", "legal", "security", "wp.com",
    "wordpress", "gravatar", "doubleclick", "adservice", "wixpress",
    "protection.outlook", "google.com", "microsoft.com", "apple.com"
]

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    try:
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass

def clean_company_name(name):
    clean = re.sub(r'[^a-zA-Z0-9]', '', (name or '').lower())
    # Strip common suffixes
    for suf in ['inc', 'llc', 'corp', 'group', 'tech', 'technologies', 'solutions']:
        if clean.endswith(suf) and len(clean) > len(suf) + 3:
            clean = clean[:-len(suf)]
    return clean[:15]

def get_best_domain(company, url):
    comp_clean = clean_company_name(company)
    domain = ''
    if url:
        try:
            host = urllib.parse.urlparse(url).netloc.lower()
            if host.startswith('www.'):
                host = host[4:]
            if not any(jbh in host for jbh in JOB_BOARD_HOSTS):
                domain = host
        except Exception:
            pass
    if not domain and comp_clean and len(comp_clean) >= 3:
        domain = f"{comp_clean}.com"
    return domain

def build_300_target_queue():
    """Extracts and ranks top 300 unique targets from applications.db."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Get already sent emails to ensure ZERO duplicates
    c.execute('SELECT DISTINCT to_email FROM cold_emails WHERE status = "sent"')
    already_sent = set(r[0].lower().strip() for r in c.fetchall() if r[0])

    # Get contacts map
    c.execute('SELECT company, email, name FROM contacts WHERE email IS NOT NULL AND email != ""')
    contacts_by_comp = {r[0].lower().strip(): (r[1].lower().strip(), r[2] or '') for r in c.fetchall() if r[0] and r[1]}

    # Get jobs info
    c.execute('SELECT id, description, url FROM jobs')
    jobs_info = {r[0]: (r[1] or '', r[2] or '') for r in c.fetchall()}

    # Select all applications sorted by match_score DESC
    c.execute('''
    SELECT id, title, company, location, url, salary, match_score, recruiter_contact
    FROM applications
    WHERE match_score >= 40
    ORDER BY match_score DESC, id ASC
    ''')
    apps = c.fetchall()

    email_regex = re.compile(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+')

    targets = []
    seen_emails = set(already_sent)
    seen_companies = set()

    for app_id, title, company, location, url, salary, match_score, rec_contact in apps:
        if not company or not title:
            continue

        comp_lower = company.lower().strip()
        if any(jbn in comp_lower for jbn in ['weworkremotely', 'remoteok', 'remotive', 'arbeitnow', 'himalayas', 'jobicy']):
            # If title has real company e.g. "Coinbase: Senior Engineer"
            if ":" in title:
                company = title.split(":")[0].strip()
                title = title.split(":", 1)[1].strip()
            else:
                continue

        comp_clean = clean_company_name(company)
        if comp_clean in seen_companies:
            continue

        target_email = None
        email_source = None
        contact_name = f"{company} Hiring Team"

        # 1. Existing recruiter_contact in applications
        if rec_contact and '@' in rec_contact:
            cand = rec_contact.lower().strip()
            domain = cand.split("@")[-1]
            if not any(jbh in domain for jbh in JOB_BOARD_HOSTS) and not any(b in cand for b in BLOCKED_DOMAINS):
                if cand not in seen_emails:
                    target_email = cand
                    email_source = 'direct_recruiter_contact'

        # 2. Match from contacts table
        if not target_email and comp_lower in contacts_by_comp:
            cand, name = contacts_by_comp[comp_lower]
            domain = cand.split("@")[-1]
            if not any(jbh in domain for jbh in JOB_BOARD_HOSTS) and not any(b in cand for b in BLOCKED_DOMAINS):
                if cand not in seen_emails:
                    target_email = cand
                    if name:
                        contact_name = name
                    email_source = 'verified_contacts_table'

        # 3. Job description text search
        if not target_email and app_id in jobs_info:
            desc, j_url = jobs_info[app_id]
            if desc:
                found = email_regex.findall(desc)
                for f in found:
                    low = f.lower().strip()
                    dom = low.split("@")[-1]
                    if not any(jbh in dom for jbh in JOB_BOARD_HOSTS) and not any(b in low for b in BLOCKED_DOMAINS) and not low.endswith(('.png', '.jpg', '.webp')):
                        if low not in seen_emails:
                            target_email = low
                            email_source = 'job_posting_email'
                            break

        # 4. Fallback: domain / company careers mailbox
        if not target_email:
            domain = get_best_domain(company, url)
            if domain and '.' in domain and not any(jbh in domain for jbh in JOB_BOARD_HOSTS) and not any(b in domain for b in BLOCKED_DOMAINS):
                cand = f"careers@{domain}"
                if cand not in seen_emails:
                    target_email = cand
                    email_source = 'inferred_company_careers'

        if target_email:
            seen_emails.add(target_email)
            seen_companies.add(comp_clean)
            targets.append({
                'app_id': app_id,
                'title': title.strip(),
                'company': company.strip(),
                'location': location or 'Remote / Worldwide',
                'salary': salary or 'Competitive / Market Rate',
                'target_email': target_email,
                'contact_name': contact_name,
                'source': email_source,
                'match_score': match_score,
                'url': url or ''
            })

        if len(targets) >= 300:
            break

    conn.close()
    return targets

def generate_cold_pitch(target):
    title = target['title']
    company = target['company']
    location = target['location']
    contact_name = target['contact_name']

    first_name = contact_name.split()[0] if contact_name and " " in contact_name and not contact_name.endswith("Team") else f"{company} Hiring Team"

    subject = f"Application: {title} (Remote / C2C | 6.4+ Yrs - Databricks, dbt, SQL) — Pradeep Thallapelly"

    body_plain = f"""Hi {first_name},

I am writing to express my strong interest in the {title} opening ({location}) at {company}.

With 6.4+ years of experience as a Senior Data Engineer and Technical Lead, I specialize in modern data platform migrations, high-throughput ETL/ELT pipelines, and enterprise analytics across banking, insurance, and enterprise clients:

• Modern Data Stack & Migrations: Currently Technical Lead migrating legacy systems to Databricks SQL & dbt Core, cutting query latency by ~30% and implementing AI-agent automated data reconciliation to prevent schema drift.
• Data Warehousing & Cloud: Production-proven delivery in Google BigQuery (GCP), Microsoft Fabric / Power BI, Snowflake, and Informatica IICS.
• BI Foundations: Architected 100+ enterprise dashboards across Qlik Sense, Qlik Cloud, and Power BI with rigorous performance optimization and data modeling (Star/Snowflake).
• Contract & Remote Ready: Immediately available for global remote contract engagements (C2C / 1099 / W2 / Fixed-Term) with full business hours overlap for US and European teams.

My ATS-optimized resume is attached for your review (Pradeep_Thallapelly_Resume_Senior_DE.pdf). I would welcome the opportunity for a brief 10-15 minute introductory call this week.

Best regards,

Pradeep Thallapelly
Senior Data Engineer & Technical Lead
📱 +91-8886551138
📧 pradeep.thallapelly369@outlook.com
🔗 LinkedIn: https://linkedin.com/in/pradeep-thallapelly-890b17312
🐙 GitHub: https://github.com/pradeepthallapelly369
🌐 Portfolio: https://pradeepthallapelly369.github.io
"""

    body_html = f"""<!DOCTYPE html>
<html>
<body style="font-family:-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; font-size:14px; line-height:1.6; color:#0f172a; margin:0; padding:15px; background-color:#f8fafc;">
  <div style="max-width:620px; background:#ffffff; border:1px solid #e2e8f0; border-radius:10px; padding:25px; box-shadow:0 2px 8px rgba(0,0,0,0.04);">
    <p style="margin-top:0;">Hi {first_name},</p>

    <p>I am writing to express my strong interest in the <strong>{title}</strong> opening ({location}) at <strong>{company}</strong>.</p>

    <p>With <strong>6.4+ years of experience</strong> as a Senior Data Engineer and Technical Lead, I specialize in modern data platform migrations, high-throughput ETL/ELT pipelines, and enterprise analytics for banking and insurance clients:</p>

    <ul style="padding-left:20px; margin-bottom:18px;">
      <li style="margin-bottom:8px;"><strong>Modern Data Stack & Migrations:</strong> Currently Technical Lead migrating legacy platforms to <strong>Databricks SQL & dbt Core</strong>, cutting query latency by ~30% and deploying AI-agent automated data reconciliation to eliminate schema drift.</li>
      <li style="margin-bottom:8px;"><strong>Cloud Data Warehousing:</strong> Production delivery across <strong>Google BigQuery (GCP), Microsoft Fabric, Power BI, Snowflake</strong>, and Informatica IICS.</li>
      <li style="margin-bottom:8px;"><strong>BI Architecture:</strong> Built and optimized 100+ production dashboards across Qlik Sense and Power BI with robust dimensional data modeling.</li>
      <li style="margin-bottom:8px;"><strong>Immediate Remote Availability:</strong> Available for global remote contract engagements (C2C / 1099 / W2 / Fixed-Term) with full US/EU business hours overlap.</li>
    </ul>

    <p>My ATS-optimized resume is attached for your review (<strong>Pradeep_Thallapelly_Resume_Senior_DE.pdf</strong>). I would welcome a brief 10-minute introductory conversation this week.</p>

    <div style="margin-top:25px; padding-top:18px; border-top:1px solid #e2e8f0;">
      <p style="margin:0; font-weight:700; color:#1e293b; font-size:15px;">Pradeep Thallapelly</p>
      <p style="margin:2px 0 6px 0; color:#64748b; font-size:13px;">Senior Data Engineer | Technical Lead</p>
      <p style="margin:0; font-size:13px; color:#334155;">
        📱 +91-8886551138 &nbsp;|&nbsp; 
        📧 <a href="mailto:pradeep.thallapelly369@outlook.com" style="color:#0284c7; text-decoration:none;">pradeep.thallapelly369@outlook.com</a><br>
        🔗 <a href="https://linkedin.com/in/pradeep-thallapelly-890b17312" style="color:#0284c7; text-decoration:none;">LinkedIn Profile</a> &nbsp;|&nbsp; 
        🌐 <a href="https://pradeepthallapelly369.github.io" style="color:#0284c7; text-decoration:none;">Interactive Portfolio</a> &nbsp;|&nbsp; 
        🐙 <a href="https://github.com/pradeepthallapelly369" style="color:#0284c7; text-decoration:none;">GitHub</a>
      </p>
    </div>
  </div>
</body>
</html>
"""
    return subject, body_plain, body_html

def export_queue_to_csv_and_html(targets, sent_emails_dict):
    """Exports target list and live progress status."""
    try:
        with open(CSV_QUEUE_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["#", "Match %", "Role Title", "Company", "Location", "Recruiter Email", "Source", "Status", "Sent At"])
            for idx, t in enumerate(targets, 1):
                em = t['target_email']
                info = sent_emails_dict.get(em, {})
                status = info.get("status", "QUEUED")
                sent_at = info.get("sent_at", "")
                writer.writerow([idx, f"{t['match_score']}%", t['title'], t['company'], t['location'], em, t['source'], status, sent_at])
        log(f"📊 Exported updated CSV queue to {CSV_QUEUE_PATH}")
    except Exception as e:
        log(f"⚠️ CSV export error: {e}")

    # Build HTML Dashboard
    try:
        sent_count = sum(1 for v in sent_emails_dict.values() if v.get("status") == "SENT")
        pending_count = len(targets) - sent_count

        rows_html = ""
        for idx, t in enumerate(targets, 1):
            em = t['target_email']
            info = sent_emails_dict.get(em, {})
            is_sent = info.get("status") == "SENT"
            status_badge = '<span style="background:#dcfce7;color:#15803d;padding:3px 8px;border-radius:4px;font-weight:bold;font-size:12px;">✅ SENT</span>' if is_sent else '<span style="background:#f1f5f9;color:#64748b;padding:3px 8px;border-radius:4px;font-size:12px;">⏳ QUEUED</span>'
            time_str = info.get("sent_at", "-")
            score_badge = f'<span style="background:#e0f2fe;color:#0369a1;padding:3px 8px;border-radius:4px;font-weight:bold;">{t["match_score"]}%</span>'

            rows_html += f"""
            <tr style="border-bottom:1px solid #f1f5f9;">
              <td style="padding:10px 12px;font-weight:600;color:#64748b;">{idx}</td>
              <td style="padding:10px 12px;">{score_badge}</td>
              <td style="padding:10px 12px;font-weight:600;color:#1e293b;">{t['title']}</td>
              <td style="padding:10px 12px;color:#334155;">{t['company']}</td>
              <td style="padding:10px 12px;color:#64748b;font-size:13px;">{t['location']}</td>
              <td style="padding:10px 12px;font-family:monospace;font-size:13px;color:#0284c7;">{em}</td>
              <td style="padding:10px 12px;">{status_badge}</td>
              <td style="padding:10px 12px;font-size:12px;color:#64748b;">{time_str}</td>
            </tr>
            """

        html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Global Outreach Engine — 300 Target Status Dashboard</title>
  <style>
    body {{ font-family:-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background:#f8fafc; margin:0; padding:24px; color:#0f172a; }}
    .container {{ max-width:1200px; margin:0 auto; }}
    .header {{ background:linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%); color:#ffffff; padding:24px 30px; border-radius:12px; margin-bottom:24px; box-shadow:0 4px 15px rgba(0,0,0,0.08); }}
    .kpi-row {{ display:flex; gap:16px; margin-bottom:24px; }}
    .kpi-card {{ flex:1; background:#ffffff; border:1px solid #e2e8f0; border-radius:10px; padding:18px; text-align:center; box-shadow:0 2px 4px rgba(0,0,0,0.02); }}
    .kpi-num {{ font-size:28px; font-weight:800; }}
    .kpi-lbl {{ font-size:12px; text-transform:uppercase; color:#64748b; font-weight:600; margin-top:4px; }}
    .table-card {{ background:#ffffff; border:1px solid #e2e8f0; border-radius:12px; overflow:hidden; box-shadow:0 2px 8px rgba(0,0,0,0.03); }}
    table {{ width:100%; border-collapse:collapse; text-align:left; }}
    th {{ background:#f8fafc; padding:12px 14px; font-size:12px; text-transform:uppercase; color:#64748b; border-bottom:1px solid #e2e8f0; }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1 style="margin:0 0 6px 0; font-size:24px;">🚀 300 Cold Email Outreach & High-Match Tracker</h1>
      <p style="margin:0; opacity:0.85; font-size:14px;">Candidate: <strong>Pradeep Thallapelly</strong> (Senior Data Engineer & Technical Lead, 6.4+ YoE) | CC: <strong>pradeep.thallapelly369@outlook.com</strong></p>
    </div>

    <div class="kpi-row">
      <div class="kpi-card">
        <div class="kpi-num" style="color:#0284c7;">{len(targets)}</div>
        <div class="kpi-lbl">Total Scored Targets</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-num" style="color:#16a34a;">{sent_count}</div>
        <div class="kpi-lbl">Successfully Delivered</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-num" style="color:#d97706;">{pending_count}</div>
        <div class="kpi-lbl">Queued In Line</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-num" style="color:#7c3aed;">15s ± 2s</div>
        <div class="kpi-lbl">Safe Anti-Spam Pacing</div>
      </div>
    </div>

    <div class="table-card">
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>Match</th>
            <th>Job Title</th>
            <th>Company</th>
            <th>Location</th>
            <th>Recruiter Email</th>
            <th>Status</th>
            <th>Dispatched At</th>
          </tr>
        </thead>
        <tbody>
          {rows_html}
        </tbody>
      </table>
    </div>
  </div>
</body>
</html>
"""
        with open(HTML_DASHBOARD_PATH, "w", encoding="utf-8") as f:
            f.write(html)
        log(f"🌐 Updated Live HTML Dashboard: {HTML_DASHBOARD_PATH}")
    except Exception as e:
        log(f"⚠️ HTML dashboard error: {e}")

def run_dispatch(batch_limit=300, min_delay=14.0, max_delay=18.0):
    log("="*75)
    log("🚀 STARTING AUTONOMOUS 300 COLD OUTREACH ENGINE")
    log(f"Candidate: {CANDIDATE['name']} | Sending Account: {GMAIL_USER}")
    log(f"Outlook CC: {TARGET_CC} (Always included)")
    log(f"Attached Resume: {RESUME_PDF_PATH}")
    log(f"Pacing: {min_delay}s to {max_delay}s per email (~15s Anti-Spam Hygiene)")
    log("="*75)

    if not os.path.exists(RESUME_PDF_PATH):
        log(f"❌ CRITICAL: Resume PDF not found at {RESUME_PDF_PATH}!")
        return

    # Build queue
    targets = build_300_target_queue()
    log(f"🎯 Successfully resolved and ranked {len(targets)} unique, uncontacted target companies!")

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Load previously sent records into dict
    c.execute('SELECT to_email, sent_at, status FROM cold_emails WHERE status = "sent"')
    sent_dict = {r[0].lower().strip(): {"sent_at": r[1], "status": "SENT"} for r in c.fetchall() if r[0]}

    export_queue_to_csv_and_html(targets, sent_dict)

    sent_in_this_run = 0

    for idx, target in enumerate(targets, 1):
        if sent_in_this_run >= batch_limit:
            log(f"🏁 Reached requested batch limit of {batch_limit}. Finishing run.")
            break

        rec_email = target['target_email'].lower().strip()
        if rec_email in sent_dict:
            continue

        title = target['title']
        company = target['company']
        app_id = target['app_id']

        subject, body_plain, body_html = generate_cold_pitch(target)

        msg = MIMEMultipart("mixed")
        msg["Subject"] = subject
        msg["From"] = f"{CANDIDATE['name']} <{GMAIL_USER}>"
        msg["To"] = rec_email
        msg["Cc"] = TARGET_CC
        msg["Reply-To"] = TARGET_CC

        alt_part = MIMEMultipart("alternative")
        alt_part.attach(MIMEText(body_plain, "plain"))
        alt_part.attach(MIMEText(body_html, "html"))
        msg.attach(alt_part)

        # Attach PDF Resume
        try:
            with open(RESUME_PDF_PATH, "rb") as f:
                part = MIMEBase("application", "pdf")
                part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header("Content-Disposition", f'attachment; filename="Pradeep_Thallapelly_Resume_Senior_DE.pdf"')
            msg.attach(part)
        except Exception as e:
            log(f"⚠️ Failed to attach resume PDF: {e}")

        # Send via SMTP
        all_recipients = [rec_email, TARGET_CC]
        log(f"[{idx}/{len(targets)}] ✉️ Dispatching to {rec_email} (CC: {TARGET_CC}) | {title} @ {company} (Match: {target['match_score']}%)")

        success = False
        try:
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
                server.starttls(context=ssl.create_default_context())
                server.login(GMAIL_USER, GMAIL_PASS)
                server.sendmail(GMAIL_USER, all_recipients, msg.as_string())
            success = True
            log(f"       ✅ Successfully delivered to {rec_email} and CC'd to {TARGET_CC}!")
        except smtplib.SMTPDataError as de:
            log(f"       ❌ SMTP Data Error (possible daily quota limit): {de}")
            break
        except Exception as e:
            log(f"       ❌ Error dispatching to {rec_email}: {e}")

        if success:
            now_iso = datetime.now().isoformat()
            sent_dict[rec_email] = {"sent_at": now_iso, "status": "SENT"}
            sent_in_this_run += 1

            # Update DB
            try:
                c.execute('''
                INSERT INTO cold_emails (job_id, to_email, subject, body, sent_at, status)
                VALUES (?, ?, ?, ?, ?, 'sent')
                ''', (app_id, rec_email, subject, body_plain, now_iso))
                c.execute('''
                UPDATE applications
                SET cold_email_sent = 1, status = 'Applied', applied_date = ?, recruiter_contact = ?
                WHERE id = ?
                ''', (datetime.now().strftime("%Y-%m-%d"), rec_email, app_id))
                conn.commit()
            except Exception as e:
                log(f"⚠️ DB update warning: {e}")

            # Export updated CSV and HTML status dashboard every 3 sends
            if sent_in_this_run % 3 == 0:
                export_queue_to_csv_and_html(targets, sent_dict)

            # Polite, anti-spam delay (~15 seconds as requested by user)
            delay = random.uniform(min_delay, max_delay)
            log(f"       ⏳ Pacing pause: {delay:.1f}s before next recipient to maintain SMTP reputation...")
            time.sleep(delay)

    conn.close()
    export_queue_to_csv_and_html(targets, sent_dict)
    log("="*75)
    log(f"🎉 BATCH COMPLETE: Successfully dispatched {sent_in_this_run} emails with resume and CC to Outlook.")
    log(f"📁 Reports updated:")
    log(f"  • CSV: {CSV_QUEUE_PATH}")
    log(f"  • HTML: {HTML_DASHBOARD_PATH}")
    log("="*75)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Autonomous 300 Cold Email Outreach Engine")
    parser.add_argument("--limit", type=int, default=300, help="Max emails to send in this batch")
    parser.add_argument("--min-delay", type=float, default=14.0, help="Min delay seconds between sends")
    parser.add_argument("--max-delay", type=float, default=18.0, help="Max delay seconds between sends")
    args = parser.parse_args()

    run_dispatch(batch_limit=args.limit, min_delay=args.min_delay, max_delay=args.max_delay)
