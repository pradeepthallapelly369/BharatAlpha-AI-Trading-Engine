#!/usr/bin/env python3
"""
7-Day Autonomous Job Hunter & Full HR Cold Outreach Engine
Pradeep Thallapelly — Senior Data Engineer & Technical Lead (6.4+ YoE)

Searches:
1. LinkedIn & Indeed via JobSpy (hours_old=168, location=Remote) across candidate's core skills
2. Active Remote Job Boards (RemoteOK, Remotive, Himalayas, Jobicy, Arbeitnow, WeWorkRemotely, HackerNews)
3. Extracts all HR/Recruiter emails from 7-day postings
4. Matches & Scores against profile.json (Threshold >= 40%)
5. Auto-tailors ATS-friendly PDF resumes & cold emails in outbox/
6. Dispatches LIVE cold outreach emails to all verified HR contacts (Gmail SMTP)
7. Queues external web applications with prefilled profiles & direct links
"""

import os
import sys
import re
import json
import time
import random
import sqlite3
import hashlib
import smtplib
from datetime import datetime, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from dotenv import dotenv_values

WORKSPACE_ROOT = os.path.dirname(os.path.abspath(__file__))
ENGINE_ROOT = os.path.join(WORKSPACE_ROOT, "src", "apps", "GlobalCareer-AI-Engine")
DB_PATH = os.path.join(ENGINE_ROOT, "data", "applications.db")
OUTBOX_DIR = os.path.join(WORKSPACE_ROOT, "outbox")
PROFILE_PATH = os.path.join(WORKSPACE_ROOT, "profile.json")

sys.path.insert(0, os.path.join(ENGINE_ROOT, "engine"))
import sourcing_hub
import matching_engine
import tailor_engine
import apply_dispatcher

try:
    from jobspy import scrape_jobs
except ImportError:
    scrape_jobs = None

BLOCKED_DOMAINS = [
    "sentry", "cloudflare", "example.com", "w3.org", "schema.org", "github.com",
    "noreply", "no-reply", "donotreply", "postmaster", "abuse", "privacy",
    "support", "help", "legal", "security", "wp.com", "wordpress", "gravatar",
    "doubleclick", "adservice", "wixpress", "protection.outlook"
]

def clean_company_name(name):
    return re.sub(r'[^a-zA-Z0-9]', '', name).lower()[:15]

def extract_valid_emails(text):
    if not text:
        return []
    found = re.findall(r'[A-Za-z0-9_.+\-]+@[A-Za-z0-9\-]+\.[A-Za-z0-9.\-]+', text)
    valid = []
    for e in found:
        low = e.lower().strip()
        if any(b in low for b in BLOCKED_DOMAINS):
            continue
        if low.endswith((".png", ".jpg", ".jpeg", ".svg", ".webp", ".gif")):
            continue
        if low not in valid:
            valid.append(low)
    return valid

