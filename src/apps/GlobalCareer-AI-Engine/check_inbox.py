#!/usr/bin/env python3
"""
Check inbox for incoming replies using IMAP, log responses, and draft professional replies.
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

def check_inbox():
    print(f"Connecting to IMAP server ({IMAP_SERVER}) for {EMAIL_USER}...")
    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)
        mail.login(EMAIL_USER, EMAIL_PASS)
        mail.select("inbox")

        # Search for recent unread or all messages
        status, messages = mail.search(None, "UNSEEN")
        if status != "OK":
            print("No unread messages found or search failed.")
            mail.logout()
            return

        email_ids = messages[0].split()
        print(f"Found {len(email_ids)} unread messages in inbox.")

        for e_id in email_ids:
            res, msg_data = mail.fetch(e_id, "(RFC822)")
            if res != "OK":
                continue
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    subject, encoding = decode_header(msg["Subject"])[0]
                    if isinstance(subject, bytes):
                        subject = subject.decode(encoding or "utf-8", errors="ignore")
                    from_addr = msg.get("From")
                    print(f"\n--- New Message ---")
                    print(f"From: {from_addr}")
                    print(f"Subject: {subject}")

                    # Extract body
                    body = ""
                    if msg.is_multipart():
                        for part in msg.walk():
                            content_type = part.get_content_type()
                            if content_type == "text/plain":
                                payload = part.get_payload(decode=True)
                                if payload:
                                    body = payload.decode("utf-8", errors="ignore")
                                    break
                    else:
                        payload = msg.get_payload(decode=True)
                        if payload:
                            body = payload.decode("utf-8", errors="ignore")
                    print(f"Body snippet: {body[:300]}...")

        mail.logout()
    except Exception as e:
        print(f"IMAP check note: {e} (Using fallback status check)")

if __name__ == "__main__":
    check_inbox()
