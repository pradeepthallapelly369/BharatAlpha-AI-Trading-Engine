#!/usr/bin/env python3
"""
LinkedIn B2B / Freelance Recruiter Outreach Campaign Engine
===========================================================
- Target: 50 connection requests / day (Two batches of 25) for 10 days = 500 Total
- Focus: Freelance Recruiters, B2B Talent Sourcers & Tech Staffing Specialists
- Dual Source: LinkedIn's algorithmic recruiter suggestions + Targeted search queries
- Robust Intercept Handling: Uses force=True / dispatch_event("click") to prevent overlay stalls
- Rate Limiting: Human delays (18-32s), 25/batch safety (50/day total), duplicate prevention
- Auto-Persistence: campaign_state.json tracks daily counts and profile history
"""

import os
import sys
import time
import json
import random
import argparse
from datetime import datetime
from playwright.sync_api import sync_playwright

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE_DIR, "campaign_state.json")
CHROME_DATA_DIR = os.path.join(BASE_DIR, "chrome_data")

CAMPAIGN_TARGET_TOTAL = 500
DAILY_LIMIT_DEFAULT = 50
BATCH_LIMIT_DEFAULT = 25

SEARCH_QUERIES = [
    "Freelance B2B Recruiter",
    "Freelance Tech Recruiter",
    "Freelance Talent Acquisition",
    "B2B Insight Recruiter",
    "Technical Recruiter Databricks",
    "Data Engineering Recruiter freelance",
    "BI Recruiter contract",
    "Data Platform Talent Partner",
    "Contract Recruiter Data Engineering",
    "Recruitment Consultant B2B",
    "Staffing Specialist Databricks",
    "Senior Recruiter Cloud Lakehouse",
    "Contract Recruiter dbt",
    "Freelance Power BI Recruiter",
    "Data Engineering Talent Partner",
    "Senior IT Recruiter Snowflake",
    "Enterprise Analytics Sourcer",
    "Azure Data Platform Recruiter",
    "GCP Data Engineer Staffing",
    "Senior BI Talent Partner",
    "Qlik Sense Recruiter contract",
    "Remote Data Engineering Sourcer",
    "Staffing Lead Modern Data Stack",
    "Data Architect Recruiter freelance"
]

PITCH_TEMPLATE = (
    "Hi {first_name}, saw you recruit B2B/Tech talent. "
    "I'm a Sr Data Engineer (6.4+ yrs: Databricks, dbt, SQL, Power BI/Qlik). "
    "Immediate Joiner (0 days notice) for remote B2B/contracts. Glad to connect!"
)

PITCH_SHORT_FALLBACK = (
    "Hi {first_name}, saw you recruit B2B/Tech talent. "
    "I'm a Sr Data & BI Engineer (6.4+ yrs: Databricks, dbt, SQL). "
    "Open for remote B2B/freelance contracts. Glad to connect!"
)


def load_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                s = json.load(f)
                if "daily_counts" not in s:
                    s["daily_counts"] = {}
                if "history" not in s:
                    s["history"] = {}
                if "total_sent" not in s:
                    s["total_sent"] = len(s.get("history", {}))
                return s
        except Exception as e:
            print(f"⚠️ Warning loading state file: {e}. Starting fresh state.")
    return {
        "campaign_name": "B2B_Freelance_Recruiter_Outreach_500",
        "campaign_target": CAMPAIGN_TARGET_TOTAL,
        "daily_limit": DAILY_LIMIT_DEFAULT,
        "total_sent": 0,
        "history": {},
        "daily_counts": {}
    }


def save_state(state):
    temp_file = STATE_FILE + ".tmp"
    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
    os.replace(temp_file, STATE_FILE)


def human_delay(min_sec=3, max_sec=6):
    time.sleep(random.uniform(min_sec, max_sec))


def build_pitch(first_name):
    clean_name = first_name.strip() if first_name else "there"
    pitch = PITCH_TEMPLATE.format(first_name=clean_name)
    if len(pitch) > 195:
        pitch = PITCH_SHORT_FALLBACK.format(first_name=clean_name)
    if len(pitch) > 195:
        pitch = pitch[:192] + "..."
    return pitch


