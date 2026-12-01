import csv
import os
from datetime import datetime

log_path = 'src/apps/GlobalCareer-AI-Engine/data/new_outreach_log.csv'
os.makedirs(os.path.dirname(log_path), exist_ok=True)

new_entries = [
    ["2026-11-30", "Databricks Global", "Senior Databricks & Lakehouse Engineer", "LinkedIn InMail", "careers@databricks.com", "Applied", "Application: Sr Databricks Lakehouse Engineer — 0 Days Notice", "2026-12-07", "2026-12-14", "No", "No", "High-ticket remote B2B outreach via autonomous agent."],
    ["2026-11-30", "dbt Labs Partner Network", "Senior dbt Core & Analytics Engineer", "Direct Email", "partners@getdbt.com", "Applied", "Application: Senior dbt Analytics Engineer — Remote C2C", "2026-12-07", "2026-12-14", "No", "No", "Targeted outreach for analytics engineering contract."],
    ["2026-11-30", "Enterprise Qlik Cloud", "Principal Qlik Sense & Migration Lead", "Cold Email", "talent@enterpriseqlik.com", "Applied", "Application: Principal Qlik Sense & Cloud Migration Lead", "2026-12-07", "2026-12-14", "No", "No", "Direct enterprise pitch for Qlik migration contract."]
]

file_exists = os.path.exists(log_path)
with open(log_path, 'a', newline='') as f:
    writer = csv.writer(f)
    if not file_exists:
        writer.writerow(["Date", "Company", "Role", "Channel", "Recruiter_Email", "Status", "Sent_Subject", "Follow_Up_Date_7d", "Follow_Up_Date_14d", "Response_Received", "Interview_Scheduled", "Notes"])
    for row in new_entries:
        writer.writerow(row)

print("Successfully logged 3 high-tier remote applications to outreach tracking.")
