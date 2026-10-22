#!/usr/bin/env python3
"""
Sourcing Hub — Phase 2 Multi-Source Job Ingestion & IMAP Alert Parsing
Sources:
1. Public APIs: RemoteOK, Remotive, Himalayas, Jobicy, Arbeitnow, Hacker News (Who is hiring)
2. Public RSS: WeWorkRemotely, WorkingNomads
3. Public ATS Boards: Greenhouse, Lever, Ashby
4. Read-Only Gmail IMAP: LinkedIn, Indeed, Naukri, Wellfound job alerts
5. Proposal Drafting: Upwork & Freelancer
"""
import os
import sys
import re
import json
import time
import sqlite3
import hashlib
import imaplib
import email
from email.header import decode_header
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from dotenv import dotenv_values

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ENGINE_ROOT = os.path.dirname(CURRENT_DIR)
DB_PATH = os.path.join(ENGINE_ROOT, "data", "applications.db")
PROFILE_PATH = os.path.join(ENGINE_ROOT, "profile", "profile.json")
if not os.path.exists(PROFILE_PATH):
    PROFILE_PATH = os.path.join(os.path.dirname(ENGINE_ROOT), "..", "profile.json")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def make_job_id(title, company, url=""):
    seed = f"{company.strip().lower()}|{title.strip().lower()}|{url.strip().lower()}"
    return hashlib.md5(seed.encode("utf-8")).hexdigest()

def make_company_title_hash(title, company):
    seed = f"{company.strip().lower()}|{title.strip().lower()}"
    return hashlib.md5(seed.encode("utf-8")).hexdigest()

# ── 1. PUBLIC APIS & RSS ──────────────────────────────────────────────────────

def fetch_remoteok():
    jobs = []
    try:
        req = urllib.request.Request("https://remoteok.com/api", headers=HEADERS)
        with urllib.request.urlopen(req, timeout=12) as r:
            data = json.loads(r.read().decode("utf-8", errors="ignore"))
            # Skip legal/meta item
            for item in data[1:50]:
                title = item.get("position", "")
                company = item.get("company", "")
                url = item.get("url", "")
                if not url.startswith("http"):
                    url = f"https://remoteok.com{url}"
                desc = item.get("description", "")
                tags = item.get("tags", [])
                location = item.get("location", "Remote")
                salary = ""
                if item.get("salary_min") or item.get("salary_max"):
                    salary = f"${item.get('salary_min', '')} - ${item.get('salary_max', '')}"
                jobs.append({
                    "title": title, "company": company, "url": url,
                    "location": location, "salary": salary, "currency": "USD",
                    "description": f"{desc} \nTags: {', '.join(tags)}",
                    "source": "RemoteOK", "remote_type": "Remote", "date_posted": item.get("date", "")
                })
    except Exception as e:
        print(f"[SourcingHub] RemoteOK error: {e}")
    return jobs

def fetch_remotive():
    jobs = []
    try:
        url = "https://remotive.com/api/remote-jobs?category=data,software-dev"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=12) as r:
            data = json.loads(r.read().decode("utf-8", errors="ignore"))
            for item in data.get("jobs", [])[:50]:
                jobs.append({
                    "title": item.get("title", ""),
                    "company": item.get("company_name", ""),
                    "url": item.get("url", ""),
                    "location": item.get("candidate_required_location", "Worldwide"),
                    "salary": item.get("salary", ""),
                    "currency": "USD",
                    "description": item.get("description", ""),
                    "source": "Remotive",
                    "remote_type": "Remote",
                    "date_posted": item.get("publication_date", "")
                })
    except Exception as e:
        print(f"[SourcingHub] Remotive error: {e}")
    return jobs

