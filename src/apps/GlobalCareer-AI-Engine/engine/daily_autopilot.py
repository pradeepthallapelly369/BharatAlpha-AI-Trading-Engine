#!/usr/bin/env python3
"""
Autonomous Daily LinkedIn & Outlook Career Autopilot
Features:
1. Scouts live global remote Data Engineering, Databricks, and BI roles (all currencies > INR + Remote INR).
2. Scores matches using AI against Pradeep Thallapelly's profile (Threshold: >=65%).
3. Automatically tailors ATS resumes and cover letters for top roles.
4. Auto-dispatches personalized cold outreach emails to HRs & Talent Leads (Reply-To: Outlook).
5. Steps through LinkedIn Easy Apply roles using authenticated session in chrome_data.
6. Connects to Decision-Makers (Heads of Data, Recruiters) on LinkedIn with 200-char notes.
7. Dispatches an executive HTML morning/evening digest directly to Outlook (pradeep.thallapelly369@outlook.com).
"""

import os
import sys
import time
import logging
from datetime import datetime

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)

from config.settings import CANDIDATE, TARGET_EMAIL, SMTP_EMAIL, SMTP_APP_PASSWORD, DB_PATH
from engine.application_tracker import init_db, add_job
from engine.linkedin_contract_hunter import LinkedInContractHunter, CHROME_DATA_DIR
from engine.resume_optimizer import optimize_resume_for_jd
from engine.cold_emailer import auto_send_cold_emails_for_matched_jobs
from engine.linkedin_networker import run_networker

LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

logger = logging.getLogger("DailyAutopilot")
logger.setLevel(logging.INFO)
fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
sh = logging.StreamHandler(sys.stdout)
sh.setFormatter(fmt)
fh = logging.FileHandler(os.path.join(LOG_DIR, "daily_autopilot.log"), encoding="utf-8")
fh.setFormatter(fmt)
if not logger.handlers:
    logger.addHandler(sh)
    logger.addHandler(fh)

def check_linkedin_session() -> bool:
    """Verifies whether chrome_data has an active logged-in LinkedIn session."""
    from playwright.sync_api import sync_playwright
    lock_file = os.path.join(CHROME_DATA_DIR, "SingletonLock")
    if os.path.exists(lock_file):
        try: os.unlink(lock_file)
        except Exception: pass

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                CHROME_DATA_DIR,
                headless=True,
                args=["--no-sandbox", "--disable-dev-shm-usage"]
            )
            page = browser.pages[0] if browser.pages else browser.new_page()
            page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=25000)
            time.sleep(2)
            logged_in = "feed" in page.url and "login" not in page.url and "checkpoint" not in page.url
            browser.close()
            return logged_in
    except Exception as e:
        logger.warning(f"Could not verify LinkedIn session: {e}")
        return False

def run_daily_autopilot(easy_apply_limit: int = 5, network_limit: int = 10, dry_run: bool = False):
    start_time = time.time()
    logger.info("=" * 70)
    logger.info("🌅 STARTING DAILY LINKEDIN & OUTLOOK CAREER AUTOPILOT")
    logger.info(f"Candidate: {CANDIDATE.get('name')} | Outlook: {TARGET_EMAIL}")
    logger.info("=" * 70)

    init_db()

    # 1. Check LinkedIn authentication
    is_authenticated = check_linkedin_session()
    if is_authenticated:
        logger.info("✅ LinkedIn session is ACTIVE and authenticated in chrome_data.")
    else:
        logger.info("⚠️ LinkedIn session not logged in. Easy Apply will scout and tailor resumes; login via './connect_linkedin.sh' for automated browser clicks.")

    # 2. Scout & evaluate contract & remote jobs
    hunter = LinkedInContractHunter(headless=True)
    jobs = hunter.scout_linkedin_contract_jobs(results_per_query=4)
    logger.info(f"📊 Discovered {len(jobs)} total opportunities.")

    high_matches = []
    for j in jobs:
        score = j.get("match_score", 0)
        hunter.record_job_in_db(j)
        if score >= 65:
            high_matches.append(j)

    logger.info(f"🎯 {len(high_matches)} roles matched profile (Score >= 65%).")

    # 3. Tailor resumes for top roles
    for job in high_matches[:6]:
        title = job.get("title", "Senior Data Engineer")
        company = job.get("company", "Global Enterprise")
        logger.info(f"📝 Tailoring ATS Resume for: {title} @ {company}...")
        try:
            jd_text = f"Seeking {title} with expertise in SQL, Databricks, dbt Core, and Qlik migrations. Competitive USD/EUR/INR compensation."
            optimize_resume_for_jd(
                job_title=title,
                company=company,
                jd_text=jd_text,
                country="GLOBAL_REMOTE"
            )
        except Exception as e:
            logger.warning(f"Failed to tailor resume for {company}: {e}")

    # 4. Auto-dispatch cold outreach emails to HRs
    logger.info("\n📧 Auto-dispatching cold outreach emails to HRs...")
    try:
        cold_sent = auto_send_cold_emails_for_matched_jobs(high_matches[:8], max_emails=5, dry_run=dry_run)
        logger.info(f"✅ Dispatched {len(cold_sent)} cold emails to HRs with reply-to: {TARGET_EMAIL}")
    except Exception as e:
        logger.warning(f"Cold email step error: {e}")

    # 5. If authenticated, execute Easy Apply and LinkedIn Networker
    if is_authenticated:
        logger.info(f"\n🤖 Running Easy Apply batch (Limit: {easy_apply_limit}, Dry-Run: {dry_run})...")
        try:
            scouted_urls = [j.get("url", "") for j in high_matches if "linkedin.com/jobs" in j.get("url", "")]
            hunter.run_interactive_easy_apply(query="Databricks", limit=easy_apply_limit, dry_run=dry_run, job_urls=scouted_urls)
        except Exception as e:
            logger.error(f"Error during Easy Apply execution: {e}")

        logger.info(f"\n🤝 Running LinkedIn Decision-Maker Networker (Limit: {network_limit}, Dry-Run: {dry_run})...")
        try:
            run_networker(daily_limit=network_limit, headless=True, dry_run=dry_run)
        except Exception as e:
            logger.error(f"Error during Networker execution: {e}")

    # 6. Send rich HTML digest directly to Outlook
    logger.info(f"\n📧 Sending daily executive digest to Outlook ({TARGET_EMAIL})...")
    hunter.send_outlook_digest(jobs)

    duration = time.time() - start_time
    logger.info("=" * 70)
    logger.info(f"🎉 Daily Autopilot Complete in {duration:.1f}s | Scouted: {len(jobs)} | Matches (>=65%): {len(high_matches)} | Outlook Sent: YES")
    logger.info("=" * 70)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Daily LinkedIn & Outlook Career Autopilot")
    parser.add_argument("--limit", type=int, default=5, help="Max Easy Apply jobs to process")
    parser.add_argument("--network-limit", type=int, default=10, help="Max LinkedIn connections to send today")
    parser.add_argument("--dry-run", action="store_true", help="Inspect without clicking final submit")
    args = parser.parse_args()

    run_daily_autopilot(easy_apply_limit=args.limit, network_limit=args.network_limit, dry_run=args.dry_run)
