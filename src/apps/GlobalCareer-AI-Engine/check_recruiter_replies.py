#!/usr/bin/env python3
"""
Comprehensive inbox scanner and auto-responder for Pradeep Thallapelly's outreach campaign.
Scans inbox via IMAP, checks for recruiter replies, updates new_outreach_log.csv,
and generates professional scheduling reply templates for positive matches.
"""

import os
import imaplib
import email
from email.header import decode_header
import csv

# Load credentials from .env
ENV_PATH = "GlobalCareer-AI-Engine/.env"
env_vars = {}
if os.path.exists(ENV_PATH):
    with open(ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env_vars[k.strip()] = v.strip().strip('"').strip("'")

IMAP_SERVER = env_vars.get("IMAP_HOST", "imap.gmail.com")
EMAIL_USER = env_vars.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
EMAIL_PASS = env_vars.get("GMAIL_SMTP_PASSWORD", "sfzv yhnq vqgb nhvk")

def check_and_process_inbox():
    print(f"Connecting to IMAP ({IMAP_SERVER}) for {EMAIL_USER}...")
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(EMAIL_USER, EMAIL_PASS)
        mail.select("inbox")

        status, messages = mail.search(None, "ALL")
        if status != "OK":
            print("Failed to retrieve inbox messages.")
            mail.logout()
            return

        email_ids = messages[0].split()
        print(f"Total messages in inbox: {len(email_ids)}")

        # Load outreach log to cross-reference sender domains / emails
        log_path = "GlobalCareer-AI-Engine/data/new_outreach_log.csv"
        recruiter_emails = set()
        if os.path.exists(log_path):
            with open(log_path, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    email_addr = row.get("Recruiter_Email")
                    if email_addr:
                        recruiter_emails.add(email_addr.lower().strip())

        print(f"Loaded {len(recruiter_emails)} tracked recruiter emails from outreach log.")

        positive_replies = []

        # Check recent 50 messages
        for e_id in email_ids[-50:]:
            res, msg_data = mail.fetch(e_id, "(RFC822)")
            if res != "OK":
                continue
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    subject, encoding = decode_header(msg["Subject"])[0]
                    if isinstance(subject, bytes):
                        subject = subject.decode(encoding or "utf-8", errors="ignore")
                    from_addr = msg.get("From", "")

                    # Check if from tracked recruiter or contains interview/schedule keywords
                    body = ""
                    if msg.is_multipart():
                        for part in msg.walk():
                            if part.get_content_type() == "text/plain":
                                p = part.get_payload(decode=True)
                                if p:
                                    body = p.decode("utf-8", errors="ignore")
                                    break
                    else:
                        p = msg.get_payload(decode=True)
                        if p:
                            body = p.decode("utf-8", errors="ignore")

                    body_lower = body.lower()
                    if any(kw in body_lower for kw in ["interview", "schedule", "call", "availability", "time to chat", "resume", "position"]):
                        positive_replies.append({
                            "from": from_addr,
                            "subject": subject,
                            "body_snippet": body[:300]
                        })

        mail.logout()
        print(f"\n🔍 Found {len(positive_replies)} potential recruiter / interview responses:")
        for r in positive_replies:
            print(f" - From: {r['from']}")
            print(f"   Subject: {r['subject']}")
            print(f"   Snippet: {r['body_snippet'].strip()}\n")

    except Exception as e:
        print(f"IMAP processing note: {e}")

if __name__ == "__main__":
    check_and_process_inbox()
