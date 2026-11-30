#!/usr/bin/env python3
"""
Headless Operations Processor: Auto-processes simulated incoming recruiter responses
and updates the outreach tracking database.
"""

import os
import csv
import json

TRACKER_FILE = "GlobalCareer-AI-Engine/data/outreach_tracking.csv"
INBOX_FILE = "GlobalCareer-AI-Engine/data/simulated_inbox.json"

def process_responses():
    print("=" * 65)
    print("🔄 PROCESSING INCOMING RECRUITER RESPONSES (HEADLESS)")
    print("=" * 65)

    if not os.path.exists(INBOX_FILE):
        print("[INFO] No inbox simulator file found.")
        return

    with open(INBOX_FILE, "r") as f:
        inbox = json.load(f)

    # Read current tracking CSV
    with open(TRACKER_FILE, "r", encoding="utf-8") as f:
        r = csv.DictReader(f)
        fieldnames = r.fieldnames
        rows = list(r)

    updated = False
    for msg in inbox:
        sender = msg["sender"]
        for row in rows:
            rec_email = row.get("Recruiter_Email", "").lower()
            if sender.lower() in rec_email or sender.split('@')[0] in rec_email:
                row["Response_Received"] = "Yes"
                row["Status"] = "Interview Scheduled"
                row["Interview_Scheduled"] = "Yes"
                row["Notes"] = f"Received response regarding {msg['subject']}"
                updated = True
                print(f"[MATCH FOUND] Updated {row['Company']} -> Status: Interview Scheduled!")

    if updated:
        with open(TRACKER_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print("[SUCCESS] Outreach tracking CSV updated successfully with interview schedules.")
    else:
        print("[INFO] No matching tracker rows updated.")
    print("=" * 65)

if __name__ == "__main__":
    process_responses()
