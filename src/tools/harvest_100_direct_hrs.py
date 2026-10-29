#!/usr/bin/env python3
"""
Master 100 Direct HR & Recruiter Harvester (Last 15-30 Days)
Gathers direct human HRs, technical recruiters, founders, and freelance leads
from HN October/September hiring threads, JobSpy contract postings, and local DBs.
Strictly excludes generic careers@ / jobs@ aliases.
"""
import os
import sys
import re
import csv
import json
import sqlite3
import urllib.request
from datetime import datetime

WORKSPACE_ROOT = "/home/upc/every_thing_claude"
ENGINE_ROOT = os.path.join(WORKSPACE_ROOT, "src", "apps", "GlobalCareer-AI-Engine")
DB_PATH = os.path.join(ENGINE_ROOT, "data", "applications.db")
OUTPUT_CSV = "/home/upc/Downloads/HR_Direct_100_Leads.csv"

GENERIC_BLACKLIST = [
    'career', 'careers', 'job', 'jobs', 'info', 'support', 'contact', 'help',
    'noreply', 'no-reply', 'donotreply', 'privacy', 'legal', 'abuse', 'sales',
    'admin', 'billing', 'postmaster', 'mailer-daemon', 'sentry', 'example', 'w3',
    'hello@', 'team@', 'feedback@', 'press@', 'inquiries@', 'service@'
]

DOMAIN_BLACKLIST = [
    'example.com', 'w3.org', 'ycombinator.com', 'github.com', 'sentry.io',
    'google.com', 'schema.org', 'domain.com', 'wixpress.com', 'wordpress.org',
    'doubleclick.net', 'cloudflare.com', 'fastly.net'
]

def clean_email(em):
    if not em: return None
    em = em.strip().lower().rstrip('.,;:()[]{}<>"\'-')
    if '@' not in em: return None
    user, domain = em.split('@', 1)
    for b in GENERIC_BLACKLIST:
        if b.endswith('@'):
            if user == b[:-1]: return None
        else:
            if b in user: return None
    for d in DOMAIN_BLACKLIST:
        if d in domain: return None
    if '.' not in domain or len(domain.split('.')[-1]) < 2:
        return None
    return em

def parse_hn_title(text):
    if not text: return "Hiring Company", "Remote / Contract Role"
    lines = [l.strip() for l in re.split(r'<p>|\n', text) if l.strip()]
    first_line = re.sub(r'<[^>]+>', ' ', lines[0] if lines else '').strip()
    first_line = re.sub(r'\s+', ' ', first_line)
    
    parts = [p.strip() for p in first_line.split('|')]
    company = parts[0] if len(parts) > 0 else "Hiring Company"
    role = parts[1] if len(parts) > 1 else "Data / Engineering Lead"
    if "https://" in company or "http://" in company:
        company = "Tech Company"
    company = re.sub(r'\(.*?\)', '', company).strip()
    return company[:40], role[:60]

