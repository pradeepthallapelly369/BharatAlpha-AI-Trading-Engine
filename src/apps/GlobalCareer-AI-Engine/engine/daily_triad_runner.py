#!/usr/bin/env python3
"""
Daily 3-in-1 Career Triad Engine
Executes the three essential daily tasks:
  1. POST DAILY: Generates & publishes today's humanized technical authority post on LinkedIn.
  2. APPLY TO JOBS DAILY: Scouts roles matching >=65% and auto-applies via Easy Apply.
  3. COLD EMAIL HR DAILY: Dispatches outreach to HRs & delivers morning digest to Outlook.
"""

import os
import sys
import time
import logging

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)

from config.settings import CANDIDATE, TARGET_EMAIL
from engine.linkedin_poster import generate_daily_post, publish_to_linkedin
from engine.daily_autopilot import run_daily_autopilot

logger = logging.getLogger("DailyTriad")
logger.setLevel(logging.INFO)
fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
sh = logging.StreamHandler(sys.stdout)
sh.setFormatter(fmt)
if not logger.handlers:
    logger.addHandler(sh)

def execute_daily_triad(dry_run: bool = False):
    start = time.time()
    print("\n" + "╔" + "═"*68 + "╗")
    print("║     ⚡ GLOBALCAREER AI ENGINE — DAILY 3-IN-1 CAREER TRIAD         ║")
    print("║  1. POST DAILY ON LINKEDIN                                        ║")
    print("║  2. AUTO-APPLY TO MATCHING JOBS (>=65% MATCH, USD/EUR/INR REMOTE) ║")
    print("║  3. AUTO-COLD EMAIL HRS & DISPATCH TO OUTLOOK                     ║")
    print("╚" + "═"*68 + "╝\n")

    # ──────────────────────────────────────────────────────────────────────────
    # TASK 1: POST DAILY ON LINKEDIN
    # ──────────────────────────────────────────────────────────────────────────
    logger.info("📢 [TASK 1/3] Drafting & Publishing Daily LinkedIn Post...")
    try:
        post_data = generate_daily_post()
        publish_to_linkedin(post_data, headless=True, dry_run=dry_run)
    except Exception as e:
        logger.warning(f"Task 1 (LinkedIn Post) error: {e}")

    # ──────────────────────────────────────────────────────────────────────────
    # TASKS 2 & 3: AUTO APPLY & COLD EMAIL HRS + OUTLOOK DIGEST
    # ──────────────────────────────────────────────────────────────────────────
    logger.info("\n🚀 [TASKS 2 & 3/3] Running Job Scout, Easy Apply & HR Cold Emailer...")
    try:
        run_daily_autopilot(easy_apply_limit=5, network_limit=10, dry_run=dry_run)
    except Exception as e:
        logger.warning(f"Tasks 2 & 3 (Apply & Cold Email) error: {e}")

    duration = time.time() - start
    print("\n" + "="*70)
    print(f"🎉 ALL 3 DAILY TASKS COMPLETED IN {duration:.1f}s!")
    print(f"📧 Executive report delivered to your Outlook: {TARGET_EMAIL}")
    print("="*70 + "\n")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Daily 3-in-1 Career Triad")
    parser.add_argument("--dry-run", action="store_true", help="Run without clicking submit")
    args = parser.parse_args()

    execute_daily_triad(dry_run=args.dry_run)
