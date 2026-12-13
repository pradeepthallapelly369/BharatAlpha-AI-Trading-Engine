#!/usr/bin/env python3
"""
Naukri One-Time Authentication Connector
Launches a visible Chromium session with a dedicated persistent profile (naukri_chrome_data)
so the user can sign in once (including OTP / Google Sign-In / CAPTCHA).
Once logged in, session cookies are saved for daily Naukri profile refreshes and applications.
"""

import os
import sys
import time
import argparse
from playwright.sync_api import sync_playwright

NAUKRI_CHROME_DATA_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "naukri_chrome_data")
)


def _clear_singleton_lock(profile_dir: str) -> None:
    lock_file = os.path.join(profile_dir, "SingletonLock")
    if os.path.exists(lock_file):
        try:
            os.unlink(lock_file)
        except Exception:
            pass


def check_naukri_session(headless: bool = False) -> bool:
    """Checks whether naukri_chrome_data holds an authenticated Naukri session."""
    os.makedirs(NAUKRI_CHROME_DATA_DIR, exist_ok=True)
    _clear_singleton_lock(NAUKRI_CHROME_DATA_DIR)

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            NAUKRI_CHROME_DATA_DIR,
            headless=headless,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-blink-features=AutomationControlled"],
        )
        try:
            page = browser.pages[0] if browser.pages else browser.new_page()
            page.goto("https://www.naukri.com/mnjuser/profile", wait_until="domcontentloaded", timeout=25000)
            time.sleep(4)
            current_url = page.url.lower()
            title = page.title().lower()
            if "access denied" in title:
                print("⚠️ Naukri returned Access Denied (try visible mode).")
                return False
            logged_in = "nlogin" not in current_url and "login" not in current_url and "mnjuser" in current_url
            print(f"Naukri session check -> URL: {page.url} | Logged in: {logged_in}")
            return logged_in
        finally:
            browser.close()


def connect_naukri() -> None:
    print("\n" + "=" * 70)
    print("🌐 NAUKRI ONE-TIME AUTHENTICATION CONNECTOR")
    print("=" * 70)
    print(f"📁 Session Storage: {NAUKRI_CHROME_DATA_DIR}")
    print("\n1. Launching visible browser...")
    print("2. Please sign in to Naukri (Password, OTP, or Google Sign-In).")
    print("3. Once you see your Naukri profile / recommended jobs, return here and press [ENTER].\n")

    os.makedirs(NAUKRI_CHROME_DATA_DIR, exist_ok=True)
    _clear_singleton_lock(NAUKRI_CHROME_DATA_DIR)

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            NAUKRI_CHROME_DATA_DIR,
            headless=False,
            args=["--start-maximized", "--no-sandbox", "--disable-dev-shm-usage", "--disable-blink-features=AutomationControlled"],
            no_viewport=True,
        )
        try:
            page = browser.pages[0] if browser.pages else browser.new_page()
            page.goto("https://www.naukri.com/nlogin/login?URL=https://www.naukri.com/mnjuser/recommendedjobs", wait_until="domcontentloaded", timeout=30000)
            input("👉 Press [ENTER] in this terminal AFTER you have logged in to Naukri: ")

            page.goto("https://www.naukri.com/mnjuser/profile", wait_until="domcontentloaded", timeout=25000)
            time.sleep(3)
            current_url = page.url.lower()
            if "nlogin" not in current_url and "mnjuser" in current_url:
                print("✅ SUCCESS! Your Naukri session is authenticated and saved to naukri_chrome_data.")
            else:
                print(f"⚠️ Current URL is {page.url}. Please verify login completed before running live automation.")
        finally:
            browser.close()
            print("🔒 Browser closed safely.\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Naukri Authentication Connector")
    parser.add_argument("--check", action="store_true", help="Verify saved Naukri session status and exit")
    args = parser.parse_args()

    if args.check:
        ok = check_naukri_session(headless=False)
        sys.exit(0 if ok else 1)
    connect_naukri()
