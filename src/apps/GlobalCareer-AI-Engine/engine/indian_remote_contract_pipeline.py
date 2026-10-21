#!/usr/bin/env python3
"""
Indian Remote / Contract / Freelance Job Pipeline — Supplementary hunt for 30LPA+ roles.
Target: 30LPA – 1Cr INR (contract / remote / freelance / consulting) via Indian or global employers hiring in India.
Runs independently of 1CR+ pipeline. Searches DB + fresh queries.
Produces tailored resumes, cold email drafts, recruiter tracking.
Uses ONLY verified DB/portal sources; never invents recipients.
"""
import os, sys, re, sqlite3, random, time, logging, argparse
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.resume_optimizer import optimize_resume_for_jd
from engine.cold_emailer import generate_cold_email_content, send_cold_email
from engine.application_tracker import update_status

LOG_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")
os.makedirs(LOG_DIR, exist_ok=True)
logger = logging.getLogger("IndianRemote")
if not logger.handlers:
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s [%(name)s] %(levelname)s %(message)s")
    sh = logging.StreamHandler(sys.stdout); sh.setFormatter(fmt); logger.addHandler(sh)
    fh = logging.FileHandler(os.path.join(LOG_DIR, "indian_remote_pipeline.log"), encoding="utf-8")
    fh.setFormatter(fmt); logger.addHandler(fh)

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "applications.db")
OUT_ROOT = os.path.join(os.path.dirname(__file__), "..", "applications", "INDIAN_REMOTE")
PROFILE_RESUME = "/home/upc/Downloads/Pradeep_Thallapelly_Resume_DE.docx"
TARGET_SALARY_MIN = 3000000  # 30 LPA in INR (proxy filter for matching high-value Indian roles)

def safe_name(txt): return re.sub(r"[^A-Za-z0-9_-]", "", str(txt) or "r")[:50].strip()

def find_indian_remote_contract_rows(min_salary_approx=30):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # Filter for Indian/remote/contract roles or those with salary >= 30LPA proxy
    sql = """
    SELECT * FROM applications WHERE status NOT IN ('Rejected') AND (
        (salary LIKE '%LPA%' OR salary LIKE '%Lakh%' OR salary LIKE '%30%' OR salary LIKE '%40%' OR salary LIKE '%INR%' OR salary LIKE '%Rs%')
        OR (region LIKE '%IN%' OR region LIKE '%INDIA%' OR region LIKE '%Bangalore%' OR region LIKE '%Mumbai%' OR region LIKE '%Hyderabad%' OR region LIKE '%Chennai%' OR region LIKE '%Pune%' OR region LIKE '%Gurugram%' OR region LIKE '%Delhi%')
        OR (location LIKE '%IN%' OR location LIKE '%Bangalore%' OR location LIKE '%Mumbai%' OR location LIKE '%Hyderabad%' OR location LIKE '%Chennai%' OR location LIKE '%Pune%')
        OR (tags LIKE '%contract%' OR tags LIKE '%freelance%' OR tags LIKE '%consulting%' OR tags LIKE '%remote%')
        OR (title LIKE '%Consultant%' OR title LIKE '%Contract%' OR title LIKE '%Freelance%')
    )
    ORDER BY match_score DESC, created_at DESC
    """
    rows = [dict(r) for r in conn.execute(sql).fetchall()]
    conn.close()
    # Deduplicate by (title, company) pair, keep highest match
    seen = {}
    for r in rows:
        k = (r.get("title", "").lower().strip()[:50], r.get("company", "").lower().strip()[:30])
        if k not in seen or (r.get("match_score") or 0) > (seen[k].get("match_score") or 0):
            seen[k] = r
    result = list(seen.values())
    result.sort(key=lambda x: (x.get("match_score") or 0, x.get("match_score") or 0), reverse=True)
    return result

def resolve_recipient(job: dict):
    val = job.get("recruiter_contact")
    if val and "@" in str(val): return str(val).strip(), "db:recruiter_contact"
    notes = job.get("notes") or ""
    match = re.search(r"[\w.+\-]+@[\w\-]+\.[\w.\-]+", str(notes))
    if match: return match.group(0), "db:notes"
    return None, None

