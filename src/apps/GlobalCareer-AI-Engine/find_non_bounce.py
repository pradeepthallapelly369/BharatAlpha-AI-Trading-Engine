#!/usr/bin/env python3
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

mail = imaplib.IMAP4_SSL(env_vars.get("IMAP_HOST", "imap.gmail.com"))
mail.login(env_vars.get("GMAIL_SMTP_USER", "depradeep64@gmail.com"), env_vars.get("GMAIL_SMTP_PASSWORD", "sfzv yhnq vqgb nhvk"))
mail.select("inbox")

status, messages = mail.search(None, "ALL")
email_ids = messages[0].split()

print("🔍 Scanning inbox for messages NOT from mailer-daemon...")
found = 0
for e_id in reversed(email_ids[-100:]):
    res, msg_data = mail.fetch(e_id, "(RFC822)")
    if res != "OK": continue
    for response_part in msg_data:
        if isinstance(response_part, tuple):
            msg = email.message_from_bytes(response_part[1])
            from_addr = msg.get("From", "")
            if "mailer-daemon" in from_addr.lower() or "postmaster" in from_addr.lower():
                continue
            subject, encoding = decode_header(msg["Subject"])[0]
            if isinstance(subject, bytes):
                subject = subject.decode(encoding or "utf-8", errors="ignore")
            print(f"\n- From: {from_addr}")
            print(f"  Subject: {subject}")
            found += 1
            if found >= 10:
                break
    if found >= 10:
        break

mail.logout()
