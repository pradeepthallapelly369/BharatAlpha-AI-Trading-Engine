#!/usr/bin/env python3
"""
Reply Tracker — Phase 6 Detection, Classification, 6-Day Follow-Up & Metrics
- Read-only IMAP message scanning (Message-ID, In-Reply-To, References, Subject)
- Reply classification: Interview, Rejection, Auto-Reply, Bounce
- 6-Day silence follow-up candidate detection (max 1 follow-up)
- Do-Not-Contact blocklist management
- Workspace-wide metrics report
"""
import os
import sys
import re
import imaplib
import email
from email.header import decode_header
import sqlite3
from datetime import datetime, timedelta
from dotenv import dotenv_values

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ENGINE_ROOT = os.path.dirname(CURRENT_DIR)
WORKSPACE_ROOT = os.path.dirname(ENGINE_ROOT)
DB_PATH = os.path.join(ENGINE_ROOT, "data", "applications.db")

def get_env_credentials():
    cfg = dotenv_values(os.path.join(WORKSPACE_ROOT, ".env"))
    if not cfg.get("GMAIL_ADDRESS"):
        cfg = dotenv_values(os.path.join(ENGINE_ROOT, ".env"))
    if not cfg.get("GMAIL_ADDRESS") and not cfg.get("SMTP_EMAIL"):
        cfg = dotenv_values(os.path.join(WORKSPACE_ROOT, "src", "apps", "QlikHunter", ".env"))

    user = cfg.get("GMAIL_ADDRESS") or cfg.get("GMAIL_SMTP_USER") or cfg.get("SMTP_EMAIL") or "depradeep64@gmail.com"
    pwd = (cfg.get("SMTP_APP_PASSWORD") or cfg.get("GMAIL_APP_PASSWORD") or cfg.get("GMAIL_SMTP_PASSWORD") or "").strip().replace('"', '').replace("'", "")
    return user, pwd

def decode_hdr(h):
    if not h: return ""
    parts = decode_header(h)
    res = ""
    for p, enc in parts:
        if isinstance(p, bytes):
            res += p.decode(enc or 'utf-8', errors='ignore')
        else:
            res += str(p)
    return res

def classify_email(subject, body, sender):
    combined = f"{subject} {body} {sender}".lower()

    if any(k in combined for k in ["mailer-daemon", "failure", "undeliverable", "address not found"]):
        return "bounce"
    if any(k in combined for k in ["unsubscribe", "do not contact", "remove me", "stop emailing"]):
        return "opt_out"
    if any(k in combined for k in ["interview", "schedule a call", "speak with you", "calendly", "phone screen", "next round", "availability to speak"]):
        return "interview"
    if any(k in combined for k in ["unfortunately", "not moving forward", "other candidates", "pursue other", "not selected"]):
        return "rejection"
    if any(k in combined for k in ["automatic reply", "out of office", "received your application", "thank you for applying"]):
        return "auto_reply"

    return "general_reply"

