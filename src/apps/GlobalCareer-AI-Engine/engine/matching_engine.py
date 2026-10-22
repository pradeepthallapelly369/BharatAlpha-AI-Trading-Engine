#!/usr/bin/env python3
"""
Matching Engine — Phase 3 Profile-Grounded Heuristic Scoring
Weights:
- 70%: Must-have skills covered by profile.json
- 20%: Title and Seniority fit
- 10%: Nice-to-have skills
- Minimum MATCH_THRESHOLD = 40
- Hard Exclusions: Non-India remote restrictions & Scams
"""
import os
import sys
import re
import json
import sqlite3
from datetime import datetime

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ENGINE_ROOT = os.path.dirname(CURRENT_DIR)
DB_PATH = os.path.join(ENGINE_ROOT, "data", "applications.db")
PROFILE_PATH = os.path.join(ENGINE_ROOT, "profile", "profile.json")
if not os.path.exists(PROFILE_PATH):
    PROFILE_PATH = os.path.join(os.path.dirname(ENGINE_ROOT), "..", "profile.json")

MATCH_THRESHOLD = 40

# ── EXCLUSION PATTERNS ────────────────────────────────────────────────────────
EXCLUDE_LOCATION_PATTERNS = [
    r"\bus residents only\b",
    r"\bus only\b",
    r"\bmust reside in (the )?(us|usa|united states)\b",
    r"\bmust be located in (the )?(us|usa|united states)\b",
    r"\bmust be a us citizen\b",
    r"\bus citizenship required\b",
    r"\bgreen card or us citizen\b",
    r"\bno c2c\b",
    r"\bw2 only\b",
    r"\bauthorized to work in the us without sponsorship\b",
    r"\bno sponsorship\b",
    r"\bmust be located in the uk\b",
    r"\buk residents only\b",
    r"\bvalid uk work permit required\b",
    r"\beu citizenship required\b",
    r"\bmust reside in europe\b",
    r"\bcanada residents only\b",
    r"\bsecurity clearance required\b",
    r"\bts/sci\b",
    r"\bpolygraph\b",
]

SCAM_PATTERNS = [
    r"\bapplication fee\b",
    r"\bregistration fee\b",
    r"\bpay upfront\b",
    r"\btelegram only\b",
    r"\bcontact on telegram\b",
    r"\bwhatsapp only\b",
    r"\bcontact on whatsapp\b",
    r"\bcrypto payment\b",
]

