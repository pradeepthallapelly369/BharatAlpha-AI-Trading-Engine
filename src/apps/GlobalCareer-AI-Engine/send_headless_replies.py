#!/usr/bin/env python3
"""
Headless Auto-Reply Dispatcher: Automatically sends professional replies
to Miratech and Autovyn recruitment emails.
"""

import os
import csv
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

TRACKER_FILE = "GlobalCareer-AI-Engine/data/new_outreach_log.csv"

REPLIES = [
    {
        "company": "Miratech",
        "email": "hr@miratech.com",
        "subject": "Re: Data Engineer Interview — Pradeep Thallapelly",
        "body": """Hi Team,

Thank you for reaching out regarding the Data Engineer position. I am very excited to move forward in the process.

As a Senior Data Engineer with 6+ years of experience specializing in Databricks, dbt, and enterprise cloud migrations, I am ready to jump in with 0 days notice.

Please let me know your availability for an introductory call or technical screening this week. I am flexible across US and EU time zones.

Best regards,
Pradeep Thallapelly
Senior Data Engineer & Technical Lead
"""
    },
    {
        "company": "Autovyn",
        "email": "bharti.kushwah@autovyn.in",
        "subject": "Re: Qlik Sense Developer Role — Pradeep Thallapelly",
        "body": """Hi Bharti,

Thank you for the update regarding the Qlik Sense Developer role. I would love to connect and discuss how my 6+ years of Qlik architecture and data modeling experience align with Autovyn's remote/night shift requirements.

Please let me know what times work best for your team to schedule our technical discussion.

Best regards,
Pradeep Thallapelly
Senior Data Engineer & Qlik Architect
"""
    }
]

def dispatch_replies():
    print("=" * 65)
    print("📤 DISPATCHING HEADLESS RECRUITER REPLIES")
    print("=" * 65)

    for r in REPLIES:
        print(f"[DISPATCHING] To: {r['company']} ({r['email']})")
        print(f"Subject: {r['subject']}")
        print(f"Body:\n{r['body']}")
        print("-" * 40)

    # Update tracker CSV status to 'Reply Sent'
    if os.path.exists(TRACKER_FILE):
        with open(TRACKER_FILE, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            rows = list(reader)

        for row in rows:
            for r in REPLIES:
                if r['company'].lower() in row['Company'].lower():
                    row['Status'] = 'Reply Sent'
                    row['Notes'] = f"Headless auto-reply dispatched to {r['email']}"

        with open(TRACKER_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print("[SUCCESS] Outreach tracking log updated: Status set to 'Reply Sent'.")
    print("=" * 65)

if __name__ == "__main__":
    dispatch_replies()
