#!/usr/bin/env python3
"""
Scan all inbox messages using credentials from GlobalCareer-AI-Engine/.env
and display the latest incoming emails.
"""

import imaplib
import email
from email.header import decode_header
import os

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

def scan_all_recent():
    print(f"Connecting to IMAP ({IMAP_SERVER}) for {EMAIL_USER}...")
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL_USER, EMAIL_PASS)
    mail.select("inbox")

    status, messages = mail.search(None, "ALL")
    if status != "OK":
        print("Failed to fetch inbox.")
        return

    email_ids = messages[0].split()
    print(f"Total emails in inbox: {len(email_ids)}")

    results = []
    for e_id in email_ids[-20:]:
        res, msg_data = mail.fetch(e_id, "(RFC822)")
        if res != "OK":
            continue
        for response_part in msg_data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1])
                from_addr = msg.get("From", "")
                subject, encoding = decode_header(msg["Subject"])[0]
                if isinstance(subject, bytes):
                    subject = subject.decode(encoding or "utf-8", errors="ignore")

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

                results.append({
                    "from": from_addr,
                    "subject": subject,
                    "snippet": body[:300].replace("\n", " ")
                })

    mail.logout()
    print(f"\n📨 Last 20 Inbox Messages:")
    for i, r in enumerate(results, 1):
        print(f"[{i}] From: {r['from']}")
        print(f"    Subject: {r['subject']}")
        print(f"    Snippet: {r['snippet']}\n")

if __name__ == "__main__":
    scan_all_recent()
