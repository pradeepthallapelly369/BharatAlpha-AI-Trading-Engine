#!/usr/bin/env python3
"""
1CR+ Hunt Pipeline — Daily autonomous job-hunt run for Pradeep Thallapelly.

Goal: land a 1 Crore INR+ / USD 120K+ remote role (or equivalent contract/freelance).

Stages:
  1. SELECT   — pick the highest-value unacted roles from the live applications DB,
                biased to remote / visa-sponsored / contract / USD-EUR paying roles.
  2. TAILOR   — generate an ATS-tailored resume + cover letter per role (OpenRouter LLM).
  3. EMAIL    — generate a recruiter cold email per role and send it ONLY to a
                recipient that came from the DB row itself (job description or
                recruiter_contact). No guessed/invented addresses.
  4. LINKEDIN — run a dry-run Easy Apply pass over the matching LinkedIn roles so the
                application flow is verified end to end before any live submit.
  5. REPORT   — write a markdown + JSON summary of the run.

The pipeline is idempotent: roles already marked Applied / Emailed are skipped unless
--include-sent is passed.
"""
import os
import sys
import re
import json
import sqlite3
import logging
import argparse
from datetime import datetime

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)

from config.settings import DB_PATH, CANDIDATE, TARGET_EMAIL
from engine.application_tracker import update_status
from engine.resume_optimizer import optimize_resume_for_jd
from engine.cold_emailer import generate_cold_email_content, send_cold_email

LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
os.makedirs(LOG_DIR, exist_ok=True)
logger = logging.getLogger("OneCRPipeline")
if not logger.handlers:
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s [%(name)s] %(levelname)s %(message)s")
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    fh = logging.FileHandler(os.path.join(LOG_DIR, "one_cr_pipeline.log"), encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(sh)
    logger.addHandler(fh)

OUT_ROOT = os.path.join(PROJECT_ROOT, "applications", "1CR_PLUS_HUNT")

# Signals that a role can actually pay the target band.
HIGH_VALUE_PATTERNS = [
    r"\b(visa sponsorship|visa sponsored|sponsorship available|relocation)\b",
    r"\b(remote|100% remote|work from home|wfh|distributed|anywhere in the world|worldwide)\b",
    r"\b(contract|contractor|freelance|consulting|consultant|b2b|contract-to-hire)\b",
    r"\b(usd|\$|eur|€|gbp|£|chf)\b",
    r"\b(senior|lead|principal|staff|head of)\b",
    r"\b(databricks|dbt|qlik|power bi|bigquery|gbq|snowflake|data migration|analytics engineer)\b",
]
# Signals that the role is not worth the target band.
LOW_VALUE_PATTERNS = [
    r"\b(intern|internship|trainee|entry[- ]level|fresher|graduate)\b",
    r"\b(part[- ]time|volunteer)\b",
]


def score_value(row) -> int:
    """Rank a DB row by how likely it pays the 1CR+ target band."""
    blob = " ".join(str(row.get(k) or "") for k in
                    ("title", "company", "location", "region", "job_type", "salary", "tags", "eval_reason"))
    text = blob.lower()
    hits = sum(1 for p in HIGH_VALUE_PATTERNS if re.search(p, text))
    penalty = sum(1 for p in LOW_VALUE_PATTERNS if re.search(p, text))
    return hits - (penalty * 3)


def select_targets(limit: int, min_match: int, include_sent: bool):
    from engine.application_tracker import get_acted_job_identifiers
    acted_ids, acted_urls = get_acted_job_identifiers()

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    excluded = ("Applied", "Emailed", "Rejected", "Auto-Tailored")
    placeholders = ",".join("?" * len(excluded))
    sql = f"""
        SELECT * FROM applications
        WHERE match_score >= ? 
          AND status NOT IN ({placeholders})
          AND (cold_email_sent IS NULL OR cold_email_sent = 0)
        ORDER BY match_score DESC, created_at DESC
    """
    params = [min_match] + list(excluded)
    raw_rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    conn.close()

    if include_sent:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        raw_rows = [dict(r) for r in conn.execute(
            "SELECT * FROM applications WHERE match_score >= ? ORDER BY match_score DESC", (min_match,)
        ).fetchall()]
        conn.close()

    filtered_rows = []
    seen_urls = set()
    for r in raw_rows:
        jid = str(r.get("id", "")).strip()
        jurl = str(r.get("url", "")).split("?")[0].rstrip("/").lower()
        if not include_sent and (jid in acted_ids or (jurl and jurl in acted_urls)):
            continue
        if jurl and jurl in seen_urls:
            continue
        if jurl:
            seen_urls.add(jurl)
        filtered_rows.append(r)

    filtered_rows.sort(key=lambda r: (score_value(r), r.get("match_score") or 0), reverse=True)
    return filtered_rows[:limit]


def safe_dirname(text: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9 _-]", "", text or "role").strip().replace(" ", "_")
    return clean[:60] or "role"


def resolve_recipient(job: dict):
    """Only use a recipient that the DB row itself supplies. Never guess."""
    for key in ("recruiter_contact",):
        val = job.get(key)
        if val and "@" in str(val):
            return str(val).strip(), f"db:{key}"
    # careers@ style address recorded on the job row
    notes = job.get("notes") or ""
    match = re.search(r"[\w.+\-]+@[\w\-]+\.[\w.\-]+", str(notes))
    if match:
        return match.group(0), "db:notes"
    return None, None


def main():
    parser = argparse.ArgumentParser(description="1CR+ daily hunt pipeline")
    parser.add_argument("--limit", type=int, default=8, help="Max roles to process per run")
    parser.add_argument("--min-match", type=int, default=40, help="Minimum match score")
    parser.add_argument("--send", action="store_true", help="Actually send cold emails (SMTP)")
    parser.add_argument("--linkedin-dry-run", action="store_true", help="Run LinkedIn Easy Apply in dry-run mode")
    parser.add_argument("--include-sent", action="store_true", help="Include roles already emailed")
    parser.add_argument("--query", default="Data Migration Engineer Qlik Databricks remote visa sponsorship")
    args = parser.parse_args()

    run_stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    run_dir = os.path.join(OUT_ROOT, run_stamp)
    os.makedirs(run_dir, exist_ok=True)
    logger.info("=" * 72)
    logger.info("🎯 1CR+ HUNT — run %s | limit=%d min_match=%d send=%s linkedin=%s",
                run_stamp, args.limit, args.min_match, args.send, args.linkedin_dry_run)
    logger.info("=" * 72)

    targets = select_targets(args.limit, args.min_match, args.include_sent)
    logger.info("📋 Selected %d target roles", len(targets))

    results = []
    for idx, job in enumerate(targets, 1):
        title = job.get("title", "Role")
        company = job.get("company", "Company")
        job_id = job.get("id", "")
        logger.info("\n[%d/%d] %s @ %s (match %s)", idx, len(targets), title, company, job.get("match_score"))

        # ── 1. Tailored resume + cover letter ─────────────────────────────
        jd_text = (job.get("notes") or job.get("eval_reason") or
                   f"Seeking {title} with strong SQL, Databricks, dbt, Qlik Sense and Power BI "
                   f"migration experience. {company}. Remote / global team, contract or full-time.")
        tailored = {}
        try:
            tailored = optimize_resume_for_jd(
                job_title=title, company=company, jd_text=jd_text[:2500],
                country=job.get("region") or "GLOBAL_REMOTE",
            )
        except Exception as e:
            logger.warning("   ⚠️ tailoring failed: %s", e)

        role_dir = os.path.join(run_dir, f"{safe_dirname(company)}_{safe_dirname(title)}_{str(job_id)[:6]}")
        os.makedirs(role_dir, exist_ok=True)
        with open(os.path.join(role_dir, "Tailored_Resume.md"), "w", encoding="utf-8") as f:
            f.write(tailored.get("tailored_resume_markdown", ""))
        with open(os.path.join(role_dir, "Cover_Letter.md"), "w", encoding="utf-8") as f:
            f.write(tailored.get("cover_letter_markdown", ""))

        # ── 2. Cold email draft ──────────────────────────────────────────
        email_data = generate_cold_email_content({
            "id": job_id, "title": title, "company": company,
            "location": job.get("location") or job.get("region") or "Remote",
            "description": job.get("notes") or "",
        })
        recipient, source = resolve_recipient(job)
        with open(os.path.join(role_dir, "Cold_Email_Draft.md"), "w", encoding="utf-8") as f:
            f.write(f"# Cold Email Draft — {title} @ {company}\n\n"
                    f"**Job URL:** {job.get('url','')}\n"
                    f"**Match:** {job.get('match_score')}\n"
                    f"**Recipient:** {recipient or 'NOT FOUND — DB row has no recruiter address'} "
                    f"({source or 'no source'})\n\n"
                    f"## Subject\n{email_data['subject']}\n\n## Body\n{email_data['body']}\n")

        sent = False
        if args.send:
            if recipient and not recipient.endswith("@gmail.com"):
                # Only send when recipient is a verified/company address (DB source or scraped)
                try:
                    sent = send_cold_email({**email_data, "to": recipient}, to_address=recipient)
                    logger.info("   📧 cold email %s -> %s", "SENT" if sent else "FAILED", recipient)
                except Exception as e:
                    logger.warning("   ⚠️ email error: %s", e)
            else:
                logger.info("   ⏭️ no DB-supplied recipient for this role — draft only, not sent")

        results.append({
            "title": title, "company": company, "url": job.get("url", ""),
            "match_score": job.get("match_score"), "location": job.get("location"),
            "region": job.get("region"), "salary": job.get("salary"),
            "recipient": recipient, "recipient_source": source,
            "email_sent": sent, "asset_dir": role_dir,
        })
        try:
            if sent:
                update_status(job_id, "Emailed", f"Cold email sent to {recipient}")
        except Exception:
            pass

    # ── 3. LinkedIn dry-run pass ─────────────────────────────────────────
    linkedin_result = {"ran": False}
    if args.linkedin_dry_run:
        try:
            from engine.linkedin_1cr_automation import run_1cr_linkedin_dry_run
            logger.info("\n🔗 Running LinkedIn Easy-Apply dry-run (no live submission)...")
            run_1cr_linkedin_dry_run(query=args.query, limit=3)
            linkedin_result = {"ran": True, "dry_run": True, "query": args.query}
        except Exception as e:
            logger.warning("   ⚠️ linkedin dry-run error: %s", e)
            linkedin_result = {"ran": False, "error": str(e)}

    # ── 4. Report ────────────────────────────────────────────────────────
    report = {
        "run": run_stamp,
        "candidate": CANDIDATE.get("name"),
        "target_band": "INR 1Cr+ / USD 120K+ (remote, contract, visa)",
        "emails_sent": sum(1 for r in results if r["email_sent"]),
        "roles_processed": len(results),
        "linkedin": linkedin_result,
        "roles": results,
    }
    with open(os.path.join(run_dir, "run_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    lines = [
        f"# 1CR+ Hunt Report — {run_stamp}", "",
        f"**Roles processed:** {len(results)}  |  **Emails sent:** {report['emails_sent']}", "",
        "## Targeted Roles", "",
        "| # | Role | Company | Match | Location | Recipient | Email |",
        "|---|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(results, 1):
        lines.append(f"| {i} | {r['title']} | {r['company']} | {r['match_score']} | "
                     f"{r.get('location') or r.get('region') or 'Remote'} | "
                     f"{r['recipient'] or '—'} | {'SENT' if r['email_sent'] else 'draft only'} |")
    lines += ["", "## Next Action", "",
              "Review each `Cold_Email_Draft.md` and `Tailored_Resume.md`, then open the job URL and apply.",
              "LinkedIn Easy Apply ran in dry-run mode — no application was submitted."]
    with open(os.path.join(run_dir, "REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    logger.info("\n✅ 1CR+ run complete: %d roles, %d emails sent", len(results), report["emails_sent"])
    logger.info("📄 Report: %s", os.path.join(run_dir, "REPORT.md"))
    return report


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
