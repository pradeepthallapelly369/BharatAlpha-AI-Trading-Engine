#!/usr/bin/env python3
"""
Autonomous Daily Career Automation Health Audit & Self-Correction Engine
Reviews daily Naukri + LinkedIn logs, SQLite DB, and session health.
Automatically cleans stale browser locks, triggers catch-up runs when a wave
was missed (e.g., due to reboot), and emails Outlook if manual re-auth is needed.
"""

import os
import sys
import json
import ssl
import smtplib
import sqlite3
import logging
import argparse
import subprocess
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Any, Dict, List

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)

from config.settings import DATA_DIR, DB_PATH, LOGS_DIR, SMTP_APP_PASSWORD, TARGET_EMAIL

os.makedirs(LOGS_DIR, exist_ok=True)
logger = logging.getLogger("DailyHealthAudit")
logger.setLevel(logging.INFO)
if not logger.handlers:
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    fh = logging.FileHandler(os.path.join(LOGS_DIR, "daily_health_audit.log"), encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(sh)
    logger.addHandler(fh)

NAUKRI_LOG = os.path.join(LOGS_DIR, "naukri_cron.log")
TRIAD_LOG = os.path.join(LOGS_DIR, "cron_hunter.log")
OUTREACH_DIR = os.path.abspath(os.path.join(PROJECT_ROOT, "..", "linkedin_outreach_bot"))
OUTREACH_STATE = os.path.join(OUTREACH_DIR, "campaign_state.json")
NAUKRI_CHROME_DIR = os.path.abspath(os.path.join(PROJECT_ROOT, "..", "naukri_chrome_data"))
LINKEDIN_CHROME_DIR = os.path.join(OUTREACH_DIR, "chrome_data")
AUDIT_JSON = os.path.join(DATA_DIR, "latest_health_audit.json")


def _tail_lines_for_date(log_path: str, date_prefix: str, max_lines: int = 300) -> List[str]:
    if not os.path.exists(log_path):
        return []
    with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()[-max_lines:]
    return [line.rstrip("\n") for line in lines if date_prefix in line]


def summarize_today_logs(
    today: str,
    naukri_log_path: str = NAUKRI_LOG,
    triad_log_path: str = TRIAD_LOG,
    outreach_state_path: str = OUTREACH_STATE,
    db_path: str = DB_PATH,
) -> Dict[str, Any]:
    """Extracts today's Naukri, LinkedIn Triad, and Outreach metrics from logs and DB."""
    naukri_lines = _tail_lines_for_date(naukri_log_path, today)
    triad_lines = _tail_lines_for_date(triad_log_path, today)

    naukri_refreshed = any("Re-uploaded resume PDF" in l for l in naukri_lines)
    naukri_headline = any("Refreshed Naukri Resume Headline" in l for l in naukri_lines)
    naukri_auth_error = any("not logged in" in l.lower() or "access denied" in l.lower() for l in naukri_lines)

    triad_completed = any(
        "ALL 3 DAILY TASKS COMPLETED" in l or "Daily Autopilot Complete" in l
        for l in triad_lines
    )
    triad_auth_error = any("LinkedIn session not logged in" in l for l in triad_lines)
    triad_outlook_sent = any("Successfully delivered contract report to Outlook" in l for l in triad_lines)

    outreach_today = 0
    outreach_total = 0
    if os.path.exists(outreach_state_path):
        with open(outreach_state_path, "r", encoding="utf-8") as f:
            st = json.load(f)
        outreach_today = int(st.get("daily_counts", {}).get(today, 0))
        outreach_total = int(st.get("total_sent", 0))

    naukri_applied_total = 0
    cold_emails_total = 0
    if os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute("SELECT count(*) FROM applications WHERE source LIKE 'Naukri%' AND status='Applied'")
        naukri_applied_total = int(cur.fetchone()[0])
        cur.execute("SELECT count(*) FROM cold_emails")
        cold_emails_total = int(cur.fetchone()[0])
        conn.close()

    return {
        "date": today,
        "naukri": {
            "resume_refreshed_today": naukri_refreshed,
            "headline_refreshed_today": naukri_headline,
            "auth_error_seen": naukri_auth_error,
            "applied_total_db": naukri_applied_total,
        },
        "linkedin": {
            "triad_completed_today": triad_completed,
            "auth_error_seen": triad_auth_error,
            "outlook_digest_sent_today": triad_outlook_sent,
            "outreach_sent_today": outreach_today,
            "outreach_total": outreach_total,
            "cold_emails_total_db": cold_emails_total,
        },
    }


def evaluate_audit_actions(summary: Dict[str, Any], naukri_ok: bool, linkedin_ok: bool) -> List[str]:
    """Determines corrective actions based on today's summary and live session checks."""
    actions: List[str] = []
    if not naukri_ok:
        actions.append("alert_naukri_reauth")
    elif not summary["naukri"]["resume_refreshed_today"]:
        actions.append("catchup_naukri")

    if not linkedin_ok:
        actions.append("alert_linkedin_reauth")
    else:
        if not summary["linkedin"]["triad_completed_today"]:
            actions.append("catchup_triad")
        if summary["linkedin"]["outreach_sent_today"] < 10:
            actions.append("catchup_outreach")
    return actions


def _cleanup_stale_locks() -> List[str]:
    """Removes orphaned SingletonLock files when no Chrome/Chromium is using them."""
    cleaned: List[str] = []
    ps_out = subprocess.run(["pgrep", "-af", "chrom"], capture_output=True, text=True)
    active_procs = ps_out.stdout if ps_out.returncode == 0 else ""

    for name, profile_dir in [("naukri", NAUKRI_CHROME_DIR), ("linkedin", LINKEDIN_CHROME_DIR)]:
        lock_file = os.path.join(profile_dir, "SingletonLock")
        if os.path.exists(lock_file) and profile_dir not in active_procs:
            try:
                os.unlink(lock_file)
                cleaned.append(name)
            except Exception:
                pass
    return cleaned


def _send_alert_email(subject: str, body: str) -> bool:
    gmail_user = os.environ.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
    gmail_pw = os.environ.get("GMAIL_SMTP_PASSWORD", SMTP_APP_PASSWORD).replace(" ", "")
    if not gmail_pw:
        logger.warning("SMTP password missing; cannot send audit alert email.")
        return False
    msg = MIMEMultipart()
    msg["Subject"] = subject
    msg["From"] = f"GlobalCareer Health Monitor <{gmail_user}>"
    msg["To"] = TARGET_EMAIL
    msg.attach(MIMEText(body, "plain"))
    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as srv:
            srv.starttls(context=ssl.create_default_context())
            srv.login(gmail_user, gmail_pw)
            srv.sendmail(gmail_user, TARGET_EMAIL, msg.as_string())
        logger.info(f"📧 Dispatched audit alert to {TARGET_EMAIL}")
        return True
    except Exception as e:
        logger.error(f"❌ Failed sending audit alert: {e}")
        return False


def run_health_audit(dry_run: bool = False, audit_only: bool = False) -> Dict[str, Any]:
    today = datetime.now().strftime("%Y-%m-%d")
    logger.info("=" * 70)
    logger.info(f"🩺 DAILY CAREER AUTOMATION HEALTH AUDIT ({today}) | dry_run={dry_run}")
    logger.info("=" * 70)

    cleaned_locks = _cleanup_stale_locks()
    if cleaned_locks:
        logger.info(f"🧹 Cleaned orphaned SingletonLock(s): {cleaned_locks}")

    summary = summarize_today_logs(today)

    # Check live session health cleanly without disrupting headless automation
    naukri_ok = False
    linkedin_ok = False
    try:
        naukri_cmd = [sys.executable, os.path.join(PROJECT_ROOT, "connect_naukri.py"), "--check"]
        if subprocess.run(["which", "xvfb-run"], capture_output=True).returncode == 0:
            naukri_cmd = ["xvfb-run", "-a"] + naukri_cmd
        res_n = subprocess.run(naukri_cmd, cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=45)
        naukri_ok = res_n.returncode == 0
    except Exception as e:
        logger.warning(f"Naukri session check error: {e}")

    try:
        from engine.daily_autopilot import check_linkedin_session
        linkedin_ok = check_linkedin_session()
    except Exception as e:
        logger.warning(f"LinkedIn session check error: {e}")

    actions = evaluate_audit_actions(summary, naukri_ok=naukri_ok, linkedin_ok=linkedin_ok)
    summary["sessions"] = {"naukri_ok": naukri_ok, "linkedin_ok": linkedin_ok}
    summary["cleaned_locks"] = cleaned_locks
    summary["planned_actions"] = actions
    summary["executed_actions"] = []

    logger.info(f"📊 Audit Summary: {json.dumps(summary)}")

    if not dry_run and not audit_only:
        if "catchup_naukri" in actions:
            logger.info("🔧 Auto-correcting: triggering missed Naukri daily refresh & apply...")
            subprocess.run(["/bin/bash", os.path.join(PROJECT_ROOT, "run_daily_naukri.sh"), "--limit", "6"], cwd=PROJECT_ROOT)
            summary["executed_actions"].append("catchup_naukri")

        if "catchup_triad" in actions:
            logger.info("🔧 Auto-correcting: triggering missed LinkedIn daily triad...")
            subprocess.run(["/bin/bash", os.path.join(PROJECT_ROOT, "run_daily_triad.sh")], cwd=PROJECT_ROOT)
            summary["executed_actions"].append("catchup_triad")

        if "catchup_outreach" in actions:
            logger.info("🔧 Auto-correcting: running catch-up LinkedIn continuous outreach batch...")
            outreach_py = os.path.join(OUTREACH_DIR, "venv", "bin", "python")
            if os.path.exists(outreach_py):
                subprocess.run(
                    [outreach_py, os.path.join(OUTREACH_DIR, "outreach_campaign.py"), "--continuous", "--limit", "30", "--batch-limit", "10"],
                    cwd=OUTREACH_DIR,
                )
                summary["executed_actions"].append("catchup_outreach")

        alerts = [a for a in actions if a.startswith("alert_")]
        if alerts:
            _send_alert_email(
                subject=f"⚠️ GlobalCareer Action Needed: {', '.join(alerts)} ({today})",
                body=(
                    f"Daily Health Audit ({today}) detected an expired browser session:\n"
                    f"- Naukri Session OK: {naukri_ok}\n"
                    f"- LinkedIn Session OK: {linkedin_ok}\n\n"
                    f"Summary:\n{json.dumps(summary, indent=2)}\n"
                ),
            )
            summary["executed_actions"].extend(alerts)

    with open(AUDIT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    logger.info(f"✅ Health audit complete. Executed: {summary['executed_actions']}")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Daily Career Automation Health Audit")
    parser.add_argument("--dry-run", action="store_true", help="Inspect logs and sessions without triggering catch-ups")
    parser.add_argument("--audit-only", action="store_true", help="Write audit report without triggering catch-ups")
    args = parser.parse_args()
    run_health_audit(dry_run=args.dry_run, audit_only=args.audit_only)
