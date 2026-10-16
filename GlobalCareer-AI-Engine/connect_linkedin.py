#!/usr/bin/env python3
"""
LinkedIn One-Time Authentication Connector
Launches a visible Chromium session with persistent user profile (chrome_data).
Allows user to log in safely (including 2FA/Captchas). Once logged in,
session cookies are permanently saved for autonomous daily job applying.
"""

import os
import sys
import time
from playwright.sync_api import sync_playwright

CHROME_DATA_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "linkedin_outreach_bot", "chrome_data")
)

def connect_linkedin():
    print("\n" + "="*70)
    print("🌐 LINKEDIN ONE-TIME AUTHENTICATION CONNECTOR")
    print("="*70)
    print(f"📁 Session Storage: {CHROME_DATA_DIR}")
    print("\n1. Launching visible browser...")
    print("2. Please enter your LinkedIn credentials and complete any 2FA/SMS verification.")
    print("3. Once you see your LinkedIn Home Feed, return here and press [ENTER].\n")

    os.makedirs(CHROME_DATA_DIR, exist_ok=True)
    lock_file = os.path.join(CHROME_DATA_DIR, "SingletonLock")
    if os.path.exists(lock_file):
        try: os.unlink(lock_file)
        except Exception: pass

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            CHROME_DATA_DIR,
            headless=False,
            args=["--start-maximized", "--no-sandbox", "--disable-dev-shm-usage"],
            no_viewport=True,
            user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
        )
        page = browser.pages[0] if browser.pages else browser.new_page()
        page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded")

        input("👉 Press [ENTER] in this terminal AFTER you have logged in to your LinkedIn feed: ")

        # Verify login state
        current_url = page.url
        title = page.title()
        print(f"\nVerifying session... (Current URL: {current_url})")

        if "feed" in current_url or "mynetwork" in current_url or "jobs" in current_url or ("login" not in current_url and "checkpoint" not in current_url):
            print("✅ SUCCESS! Your LinkedIn session is securely authenticated and saved to chrome_data.")
            print("🚀 The automated Daily Job Applier can now run headlessly and apply to jobs!")
        else:
            print("⚠️ Note: Current page is not the main feed. If you finished logging in, cookies are still saved.")

        browser.close()
        print("🔒 Browser closed safely.\n")

if __name__ == "__main__":
    connect_linkedin()