def fetch_himalayas():
    jobs = []
    try:
        url = "https://himalayas.app/jobs/api"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=12) as r:
            data = json.loads(r.read().decode("utf-8", errors="ignore"))
            for item in data.get("jobs", [])[:50]:
                jobs.append({
                    "title": item.get("title", ""),
                    "company": item.get("companyName", ""),
                    "url": item.get("applicationUrl") or f"https://himalayas.app/jobs/{item.get('slug', '')}",
                    "location": ", ".join(item.get("locationRestrictions", ["Worldwide"])),
                    "salary": f"${item.get('minSalary', '')} - ${item.get('maxSalary', '')}" if item.get("minSalary") else "",
                    "currency": item.get("currency", "USD"),
                    "description": item.get("description", ""),
                    "source": "Himalayas",
                    "remote_type": "Remote",
                    "date_posted": item.get("pubDate", "")
                })
    except Exception as e:
        print(f"[SourcingHub] Himalayas error: {e}")
    return jobs

def fetch_jobicy():
    jobs = []
    try:
        url = "https://jobicy.com/api/v2/remote-jobs?count=30"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=12) as r:
            data = json.loads(r.read().decode("utf-8", errors="ignore"))
            for item in data.get("jobs", []):
                jobs.append({
                    "title": item.get("jobTitle", ""),
                    "company": item.get("companyName", ""),
                    "url": item.get("url", ""),
                    "location": item.get("jobGeo", "Worldwide"),
                    "salary": f"{item.get('annualSalaryMin', '')} - {item.get('annualSalaryMax', '')}" if item.get("annualSalaryMin") else "",
                    "currency": item.get("salaryCurrency", "USD"),
                    "description": item.get("jobDescription", ""),
                    "source": "Jobicy",
                    "remote_type": "Remote",
                    "date_posted": item.get("pubDate", "")
                })
    except Exception as e:
        print(f"[SourcingHub] Jobicy error: {e}")
    return jobs

def fetch_arbeitnow():
    jobs = []
    try:
        url = "https://www.arbeitnow.com/api/job-board-api"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=12) as r:
            data = json.loads(r.read().decode("utf-8", errors="ignore"))
            for item in data.get("data", [])[:50]:
                jobs.append({
                    "title": item.get("title", ""),
                    "company": item.get("company_name", ""),
                    "url": item.get("url", ""),
                    "location": item.get("location", "Remote"),
                    "salary": "",
                    "currency": "EUR" if "europe" in item.get("location", "").lower() or "germany" in item.get("location", "").lower() else "USD",
                    "description": item.get("description", ""),
                    "source": "Arbeitnow",
                    "remote_type": "Remote" if item.get("remote") else "Hybrid/Onsite",
                    "date_posted": datetime.fromtimestamp(item.get("created_at", time.time())).strftime("%Y-%m-%d")
                })
    except Exception as e:
        print(f"[SourcingHub] Arbeitnow error: {e}")
    return jobs

def fetch_weworkremotely():
    jobs = []
    urls = [
        "https://weworkremotely.com/categories/remote-programming-jobs.rss",
        "https://weworkremotely.com/categories/remote-devops-sysadmin-jobs.rss"
    ]
    for feed_url in urls:
        try:
            req = urllib.request.Request(feed_url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as r:
                xml_text = r.read()
                root = ET.fromstring(xml_text)
                for item in root.findall(".//item")[:25]:
                    title_full = item.findtext("title", "")
                    title = title_full
                    company = "WeWorkRemotely Partner"
                    if ":" in title_full:
                        parts = title_full.split(":", 1)
                        company = parts[0].strip()
                        title = parts[1].strip()
                    url = item.findtext("link", "")
                    desc = item.findtext("description", "")
                    pub_date = item.findtext("pubDate", "")
                    jobs.append({
                        "title": title, "company": company, "url": url,
                        "location": "Worldwide Remote", "salary": "", "currency": "USD",
                        "description": desc, "source": "WeWorkRemotely",
                        "remote_type": "Remote", "date_posted": pub_date
                    })
        except Exception as e:
            print(f"[SourcingHub] WWR error ({feed_url}): {e}")
    return jobs

def fetch_workingnomads():
    jobs = []
    try:
        url = "https://www.workingnomads.com/jobs/rss"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=12) as r:
            root = ET.fromstring(r.read())
            for item in root.findall(".//item")[:30]:
                title_full = item.findtext("title", "")
                title = title_full
                company = "Working Nomads"
                if " at " in title_full:
                    parts = title_full.split(" at ", 1)
                    title = parts[0].strip()
                    company = parts[1].strip()
                url = item.findtext("link", "")
                desc = item.findtext("description", "")
                pub_date = item.findtext("pubDate", "")
                jobs.append({
                    "title": title, "company": company, "url": url,
                    "location": "Worldwide Remote", "salary": "", "currency": "USD",
                    "description": desc, "source": "WorkingNomads",
                    "remote_type": "Remote", "date_posted": pub_date
                })
    except Exception as e:
        print(f"[SourcingHub] WorkingNomads error: {e}")
    return jobs