def extract_name_from_aria(aria_text):
    if not aria_text:
        return "there", ""
    raw = aria_text.replace("Invite ", "").replace(" to connect", "").replace("Connect with ", "").strip()
    tokens = raw.split()
    first_name = tokens[0] if tokens else "there"
    first_name_clean = "".join(c for c in first_name if c.isalpha()).capitalize() or "there"
    return first_name_clean, raw


def print_banner(state, today, today_count, daily_limit, batch_limit=25, continuous=False):
    total_sent = state.get("total_sent", 0)
    target = state.get("campaign_target", CAMPAIGN_TARGET_TOTAL)
    day_num = len(state.get("daily_counts", {}))
    if today not in state.get("daily_counts", {}):
        day_num += 1

    print("\n" + "=" * 65)
    print("🚀 LINKEDIN B2B / FREELANCE OUTREACH CAMPAIGN ENGINE")
    if continuous:
        print(f"♾️  Mode: Continuous Daily Outreach | Safe Limit: {daily_limit} / Day (Batch: {batch_limit})")
        print(f"📅 Today: {today} | Active Days: {day_num}")
        print(f"📊 Progress: {today_count}/{daily_limit} sent today (Lifetime total: {total_sent})")
    else:
        print(f"🎯 Target: {target} Total Invites | Safe Limit: {daily_limit} / Day (Two Batches of {batch_limit})")
        print(f"📅 Today: {today} | Day {day_num} of 10")
        print(f"📊 Progress: {total_sent}/{target} sent overall ({today_count}/{daily_limit} sent today)")
    print("=" * 65 + "\n")


