#!/usr/bin/env python3
"""
LinkedIn Autonomous Networker & Lead Connector Agent
Inspired by NxtJob.ai Networker & Reel strategies:
1. Targets Decision Makers & Tech Recruiters (Heads of Data, Engineering Managers, Talent Partners).
2. Sends high-converting <= 200-character connection notes highlighting 30% migration latency cut.
3. Automatically throttles to a safe 10-15 invites/day to prevent account checkpoints.
4. Records all outreach in SQLite (applications.db -> networking_leads).
"""

import os
import sys
import time
import random
import sqlite3
import urllib.parse
from datetime import datetime

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)

from config.settings import CANDIDATE, DB_PATH
from engine.linkedin_contract_hunter import CHROME_DATA_DIR

# Target audiences for high-paying remote roles
NETWORK_QUERIES = [
    "Technical Recruiter Databricks",
    "Technical Recruiter Qlik",
    "Talent Partner Data Engineering",
    "Head of Data Engineering",
    "Engineering Manager Databricks",
    "BI Director Remote",
    "Talent Acquisition Cloud Analytics"
]

def human_delay(min_sec=3.0, max_sec=6.0):
    time.sleep(random.uniform(min_sec, max_sec))

def init_networker_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS networking_leads (
            id TEXT PRIMARY KEY,
            name TEXT,
            headline TEXT,
            query TEXT,
            profile_url TEXT,
            note_sent TEXT,
            status TEXT DEFAULT 'Invited',
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def is_already_invited(lead_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id FROM networking_leads WHERE id = ?", (lead_id,))
    res = c.fetchone()
    conn.close()
    return res is not None

def record_lead(lead_id, name, headline, query, note_sent, status="Invited"):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT OR REPLACE INTO networking_leads (id, name, headline, query, note_sent, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (lead_id, name, headline, query, note_sent, status, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def build_200char_note(first_name="there", company="your team"):
    """
    Constructs high-converting connection note strictly <= 200 characters.
    Features: No ask, quantified credential, remote contract readiness.
    """
    name_str = f"Hi {first_name}, " if first_name and first_name != "there" else "Hi, "
    # Note template <= 185 chars:
    note = f"{name_str}noticed you build modern data teams. Senior Data Engineer (6+ yrs, Databricks/dbt/Qlik, 30% query cut for UK bank). Open for remote contracts. Would love to connect!"
    if len(note) > 200:
        note = f"{name_str}Senior Data Engineer (6+ yrs, Databricks/dbt/Qlik, 30% latency cut for UK bank). Open for remote/contract roles. Would love to connect!"
    return note[:200]

def run_networker(daily_limit: int = 12, headless: bool = False, dry_run: bool = False):
    from playwright.sync_api import sync_playwright

    print("\n" + "="*70)
    print("🤝 LINKEDIN DECISION-MAKER NETWORKER & LEAD CONNECTOR AGENT")
    print(f"Candidate: {CANDIDATE['name']} | Daily Safe Limit: {daily_limit}")
    print(f"Mode: {'DRY RUN (Inspect only)' if dry_run else 'LIVE INVITATIONS'} | Headless: {headless}")
    print("="*70 + "\n")

    init_networker_db()

    lock_file = os.path.join(CHROME_DATA_DIR, "SingletonLock")
    if os.path.exists(lock_file):
        try: os.unlink(lock_file)
        except Exception: pass

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            CHROME_DATA_DIR,
            headless=headless,
            args=["--start-maximized", "--no-sandbox", "--disable-dev-shm-usage"],
            no_viewport=True if not headless else False,
        )
        page = browser.pages[0] if browser.pages else browser.new_page()
        
        # Verify feed access
        page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=25000)
        human_delay(3, 5)
        
        if "login" in page.url or "checkpoint" in page.url:
            print("❌ Error: LinkedIn session is not logged in. Please run './connect_linkedin.sh' first!")
            browser.close()
            return

        total_sent = 0
        random.shuffle(NETWORK_QUERIES)

        for query in NETWORK_QUERIES:
            if total_sent >= daily_limit:
                break

            print(f"\n🔍 Sourcing decision-makers: '{query}'...")
            encoded_q = urllib.parse.quote(query)
            search_url = f"https://www.linkedin.com/search/results/people/?keywords={encoded_q}&origin=GLOBAL_SEARCH_HEADER"
            page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
            human_delay(4, 7)

            # Scroll down slowly to load lazy items
            for _ in range(3):
                page.mouse.wheel(0, 400)
                human_delay(1, 2)

            # Locate people cards
            buttons = page.locator(
                "button:has-text('Connect'), "
                "a[aria-label*='Invite '][aria-label*=' to connect'], "
                "button[aria-label*='Invite '][aria-label*=' to connect']"
            ).all()
            print(f"   Found {len(buttons)} available Connect buttons on Page 1")

            for btn in buttons:
                if total_sent >= daily_limit:
                    break
                try:
                    if not btn.is_visible() or not btn.is_enabled():
                        continue

                    # Extract lead details
                    aria_label = btn.get_attribute("aria-label") or ""
                    name = "there"
                    if "Invite " in aria_label:
                        name = aria_label.replace("Invite ", "").split(" to connect")[0].strip()
                    elif "Connect with " in aria_label:
                        name = aria_label.replace("Connect with ", "").strip()
                    
                    first_name = name.split(" ")[0] if name != "there" else "there"
                    lead_id = f"lead_{query.replace(' ', '_')}_{name.replace(' ', '_')}"

                    if is_already_invited(lead_id):
                        continue

                    print(f"\n👉 [{total_sent+1}/{daily_limit}] Reaching out to: {name}")
                    btn.scroll_into_view_if_needed()
                    human_delay(1, 2)
                    try:
                        btn.click(timeout=3000)
                    except Exception:
                        try:
                            btn.dispatch_event("click")
                        except Exception:
                            btn.click(force=True, timeout=3000)
                    human_delay(2, 3)

                    # Click "Add a note" if available, otherwise fall back to "Send without a note"
                    add_note_btn = page.locator("button:has-text('Add a note'), button[aria-label*='Add a note']").first
                    if add_note_btn.count() > 0 and add_note_btn.is_visible():
                        add_note_btn.click(force=True)
                        human_delay(1, 2)

                        textbox = page.locator("textarea[name='message'], textarea#custom-message").first
                        if textbox.count() > 0 and textbox.is_visible():
                            note = build_200char_note(first_name=first_name)
                            print(f"   📝 Note [{len(note)}/200 chars]: {note}")

                            textbox.fill(note)
                            human_delay(2, 4)

                            send_btn = page.locator("button:has-text('Send'), button[aria-label*='Send invitation']").first
                            if dry_run:
                                print(f"   🛡️ [DRY RUN] Would send note to {name}. Safely canceling modal.")
                                dismiss_btn = page.locator("button[aria-label='Dismiss']").first
                                if dismiss_btn.is_visible():
                                    dismiss_btn.click(force=True)
                            else:
                                if send_btn.is_visible() and send_btn.is_enabled():
                                    send_btn.click(force=True)
                                    print(f"   ✅ Successfully sent tailored connection note to: {name}!")
                                    record_lead(lead_id, name, "", query, note, status="Invited")
                                    total_sent += 1
                                    human_delay(8, 16)
                        else:
                            dismiss_btn = page.locator("button[aria-label='Dismiss']").first
                            if dismiss_btn.is_visible():
                                dismiss_btn.click(force=True)
                    else:
                        send_no_note = page.locator(
                            "button[aria-label*='Send without a note'], button:has-text('Send without a note'), button:has-text('Send now')"
                        ).first
                        if send_no_note.count() > 0 and send_no_note.is_visible():
                            if dry_run:
                                print(f"   🛡️ [DRY RUN] Would send direct invite (no note) to {name}. Safely canceling modal.")
                                dismiss_btn = page.locator("button[aria-label='Dismiss']").first
                                if dismiss_btn.is_visible():
                                    dismiss_btn.click(force=True)
                            else:
                                send_no_note.click(force=True)
                                print(f"   ✅ Successfully sent direct connection request to: {name}!")
                                record_lead(lead_id, name, "", query, "(Direct - no note option)", status="Invited")
                                total_sent += 1
                                human_delay(8, 16)
                        else:
                            dismiss_btn = page.locator("button[aria-label='Dismiss']").first
                            if dismiss_btn.is_visible():
                                dismiss_btn.click(force=True)

                except Exception as e:
                    # Dismiss any hanging dialog
                    try:
                        dismiss = page.locator("button[aria-label='Dismiss']").first
                        if dismiss.is_visible(): dismiss.click()
                    except Exception: pass
                    continue

        print("\n" + "="*70)
        print(f"🎉 Networker Session Complete! Sent {total_sent} invitations (Daily safe cap: {daily_limit}).")
        print("="*70 + "\n")
        browser.close()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="LinkedIn Decision-Maker Networker Agent")
    parser.add_argument("--limit", type=int, default=12, help="Max invites to send today (default: 12)")
    parser.add_argument("--visible", action="store_true", help="Run browser visibly on desktop")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without clicking Send")
    args = parser.parse_args()

    run_networker(daily_limit=args.limit, headless=not args.visible, dry_run=args.dry_run)
