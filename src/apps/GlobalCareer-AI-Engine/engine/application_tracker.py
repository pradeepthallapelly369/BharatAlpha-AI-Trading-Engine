"""
Application Tracker — SQLite-backed job pipeline tracker.
"""

import sqlite3
import os
import logging
from datetime import datetime

from config.settings import DB_PATH

logger = logging.getLogger("GlobalCareer")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            location TEXT,
            region TEXT,
            url TEXT,
            salary TEXT,
            currency TEXT DEFAULT 'USD',
            job_type TEXT,
            match_score INTEGER DEFAULT 75,
            eval_reason TEXT,
            status TEXT DEFAULT 'Discovered',
            source TEXT,
            applied_date TEXT,
            recruiter_contact TEXT,
            cold_email_sent INTEGER DEFAULT 0,
            cold_email_text TEXT,
            notes TEXT,
            tags TEXT,
            created_at TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scan_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scan_time TEXT NOT NULL,
            total_scanned INTEGER,
            total_matched INTEGER,
            portals_active INTEGER,
            portal_stats TEXT,
            duration_seconds REAL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cold_emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id TEXT,
            to_email TEXT,
            subject TEXT,
            body TEXT,
            sent_at TEXT,
            status TEXT DEFAULT 'drafted'
        )
    """)
    conn.commit()
    conn.close()

def add_job(job_dict):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    job_id = job_dict.get("id", "")
    status = job_dict.get("status", "Discovered")
    applied_date = job_dict.get("applied_date") or (
        datetime.now().strftime("%Y-%m-%d") if status == "Applied" else None
    )

    cursor.execute("""
        INSERT OR IGNORE INTO applications (
            id, title, company, location, region, url, salary, currency, job_type,
            match_score, eval_reason, status, source, applied_date, tags, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        job_id,
        job_dict.get("title", ""),
        job_dict.get("company", ""),
        job_dict.get("location", ""),
        job_dict.get("region", ""),
        job_dict.get("url", ""),
        job_dict.get("salary", ""),
        job_dict.get("currency", "USD"),
        job_dict.get("job_type") or job_dict.get("type", "Remote"),
        job_dict.get("match_score", 75),
        job_dict.get("eval_reason", ""),
        status,
        job_dict.get("source", ""),
        applied_date,
        str(job_dict.get("tags", [])),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    ))
    conn.commit()
    conn.close()
    return job_id

def add_jobs_batch(jobs_list):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    added = 0
    for job in jobs_list:
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO applications (
                    id, title, company, location, region, url, salary, currency, job_type,
                    match_score, eval_reason, status, source, tags, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                job.get("id", ""),
                job.get("title", ""),
                job.get("company", ""),
                job.get("location", ""),
                job.get("region", ""),
                job.get("url", ""),
                job.get("salary", ""),
                "USD",
                job.get("type", "Remote"),
                job.get("match_score", 75),
                job.get("eval_reason", ""),
                "Discovered",
                job.get("source", ""),
                str(job.get("tags", [])),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ))
            if cursor.rowcount > 0:
                added += 1
        except Exception:
            pass
    conn.commit()
    conn.close()
    logger.info(f"💾 Saved {added} new jobs to database")
    return added

def get_acted_job_identifiers():
    """
    Returns (acted_ids, acted_urls) for any role already acted upon:
    - Status is Auto-Tailored, Applied, Emailed, Shortlisted, Rejected, Queued_Manual
    - cold_email_sent == 1
    - job_id exists in cold_emails table
    """
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    acted_ids = set()
    acted_urls = set()
    
    cursor.execute("""
        SELECT id, url FROM applications
        WHERE status IN ('Auto-Tailored', 'Applied', 'Emailed', 'Shortlisted', 'Rejected', 'Queued_Manual')
           OR cold_email_sent = 1
    """)
    for row in cursor.fetchall():
        if row[0]:
            acted_ids.add(str(row[0]).strip())
        if row[1]:
            clean_url = str(row[1]).split("?")[0].rstrip("/").lower()
            acted_urls.add(clean_url)
            
    cursor.execute("SELECT DISTINCT job_id FROM cold_emails WHERE job_id IS NOT NULL AND job_id != ''")
    for row in cursor.fetchall():
        if row[0]:
            acted_ids.add(str(row[0]).strip())
            
    conn.close()
    return acted_ids, acted_urls

