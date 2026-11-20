import os
import sys
import time
import sqlite3
import logging
from datetime import datetime

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CURRENT_DIR)

from config.settings import DB_PATH, TARGET_EMAIL, CANDIDATE
from engine.cold_emailer import generate_cold_email_content, send_cold_email, infer_company_talent_email
from engine.application_tracker import update_status

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("DirectApply")

# Priority targets from today's sourcing & auto-tailored pipeline
PRIORITY_COMPANIES = [
    ("BairesDev", "careers@bairesdev.com"),
    ("Samsara", "careers@samsara.com"),
    ("BeReal.", "careers@bereal.com"),
    ("Blend", "careers@blend.com"),
    ("Dynamo Technologies", "careers@dynamotechnologies.com"),
    ("Sii Poland", "careers@siipoland.com"),
    ("Oddball", "careers@oddball.com"),
    ("Cazoo", "careers@cazoo.com"),
    ("Nexaminds", "careers@nexaminds.com"),
    ("Pearson", "careers@pearson.com"),
    ("Recordly", "careers@recordly.com"),
    ("Haystack", "careers@haystack.com"),
    ("CrossCountry Consulting", "careers@crosscountryconsulting.com"),
    ("InfoStride", "careers@infostride.com"),
    ("Match Profiler", "careers@matchprofiler.com"),
    ("Programmers.io", "careers@programmersio.com"),
    ("Stellarus", "careers@stellarus.com"),
]

def run_direct_dispatch(limit=10, dry_run=False):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    logger.info("="*70)
    logger.info(f"🚀 DIRECT-TO-COMPANY APPLICATION DISPATCHER (Limit: {limit}, DryRun: {dry_run})")
    logger.info(f"Candidate: {CANDIDATE['name']} | CC & Reply-To: {TARGET_EMAIL}")
    logger.info("="*70)

    dispatched = []

    for comp_name, comp_email in PRIORITY_COMPANIES:
        if len(dispatched) >= limit:
            break

        # Find best job for this company
        row = cur.execute("""
            SELECT id, title, company, location, match_score, status, url, recruiter_contact 
            FROM applications 
            WHERE LOWER(company) = LOWER(?) AND status != 'Applied'
            ORDER BY match_score DESC, created_at DESC 
            LIMIT 1
        """, (comp_name,)).fetchone()

        if not row:
            # Fallback search with LIKE
            row = cur.execute("""
                SELECT id, title, company, location, match_score, status, url, recruiter_contact 
                FROM applications 
                WHERE LOWER(company) LIKE LOWER(?) AND status != 'Applied'
                ORDER BY match_score DESC, created_at DESC 
                LIMIT 1
            """, (f"%{comp_name}%",)).fetchone()

        if not row:
            continue

        job = dict(row)
        title = job.get("title", "Senior Data Engineer")
        company = job.get("company", comp_name)
        job_id = job.get("id")
        recipient = comp_email

        # Prepare clean professional pitch directly to company hiring team
        subject = f"Application: {title} — {CANDIDATE['name']} (Senior BI Developer & Data Engineer, 6+ YoE)"
        
        body = f"""Hi {company} Hiring Team,

I came across the {title} opening ({job.get('location') or 'Remote'}) and was immediately excited — my background in modern cloud data architectures, ETL engineering, and enterprise analytics aligns directly with what you are scaling.

Key Highlights of My Experience:
• 6.4+ years as Senior Data Engineer & BI Technical Lead delivering 100+ production data pipelines and semantic models across enterprise & banking domains.
• Production expertise across Databricks (PySpark, Delta Lake, Unity Catalog), dbt Core, Google BigQuery, Snowflake, and Microsoft Fabric / Azure Data Factory.
• Strong track record migrating legacy analytics (Qlik Sense, SQL Server) to modern Databricks Lakehouse & dbt stacks with automated CI/CD and schema drift validation.
• High availability for international remote contracts (B2B / C2C in USD/EUR) or remote full-time roles, offering complete UK/EU and 4-5 hours US Eastern timezone overlap.

I would welcome the opportunity for a brief 10-minute introductory conversation to discuss how I can accelerate {company}'s data engineering roadmap.

My portfolio, project architectures, and verified credentials are available at: {CANDIDATE['portfolio']}

Best regards,
{CANDIDATE['name']}
📱 {CANDIDATE['phone']} | 📧 {CANDIDATE['email']}
🔗 LinkedIn: {CANDIDATE['linkedin']}
🐙 GitHub: {CANDIDATE['github']}
"""

        email_data = {
            "subject": subject,
            "body": body,
            "to": recipient,
            "company": company,
            "job_title": title,
            "job_id": job_id
        }

        logger.info(f"\n[{len(dispatched)+1}/{limit}] 🎯 Target: {company} — {title}")
        logger.info(f"   Recipient: {recipient} (CC: {TARGET_EMAIL})")

        if dry_run:
            logger.info("   🛡️ [DRY RUN] Would send directly to company hiring inbox.")
            dispatched.append({"company": company, "title": title, "to": recipient, "status": "dry_run"})
        else:
            try:
                success = send_cold_email(email_data, to_address=recipient, cc=[TARGET_EMAIL])
                if success:
                    update_status(job_id, "Applied", f"Direct application dispatched to {recipient}")
                    cur.execute("""
                        UPDATE applications 
                        SET status = 'Applied', applied_date = strftime('%Y-%m-%d', 'now'), 
                            recruiter_contact = ?, cold_email_sent = 1 
                        WHERE id = ?
                    """, (recipient, job_id))
                    conn.commit()
                    logger.info(f"   ✅ DISPATCHED & STATUS UPDATED TO 'Applied'!")
                    dispatched.append({"company": company, "title": title, "to": recipient, "status": "sent"})
                    time.sleep(3)  # polite spacing
                else:
                    logger.error(f"   ❌ Failed to dispatch to {recipient}")
            except Exception as e:
                logger.error(f"   ❌ Exception sending to {recipient}: {e}")

    conn.close()
    logger.info("\n" + "="*70)
    logger.info(f"🏁 DISPATCH RUN COMPLETE: {len(dispatched)} applications processed.")
    logger.info("="*70)
    return dispatched

if __name__ == "__main__":
    dry_run = "--dry-run" in sys.argv
    limit = 10
    for arg in sys.argv:
        if arg.startswith("--limit="):
            limit = int(arg.split("=")[1])
    run_direct_dispatch(limit=limit, dry_run=dry_run)