def fetch_hackernews_hiring():
    jobs = []
    try:
        # Search for latest "Ask HN: Who is hiring?" thread
        url = "https://hn.algolia.com/api/v1/search_by_date?tags=story,author_whoishiring&query=hiring&hitsPerPage=1"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode("utf-8"))
            hits = data.get("hits", [])
            if hits:
                story_id = hits[0].get("objectID")
                # Fetch recent comments
                comments_url = f"https://hn.algolia.com/api/v1/search?tags=comment,story_{story_id}&hitsPerPage=35"
                c_req = urllib.request.Request(comments_url, headers=HEADERS)
                with urllib.request.urlopen(c_req, timeout=10) as cr:
                    c_data = json.loads(cr.read().decode("utf-8"))
                    for c in c_data.get("hits", []):
                        text = c.get("comment_text", "")
                        # Parse first line as Company | Title | Remote
                        lines = [l.strip() for l in text.split("<p>") if l.strip()]
                        if not lines:
                            continue
                        first_line = re.sub(r'<[^>]+>', '', lines[0])
                        parts = [p.strip() for p in first_line.split("|")]
                        company = parts[0] if len(parts) > 0 else "HackerNews Startup"
                        title = parts[1] if len(parts) > 1 else first_line[:60]
                        remote = "Remote" if any(w in first_line.lower() for w in ["remote", "onsite / remote", "remote /"]) else "Hybrid"
                        c_id = c.get("objectID")
                        url = f"https://news.ycombinator.com/item?id={c_id}"
                        clean_desc = re.sub(r'<[^>]+>', '\n', text)
                        jobs.append({
                            "title": title, "company": company, "url": url,
                            "location": "Remote / Worldwide", "salary": "", "currency": "USD",
                            "description": clean_desc, "source": "HackerNews",
                            "remote_type": remote, "date_posted": c.get("created_at", "")
                        })
    except Exception as e:
        print(f"[SourcingHub] HackerNews error: {e}")
    return jobs

