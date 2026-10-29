#!/usr/bin/env python3
"""
Autonomous HR & Recruiter Email Harvester
Scrapes active hiring posts and listings for real human recruiter emails
(bypassing generic careers@ / jobs@ corporate aliases).
"""
import os
import sys
import re
import sqlite3
import hashlib
from datetime import datetime
from jobspy import scrape_jobs

WORKSPACE_ROOT = "/home/upc/every_thing_claude"
ENGINE_ROOT = os.path.join(WORKSPACE_ROOT, "src", "apps", "GlobalCareer-AI-Engine")
DB_PATH = os.path.join(ENGINE_ROOT, "data", "applications.db")
LEADS_DB = os.path.join(WORKSPACE_ROOT, "src", "apps", "career_hunter", "data", "recruiter_leads.db")

GENERIC_BLACKLIST = [
    'career', 'careers', 'job', 'jobs', 'info', 'support', 'contact', 'help',
    'noreply', 'no-reply', 'donotreply', 'privacy', 'legal', 'abuse', 'sales',
    'admin', 'billing', 'postmaster', 'mailer-daemon', 'sentry', 'example', 'w3'
]

SEARCH_QUERIES = [
    '("Data Engineer" OR "Databricks") AND ("c2c" OR "contract") AND ("send resume" OR "email")',
    '("Senior Data Engineer" OR "Lead Data Engineer") AND "c2c" AND "email"',
    '("dbt" OR "Snowflake") AND ("c2c" OR "contract") AND ("send resume" OR "email me")',
    '("Qlik" OR "Power BI") AND ("contract" OR "remote") AND "send resume"'
]

def extract_clean_emails(text):
    if not text:
        return []
    raw = re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)
    clean = []
    for em in raw:
        em = em.strip().lower().rstrip('.')
        if '@' not in em: continue
        user, domain = em.split('@', 1)
        if any(b in user for b in GENERIC_BLACKLIST): continue
        if any(b in domain for b in ['example', 'sentry', 'w3', 'domain', 'github', 'doubleclick', 'wixpress', 'wordpress']): continue
        clean.append(em)
    return list(dict.fromkeys(clean))

def harvest():
    print("="*75)
    print("🎯 AUTONOMOUS HR & RECRUITER POST HARVESTER")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*75)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    total_scouted = 0
    new_recruiters = []

    for q in SEARCH_QUERIES:
        print(f"\n📡 Querying: {q[:70]}...")
        try:
            df = scrape_jobs(
                site_name=['indeed', 'linkedin'],
                search_term=q,
                results_wanted=15,
                hours_old=168,
                is_remote=True
            )
            if df is None or len(df) == 0:
                continue

            for _, row in df.iterrows():
                total_scouted += 1
                title = str(row.get('title', '')).strip()
                comp = str(row.get('company', '')).strip()
                desc = str(row.get('description', '')).strip()
                url = str(row.get('job_url', '')).strip()
                loc = str(row.get('location', 'Remote')).strip()

                emails = extract_clean_emails(desc)
                if row.get('emails') and str(row.get('emails')) != 'nan':
                    emails.extend(extract_clean_emails(str(row.get('emails'))))
                emails = list(dict.fromkeys(emails))

                for em in emails:
                    # Check if already in contacts or cold_emails
                    cur.execute('SELECT count(*) FROM contacts WHERE LOWER(email) = ?', (em,))
                    if cur.fetchone()[0] == 0:
                        cur.execute('''
                        INSERT OR IGNORE INTO contacts (job_id, name, title, company, email, source, notes, created_at)
                        VALUES (?, ?, 'Technical Recruiter / Talent Lead', ?, ?, 'LinkedIn/Indeed Direct Post', ?, datetime('now'))
                        ''', (hashlib.md5(em.encode()).hexdigest(), f"{comp} Recruiter", comp, em, f"Extracted from post for {title}"))
                        new_recruiters.append({'email': em, 'company': comp, 'role': title, 'url': url})
                        print(f"   ✨ Discovered Direct Recruiter: {em} | {comp} ({title[:35]})")
        except Exception as e:
            print(f"   ⚠️ Scrape warning on '{q[:30]}': {e}")

    conn.commit()
    conn.close()

    print("\n" + "="*75)
    print(f"🏁 HARVEST SUMMARY: Scouted {total_scouted} postings. Found {len(new_recruiters)} new direct recruiter emails!")
    print("="*75)
    return new_recruiters

if __name__ == "__main__":
    harvest()