def load_profile():
    with open(PROFILE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def is_scam(text):
    text_lower = text.lower()
    for pat in SCAM_PATTERNS:
        if re.search(pat, text_lower):
            return True, pat
    return False, ""

def is_open_to_india(text, location=""):
    full_text = f"{location} {text}".lower()
    for pat in EXCLUDE_LOCATION_PATTERNS:
        if re.search(pat, full_text):
            return False, pat
    return True, ""

def score_job(job, profile):
    title = (job["title"] or "").lower()
    desc = (job["description"] or "").lower()
    combined_text = f"{title} {desc}"

    # 1. Hard Exclusions Check
    scam_found, scam_reason = is_scam(combined_text)
    if scam_found:
        return {
            "score": 0, "open_to_india": 0, "is_scam": 1,
            "reason": f"Scam detected: {scam_reason}",
            "matched_skills": [], "missing_skills": []
        }

    open_india, loc_reason = is_open_to_india(combined_text, job.get("location", ""))
    if not open_india:
        return {
            "score": 0, "open_to_india": 0, "is_scam": 0,
            "reason": f"Excluded location restriction: {loc_reason}",
            "matched_skills": [], "missing_skills": []
        }

    # 2. Must-Have Skills (70% Max)
    # Grounded directly in profile.json skills
    must_haves = [
        ("sql", 15),
        ("dbt", 15),
        ("databricks", 12),
        ("qlik", 12),
        ("power bi", 8),
        ("fabric", 6),
        ("bigquery", 6),
        ("informatica", 6),
        ("pyspark", 6),
        ("data modeling", 5),
        ("etl", 5),
        ("data migration", 5),
        ("data warehouse", 4),
    ]

    matched_must = []
    missing_must = []
    must_score = 0
    for skill, pts in must_haves:
        if skill in combined_text:
            matched_must.append(skill)
            must_score += pts
        else:
            missing_must.append(skill)
    # Cap must-have score at 70
    must_score = min(70, must_score)

    # 3. Title & Seniority Fit (20% Max)
    title_score = 0
    target_role_keywords = [
        ("data engineer", 10),
        ("lead", 6),
        ("senior", 6),
        ("bi engineer", 8),
        ("bi developer", 8),
        ("analytics engineer", 8),
        ("migration", 5),
        ("architect", 5),
    ]
    for kw, pts in target_role_keywords:
        if kw in title:
            title_score += pts
    title_score = min(20, title_score)

    # 4. Nice-to-Have Skills (10% Max)
    nice_to_haves = [
        ("ci/cd", 3),
        ("github actions", 3),
        ("git", 2),
        ("ai agents", 3),
        ("mcp", 3),
        ("snowflake", 2),
        ("aws", 2),
        ("gcp", 2),
        ("python", 3),
        ("nprinting", 2),
    ]
    nice_score = 0
    matched_nice = []
    for skill, pts in nice_to_haves:
        if skill in combined_text:
            matched_nice.append(skill)
            nice_score += pts
    nice_score = min(10, nice_score)

    total_score = min(100, must_score + title_score + nice_score)

    return {
        "score": total_score,
        "must_score": must_score,
        "title_score": title_score,
        "nice_score": nice_score,
        "open_to_india": 1,
        "is_scam": 0,
        "matched_skills": matched_must + matched_nice,
        "missing_skills": missing_must[:4],
        "reason": f"Matched skills ({len(matched_must)} core, {len(matched_nice)} nice-to-have) + title seniority fit."
    }

def run_matching_cycle(min_score=MATCH_THRESHOLD):
    print("="*70)
    print("🎯 PHASE 3 — MATCHING & SCORING STARTING")
    print(f"Minimum Match Threshold: {min_score}%")
    print("="*70)

    profile = load_profile()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute("SELECT * FROM jobs ORDER BY created_at DESC")
    jobs = c.fetchall()
    print(f"[MatchingEngine] Evaluating {len(jobs)} jobs in database...")

    shortlisted = []
    filtered_out = 0
    scam_count = 0
    non_india_count = 0

    for job in jobs:
        res = score_job(dict(job), profile)
        score = res["score"]

        if res.get("is_scam"):
            scam_count += 1
            continue

        if not res.get("open_to_india"):
            non_india_count += 1
            continue

        if score < min_score:
            filtered_out += 1
            continue

        # Valid shortlisted candidate!
        shortlisted.append((job, res))

        # Update or Insert into applications table
        c.execute("SELECT id FROM applications WHERE url = ? OR id = ?", (job["url"], job["id"]))
        existing = c.fetchone()

        matched_str = ", ".join(res["matched_skills"])
        missing_str = ", ".join(res["missing_skills"])

        if existing:
            c.execute("""
            UPDATE applications
            SET match_score = ?, eval_reason = ?, tags = ?
            WHERE id = ?
            """, (score, res["reason"], matched_str, existing["id"]))
        else:
            c.execute("""
            INSERT INTO applications (id, title, company, location, url, salary, currency, job_type, match_score, eval_reason, status, source, tags, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Shortlisted', ?, ?, datetime('now'))
            """, (
                job["id"],
                job["title"],
                job["company"],
                job["location"],
                job["url"],
                job["salary"],
                job["currency"] or "USD",
                job["remote_type"],
                score,
                res["reason"],
                job["source"],
                matched_str
            ))

        # Log to match_log
        c.execute("""
        INSERT INTO match_log (source_app, job_id, title, company, score, matched_skills, missing_skills, remote_type, employment_type, pay_currency, open_to_india, created_at)
        VALUES ('GlobalCareer', ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, datetime('now'))
        """, (
            job["id"],
            job["title"],
            job["company"],
            score,
            matched_str,
            missing_str,
            job["remote_type"],
            "Contract / Remote",
            job["currency"] or "USD"
        ))

    # Record event
    c.execute("""
    INSERT INTO events (event_type, entity_id, details)
    VALUES ('MATCHING_RUN', 'ALL_JOBS', ?)
    """, (f"Scored {len(jobs)} jobs. Shortlisted: {len(shortlisted)} (Score >= {min_score}). Excluded: {non_india_count} non-India, {scam_count} scam, {filtered_out} below threshold.",))

    conn.commit()
    conn.close()

    print(f"\n[MatchingEngine] Summary:")
    print(f"  • Total Jobs Scored: {len(jobs)}")
    print(f"  • Shortlisted (>= {min_score}%): {len(shortlisted)}")
    print(f"  • Excluded (Non-India Restrictions): {non_india_count}")
    print(f"  • Excluded (Scam Signals): {scam_count}")
    print(f"  • Below Threshold (< {min_score}%): {filtered_out}")

    print("\n[MatchingEngine] 🌟 Top 5 Shortlisted Matches:")
    shortlisted_sorted = sorted(shortlisted, key=lambda x: x[1]["score"], reverse=True)
    for idx, (j, r) in enumerate(shortlisted_sorted[:5], 1):
        print(f"  {idx}. [{r['score']}%] {j['title']} @ {j['company']} ({j['location']})")
        print(f"     Skills: {', '.join(r['matched_skills'][:6])}")
        print(f"     URL: {j['url']}")

    return shortlisted_sorted

if __name__ == "__main__":
    run_matching_cycle()
