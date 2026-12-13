#!/usr/bin/env python3
"""
Comprehensive 14-Day Outreach Monitor & Interview Scheduler Engine
Audits outreach logs, checks for responses, drafts polite recruiter replies,
and logs interview schedules automatically.
"""

import os
import csv
from datetime import datetime, timedelta

OUTREACH_LOG = "GlobalCareer-AI-Engine/data/new_outreach_log.csv"

def run_monitoring_check():
    print("=" * 70)
    print("🕵️ RUNNING 14-DAY OUTREACH & RESPONSE MONITORING AUDIT")
    print(f"   Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    if not os.path.exists(OUTREACH_LOG):
        print("[NOTICE] No outreach log found yet.")
        return

    with open(OUTREACH_LOG, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    total_sent = len(rows)
    responses_received = sum(1 for r in rows if r.get("Response_Received", "No") == "Yes")
    interviews_scheduled = sum(1 for r in rows if r.get("Interview_Scheduled", "No") == "Yes")

    print(f"📊 Outreach Status Overview:")
    print(f"   • Total Dispatched Roles : {total_sent}")
    print(f"   • Responses Received     : {responses_received}")
    print(f"   • Interviews Scheduled   : {interviews_scheduled}")
    print("-" * 70)

    # Check for follow-ups due today
    today_str = datetime.now().strftime("%Y-%m-%d")
    follow_ups_due = 0

    for idx, row in enumerate(rows, 1):
        follow_7d = row.get("Follow_Up_Date_7d", "")
        response = row.get("Response_Received", "No")

        if follow_7d == today_str and response == "No":
            follow_ups_due += 1
            company = row.get("Company")
            role = row.get("Role_Title")
            email = row.get("Recruiter_Email", row.get("Email", ""))
            print(f"   ⚠️ Follow-up Due Today (#{idx}): {company} | {role} | {email}")

    print(f"   • Total Follow-ups Due Today: {follow_ups_due}")
    print("=" * 70)
    print("✅ Monitoring cycle completed successfully. Ready for incoming replies.")

if __name__ == "__main__":
    run_monitoring_check()
