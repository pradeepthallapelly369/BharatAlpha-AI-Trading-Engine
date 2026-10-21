#!/usr/bin/env python3
"""
LinkedIn session connect — opens a VISIBLE browser on the authenticated chrome_data
profile so the session can be re-established (or login completed) by the user.
Also verifies whether the existing session is still valid.
"""
import os
import sys
import time
import argparse
import logging

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)

from playwright.sync_api import sync_playwright

CHROME_DATA_DIR = "/home/upc/pradeep-workspace/src/apps/linkedin_outreach_bot/chrome_data"
logger = logging.getLogger("LIConnect")


def check_and_open(headless=False, timeout=180):
    lock = os.path.join(CHROME_DATA_DIR, "SingletonLock")
    if os.path.exists(lock):
        try:
            os.unlink(lock)
            logger.info("🔓 Removed stale SingletonLock")
        except Exception:
            pass

    with sync_playwright() as pw:
        ctx = pw.chromium.launch_persistent_context(
            CHROME_DATA_DIR,
            headless=headless,
            args=["--disable-dev-shm-usage", "--start-maximized"],
            no_viewport=not headless,
            user_agent=("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                        "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"),
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=45000)
        time.sleep(4)
        logged_in = "login" not in page.url and "checkpoint" not in page.url
        logger.info("🔐 Session valid: %s", logged_in)
        logger.info("   URL: %s", page.url[:90])

        if not logged_in and not headless:
            logger.info("🖐️  Browser is open on the LinkedIn login page — please sign in manually.")
            logger.info("    Once you are in, this script will detect it and continue.")
            deadline = time.time() + timeout
            while time.time() < deadline:
                time.sleep(5)
                try:
                    if "login" not in page.url and "checkpoint" not in page.url:
                        logger.info("✅ Login detected!")
                        logged_in = True
                        break
                except Exception:
                    continue
        ctx.close()
        return logged_in


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--headless", action="store_true")
    ap.add_argument("--timeout", type=int, default=180)
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    ok = check_and_open(headless=args.headless, timeout=args.timeout)
    print(f"RESULT: {'LOGGED_IN' if ok else 'NOT_LOGGED_IN'}")
