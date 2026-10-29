#!/usr/bin/env python3
"""
Autonomous Job Hunter — Master Controller (Phases 1-7)
Pradeep Thallapelly (Senior Data Engineer & Technical Lead)
"""
import os
import sys
import argparse
from datetime import datetime

WORKSPACE_ROOT = os.environ.get("WORKSPACE_ROOT", "/home/upc/every_thing_claude")
ENGINE_ROOT = os.path.join(WORKSPACE_ROOT, "src", "apps", "GlobalCareer-AI-Engine")
sys.path.insert(0, os.path.join(ENGINE_ROOT, "engine"))

import sourcing_hub
import matching_engine
import tailor_engine
import apply_dispatcher
import reply_tracker

def main():
    parser = argparse.ArgumentParser(description="Autonomous Job Hunter — All Phases Controller")
    parser.add_argument("--phase", default="all", choices=["1", "2", "3", "4", "5", "6", "all"], help="Specific phase or all")
    parser.add_argument("--live", action="store_true", help="Switch to LIVE mode (send real emails / applications)")
    parser.add_argument("--limit", type=int, default=10, help="Number of shortlisted roles to tailor / dispatch per run")
    parser.add_argument("--min-match", type=int, default=40, help="Minimum match score threshold (default: 40)")
    args = parser.parse_args()

    print("="*75)
    print("🚀 AUTONOMOUS JOB HUNTING ENGINE")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}")
    print(f"Execution Mode: {'🔥 LIVE (Applications Sent)' if args.live else '🛡️ DRY RUN (Safety Outbox Mode)'}")
    print(f"Match Threshold: {args.min_match}% | Batch Limit: {args.limit}")
    print("="*75)

    if args.phase in ["2", "all"]:
        print("\n>>> EXECUTING PHASE 2: SOURCING")
        sourcing_hub.run_sourcing_cycle()

    if args.phase in ["3", "all"]:
        print("\n>>> EXECUTING PHASE 3: MATCHING & SCORING")
        matching_engine.run_matching_cycle(min_score=args.min_match)

    if args.phase in ["4", "all"]:
        print("\n>>> EXECUTING PHASE 4: RESUME & EMAIL TAILORING")
        tailor_engine.run_tailor_cycle(limit=args.limit)

    if args.phase in ["5", "all"]:
        print("\n>>> EXECUTING PHASE 5: DISPATCH & APPLICATION QUEUE")
        apply_dispatcher.dispatch_applications(live=args.live, max_limit=30)

    if args.phase in ["6", "all"]:
        print("\n>>> EXECUTING PHASE 6: TRACKING, REPLIES & FOLLOW-UPS")
        reply_tracker.run_tracking_cycle()

    print("\n" + "="*75)
    print("🏁 JOB HUNTING CYCLE COMPLETED SUCCESSFULLY!")
    print("="*75)

if __name__ == "__main__":
    main()
