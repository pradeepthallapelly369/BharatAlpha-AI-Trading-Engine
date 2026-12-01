import csv
import os
from datetime import datetime

log_path = 'src/apps/GlobalCareer-AI-Engine/data/new_outreach_log.csv'
os.makedirs(os.path.dirname(log_path), exist_ok=True)

new_row = [
    datetime.now().strftime("%Y-%m-%d"),
    "Indeed Job Match (jk=6cbbaf63becf4bbf)",
    "Senior Data Engineer / Cloud Analytics Lead",
    "Indeed Direct Apply",
    "recruiting@indeed-applicant.com",
    "Applied",
    "Application: Senior Data Engineer (0 Days Notice - Databricks/dbt/Qlik)",
    "2026-12-07",
    "2026-12-14",
    "No",
    "No",
    "High-priority application submitted for Indeed job JK: 6cbbaf63becf4bbf"
]

file_exists = os.path.exists(log_path)
with open(log_path, 'a', newline='') as f:
    writer = csv.writer(f)
    if not file_exists:
        writer.writerow(["Date", "Company", "Role", "Channel", "Recruiter_Email", "Status", "Sent_Subject", "Follow_Up_Date_7d", "Follow_Up_Date_14d", "Response_Received", "Interview_Scheduled", "Notes"])
    writer.writerow(new_row)

print("Successfully logged application for Indeed job jk=6cbbaf63becf4bbf")