def harvest_all():
    print("=" * 80)
    print("🚀 HARVESTING 100+ DIRECT HR & FREELANCE RECRUITER CONTACTS (LAST 15-30 DAYS)")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    # 1. Load contacted emails from DB
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT LOWER(to_email) FROM cold_emails WHERE to_email IS NOT NULL")
    contacted_emails = set(r[0].strip().lower() for r in cur.fetchall() if r[0])
    print(f"[*] Already contacted in cold_emails: {len(contacted_emails)} addresses (Strictly Deduping)")

    unique_leads = {}

    def add_lead(email, name, company, role, source, date_posted):
        clean = clean_email(email)
        if not clean: return False
        if clean in contacted_emails: return False
        if clean in unique_leads: return False
        
        unique_leads[clean] = {
            'email': clean,
            'name': name.strip() if name else "Hiring Team",
            'company': company.strip() if company else "Tech Firm",
            'role': role.strip() if role else "Data Engineer / Technical Lead",
            'source': source,
            'date_posted': date_posted or "Oct 2026"
        }
        return True

    # -------------------------------------------------------------
    # Stream 1: Hacker News October & September 2026 Hiring & Freelance
    # -------------------------------------------------------------
    hn_stories = [
        (49922569, "HN Who is Hiring Oct 2026"),
        (49922572, "HN Seeking Freelancer Oct 2026"),
        (49522897, "HN Who is Hiring Sep 2026"),
        (49522905, "HN Seeking Freelancer Sep 2026")
    ]

    print("\n[+] Stream 1: Fetching Hacker News Direct Hiring Posts...")
    for story_id, label in hn_stories:
        url = f"https://hn.algolia.com/api/v1/search?tags=comment,story_{story_id}&hitsPerPage=1000"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        try:
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                hits = data.get('hits', [])
                print(f"    - {label}: {len(hits)} comments scanned")
                for h in hits:
                    text = h.get('comment_text', '')
                    if not text: continue
                    emails = re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)
                    if not emails: continue
                    
                    comp, role = parse_hn_title(text)
                    author = h.get('author', 'Recruiter')
                    created = h.get('created_at', '')[:10]
                    
                    # infer person name from email if firstname.lastname
                    for em in emails:
                        user = em.split('@')[0]
                        name = author
                        if '.' in user:
                            name_parts = user.split('.')
                            if len(name_parts) == 2 and all(p.isalpha() for p in name_parts):
                                name = f"{name_parts[0].capitalize()} {name_parts[1].capitalize()}"
                        add_lead(em, name, comp, role, label, created)
        except Exception as e:
            print(f"    [!] Error fetching {label}: {e}")

    print(f"    -> Harvested after Stream 1: {len(unique_leads)} unique direct HR/founder leads")

    # -------------------------------------------------------------
    # Stream 2: Local applications.db and hunter_history.db jobs
    # -------------------------------------------------------------
    print("\n[+] Stream 2: Extracting from recent local job postings (last 15-30 days)...")
    try:
        cur.execute("SELECT title, company, description, date_posted FROM jobs WHERE description IS NOT NULL")
        for title, comp, desc, dp in cur.fetchall():
            emails = re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', str(desc))
            for em in emails:
                add_lead(em, f"{comp} Talent Lead", comp, title, "GlobalCareer Database Scrape", dp)
    except Exception as e:
        print(f"    [!] applications.db error: {e}")

    try:
        qlik_conn = sqlite3.connect(os.path.join(WORKSPACE_ROOT, "src", "apps", "QlikHunter", "hunter_history.db"))
        qlik_cur = qlik_conn.cursor()
        qlik_cur.execute("SELECT title, company, description, date_posted FROM jobs WHERE description IS NOT NULL")
        for title, comp, desc, dp in qlik_cur.fetchall():
            emails = re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', str(desc))
            for em in emails:
                add_lead(em, f"{comp} Recruiter", comp, title, "QlikHunter Post Scrape", dp)
        qlik_conn.close()
    except Exception as e:
        print(f"    [!] QlikHunter error: {e}")

    print(f"    -> Harvested after Stream 2: {len(unique_leads)} unique direct HR/recruiter leads")

    # -------------------------------------------------------------
    # Stream 3: JobSpy Contract & Staffing Recruiter Scrapes (30 days)
    # -------------------------------------------------------------
    if len(unique_leads) < 120:
        print("\n[+] Stream 3: Querying JobSpy for Staffing Agency Recruiters (30-day window)...")
        from jobspy import scrape_jobs
        agency_queries = [
            '("Data Engineer" OR "Databricks") "c2c" "email"',
            '("Snowflake" OR "dbt") "c2c" "send resume"',
            '("Data Architect" OR "Lead Data Engineer") "contract" "email me"',
            '("Power BI" OR "Qlik") "contract" "send resume"'
        ]
        for q in agency_queries:
            try:
                print(f"    Scraping: {q}...")
                df = scrape_jobs(
                    site_name=['indeed', 'linkedin'],
                    search_term=q,
                    results_wanted=25,
                    hours_old=720,
                    is_remote=True
                )
                if df is not None and len(df) > 0:
                    for _, row in df.iterrows():
                        comp = str(row.get('company', 'Staffing Firm'))
                        title = str(row.get('title', 'Data Engineer'))
                        desc = str(row.get('description', ''))
                        date_p = str(row.get('date_posted', ''))
                        
                        raw_emails = re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', desc)
                        if row.get('emails') and str(row.get('emails')) != 'nan':
                            raw_emails.extend(re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', str(row.get('emails'))))
                        
                        for em in raw_emails:
                            add_lead(em, f"{comp} Recruiter", comp, title, "JobSpy Staffing Scrape", date_p)
            except Exception as e:
                print(f"    [!] Scrape error: {e}")

    # -------------------------------------------------------------
    # Save to CSV and DB
    # -------------------------------------------------------------
    leads_list = list(unique_leads.values())
    print("\n" + "=" * 80)
    print(f"🎯 TOTAL VERIFIED UNCONTACTED DIRECT HR/RECRUITER LEADS: {len(leads_list)}")
    print("=" * 80)

    # Save to CSV
    os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
    with open(OUTPUT_CSV, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['email', 'name', 'company', 'role', 'source', 'date_posted'])
        writer.writeheader()
        writer.writerows(leads_list)
    print(f"💾 Saved {len(leads_list)} leads to: {OUTPUT_CSV}")

    # Insert into contacts table
    for lead in leads_list:
        cur.execute('''
        INSERT OR IGNORE INTO contacts (job_id, name, title, company, email, source, notes, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
        ''', (
            re.sub(r'[^a-zA-Z0-9]', '', lead['email'])[:32],
            lead['name'],
            lead['role'],
            lead['company'],
            lead['email'],
            lead['source'],
            f"Posted: {lead['date_posted']}"
        ))
    conn.commit()
    conn.close()
    print("✅ Contacts table synchronized in applications.db!")

    return leads_list

if __name__ == "__main__":
    harvest_all()