def get_unacted_high_score_jobs(min_score=65, limit=10):
    """
    Retrieves fresh, unacted jobs from the applications database with match score >= min_score.
    Excludes any job already applied, tailored, or emailed by ID or URL.
    """
    acted_ids, acted_urls = get_acted_job_identifiers()
    
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM applications
        WHERE (status IS NULL OR status = 'Discovered')
          AND (cold_email_sent IS NULL OR cold_email_sent = 0)
          AND match_score >= ?
        ORDER BY match_score DESC, created_at DESC
        LIMIT ?
    """, (min_score, max(limit * 5, 50)))
    
    rows = cursor.fetchall()
    conn.close()
    
    valid_jobs = []
    seen_urls = set()
    for r in rows:
        d = dict(r)
        jid = str(d.get("id", "")).strip()
        jurl = str(d.get("url", "")).split("?")[0].rstrip("/").lower()
        if jid in acted_ids or (jurl and jurl in acted_urls) or (jurl and jurl in seen_urls):
            continue
        valid_jobs.append(d)
        if jurl:
            seen_urls.add(jurl)
        if len(valid_jobs) >= limit:
            break
            
    return valid_jobs

def record_scan(total_scanned, total_matched, portals_active, portal_stats, duration):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    import json
    cursor.execute("""
        INSERT INTO scan_history (scan_time, total_scanned, total_matched, portals_active, portal_stats, duration_seconds)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        total_scanned,
        total_matched,
        portals_active,
        json.dumps(portal_stats),
        duration,
    ))
    conn.commit()
    conn.close()

def update_status(job_id, status, notes=None):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    if status == "Applied":
        cursor.execute("UPDATE applications SET status=?, applied_date=?, notes=? WHERE id=?",
                       (status, datetime.now().strftime("%Y-%m-%d"), notes or "", job_id))
    else:
        cursor.execute("UPDATE applications SET status=?, notes=? WHERE id=?",
                       (status, notes or "", job_id))
    conn.commit()
    conn.close()

def get_all_applications(limit=500, max_days=45):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    from datetime import timedelta
    cutoff = (datetime.now() - timedelta(days=max_days)).strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("SELECT * FROM applications WHERE created_at >= ? ORDER BY match_score DESC, created_at DESC LIMIT ?", (cutoff, limit))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_stats(max_days=45):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    from datetime import timedelta
    cutoff = (datetime.now() - timedelta(days=max_days)).strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("SELECT COUNT(*) FROM applications WHERE created_at >= ?", (cutoff,))
    total = cursor.fetchone()[0]
    cursor.execute("SELECT status, COUNT(*) FROM applications WHERE created_at >= ? GROUP BY status", (cutoff,))
    by_status = dict(cursor.fetchall())
    cursor.execute("SELECT region, COUNT(*) FROM applications WHERE created_at >= ? GROUP BY region ORDER BY COUNT(*) DESC LIMIT 20", (cutoff,))
    by_region = dict(cursor.fetchall())
    cursor.execute("SELECT source, COUNT(*) FROM applications WHERE created_at >= ? GROUP BY source ORDER BY COUNT(*) DESC LIMIT 20", (cutoff,))
    by_source = dict(cursor.fetchall())
    cursor.execute("SELECT AVG(match_score) FROM applications WHERE created_at >= ?", (cutoff,))
    avg_score = cursor.fetchone()[0] or 0
    cursor.execute("SELECT COUNT(*) FROM scan_history")
    total_scans = cursor.fetchone()[0]

    conn.close()
    return {
        "total_jobs": total,
        "by_status": by_status,
        "by_region": by_region,
        "by_source": by_source,
        "avg_match_score": round(avg_score, 1),
        "total_scans": total_scans,
    }

def get_scan_history(limit=20):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scan_history ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]
