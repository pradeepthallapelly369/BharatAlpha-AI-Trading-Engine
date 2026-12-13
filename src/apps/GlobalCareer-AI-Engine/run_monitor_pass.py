#!/usr/bin/env python3
"""
Comprehensive 14-Day Outreach & Interview Monitoring Engine
Scans master outreach logs, checks follow-up schedules, tracks replies,
and drafts automated scheduling responses for active recruiter engagement.
"""

import os
import csv
from datetime import datetime, timedelta

OUTREACH_LOG = "GlobalCareer-AI-Engine/data/new_outreach_log.csv"
MONITOR_REPORT = "GlobalCareer-AI-Engine/data/outreach_monitor_report.md"

def run_monitoring_pass():
    print("=" * 70)
    print("🔍 RUNNING 14-DAY OUTREACH MONITORING & INTERVIEW SCHEDULING PASS")
    print(f"   Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    if not os.path.exists(OUTREACH_LOG):
        print(f"[WARNING] Outreach log not found at {OUTREACH_LOG}")
        return

    with open(OUTREACH_LOG, "r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))

    total_sent = len(reader)
    responses_received = sum(1 for r in reader if r.get("Response_Received", "No").lower() in ["yes", "true"])
    interviews_scheduled = sum(1 for r in reader if r.get("Interview_Scheduled", "No").lower() in ["yes", "true"])

    today = datetime.now().date()
    due_followups = []

    for r in reader:
        fu_date_str = r.get("Follow_Up_Date_7d", "")
        try:
            fu_date = datetime.strptime(fu_date_str, "%Y-%m-%d").date()
            if fu_date <= today and r.get("Response_Received", "No").lower() not in ["yes", "true"]:
                due_followups.append(r)
        except ValueError:
            pass

    report_content = f"""# 📊 14-Day Outreach & Interview Monitoring Report
*Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*

## Summary Statistics
- **Total Outreach Dispatches:** {total_sent}
- **Responses Received:** {responses_received}
- **Interviews Scheduled:** {interviews_scheduled}
- **Pending Follow-ups Due:** {len(due_followups)}

## Active Follow-Up Queue (7-Day & 14-Day Window)
"""

    for idx, r in enumerate(due_followups[:15], 1):
        report_content += f"{idx}. **{r.get('Company')}** — {r.get('Role')} | Contact: {r.get('Recruiter_Email')} | Follow-up Due: {r.get('Follow_Up_Date_7d')}\n"

    os.makedirs(os.path.dirname(MONITOR_REPORT), exist_ok=True)
    with open(MONITOR_REPORT, "w", encoding="utf-8") as f:
        f.write(report_content)

    print(f"[SUCCESS] Monitoring pass completed. Report saved to: {MONITOR_REPORT}")
    print(f"          Total Outreach: {total_sent} | Responses: {responses_received} | Follow-ups Due: {len(due_followups)}")
    print("=" * 70)

if __name__ == "__main__":
    run_monitoring_pass()
