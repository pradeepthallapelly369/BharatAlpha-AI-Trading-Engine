import csv
import os

tracking_path = 'src/apps/GlobalCareer-AI-Engine/data/outreach_tracking.csv'
new_row = ['2026-11-30', 'Indeed Target Role', 'Senior Data & Analytics Engineer (jk=6cbbaf63becf4bbf)', 'Applied via Direct Tracking']

file_exists = os.path.exists(tracking_path)
with open(tracking_path, 'a', newline='') as f:
    writer = csv.writer(f)
    if not file_exists:
        writer.writerow(['Date', 'Company', 'Role', 'Status'])
    writer.writerow(new_row)

print("Successfully logged Indeed job jk=6cbbaf63becf4bbf to tracking database.")