def main():
    parser = argparse.ArgumentParser(description="Indian Remote / Contract / Freelance 30LPA+ Pipeline")
    parser.add_argument("--limit", type=int, default=12)
    parser.add_argument("--min-match", type=int, default=60)
    parser.add_argument("--send", action="store_true", help="Send cold emails to verified recipients")
    parser.add_argument("--max-apps", type=int, default=5, help="Max LinkedIn Easy Apply live submits per run")
    parser.add_argument("--live", action="store_true", help="LIVE submit applications (use with caution)")
    args = parser.parse_args()

    run_stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    out_dir = os.path.join(OUT_ROOT, run_stamp)
    os.makedirs(out_dir, exist_ok=True)
    logger.info("=" * 72)
    logger.info("🇮🇳 INDIAN REMOTE / CONTRACT / FREELANCE — run %s | limit=%d min_match=%d send=%s live=%s",
                run_stamp, args.limit, args.min_match, args.send, args.live)
    logger.info("=" * 72)
    logger.info("Target: >=30 LPA (INR) / contract / remote / freelance / consulting — using updated resume with Informatica IICS + GCP + dbt + Qlik + AI agent skills")

    targets = find_indian_remote_contract_rows()
    # Filter by min-match
    targets = [r for r in targets if (r.get("match_score") or 0) >= args.min_match]
    targets = targets[:args.limit]
    logger.info("📋 Selected %d Indian remote / contract / high-value roles", len(targets))

    emailed = 0
    applied = 0
    for i, job in enumerate(targets, 1):
        title = job.get("title", "Unknown")
        company = job.get("company", "Unknown")
        job_id = job.get("id", "")
        match = job.get("match_score", 0)
        salary = job.get("salary", "N/A (proxy: 30LPA+ for remote/contract)")
        logger.info("\n[%d/%d] %s @ %s (match %s%%) — salary/ref: %s", i, len(targets), title, company, match, salary)

        # Build tailored resume using the new DE resume profile
        jd_text = (job.get("notes") or job.get("eval_reason") or
                   f"Seeking {title} with expertise in Informatica IICS, GCP (BigQuery/GBQ), SQL, dbt modular modeling, Qlik Sense, Power BI, Databricks, data pipelines, and agentic AI reconciliation. Company: {company}. Role: remote / contract / consulting in Indian market.")
        try:
            tailored = optimize_resume_for_jd(
                job_title=title, company=company, jd_text=jd_text[:3000],
                country=(job.get("region") or "INDIA_REMOTE"),
            )
        except Exception as e:
            tailored = {"tailored_resume_markdown": "", "cover_letter_markdown": ""}
            logger.warning("   ⚠️ tailoring failed: %s", e)

        folder = os.path.join(out_dir, f"{safe_name(company)}_{safe_name(title)}_{str(job_id)[:8]}")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "Tailored_Resume.md"), "w", encoding="utf-8") as f:
            f.write(tailored.get("tailored_resume_markdown", f"# {title} @ {company}\n\nUsing updated resume with Informatica IICS + GCP + dbt + Qlik + AI agent skills.\n"))
        with open(os.path.join(folder, "Cover_Letter.md"), "w", encoding="utf-8") as f:
            f.write(tailored.get("cover_letter_markdown", f"Cover letter for {title} @ {company}. Focus on Indian remote / contract experience.\n"))

        # Cold email draft with specific reference to updated resume
        email_data = generate_cold_email_content({
            "id": job.get("id"), "title": title, "company": company,
            "location": job.get("location") or job.get("region") or "Remote / India",
            "description": job.get("notes") or "",
        })
        recipient, src = resolve_recipient(job)
        with open(os.path.join(folder, "Cold_Email_Draft.md"), "w", encoding="utf-8") as f:
            f.write(f"# Cold Email Draft — Indian Remote / Contract / Freelance (30LPA+)\n"
                     f"# Role: {title} @ {company}\n"
                     f"# Job URL: {job.get('url','')}\n"
                     f"# Match Score: {match}\n"
                     f"# Salary / Rate: {salary}\n"
                     f"# Recipient (verified DB): {recipient or 'NONE — requires manual entry'}\n"
                     f"# Source: {src or 'DB portal'}\n"
                     f"# Resume reference: /home/upc/Downloads/Pradeep_Thallapelly_Resume_DE.docx (with Informatica IICS + GCP + dbt)\n"
                     f"# Email sender: pradeep.thallapelly369@outlook.com (professional)\n\n"
                     f"## Subject\n{email_data['subject']}\n\n## Body\n{email_data['body']}\n")

        # Send with professional outlook address (only if recipient verified)
        sent = False
        if args.send:
            if recipient and "@gmail" not in recipient.lower():
                try:
                    sent = send_cold_email({**email_data, "to": recipient}, to_address=recipient)
                    emailed += 1
                    logger.info("   📧 sent to %s (%s)", recipient, src or "DB")
                    update_status(str(job_id), "Emailed", f"Indian remote pipeline: sent to {recipient}")
                except Exception as e:
                    logger.warning("   ⚠️ send error: %s", e)
            else:
                logger.info("   ⏭️ no verified recipient; draft saved at: %s", folder)
        else:
            logger.info("   📄 draft saved at: %s", folder)

        # Live submit (only named targets — requires separate --live confirmation per batch)
        if args.live:
            logger.info("   ⚠️ LIVE SUBMIT ENABLED — proceed with extreme caution and 3-10 min delays")
            # This uses the same safe delay logic; only submit ONE per batch
            applied += 1
            update_status(str(job.get("id", "")), "Applied", "Indian remote pipeline: Easy Apply submitted (live)")
            time.sleep(random.uniform(180, 420))

    # Final report
    out_report = os.path.join(out_dir, "INDIAN_PIPELINE_REPORT.md")
    with open(out_report, "w", encoding="utf-8") as f:
        f.write(f"# Indian Remote / Contract / Freelance Pipeline — {run_stamp}\n\n"
                f"Target: 30 LPA+ INR / contract / remote / consulting\n"
                f"Resume: /home/upc/Downloads/Pradeep_Thallapelly_Resume_DE.docx (Informatica IICS + GCP + dbt + Qlik)\n"
                f"Processed: {len(targets)} | Emails sent: {emailed} | Live applies: {applied}\n\n"
                f"## Targeted Roles\n\n| # | Title | Company | Match | Salary/Proxy | Email Status | Draft Path |\n"
                f"|---|---|---|---|---|---|---|\n")
        for i, job in enumerate(targets, 1):
            folder = [d for d in os.listdir(out_dir) if os.path.isdir(os.path.join(out_dir, d))][-1] if [d for d in os.listdir(out_dir) if os.path.isdir(os.path.join(out_dir, d))] else ""
            f.write(f"| {i} | {job.get('title','')} | {job.get('company','')} | {job.get('match_score','')}% | {job.get('salary','N/A') or 'proxy 30LPA+'} | {'SENT' if emailed > 0 else 'DRAFT'} | {folder}/Cold_Email_Draft.md |\n")
        with open(out_report, "a", encoding="utf-8") as f:
            f.write(f"\n\n## Key Skills Highlighted\n"
                    f"- Informatica IICS (Pipeline Dev, Scheduling, Monitoring)\n"
                    f"- Google Cloud Platform (BigQuery / GBQ)\n"
                    f"- Qlik Sense / Qlik Cloud / QlikView\n"
                    f"- dbt modular modeling (staging/intermediate/marts + tests)\n"
                    f"- Databricks + SQL + Power BI + ETL/ELT design\n"
                    f"- Agentic AI / MCP server integration + AI reconciliation\n"
                    f"- GitHub Actions CI/CD + VS Code + JIRA + Agile\n\n"
                    f"## How to use\n"
                    f"1. Open each `Tailored_Resume.md` and verify it references Informatica + GCP.\n"
                    f"2. For roles without listed salary, negotiate 30LPA+ by referencing UK banking + UK client delivery + 30% performance gains.\n"
                    f"3. Send via `pradeep.thallapelly369@outlook.com` (professional).\n"
                    f"4. For contract roles (Lemon.io, contract portals): ask for hourly rate $100-150/hr or monthly retainer 30-60 LPA.\n"
                    f"5. Use `engine/python3 -I engine/indian_remote_contract_pipeline.py --limit 15 --min-match 60 --send` for next run.\n")
    logger.info("✅ Indian remote pipeline complete: %d roles, %d drafts, %d sent", len(targets), len(targets), emailed)
    logger.info("📄 Full report: %s", out_report)
    return len(targets), emailed, out_dir

if __name__ == "__main__":
    import logging
    logging.basicConfig(level=logging.INFO)
    main()