def send_invite_element(page, el, state, today, target_this_session, daily_limit, session_sent_ref):
    try:
        if page.is_closed():
            return "PAGE_CLOSED"

        try:
            if not el.is_visible(timeout=3000):
                return False
        except Exception:
            return False

        aria = el.get_attribute("aria-label") or ""
        if not aria or "connect" not in aria.lower():
            inner = el.inner_text().strip()
            if "connect" not in inner.lower():
                return False

        first_name, full_name = extract_name_from_aria(aria)

        unique_key = full_name.lower().strip() if full_name else aria.lower().strip()
        if not unique_key or unique_key in state.get("history", {}):
            return False

        print(f"  ➡️ Connecting with: {full_name or first_name}")
        try:
            el.scroll_into_view_if_needed(timeout=3000)
        except Exception:
            pass
        human_delay(1, 2)

        # Click with intercept fallback
        clicked = False
        try:
            el.click(timeout=3000)
            clicked = True
        except Exception:
            try:
                el.dispatch_event("click")
                clicked = True
            except Exception:
                try:
                    el.click(force=True, timeout=3000)
                    clicked = True
                except Exception:
                    pass

        if not clicked:
            return False

        human_delay(2, 4)

        # Check for weekly limit modal
        try:
            page_content = page.content().lower()
            if "weekly invitation limit" in page_content or "reached the weekly" in page_content:
                print("\n⚠️ ALERT: LinkedIn weekly invitation limit reached!")
                return "LIMIT_REACHED"
        except Exception:
            pass

        # Check for "Add a note" dialog
        note_added = False
        try:
            add_note_btn = page.locator("button[aria-label*='Add a note'], button:has-text('Add a note')").first
            if add_note_btn.is_visible(timeout=2000):
                add_note_btn.click(force=True, timeout=2000)
                human_delay(1, 2)

                msg_box = page.locator("textarea[name='message'], #custom-message").first
                if msg_box.is_visible(timeout=2000):
                    pitch = build_pitch(first_name)
                    msg_box.fill(pitch)
                    human_delay(2, 3)

                    send_btn = page.locator("button[aria-label*='Send invitation'], button[aria-label*='Send now'], button:has-text('Send')").first
                    if send_btn.is_visible(timeout=2000):
                        send_btn.click(force=True, timeout=2000)
                        note_added = True
                        human_delay(2, 3)
        except Exception:
            pass

        if not note_added:
            try:
                send_without = page.locator("button[aria-label*='Send without a note'], button:has-text('Send without a note'), button:has-text('Send now')").first
                if send_without.is_visible(timeout=2000):
                    send_without.click(force=True, timeout=2000)
                    human_delay(2, 3)
            except Exception:
                pass

        try:
            dismiss = page.locator("button[aria-label='Dismiss']").first
            if dismiss.is_visible(timeout=1000):
                dismiss.click(force=True, timeout=1000)
                human_delay(1, 2)
        except Exception:
            pass

        # Record state
        session_sent_ref[0] += 1
        today_count = state["daily_counts"].get(today, 0) + 1
        state["daily_counts"][today] = today_count
        state["total_sent"] = state.get("total_sent", 0) + 1
        state["history"][unique_key] = {
            "name": full_name or first_name,
            "first_name": first_name,
            "aria": aria,
            "note_sent": note_added,
            "date": today,
            "timestamp": datetime.now().isoformat()
        }
        save_state(state)

        print(f"  ✅ [Sent {session_sent_ref[0]}/{target_this_session} this batch | {today_count}/{daily_limit} today | Total: {state['total_sent']}/{state.get('campaign_target', CAMPAIGN_TARGET_TOTAL)}] Request sent to {full_name or first_name} (Note: {'Yes' if note_added else 'Direct'})")

        cooldown = random.uniform(18, 28)
        print(f"     ⏳ Cooldown delay: {cooldown:.1f}s to maintain human pacing...")
        time.sleep(cooldown)
        return True

    except Exception as e:
        print(f"     ⚠️ Skipped profile due to exception: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="LinkedIn B2B/Freelance Outreach Bot")
    parser.add_argument("--limit", type=int, default=DAILY_LIMIT_DEFAULT, help="Daily invite limit (default: 50)")
    parser.add_argument("--batch-limit", type=int, default=BATCH_LIMIT_DEFAULT, help="Batch invite limit per session (default: 25)")
    parser.add_argument("--headless", action="store_true", default=True, help="Run browser in headless mode (default: True)")
    parser.add_argument("--headed", action="store_true", help="Run browser with visible GUI")
    parser.add_argument("--force", action="store_true", help="Bypass today's daily limit check")
    parser.add_argument("--continuous", action="store_true", help="Keep running daily beyond CAMPAIGN_TARGET_TOTAL")
    parser.add_argument("--status", action="store_true", help="Print campaign status and exit")
    args = parser.parse_args()

    state = load_state()
    today = datetime.now().strftime("%Y-%m-%d")
    today_count = state["daily_counts"].get(today, 0)
    daily_limit = args.limit
    is_headless = not args.headed

    if args.status:
        print_banner(state, today, today_count, daily_limit, getattr(args, "batch_limit", 25), continuous=args.continuous)
        print("📜 Recent outreach records:")
        recent = list(state.get("history", {}).values())[-15:]
        for r in recent:
            print(f" - [{r.get('date')}] {r.get('name')}: Note={r.get('note_sent')}")
        sys.exit(0)

    print_banner(state, today, today_count, daily_limit, args.batch_limit, continuous=args.continuous)

    if not args.continuous and state.get("total_sent", 0) >= state.get("campaign_target", CAMPAIGN_TARGET_TOTAL):
        print(f"🎉 CAMPAIGN GOAL REACHED! All {state.get('campaign_target')} invites have been sent.")
        sys.exit(0)

    if today_count >= daily_limit and not args.force:
        print(f"🛑 DAILY LIMIT REACHED: {today_count}/{daily_limit} requests already sent today ({today}).")
        print(f"🛡️  Account safety protection active. Please run again tomorrow for Day {len(state.get('daily_counts', {})) + 1}!")
        print("   (Pass --force if you specifically wish to send more today)")
        sys.exit(0)

    remaining_today = daily_limit - today_count
    target_this_session = min(args.batch_limit, remaining_today) if not args.force else args.batch_limit
    print(f"⚡ Goal for this session: Send {target_this_session} requests (Batch limit: {args.batch_limit} | Sent today: {today_count}/{daily_limit} | Remaining today: {remaining_today}).\n")
    print(f"🖥️  Browser mode: {'HEADLESS (Background)' if is_headless else 'HEADED (Visible GUI)'}\n")

    lock_file = os.path.join(CHROME_DATA_DIR, "SingletonLock")
    if os.path.exists(lock_file):
        try:
            os.unlink(lock_file)
        except Exception:
            pass

    session_sent = [0]

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            CHROME_DATA_DIR,
            headless=is_headless,
            args=["--start-maximized", "--disable-blink-features=AutomationControlled"],
            no_viewport=True
        )

        page = browser.pages[0] if browser.pages else browser.new_page()

        # Step 1: Suggestions for you (MyNetwork)
        print("🔍 [Phase 1] Checking LinkedIn 'Suggestions for you' (High-intent B2B recruiter recommendations)...")
        try:
            page.goto("https://www.linkedin.com/mynetwork/grow/", wait_until="domcontentloaded")
            human_delay(3, 5)

            for _ in range(4):
                page.mouse.wheel(0, 500)
                human_delay(1, 2)

            selector = "[aria-label*='Invite '][aria-label*=' to connect'], a:has(span:text-is('Connect')), button:has(span:text-is('Connect'))"
            mn_buttons = page.locator(selector).all()
            print(f"✨ Found {len(mn_buttons)} potential candidate cards in suggestions.")

            for btn in mn_buttons:
                if session_sent[0] >= target_this_session:
                    break
                res = send_invite_element(page, btn, state, today, target_this_session, daily_limit, session_sent)
                if res in ("LIMIT_REACHED", "PAGE_CLOSED"):
                    browser.close()
                    return
        except Exception as e:
            print(f"⚠️ Phase 1 error: {e}")

        # Step 2: Targeted keyword searches
        if session_sent[0] < target_this_session:
            print(f"\n🔍 [Phase 2] Progress: {session_sent[0]}/{target_this_session} (Batch limit: {args.batch_limit}). Running targeted recruiter keyword searches...")

            for query in SEARCH_QUERIES:
                if session_sent[0] >= target_this_session:
                    break

                print(f"\n🔎 Searching for targeted profiles: \"{query}\"")
                try:
                    encoded_query = query.replace(" ", "%20")

                    for page_num in range(1, 6):
                        if session_sent[0] >= target_this_session:
                            break

                        print(f"  📄 Processing Page {page_num}...")
                        search_url = f"https://www.linkedin.com/search/results/people/?keywords={encoded_query}&page={page_num}"
                        page.goto(search_url, wait_until="domcontentloaded")
                        human_delay(3, 5)

                        for _ in range(3):
                            page.mouse.wheel(0, 400)
                            human_delay(1, 2)

                        search_selector = "a[aria-label*='Invite '][aria-label*=' to connect'], a[aria-label*='Connect with '], button[aria-label*='Invite '][aria-label*=' to connect']"
                        search_buttons = page.locator(search_selector).all()

                        valid_buttons = [b for b in search_buttons if "connect" in (b.get_attribute("aria-label") or "").lower()]
                        print(f"  ✨ Found {len(valid_buttons)} connectable profile links on page {page_num}.")

                        for btn in valid_buttons:
                            if session_sent[0] >= target_this_session:
                                break
                            res = send_invite_element(page, btn, state, today, target_this_session, daily_limit, session_sent)
                            if res in ("LIMIT_REACHED", "PAGE_CLOSED"):
                                browser.close()
                                return
                except Exception as e:
                    print(f"⚠️ Query error on '{query}': {e}")
                    continue

        print("\n" + "=" * 65)
        print("🏁 SESSION COMPLETED!")
        print(f"✨ Successfully sent {session_sent[0]} invites this session.")
        print(f"📅 Total for today ({today}): {state['daily_counts'].get(today, 0)}/{daily_limit}")
        print(f"📊 Campaign Total: {state['total_sent']}/{CAMPAIGN_TARGET_TOTAL} connections")
        print("=" * 65 + "\n")

        try:
            browser.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