def search_jobspy_7days():
    """Scrape LinkedIn & Indeed for remote roles posted strictly within the past 7 days (168h)."""
    if not scrape_jobs:
        print("[JobSpy 7d] ⚠️ JobSpy is not available. Skipping portal scraper.")
        return []

    queries = [
        "Senior Data Engineer",
        "Databricks dbt Engineer",
        "Qlik Sense Developer",
        "Analytics Engineer Remote",
        "Azure Data Engineer",
        "BI Developer Remote",
        "Data Migration Lead",
        "Snowflake Data Engineer",
    ]

    all_jobs = []
    seen_urls = set()

    for q in queries:
        print(f"[JobSpy 7d] 📡 Querying LinkedIn & Indeed for '{q}' (past 7 days / 168 hours)...")
        try:
            df = scrape_jobs(
                site_name=["linkedin", "indeed"],
                search_term=q,
                location="Remote",
                results_wanted=20,
                hours_old=168,
                country_linkedin="usa",
                linkedin_fetch_description=True
            )
            if df is not None and not df.empty:
                df = df.fillna("")
                count = 0
                for _, row in df.iterrows():
                    title = str(row.get("title", "")).strip()
                    company = str(row.get("company", "")).strip()
                    url = str(row.get("job_url") or row.get("job_url_direct") or "").strip()
                    desc = str(row.get("description", ""))
                    if not title or not company:
                        continue
                    if url and url in seen_urls:
                        continue
                    if url:
                        seen_urls.add(url)

                    # Extract emails from emails column & description
                    emails = []
                    raw_emails = str(row.get("emails", ""))
                    if raw_emails and raw_emails != "nan" and "@" in raw_emails:
                        emails.extend(extract_valid_emails(raw_emails))
                    if desc and "@" in desc:
                        emails.extend(extract_valid_emails(desc))

                    recruiter_email = emails[0] if emails else ""

                    salary = ""
                    min_amt = row.get("min_amount")
                    max_amt = row.get("max_amount")
                    if min_amt:
                        currency = str(row.get("currency", "USD"))
                        salary = f"{currency} {min_amt}" + (f" - {max_amt}" if max_amt else "")

                    job = {
                        "title": title,
                        "company": company,
                        "url": url,
                        "location": str(row.get("location", "Remote")),
                        "salary": salary,
                        "currency": str(row.get("currency", "USD")),
                        "description": desc,
                        "source": f"JobSpy-{str(row.get('site', 'linkedin')).title()} (7d)",
                        "remote_type": "Remote",
                        "date_posted": str(row.get("date_posted", datetime.now().strftime("%Y-%m-%d"))),
                        "recruiter_email": recruiter_email
                    }
                    all_jobs.append(job)
                    count += 1
                print(f"  → Found {count} unique roles for '{q}'")
        except Exception as e:
            print(f"  ⚠️ Error during search '{q}': {e}")
        time.sleep(2)

    return all_jobs

def ingest_jobs_and_contacts(jobs):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute("SELECT url, company, title FROM jobs")
    existing_jobs = set(r["url"] for r in c.fetchall() if r["url"])

    new_jobs = []
    contacts_added = 0

    for job in jobs:
        url = job.get("url", "")
        title = job.get("title", "")
        company = job.get("company", "")
        if not title:
            continue

        job_id = sourcing_hub.make_job_id(title, company, url)

        # Ingest into jobs table if not present
        if url not in existing_jobs:
            try:
                c.execute("""
                INSERT INTO jobs (id, title, company, location, url, salary, currency, description, source, date_posted, remote_type, open_to_india, raw_data, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, datetime('now'))
                """, (
                    job_id,
                    title,
                    company,
                    job.get("location", "Remote"),
                    url,
                    job.get("salary", ""),
                    job.get("currency", "USD"),
                    job.get("description", ""),
                    job.get("source", "JobSpy-7d"),
                    job.get("date_posted", datetime.now().strftime("%Y-%m-%d")),
                    job.get("remote_type", "Remote"),
                    json.dumps(job)
                ))
                new_jobs.append(job)
                existing_jobs.add(url)
            except sqlite3.IntegrityError:
                pass

        # If a recruiter email was found, add to contacts
        rec_email = job.get("recruiter_email")
        if rec_email:
            c.execute("SELECT id FROM contacts WHERE email = ?", (rec_email,))
            if not c.fetchone():
                c.execute("""
                INSERT INTO contacts (job_id, name, title, company, email, source, notes, created_at)
                VALUES (?, ?, 'Hiring Team / Recruiter', ?, ?, '7d Posting Contact', ?, datetime('now'))
                """, (
                    job_id,
                    f"{company} Hiring Team",
                    company,
                    rec_email,
                    f"Role: {title} | Source: {job.get('source')}"
                ))
                contacts_added += 1

    conn.commit()
    conn.close()
    return len(new_jobs), contacts_added

