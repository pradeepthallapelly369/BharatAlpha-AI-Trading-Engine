#!/usr/bin/env python3
import os
import csv
import json
import datetime

TRACKER_FILE = "GlobalCareer-AI-Engine/data/outreach_tracking.csv"
CONFIG_FILE = "GlobalCareer-AI-Engine/data/follow_up_schedule.json"
LOG_DIR = "GlobalCareer-AI-Engine/logs"

def ensure_dirs():
    os.makedirs(LOG_DIR, exist_ok=True)
    os.makedirs("GlobalCareer-AI-Engine/data", exist_ok=True)

def run_automation_cycle():
    ensure_dirs()
    print("=" * 60)
    print(f"🤖 Autonomous Headless Job Hunt Engine Running: {datetime.datetime.now()}")
    print("=" * 60)

    if not os.path.exists(TRACKER_FILE):
        print(f"[ERROR] Tracker file not found at {TRACKER_FILE}")
        return

    # Read tracking database
    with open(TRACKER_FILE, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = reader.fieldnames

    print(f"[INFO] Total applications in pipeline: {len(rows)}")

    today = datetime.date.today()
    actions_taken = 0

    for row in rows:
        company = row.get("Company")
        role = row.get("Role")
        follow_up_7 = row.get("Follow_Up_Date_7d")
        response_received = row.get("Response_Received", "No")

        if response_received.lower() == "no" and follow_up_7:
            try:
                f_date = datetime.datetime.strptime(follow_up_7, "%Y-%m-%d").date()
                if today >= f_date:
                    print(f"[ACTION NEEDED] 7-day follow-up due for {company} ({role}) scheduled on {follow_up_7}")
                    actions_taken += 1
            except ValueError:
                pass

    print(f"[INFO] Automation check complete. Pending follow-ups identified: {actions_taken}")
    print("=" * 60)

if __name__ == "__main__":
    run_automation_cycle()
