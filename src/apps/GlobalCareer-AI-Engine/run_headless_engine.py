import csv
import json
import os
from datetime import datetime

print("Initializing Headless Job Hunt Engine...")

tracking_path = "/home/upc/pradeep-workspace/.claude/worktrees/globalcareer-engine/GlobalCareer-AI-Engine/data/outreach_tracking.csv"
schedule_path = "/home/upc/pradeep-workspace/.claude/worktrees/globalcareer-engine/GlobalCareer-AI-Engine/data/follow_up_schedule.json"

# Verify files exist
if os.path.exists(tracking_path):
    print(f"[OK] Tracking database verified at {tracking_path}")
else:
    print(f"[ERROR] Tracking database missing!")

if os.path.exists(schedule_path):
    print(f"[OK] Follow-up schedule verified at {schedule_path}")
else:
    print(f"[ERROR] Follow-up schedule missing!")

# Run pipeline status check
with open(tracking_path, mode='r') as f:
    reader = csv.DictReader(f)
    rows = list(reader)
    print(f"Total tracked applications in pipeline: {len(rows)}")
    responses = [r for r in rows if r['Response_Received'].lower() == 'yes']
    print(f"Responses received so far: {len(responses)}")

print("Headless engine check completed successfully. Ready for continuous monitoring.")
