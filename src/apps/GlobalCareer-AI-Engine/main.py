import threading
"""
GlobalCareer AI Engine — Main Entry Point
Autonomous job hunting machine: Scan → Evaluate → Track → Email → Cold Outreach
"""

import os
import sys
import time
import logging
from datetime import datetime

# Setup logging
LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(os.path.join(LOG_DIR, "scanner.log"), encoding="utf-8"),
    ]
)
logger = logging.getLogger("GlobalCareer")

# Load env
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

from engine.job_aggregator import aggregate_all_jobs
from engine.ai_evaluator import filter_and_score_jobs
from engine.application_tracker import add_jobs_batch, record_scan, get_stats, update_status
from engine.email_notifier import send_digest_email, save_report_markdown
from engine.cold_emailer import batch_generate_cold_emails, send_cold_email
try:
    from engine.resume_optimizer import optimize_resume_for_jd
except ImportError:
    optimize_resume_for_jd = None

def run_scan():
    """Execute a single scan cycle."""
    scan_start = time.time()
    scan_time = datetime.now().strftime("%Y-%m-%d %H:%M IST")

    logger.info("=" * 70)
    logger.info(f"🚀 GlobalCareer AI Engine — Scan Starting at {scan_time}")
    logger.info("=" * 70)

    # 1. Aggregate jobs from all portals
    logger.info("\n📡 Phase 1: Aggregating jobs from 300+ portals across 80+ countries...")
    all_jobs, portal_stats = aggregate_all_jobs(max_workers=10)
    logger.info(f"   Found {len(all_jobs)} raw jobs from {len(portal_stats)} active portals")

    if not all_jobs:
        logger.warning("No jobs found this scan. Sending empty report.")
        send_digest_email([], portal_stats)
        return

    # 2. Evaluate and score
    logger.info("\n📊 Phase 2: AI Evaluation & Scoring...")
    matched_jobs = filter_and_score_jobs(all_jobs, threshold=50)
    logger.info(f"   {len(matched_jobs)} jobs passed evaluation")

    # 3. Save to database
    logger.info("\n💾 Phase 3: Saving to database...")
    added = add_jobs_batch(matched_jobs)
    logger.info(f"   {added} new jobs saved")

    # 4. Generate cold email drafts & Auto-Tailoring for UNIQUE UNPROCESSED jobs
    logger.info("\n📧 Phase 4: Selecting unacted jobs & Auto-Tailoring...")
    from engine.application_tracker import get_acted_job_identifiers, get_unacted_high_score_jobs
    
    acted_ids, acted_urls = get_acted_job_identifiers()
    
    def is_already_acted(j):
        jid = str(j.get("id", "")).strip()
        jurl = str(j.get("url", "")).split("?")[0].rstrip("/").lower()
        return (jid in acted_ids) or (jurl and jurl in acted_urls)

    # Prioritize fresh unacted jobs from the current scan
    fresh_matched = [j for j in matched_jobs if not is_already_acted(j) and j.get("match_score", 0) >= 50]
    logger.info(f"   Found {len(fresh_matched)} fresh unacted jobs in current scan ({len(matched_jobs) - len(fresh_matched)} were previously acted on)")

    # Backfill up to 10 from unacted database backlog if current scan didn't yield 10 new roles
    jobs_to_process = list(fresh_matched[:10])
    if len(jobs_to_process) < 10:
        needed = 10 - len(jobs_to_process)
        seen_batch_ids = {j.get("id") for j in jobs_to_process}
        seen_batch_urls = {str(j.get("url", "")).split("?")[0].rstrip("/").lower() for j in jobs_to_process}
        
        backlog_candidates = get_unacted_high_score_jobs(min_score=50, limit=needed * 3)
        backfilled = 0
        for bj in backlog_candidates:
            bj_url = str(bj.get("url", "")).split("?")[0].rstrip("/").lower()
            if bj.get("id") not in seen_batch_ids and bj_url not in seen_batch_urls and not is_already_acted(bj):
                jobs_to_process.append(bj)
                seen_batch_ids.add(bj.get("id"))
                if bj_url:
                    seen_batch_urls.add(bj_url)
                backfilled += 1
                if len(jobs_to_process) >= 10:
                    break
        if backfilled > 0:
            logger.info(f"   Backfilled {backfilled} fresh unacted high-scoring jobs from pipeline backlog")

    if not jobs_to_process:
        logger.info("   ℹ️ No unacted jobs to process in this run. (All matches previously tailored/emailed).")
    else:
        logger.info(f"   🎯 Processing {len(jobs_to_process)} unique, unacted jobs for auto-apply...")

    cold_emails = batch_generate_cold_emails(jobs_to_process, max_emails=len(jobs_to_process)) if jobs_to_process else []
    
    tailored_count = 0
    applied_jobs_summary = []
    
    for job, email_data in zip(jobs_to_process, cold_emails):
        if job.get("match_score", 0) >= 50:
            tailored = None
            if optimize_resume_for_jd:
                logger.info(f"   Auto-tailoring assets for: {job.get('title')} ({job.get('company')})...")
                try:
                    tailored = optimize_resume_for_jd(
                        job_title=job.get("title", ""),
                        company=job.get("company", ""),
                        jd_text=job.get("description", "")[:2000],
                        country=job.get("region", "Global")
                    )
                    tailored_count += 1
                except Exception as e:
                    logger.debug(f"Tailoring failed: {e}")
            
            # Send application DIRECTLY to company hiring team / recruiter email
            from config.settings import TARGET_EMAIL, CANDIDATE
            from engine.cold_emailer import infer_company_talent_email
            
            company_email = email_data.get("to") or infer_company_talent_email(job.get("company", ""))
            
            if company_email:
                clean_subject = email_data.get("subject", "").replace("[DRAFT] ", "").strip()
                email_data["subject"] = clean_subject
                email_data["to"] = company_email
                
                # Compose professional direct application pitch
                base_body = email_data.get("body", "")
                if tailored and tailored.get("cover_letter_markdown"):
                    email_data["body"] = (
                        f"{base_body}\n\n"
                        f"--- Tailored Application & Cover Note ---\n\n"
                        f"{tailored.get('cover_letter_markdown', '')}"
                    )
                
                logger.info(f"   🚀 Dispatching direct application to {company_email} for {job.get('company')}...")
                success = send_cold_email(email_data, to_address=company_email, cc=[TARGET_EMAIL])
                
                if success:
                    update_status(job.get("id", ""), "Applied", f"Direct application dispatched to {company_email}")
                    applied_jobs_summary.append({
                        "title": job.get("title", ""),
                        "company": job.get("company", ""),
                        "to": company_email,
                        "url": job.get("url", "N/A")
                    })
                else:
                    logger.warning(f"   ⚠️ Direct send failed to {company_email}")
                    update_status(job.get("id", ""), "Auto-Tailored", "Direct email dispatch failed")
            else:
                logger.info(f"   ℹ️ No company email could be resolved for {job.get('company')}; queued for portal apply.")
                update_status(job.get("id", ""), "Queued_Manual", "No company email resolved; queued for portal apply")

    logger.info(f"   {len(cold_emails)} cold emails generated, {tailored_count} resumes tailored")
    
    if applied_jobs_summary:
        summary_lines = ["Here is the summary of jobs that were automatically applied (tailored and drafted) in this scheduled run:\n"]
        for i, aj in enumerate(applied_jobs_summary, 1):
            summary_lines.append(f"{i}. {aj['title']} at {aj['company']}")
            summary_lines.append(f"   URL: {aj['url']}\n")
        
        summary_body = "\n".join(summary_lines)
        summary_email_data = {
            "subject": f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] Scheduled Auto-Apply Summary Report",
            "body": summary_body
        }
        logger.info(f"📧 Sending summary report to {TARGET_EMAIL}...")
        send_cold_email(summary_email_data, to_address=TARGET_EMAIL)
        logger.info("✅ Summary report sent!")
    else:
        logger.info("ℹ️ No new unacted jobs drafted this run (all matches previously processed).")

    # 5. Send digest email
    logger.info("\n📨 Phase 5: Sending digest email...")
    send_digest_email(matched_jobs, portal_stats)

    # 6. Save local report
    logger.info("\n📄 Phase 6: Saving local report...")
    save_report_markdown(matched_jobs, portal_stats)

    # 7. Record scan stats
    duration = time.time() - scan_start
    total_scanned = sum(portal_stats.values()) if portal_stats else len(all_jobs)
    record_scan(total_scanned, len(matched_jobs), len(portal_stats), portal_stats, duration)

    # Summary
    logger.info("\n" + "=" * 70)
    logger.info(f"✅ Scan Complete in {duration:.1f}s")
    logger.info(f"   📡 Portals Active: {len(portal_stats)}")
    logger.info(f"   🔍 Total Scanned: {total_scanned}")
    logger.info(f"   🎯 Matched: {len(matched_jobs)}")
    logger.info(f"   📧 Cold Emails: {len(cold_emails)}")
    logger.info(f"   💾 Saved: {added}")

    stats = get_stats()
    logger.info(f"   📊 Total in DB: {stats['total_jobs']} | Scans: {stats['total_scans']}")
    logger.info("=" * 70)

    return {
        "matched": len(matched_jobs),
        "total_scanned": total_scanned,
        "portals_active": len(portal_stats),
        "duration": duration,
        "cold_emails": len(cold_emails),
    }