def execute_cold_outreach_all_hrs(limit=35):
    """
    Sends personalized cold emails with attached tailored ATS resume PDF
    to all verified HR / Recruiter contacts from the past 7 days.
    """
    print("\n" + "="*75)
    print("🚀 LIVE COLD EMAIL DISPATCH TO ALL 7-DAY HR CONTACTS")
    print("="*75)

    user, pwd, target_reply = apply_dispatcher.get_env_credentials()
    pwd_clean = pwd.replace(" ", "")

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # Find all contacts not yet emailed via cold_emails table
    query = """
    SELECT c.id as contact_id, c.company, c.email as contact_email, c.name as contact_name, c.notes,
           a.id as app_id, a.title, a.match_score
    FROM contacts c
    LEFT JOIN applications a ON (a.id = c.job_id OR LOWER(a.company) = LOWER(c.company))
    WHERE c.email IS NOT NULL AND c.email != ''
      AND c.email NOT IN (SELECT to_email FROM cold_emails WHERE status = 'sent')
    ORDER BY COALESCE(a.match_score, 75) DESC, c.id DESC
    LIMIT ?
    """
    candidates = c.execute(query, (limit,)).fetchall()

    if not candidates:
        print("[ColdOutreach] No uncontacted HRs found in database.")
        conn.close()
        return []

    print(f"[ColdOutreach] Found {len(candidates)} uncontacted HR contacts ready for live cold outreach.")

    sent_records = []
    skipped_cooldown = 0

    for idx, role in enumerate(candidates, 1):
        company = role["company"] or "Hiring Team"
        title = role["title"] or "Senior Data Engineer / BI Developer"
        target_email = role["contact_email"]

        # 30-Day company deduplication check
        if apply_dispatcher.check_company_cooldown(conn, company):
            skipped_cooldown += 1
            print(f"  [{idx}] ⏳ Cooldown: {company} contacted in last 30 days. Skipping.")
            continue

        # Locate tailored resume PDF
        pdf_path = None
        for f in os.listdir(OUTBOX_DIR):
            if f.endswith(".pdf") and clean_company_name(company) in f:
                pdf_path = os.path.join(OUTBOX_DIR, f)
                break
        if not pdf_path:
            fallback = "/home/upc/Downloads/Pradeep_Thallapelly_ATS_Resume.pdf"
            if os.path.exists(fallback):
                pdf_path = fallback

        # Load tailored cold email body from outbox if exists
        body_file = None
        for f in os.listdir(OUTBOX_DIR):
            if f.endswith("_cold_email.txt") and clean_company_name(company) in f:
                body_file = os.path.join(OUTBOX_DIR, f)
                break

        if body_file and os.path.exists(body_file):
            with open(body_file, "r", encoding="utf-8") as bf:
                email_content = bf.read()
            lines = email_content.splitlines()
            subject_line = lines[0].replace("Subject:", "").strip() if lines and lines[0].startswith("Subject:") else f"Application: {title} (6.4+ Yrs - dbt, Databricks, SQL) — Pradeep Thallapelly"
            body_text = "\n".join(lines[1:]).strip() if len(lines) > 1 else email_content
        else:
            subject_line = f"Application: {title} (Remote C2C | 6.4+ Yrs - dbt, Databricks, SQL) — Pradeep Thallapelly"
            body_text = (
                f"Hi {company} Hiring Team,\n\n"
                f"I am writing regarding your remote data engineering and analytics openings. "
                f"With 6.4+ years as a Senior Data Engineer & Technical Lead (dbt Core/Cloud, Databricks, SQL, PySpark, BigQuery, Qlik Sense), "
                f"I deliver scalable data architectures, automated CI/CD pipelines, and rigorous data reconciliation.\n\n"
                f"Core strengths:\n"
                f"• Built end-to-end dbt & Databricks pipelines with CI/CD and automated schema validation\n"
                f"• Optimized SQL & PySpark transformations cutting data warehouse compute and latency\n"
                f"• Immediate availability for remote contracts (C2C/W2) with full US/EU business hours overlap\n\n"
                f"My tailored resume is attached for your review. I look forward to connecting.\n\n"
                f"Best regards,\n"
                f"Pradeep Thallapelly\n"
                f"Senior Data Engineer & Technical Lead\n"
                f"{os.environ.get('CANDIDATE_PHONE', 'Remote-Ready')} | pradeep.thallapelly369@outlook.com\n"
                f"LinkedIn: https://linkedin.com/in/pradeep-thallapelly-890b17312\n"
                f"Portfolio: https://pradeepthallapelly369.github.io"
            )

        print(f"  [{idx}] ✉️ Sending LIVE Cold Email to {target_email} ({title} @ {company})...")
        try:
            msg = MIMEMultipart()
            msg["From"] = f"Pradeep Thallapelly <{user}>"
            msg["To"] = target_email
            msg["Reply-To"] = target_reply
            msg["Cc"] = target_reply
            msg["Subject"] = subject_line

            msg.attach(MIMEText(body_text, "plain"))

            if pdf_path and os.path.exists(pdf_path):
                apply_dispatcher.attach_pdf(msg, pdf_path)
                print(f"       📎 Attached: {os.path.basename(pdf_path)}")

            server = smtplib.SMTP("smtp.gmail.com", 587)
            server.starttls()
            server.login(user, pwd_clean)
            server.sendmail(user, [target_email, target_reply], msg.as_string())
            server.quit()

            print(f"       ✅ Successfully delivered to {target_email}!")

            # Record in cold_emails and update applications status
            app_id = role["app_id"] or f"contact_{role['contact_id']}"
            today = datetime.now().strftime("%Y-%m-%d")
            c.execute("""
            INSERT INTO cold_emails (job_id, to_email, subject, body, sent_at, status)
            VALUES (?, ?, ?, ?, datetime('now'), 'sent')
            """, (app_id, target_email, subject_line, body_text))

            if role["app_id"]:
                c.execute("UPDATE applications SET status = 'Applied', applied_date = ? WHERE id = ?", (today, role["app_id"]))

            conn.commit()

            sent_records.append({
                "company": company,
                "title": title,
                "to_email": target_email,
                "subject": subject_line,
                "status": "SENT",
                "pdf": pdf_path
            })

            # Pacing to protect deliverability
            delay = random.uniform(20, 35)
            print(f"       ⏳ Pacing pause: {delay:.1f}s before next send...")
            time.sleep(delay)

        except Exception as e:
            print(f"       ❌ Failed to dispatch email to {target_email}: {e}")

    conn.close()
    return sent_records

