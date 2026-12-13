#!/usr/bin/env python3
"""
Autonomous 24-Hour Job Hunter & HR Cold Outreach Engine
Pradeep Thallapelly — Senior Data Engineer & Technical Lead (6.4+ YoE)

Searches:
1. LinkedIn & Indeed via JobSpy (hours_old=24, location=Remote) across candidate's core skills
2. Active Remote Boards (RemoteOK, Remotive, Himalayas, Jobicy, Arbeitnow, WeWorkRemotely, HackerNews)
3. Extracts HR/Recruiter emails from postings and stores in contacts table
4. Matches & Scores against profile.json (Threshold >= 40%)
5. Auto-tailors ATS-friendly PDF resumes & cold emails into outbox/
6. Dispatches LIVE cold outreach to all HR contacts with resume attached (Gmail SMTP)
7. Queues web portal applications with direct links and prefilled details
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
    "support", "help", "legal", "security", "wp.com", "wordpress"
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

def search_jobspy_24h():
    """Scrape LinkedIn & Indeed for remote roles posted strictly within the last 24 hours."""
    if not scrape_jobs:
        print("[JobSpy 24h] ⚠️ JobSpy is not available. Skipping portal scraper.")
        return []

    queries = [
        "Senior Data Engineer",
        "Databricks dbt Engineer",
        "Qlik Sense Developer",
        "Analytics Engineer Remote",
        "Azure Data Engineer",
        "BI Developer Remote",
        "Data Migration Lead"
    ]

    all_jobs = []
    seen_urls = set()

    for q in queries:
        print(f"[JobSpy 24h] 📡 Querying LinkedIn & Indeed for '{q}' (posted in last 24 hours)...")
        try:
            df = scrape_jobs(
                site_name=["linkedin", "indeed"],
                search_term=q,
                location="Remote",
                results_wanted=15,
                hours_old=24,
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
                        "source": f"JobSpy-{str(row.get('site', 'linkedin')).title()} (24h)",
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
                    job.get("source", "JobSpy-24h"),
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
                VALUES (?, ?, 'Hiring Team / Recruiter', ?, ?, '24h Posting Contact', ?, datetime('now'))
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

def execute_cold_outreach(limit=25):
    """
    Sends personalized cold emails with attached tailored resume PDF
    to verified HR / Recruiter emails discovered in 24h postings.
    """
    print("\n" + "="*75)
    print("🚀 LIVE COLD EMAIL DISPATCH TO 24H HR CONTACTS")
    print("="*75)

    user, pwd, target_reply = apply_dispatcher.get_env_credentials()
    pwd_clean = pwd.replace(" ", "")

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # Find shortlisted jobs that have verified HR contact emails
    query = """
    SELECT a.*, c.email as contact_email, c.name as contact_name
    FROM applications a
    JOIN contacts c ON (c.job_id = a.id OR LOWER(c.company) = LOWER(a.company))
    WHERE a.status IN ('Shortlisted', 'Auto-Tailored')
      AND c.email IS NOT NULL AND c.email != ''
    ORDER BY a.match_score DESC
    LIMIT ?
    """
    candidates = c.execute(query, (limit,)).fetchall()

    if not candidates:
        print("[ColdOutreach] No uncontacted shortlisted candidates with direct HR emails.")
        conn.close()
        return []

    print(f"[ColdOutreach] Found {len(candidates)} verified HR contacts ready for live cold outreach.")

    sent_records = []
    for idx, role in enumerate(candidates, 1):
        company = role["company"]
        title = role["title"]
        target_email = role["contact_email"]

        # Check 30-day cooldown
        if apply_dispatcher.check_company_cooldown(conn, company):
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
            # Split subject and body
            lines = email_content.splitlines()
            subject_line = lines[0].replace("Subject:", "").strip() if lines and lines[0].startswith("Subject:") else f"Application: {title} (6.4+ Yrs - dbt, Databricks, SQL) - Pradeep Thallapelly"
            body_text = "\n".join(lines[1:]).strip() if len(lines) > 1 else email_content
        else:
            subject_line = f"Application: {title} (Remote C2C | 6.4+ Yrs - dbt, Databricks, SQL) — Pradeep Thallapelly"
            body_text = (
                f"Hi {company} Hiring Team,\n\n"
                f"I am writing regarding the remote {title} opening posted recently. "
                f"With 6.4+ years as a Senior Data Engineer & Technical Lead (dbt Core/Cloud, Databricks, SQL, PySpark, BigQuery, Qlik Sense), "
                f"I specialize in architecting performant modern data platforms, data modeling, and automated data pipelines.\n\n"
                f"Highlights from my background:\n"
                f"• Built enterprise dbt & Databricks pipelines with CI/CD and rigorous schema validation\n"
                f"• Engineered scalable SQL & PySpark transformations with end-to-end data reconciliation\n"
                f"• Immediate availability for global remote contracts (C2C/W2) with full US/EU business hours overlap\n\n"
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

            # Record in applications and cold_emails
            today = datetime.now().strftime("%Y-%m-%d")
            c.execute("UPDATE applications SET status = 'Applied', applied_date = ? WHERE id = ?", (today, role["id"]))
            c.execute("""
            INSERT INTO cold_emails (job_id, to_email, subject, body, sent_at, status)
            VALUES (?, ?, ?, ?, datetime('now'), 'sent')
            """, (role["id"], target_email, subject_line, body_text))
            conn.commit()

            sent_records.append({
                "company": company,
                "title": title,
                "to_email": target_email,
                "subject": subject_line,
                "status": "SENT",
                "pdf": pdf_path
            })

            # Polite deliverability pacing
            sleep_s = random.uniform(30, 60)
            print(f"       ⏳ Pacing pause: {sleep_s:.1f}s before next send...")
            time.sleep(sleep_s)

        except Exception as e:
            print(f"       ❌ Failed to dispatch email to {target_email}: {e}")

    conn.close()
    return sent_records

def main():
    print("="*75)
    print("🚀 24-HOUR AUTONOMOUS JOB HUNTING & HR OUTREACH ENGINE")
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}")
    print("Candidate: Pradeep Thallapelly (Senior Data Engineer & Technical Lead)")
    print("Profile: dbt, Databricks, SQL, PySpark, Qlik Sense, BigQuery, Snowflake, Azure")
    print("="*75)

    # 1. SOURCING
    print("\n>>> STEP 1: SOURCING JOBS POSTED IN LAST 24 HOURS")
    print("[Sourcing] Running Public API & RSS scrapers (RemoteOK, Remotive, Himalayas, Jobicy, etc.)...")
    sourcing_hub.run_sourcing_cycle()

    print("\n[Sourcing] Running LinkedIn & Indeed JobSpy scraper for last 24h postings...")
    jobspy_jobs = search_jobspy_24h()
    new_jobs_count, contacts_added = ingest_jobs_and_contacts(jobspy_jobs)
    print(f"[Sourcing] ✅ JobSpy 24h ingestion: {new_jobs_count} new jobs added, {contacts_added} verified HR contacts extracted.")

    # 2. MATCHING & SCORING
    print("\n>>> STEP 2: PROFILE EVALUATION & SHORTLISTING")
    matching_engine.run_matching_cycle(min_score=40)

    # 3. RESUME & EMAIL TAILORING
    print("\n>>> STEP 3: TAILORING 1-PAGE ATS RESUMES & PITCHES")
    tailor_engine.run_tailor_cycle(limit=15)

    # 4. LIVE COLD OUTREACH TO HR
    print("\n>>> STEP 4: DISPATCHING LIVE COLD OUTREACH TO 24H HR POSTINGS")
    sent_outreach = execute_cold_outreach(limit=15)

    # 5. WEB PORTAL APPLICATION DISPATCH & PREFILL
    print("\n>>> STEP 5: APPLICATION DISPATCHER & WEB FORM QUEUE")
    apply_dispatcher.dispatch_applications(live=True, max_limit=30)

    print("\n" + "="*75)
    print("🏁 24-HOUR JOB HUNT & OUTREACH COMPLETED!")
    print(f"HR Cold Emails Dispatched: {len(sent_outreach)}")
    print("="*75)

if __name__ == "__main__":
    main()