def start_background_dashboard(ports=[8888, 5070]):
    """Start the FastAPI dashboard in background threads on ports 5060 and 8888."""
    import threading
    import uvicorn
    from dashboard.app import app

    def _run_server(port):
        try:
            logger.info(f"🌐 Starting GlobalCareer Web Dashboard on http://0.0.0.0:{port}")
            uvicorn.run(app, host="0.0.0.0", port=port, log_level="warning")
        except Exception as e:
            logger.warning(f"Could not bind dashboard on port {port}: {e}")

    for p in ports:
        t = threading.Thread(target=_run_server, args=(p,), daemon=True)
        t.start()

def run_scheduler():
    """Run the scan on schedule (4x daily)."""
    start_background_dashboard(ports=[8888, 5070])
    time.sleep(1)
    try:
        from apscheduler.schedulers.blocking import BlockingScheduler
        from apscheduler.triggers.cron import CronTrigger
    except ImportError:
        logger.error("APScheduler not installed. Run: pip install apscheduler")
        logger.info("Running single scan instead...")
        run_scan()
        return

    scheduler = BlockingScheduler()

    # 2 daily scans (Server local time is IST)
    # 09:30 AM IST
    # 09:30 PM IST (21:30)
    scheduler.add_job(run_scan, CronTrigger(hour=9, minute=30), id="scan_morning")
    scheduler.add_job(run_scan, CronTrigger(hour=21, minute=30), id="scan_evening")

    logger.info("⏰ Scheduler started — scanning 2x daily (9:30AM and 9:30PM IST)")
    logger.info("   Running initial scan now...")
    threading.Thread(target=run_scan, daemon=True).start()

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="GlobalCareer AI Engine")
    parser.add_argument("--scan", action="store_true", help="Run a single scan")
    parser.add_argument("--schedule", action="store_true", help="Start scheduler (4x daily)")
    parser.add_argument("--dashboard", action="store_true", help="Start web dashboard")
    parser.add_argument("--stats", action="store_true", help="Show current stats")
    args = parser.parse_args()

    if args.dashboard:
        from dashboard.app import start_dashboard
        start_dashboard(port=8888)
    elif args.schedule:
        run_scheduler()
    elif args.stats:
        stats = get_stats()
        print("\n📊 GlobalCareer AI Engine — Stats")
        print("=" * 40)
        for k, v in stats.items():
            print(f"  {k}: {v}")
    else:
        # Default: single scan
        run_scan()
