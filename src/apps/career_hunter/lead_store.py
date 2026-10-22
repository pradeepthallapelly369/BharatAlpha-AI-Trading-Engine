import sqlite3
import csv
import os
import json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "recruiter_leads.db")
CSV_EXPORT_PATH = "/home/upc/Downloads/recruiter_leads_master.csv"
JSON_EXPORT_PATH = os.path.join(os.path.dirname(__file__), "data", "recruiter_leads.json")

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS recruiter_leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        recruiter_name TEXT,
        recruiter_title TEXT,
        company TEXT,
        email TEXT UNIQUE,
        job_title TEXT,
        location TEXT,
        rate_comp TEXT,
        required_skills TEXT,
        match_score INTEGER,
        post_snippet TEXT,
        source TEXT,
        status TEXT DEFAULT 'collected',
        date_collected TEXT,
        last_contacted_at TEXT,
        notes TEXT
    )""")
    cur.execute("""CREATE TABLE IF NOT EXISTS job_applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id TEXT UNIQUE,
        title TEXT,
        company TEXT,
        location TEXT,
        job_url TEXT,
        match_score INTEGER,
        matched_skills TEXT,
        source TEXT,
        status TEXT DEFAULT 'scouted',
        date_scouted TEXT,
        applied_at TEXT
    )""")
    conn.commit()
    conn.close()

def add_or_update_lead(lead_dict):
    conn = get_connection()
    cur = conn.cursor()
    now_str = datetime.now().isoformat()
    cur.execute("""INSERT INTO recruiter_leads (
        recruiter_name, recruiter_title, company, email, job_title,
        location, rate_comp, required_skills, match_score, post_snippet,
        source, status, date_collected, notes
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(email) DO UPDATE SET
        job_title = excluded.job_title,
        rate_comp = excluded.rate_comp,
        required_skills = excluded.required_skills,
        match_score = excluded.match_score,
        post_snippet = excluded.post_snippet,
        notes = excluded.notes
    """, (
        lead_dict.get('recruiter_name', 'Hiring Team'),
        lead_dict.get('recruiter_title', 'Technical Recruiter'),
        lead_dict.get('company', 'Direct Client / Staffing'),
        lead_dict['email'].strip().lower(),
        lead_dict.get('job_title', 'Senior Data Engineer'),
        lead_dict.get('location', 'Remote'),
        lead_dict.get('rate_comp', 'Market Rate'),
        lead_dict.get('required_skills', ''),
        int(lead_dict.get('match_score', 0)),
        lead_dict.get('post_snippet', ''),
        lead_dict.get('source', 'LinkedIn'),
        lead_dict.get('status', 'collected'),
        now_str,
        lead_dict.get('notes', '')
    ))
    conn.commit()
    conn.close()
    export_to_csv_and_json()

def mark_lead_emailed(email, status='email_sent', notes=''):
    conn = get_connection()
    cur = conn.cursor()
    now_str = datetime.now().isoformat()
    cur.execute("""UPDATE recruiter_leads
        SET status = ?, last_contacted_at = ?, notes = ?
        WHERE LOWER(email) = LOWER(?)
    """, (status, now_str, notes, email.strip()))
    conn.commit()
    conn.close()
    export_to_csv_and_json()

def get_all_leads():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('SELECT * FROM recruiter_leads ORDER BY date_collected DESC')
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def get_pending_leads(min_match=40):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""SELECT * FROM recruiter_leads
        WHERE status = 'collected' AND match_score >= ?
        ORDER BY match_score DESC
    """, (min_match,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def add_scouted_job(job_dict):
    conn = get_connection()
    cur = conn.cursor()
    now_str = datetime.now().isoformat()
    cur.execute("""INSERT OR IGNORE INTO job_applications (
        job_id, title, company, location, job_url,
        match_score, matched_skills, source, status, date_scouted
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        job_dict['job_id'],
        job_dict.get('title', ''),
        job_dict.get('company', ''),
        job_dict.get('location', 'Remote'),
        job_dict.get('job_url', ''),
        int(job_dict.get('match_score', 0)),
        job_dict.get('matched_skills', ''),
        job_dict.get('source', 'LinkedIn'),
        job_dict.get('status', 'scouted'),
        now_str
    ))
    conn.commit()
    conn.close()

def export_to_csv_and_json():
    leads = get_all_leads()
    if not leads:
        return
    try:
        keys = leads[0].keys()
        with open(CSV_EXPORT_PATH, 'w', newline='', encoding='utf-8') as f:
            dict_writer = csv.DictWriter(f, fieldnames=keys)
            dict_writer.writeheader()
            dict_writer.writerows(leads)
    except Exception as e:
        print(f'[LeadStore Error] CSV export failed: {e}')

    try:
        with open(JSON_EXPORT_PATH, 'w', encoding='utf-8') as f:
            json.dump(leads, f, indent=2)
    except Exception as e:
        print(f'[LeadStore Error] JSON export failed: {e}')

if __name__ == '__main__':
    init_db()
    print('LeadStore initialized.')
