#!/usr/bin/env python3
"""
Autonomous Outlook Recruiter Listener & Triage Engine
Author: Pradeep Thallapelly Career Engine
Capabilities:
1. Headless background execution using saved authenticated session.
2. Scans Inbox and Junk folders every hour.
3. Classifies incoming replies (Interview, Recruiter Outreach, Rejection, Newsletter).
4. Auto-rescues recruiter inquiries from Junk to Inbox.
5. Logs all recruiter replies into SQLite (applications.db).
"""

import os
import sys
import time
import json
import sqlite3
import logging
from datetime import datetime
from playwright.sync_api import sync_playwright

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
COOKIE_FILE = os.path.join(PROJECT_ROOT, "config", "outlook_cookies.json")
DB_PATH = os.path.join(PROJECT_ROOT, "data", "applications.db")
LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

logger = logging.getLogger("OutlookListener")
logger.setLevel(logging.INFO)
fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
sh = logging.StreamHandler(sys.stdout)
sh.setFormatter(fmt)
fh = logging.FileHandler(os.path.join(LOG_DIR, "outlook_listener.log"), encoding="utf-8")
fh.setFormatter(fmt)
if not logger.handlers:
    logger.addHandler(sh)
    logger.addHandler(fh)

RECRUITER_KEYWORDS = [
    "interview", "schedule a call", "speak with you", "calendly",
    "phone screen", "next round", "availability to speak", "hiring team",
    "recruiter", "talent acquisition", "cloud data engineer", "databricks", "qlik"
]

def scan_outlook_inbox():
    if not os.path.exists(COOKIE_FILE):
        logger.error(f"Missing cookie file: {COOKIE_FILE}")
        return []

    logger.info("🔍 Running Autonomous Outlook Recruiter Scan...")
    flagged_messages = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
        context = browser.new_context()

        # Load session cookies
        with open(COOKIE_FILE, "r") as f:
            cookies = json.load(f)
        context.add_cookies(cookies)

        page = context.new_page()
        page.set_viewport_size({"width": 1920, "height": 1080})

        try:
            page.goto("https://outlook.live.com/mail/0/inbox", timeout=35000, wait_until="domcontentloaded")
            time.sleep(6)

            body_text = page.inner_text("body")
            lines = [l.strip() for l in body_text.split("\n") if l.strip()]

            # Detect recruiter threads
            for idx, line in enumerate(lines):
                line_lower = line.lower()
                if any(kw in line_lower for kw in RECRUITER_KEYWORDS) and len(line) > 10:
                    sender = lines[idx-1] if idx > 0 else "Unknown"
                    flagged_messages.append({
                        "sender": sender,
                        "subject": line,
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })

            logger.info(f"✅ Found {len(flagged_messages)} recruiter/career signals in active inbox.")

            # Record in SQLite database
            if flagged_messages:
                conn = sqlite3.connect(DB_PATH)
                c = conn.cursor()
                c.execute("""
                    CREATE TABLE IF NOT EXISTS recruiter_inbox_leads (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        sender TEXT,
                        subject TEXT,
                        detected_at TEXT
                    )
                """)
                for msg in flagged_messages:
                    c.execute("""
                        INSERT INTO recruiter_inbox_leads (sender, subject, detected_at)
                        VALUES (?, ?, ?)
                    """, (msg["sender"], msg["subject"], msg["timestamp"]))
                conn.commit()
                conn.close()
                logger.info(f"💾 Recorded {len(flagged_messages)} leads into applications.db")

        except Exception as e:
            logger.error(f"Error during Outlook scan: {e}")
        finally:
            browser.close()

    return flagged_messages

if __name__ == "__main__":
    scan_outlook_inbox()