def main():
    print("="*75)
    print("🚀 7-DAY AUTONOMOUS JOB HUNTING & FULL HR OUTREACH ENGINE")
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}")
    print("Candidate: Pradeep Thallapelly (Senior Data Engineer & Technical Lead)")
    print("Timeframe: Past 1 Week (168 Hours)")
    print("="*75)

    # 1. SOURCING
    print("\n>>> STEP 1: SOURCING JOBS POSTED IN PAST 7 DAYS (168 HOURS)")
    print("[Sourcing] Fetching Public APIs & Remote Feeds...")
    sourcing_hub.run_sourcing_cycle()

    print("\n[Sourcing] Querying LinkedIn & Indeed for past 7 days via JobSpy...")
    jobspy_jobs = search_jobspy_7days()
    new_jobs_count, contacts_added = ingest_jobs_and_contacts(jobspy_jobs)
    print(f"[Sourcing] ✅ JobSpy 7-day ingestion: {new_jobs_count} new jobs added, {contacts_added} verified HR contacts extracted.")

    # 2. MATCHING & SCORING
    print("\n>>> STEP 2: PROFILE EVALUATION & SHORTLISTING")
    matching_engine.run_matching_cycle(min_score=40)

    # 3. RESUME & EMAIL TAILORING
    print("\n>>> STEP 3: TAILORING ATS RESUMES & PITCHES")
    tailor_engine.run_tailor_cycle(limit=25)

    # 4. LIVE COLD OUTREACH TO ALL HRS
    print("\n>>> STEP 4: DISPATCHING LIVE COLD OUTREACH TO ALL 7-DAY HR CONTACTS")
    sent_outreach = execute_cold_outreach_all_hrs(limit=25)

    # 5. WEB APPLICATION DISPATCH & PREFILL
    print("\n>>> STEP 5: APPLICATION DISPATCHER & WEB FORM QUEUE")
    apply_dispatcher.dispatch_applications(live=True, max_limit=30)

    print("\n" + "="*75)
    print("🏁 7-DAY JOB HUNT & FULL HR OUTREACH COMPLETED!")
    print(f"Total Cold Emails Dispatched: {len(sent_outreach)}")
    print("="*75)

if __name__ == "__main__":
    main()