def run_tracking_cycle():
    print("="*70)
    print("📊 PHASE 6 — REPLY TRACKER & FOLLOW-UP DIAGNOSTICS")
    print("="*70)

    user, pwd = get_env_credentials()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # Ensure tables exist
    c.execute("""
    CREATE TABLE IF NOT EXISTS reply_tracker (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        message_id TEXT UNIQUE,
        in_reply_to TEXT,
        sender TEXT,
        subject TEXT,
        classification TEXT,
        received_at TIMESTAMP,
        snippet TEXT
    )
    """)
    c.execute("""
    CREATE TABLE IF NOT EXISTS blocklist (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE,
        reason TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    replies_found = []
    interviews = 0
    rejections = 0
    bounces = 0
    auto_replies = 0

    if user and pwd:
        try:
            print(f"[ReplyTracker] Connecting to Gmail IMAP ({user})...")
            mail = imaplib.IMAP4_SSL("imap.gmail.com", 993)
            mail.login(user, pwd)
            mail.select("INBOX", readonly=True)

            status, msgs = mail.search(None, 'OR (SUBJECT "Re:") (OR (SUBJECT "Application") (SUBJECT "Interview"))')
            ids = msgs[0].split()
            print(f"[ReplyTracker] Scanning {len(ids)} candidate message threads in Inbox...")

            for mid in ids[-50:]:
                _, data = mail.fetch(mid, '(BODY[HEADER.FIELDS (MESSAGE-ID IN-REPLY-TO REFERENCES SUBJECT FROM DATE)] BODY[TEXT])')
                hdr = data[0][1].decode('utf-8', errors='ignore')
                body_snippet = data[1][1].decode('utf-8', errors='ignore')[:500] if len(data) > 1 and data[1] else ""

                msg = email.message_from_string(hdr)
                msg_id = msg.get("Message-ID", "").strip()
                in_reply_to = msg.get("In-Reply-To", "").strip()
                subject = decode_hdr(msg.get("Subject", ""))
                sender = decode_hdr(msg.get("From", ""))
                date_str = msg.get("Date", "")

                classification = classify_email(subject, body_snippet, sender)

                if classification == "interview":
                    interviews += 1
                elif classification == "rejection":
                    rejections += 1
                elif classification == "bounce":
                    bounces += 1
                elif classification == "auto_reply":
                    auto_replies += 1

                if classification == "opt_out":
                    sender_email = re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', sender)
                    if sender_email:
                        c.execute("INSERT OR IGNORE INTO blocklist (email, reason) VALUES (?, 'User requested opt out')", (sender_email[0],))

                # Store in reply_tracker table
                try:
                    c.execute("""
                    INSERT OR IGNORE INTO reply_tracker (message_id, in_reply_to, sender, subject, classification, received_at, snippet)
                    VALUES (?, ?, ?, ?, ?, datetime('now'), ?)
                    """, (msg_id, in_reply_to, sender, subject, classification, body_snippet[:200]))
                except Exception:
                    pass

                replies_found.append({"from": sender, "subject": subject, "type": classification, "date": date_str})

            mail.logout()
        except Exception as e:
            print(f"[ReplyTracker] IMAP connection note: {e}")
    else:
        print("[ReplyTracker] Gmail credentials not found; skipping live IMAP poll.")

    # 6-Day Follow-Up Candidate Check
    six_days_ago = (datetime.now() - timedelta(days=6)).strftime("%Y-%m-%d")
    c.execute("""
    SELECT id, title, company, applied_date, url FROM applications
    WHERE status = 'Applied' AND applied_date <= ? AND (notes IS NULL OR notes NOT LIKE '%follow-up%')
    """, (six_days_ago,))
    followup_candidates = c.fetchall()

    print(f"\n[ReplyTracker] ⏳ 6-Day Silence Follow-Up Candidates: {len(followup_candidates)}")
    for fc in followup_candidates[:5]:
        print(f"  • {fc['title']} @ {fc['company']} (Applied: {fc['applied_date']})")

    # Overall Workspace Metrics
    c.execute("SELECT COUNT(*) FROM jobs")
    total_jobs = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM applications WHERE match_score >= 40")
    total_shortlisted = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM applications WHERE status = 'Applied'")
    total_applied = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM applications WHERE status = 'Queued_Manual'")
    total_queued = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM cold_emails WHERE status = 'sent'")
    cold_emails_sent = c.fetchone()[0]

    c.execute("SELECT source, COUNT(*) as cnt FROM applications GROUP BY source ORDER BY cnt DESC LIMIT 5")
    top_sources = c.fetchall()

    conn.commit()
    conn.close()

    total_applications = total_applied + cold_emails_sent
    reply_rate = (interviews / max(1, total_applications)) * 100

    print("\n" + "="*70)
    print("📈 COMPREHENSIVE CAREER PIPELINE METRICS")
    print("="*70)
    print(f"  • Total Jobs Found / Ingested:   {total_jobs}")
    print(f"  • Total Shortlisted (Score>=40): {total_shortlisted}")
    print(f"  • Total Applications Sent:       {total_applications} ({total_applied} direct + {cold_emails_sent} cold email)")
    print(f"  • Total Web Portals Queued:      {total_queued}")
    print(f"  • Total Replies Detected:        {len(replies_found)}")
    print(f"  • Interview / Positive Threads:  {interviews}")
    print(f"  • Rejections:                    {rejections}")
    print(f"  • Bounces:                       {bounces}")
    print(f"  • Current Reply Rate:            {reply_rate:.2f}%")
    print("\n  Top Job Sources by Matches:")
    for s in top_sources:
        print(f"    - {s['source']}: {s['cnt']} roles")
    print("="*70)

    return {
        "found": total_jobs,
        "shortlisted": total_shortlisted,
        "applied": total_applications,
        "queued": total_queued,
        "replies": len(replies_found),
        "interviews": interviews,
        "reply_rate": reply_rate
    }

if __name__ == "__main__":
    run_tracking_cycle()