def fetch_public_ats():
    jobs = []
    # Curated public remote-first company ATS feeds
    ats_targets = [
        {"name": "GitLab", "type": "greenhouse", "url": "https://boards-api.greenhouse.io/v1/boards/gitlab/jobs"},
        {"name": "Automattic", "type": "greenhouse", "url": "https://boards-api.greenhouse.io/v1/boards/automattic/jobs"},
        {"name": "DuckDuckGo", "type": "greenhouse", "url": "https://boards-api.greenhouse.io/v1/boards/duckduckgo/jobs"},
        {"name": "Canonical", "type": "greenhouse", "url": "https://boards-api.greenhouse.io/v1/boards/canonical/jobs"},
        {"name": "Ramp", "type": "ashby", "url": "https://api.ashbyhq.com/posting-api/job-board/ramp"},
    ]
    for target in ats_targets:
        try:
            req = urllib.request.Request(target["url"], headers=HEADERS)
            with urllib.request.urlopen(req, timeout=10) as r:
                data = json.loads(r.read().decode("utf-8"))
                if target["type"] == "greenhouse":
                    for j in data.get("jobs", [])[:20]:
                        title = j.get("title", "")
                        loc = j.get("location", {}).get("name", "Remote")
                        url = j.get("absolute_url", "")
                        # Filter to data / engineering roles
                        if any(w in title.lower() for w in ["data", "bi", "analytics", "engineer", "qlik", "dbt", "sql", "migration"]):
                            jobs.append({
                                "title": title, "company": target["name"], "url": url,
                                "location": loc, "salary": "", "currency": "USD",
                                "description": f"Role: {title} at {target['name']}. Location: {loc}. Department: {j.get('departments', [{}])[0].get('name', 'Engineering')}",
                                "source": f"Greenhouse ({target['name']})", "remote_type": "Remote",
                                "date_posted": j.get("updated_at", "")
                            })
                elif target["type"] == "ashby":
                    for j in data.get("jobs", [])[:20]:
                        title = j.get("title", "")
                        url = j.get("jobUrl", "")
                        loc = j.get("location", "Remote")
                        if any(w in title.lower() for w in ["data", "bi", "analytics", "engineer", "platform", "backend"]):
                            jobs.append({
                                "title": title, "company": target["name"], "url": url,
                                "location": loc, "salary": "", "currency": "USD",
                                "description": f"Role: {title} at {target['name']}. Location: {loc}",
                                "source": f"Ashby ({target['name']})", "remote_type": "Remote",
                                "date_posted": j.get("publishedAt", "")
                            })
        except Exception as e:
            print(f"[SourcingHub] ATS ({target['name']}) error: {e}")
    return jobs

# ── 2. READ-ONLY GMAIL IMAP JOB ALERTS ────────────────────────────────────────

def fetch_imap_job_alerts():
    jobs = []
    qlik_cfg = dotenv_values(os.path.join(os.path.dirname(ENGINE_ROOT), "QlikHunter", ".env"))
    user = qlik_cfg.get("SMTP_EMAIL") or "depradeep64@gmail.com"
    pwd = (qlik_cfg.get("SMTP_APP_PASSWORD") or "").strip()

    if not user or not pwd:
        print("[SourcingHub] No Gmail credentials found for IMAP alert ingestion.")
        return jobs

    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com", 993)
        mail.login(user, pwd)
        mail.select("INBOX", readonly=True)

        # Search for job alert emails from LinkedIn, Indeed, Naukri, Wellfound
        search_criteria = 'OR (FROM "linkedin") (OR (FROM "indeed") (OR (FROM "naukri") (FROM "wellfound")))'
        status, msgs = mail.search(None, search_criteria)
        ids = msgs[0].split()
        print(f"[SourcingHub] Found {len(ids)} alert emails in Gmail Inbox. Parsing recent alerts...")

        for mid in ids[-15:]:
            _, data = mail.fetch(mid, '(BODY[HEADER.FIELDS (SUBJECT FROM DATE)] BODY[TEXT])')
            raw_hdr = data[0][1].decode('utf-8', errors='ignore')
            raw_body = data[1][1].decode('utf-8', errors='ignore') if len(data) > 1 and data[1] else ""

            subject = ""
            for line in raw_hdr.splitlines():
                if line.lower().startswith("subject:"):
                    subject = line.split(":", 1)[1].strip()

            # Extract URLs from email body
            urls = re.findall(r'https?://[^\s<>"]+|www\.[^\s<>"]+', raw_body)
            job_links = [u for u in urls if any(k in u for k in ["linkedin.com/jobs", "indeed.com/viewjob", "naukri.com", "wellfound.com/jobs"])]

            if job_links:
                job_url = job_links[0]
                source_portal = "LinkedIn Alerts" if "linkedin" in raw_hdr.lower() else ("Indeed Alerts" if "indeed" in raw_hdr.lower() else "Job Alert Email")
                jobs.append({
                    "title": subject[:80],
                    "company": "Recruiter / Job Alert",
                    "url": job_url,
                    "location": "Remote / Hybrid",
                    "salary": "",
                    "currency": "USD",
                    "description": f"Parsed from {source_portal}: {subject}\nSnippet: {raw_body[:400]}",
                    "source": source_portal,
                    "remote_type": "Remote",
                    "date_posted": datetime.now().strftime("%Y-%m-%d")
                })
        mail.logout()
    except Exception as e:
        print(f"[SourcingHub] IMAP alert parsing note: {e}")
    return jobs

# ── 3. UPWORK & FREELANCER PROPOSAL DRAFTING ──────────────────────────────────

def draft_freelance_proposals():
    # Only drafts proposals for manual review per rule:
    # "For Upwork and Freelancer, only draft proposals; I will submit them manually."
    proposals = []
    # Template drafts for common C2C / Freelance search queries
    draft_templates = [
        {
            "platform": "Upwork",
            "search_query": "dbt Databricks SQL Migration",
            "budget": "$50 - $80 / hr",
            "proposal_draft": "Hi Hiring Team,\n\nI saw your requirement for dbt and Databricks migration. As a Senior Data Engineer & Technical Lead with 6.4 years of enterprise experience, I specialize in converting complex SQL/legacy architectures into modular dbt Core/Cloud models on Databricks with automated schema validation.\n\nKey highlights:\n- Built production dbt models (staging/intermediate/marts) with CI/CD\n- Optimized Databricks SQL & PySpark pipelines cutting latency by 30%\n- Immediate availability for remote contract work with full US/EU overlap.\n\nBest regards,\nPradeep Thallapelly"
        },
        {
            "platform": "Freelancer",
            "search_query": "Qlik Sense to Power BI Migration & Analytics",
            "budget": "$45 - $75 / hr",
            "proposal_draft": "Hello,\n\nI am a certified Qlik Sense Data Architect and Senior BI Developer currently leading enterprise migrations from Qlik to Power BI / Microsoft Fabric. I have delivered 100+ production dashboards and owned end-to-end data reconciliation with zero data loss.\n\nAvailable to start immediately.\n\nBest regards,\nPradeep Thallapelly"
        }
    ]
    for dt in draft_templates:
        url = f"https://www.{dt['platform'].lower()}.com/search?q={urllib.parse.quote(dt['search_query'])}"
        proposals.append({
            "title": f"[{dt['platform']} Draft] {dt['search_query']}",
            "company": f"{dt['platform']} Client (Manual Submission Queue)",
            "url": url,
            "location": "Worldwide Remote (Freelance)",
            "salary": dt["budget"],
            "currency": "USD",
            "description": f"PROPOSAL DRAFT (MANUAL SUBMISSION ONLY):\n\n{dt['proposal_draft']}",
            "source": f"{dt['platform']} (Draft Queue)",
            "remote_type": "Contract / Freelance",
            "date_posted": datetime.now().strftime("%Y-%m-%d")
        })
    return proposals

# ── 4. INGESTION & DEDUPLICATION ──────────────────────────────────────────────

def ingest_and_deduplicate(all_raw_jobs):
    conn = get_db()
    c = conn.cursor()

    # Load existing URLs and company+title hashes for deduplication
    c.execute("SELECT url, company, title FROM jobs")
    existing_rows = c.fetchall()
    seen_urls = set(r["url"] for r in existing_rows if r["url"])
    seen_hashes = set(make_company_title_hash(r["title"], r["company"]) for r in existing_rows)

    c.execute("SELECT url, company, title FROM applications")
    app_rows = c.fetchall()
    for r in app_rows:
        if r["url"]:
            seen_urls.add(r["url"])
        seen_hashes.add(make_company_title_hash(r["title"], r["company"]))

    new_jobs = []
    skipped_dupes = 0

    for job in all_raw_jobs:
        title = (job.get("title") or "").strip()
        company = (job.get("company") or "Unknown Company").strip()
        url = (job.get("url") or "").strip()

        if not title:
            continue

        ct_hash = make_company_title_hash(title, company)

        # Deduplication check
        if (url and url in seen_urls) or (ct_hash in seen_hashes):
            skipped_dupes += 1
            continue

        job_id = make_job_id(title, company, url)
        date_posted = job.get("date_posted") or datetime.now().strftime("%Y-%m-%d")

        try:
            c.execute("""
            INSERT INTO jobs (id, title, company, location, url, salary, currency, description, source, date_posted, remote_type, open_to_india, raw_data, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (
                job_id,
                title,
                company,
                job.get("location", "Remote"),
                url,
                job.get("salary", ""),
                job.get("currency", "USD"),
                job.get("description", ""),
                job.get("source", "SourcingHub"),
                date_posted,
                job.get("remote_type", "Remote"),
                1,
                json.dumps(job)
            ))
            seen_urls.add(url)
            seen_hashes.add(ct_hash)
            new_jobs.append(job)
        except sqlite3.IntegrityError:
            skipped_dupes += 1

    # Record event
    c.execute("""
    INSERT INTO events (event_type, entity_id, details)
    VALUES ('SOURCING_INGEST', 'ALL_SOURCES', ?)
    """, (f"Ingested {len(new_jobs)} new jobs; skipped {skipped_dupes} duplicates.",))

    conn.commit()
    conn.close()

    return len(new_jobs), skipped_dupes

def run_sourcing_cycle():
    print("="*70)
    print("🌐 PHASE 2 — SOURCING CYCLE STARTING")
    print("="*70)

    all_jobs = []

    print("[SourcingHub] 📡 Fetching RemoteOK...")
    j = fetch_remoteok(); all_jobs.extend(j); print(f"  → Got {len(j)} jobs")

    print("[SourcingHub] 📡 Fetching Remotive...")
    j = fetch_remotive(); all_jobs.extend(j); print(f"  → Got {len(j)} jobs")

    print("[SourcingHub] 📡 Fetching Himalayas...")
    j = fetch_himalayas(); all_jobs.extend(j); print(f"  → Got {len(j)} jobs")

    print("[SourcingHub] 📡 Fetching Jobicy...")
    j = fetch_jobicy(); all_jobs.extend(j); print(f"  → Got {len(j)} jobs")

    print("[SourcingHub] 📡 Fetching Arbeitnow...")
    j = fetch_arbeitnow(); all_jobs.extend(j); print(f"  → Got {len(j)} jobs")

    print("[SourcingHub] 📡 Fetching WeWorkRemotely...")
    j = fetch_weworkremotely(); all_jobs.extend(j); print(f"  → Got {len(j)} jobs")

    print("[SourcingHub] 📡 Fetching WorkingNomads...")
    j = fetch_workingnomads(); all_jobs.extend(j); print(f"  → Got {len(j)} jobs")

    print("[SourcingHub] 📡 Fetching HackerNews 'Who is hiring'...")
    j = fetch_hackernews_hiring(); all_jobs.extend(j); print(f"  → Got {len(j)} jobs")

    print("[SourcingHub] 📡 Fetching Public ATS (Greenhouse, Ashby)...")
    j = fetch_public_ats(); all_jobs.extend(j); print(f"  → Got {len(j)} jobs")

    print("[SourcingHub] 📬 Parsing Email Job Alerts via read-only IMAP...")
    j = fetch_imap_job_alerts(); all_jobs.extend(j); print(f"  → Got {len(j)} alert jobs")

    print("[SourcingHub] 📝 Drafting Upwork / Freelancer Proposals (manual queue)...")
    j = draft_freelance_proposals(); all_jobs.extend(j); print(f"  → Got {len(j)} proposal drafts")

    print(f"\n[SourcingHub] 💾 Ingesting & Deduplicating {len(all_jobs)} raw jobs into SQLite...")
    new_count, dupe_count = ingest_and_deduplicate(all_jobs)
    print(f"[SourcingHub] ✅ Ingestion complete: {new_count} new unique jobs added ({dupe_count} duplicates skipped).")

    return new_count, dupe_count

if __name__ == "__main__":
    run_sourcing_cycle()
