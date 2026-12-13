#!/usr/bin/env python3
"""
LinkedIn Profile Updater
Parses Headline & About text from profile/linkedin_profile_optimized.md and
updates your LinkedIn profile via the authenticated chrome_data session.
"""

import os
import re
import sys
import time
import argparse
from typing import Tuple

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)

from engine.linkedin_contract_hunter import CHROME_DATA_DIR

OPTIMIZED_MD = os.path.join(PROJECT_ROOT, "profile", "linkedin_profile_optimized.md")

FALLBACK_HEADLINES = {
    "A": "Senior BI Developer | Data Engineer | Technical Lead | Qlik Sense | dbt | Remote US/EU Overlap",
    "B": "Senior Data Engineer & BI Architect | Qlik Sense | dbt Core | Databricks | Python | Open for Worldwide Remote (USD/EUR) & Consulting",
    "C": "Technical Lead — BI & Analytics Engineering | Qlik Sense Certified | Databricks | Open to International Relocation & Visa Sponsorship",
}


def load_optimized_sections(option: str = "A") -> Tuple[str, str]:
    """Extracts the chosen Headline option (A/B/C) and About block from linkedin_profile_optimized.md."""
    opt = option.upper()
    headline = FALLBACK_HEADLINES.get(opt, FALLBACK_HEADLINES["A"])
    about_text = ""

    if not os.path.exists(OPTIMIZED_MD):
        return headline, about_text

    with open(OPTIMIZED_MD, "r", encoding="utf-8") as f:
        md = f.read()

    m_head = re.search(rf"### Option {opt}[^\n]*\n>\s*\*\*(.+?)\*\*", md)
    if m_head:
        headline = m_head.group(1).strip()

    m_about = re.search(r"## 📝 Section 2: \"About\" Section.*?\n```text\n(.*?)\n```", md, re.DOTALL)
    if m_about:
        about_text = m_about.group(1).strip()

    return headline[:220], about_text


def update_linkedin_profile(option: str = "A", dry_run: bool = True, headless: bool = True) -> bool:
    """Navigates to /in/me/ and updates Headline and About section."""
    from playwright.sync_api import sync_playwright

    headline, about_text = load_optimized_sections(option)
    print(f"📝 Target Headline (Option {option.upper()}): {headline}")
    print(f"📝 About length: {len(about_text)} chars")

    if dry_run:
        print("🛡️ [DRY RUN] Parsed profile copy cleanly. Pass --live to apply changes on LinkedIn.")
        return True

    lock_file = os.path.join(CHROME_DATA_DIR, "SingletonLock")
    if os.path.exists(lock_file):
        try:
            os.unlink(lock_file)
        except Exception:
            pass

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            CHROME_DATA_DIR,
            headless=headless,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-blink-features=AutomationControlled"],
        )
        try:
            page = browser.pages[0] if browser.pages else browser.new_page()
            page.goto("https://www.linkedin.com/in/me/", wait_until="domcontentloaded", timeout=30000)
            time.sleep(4)
            if "login" in page.url.lower() or "checkpoint" in page.url.lower():
                print("⚠️ LinkedIn session not logged in. Run ./connect_linkedin.sh first.")
                return False

            # Update Headline via Intro edit modal
            edit_intro = page.locator("button[aria-label*='Edit intro'], a[aria-label*='Edit intro']").first
            if edit_intro.count() > 0 and edit_intro.is_visible(timeout=4000):
                intro_href = edit_intro.get_attribute("href")
                if intro_href and intro_href.startswith("/"):
                    page.goto(f"https://www.linkedin.com{intro_href}", wait_until="domcontentloaded", timeout=25000)
                elif intro_href and intro_href.startswith("http"):
                    page.goto(intro_href, wait_until="domcontentloaded", timeout=25000)
                else:
                    edit_intro.click()
                time.sleep(3)
                headline_input = page.locator(
                    "div[contenteditable='true'][aria-label='Headline'], "
                    "dialog input[id*='headline'], dialog textarea[id*='headline'], "
                    "div[role='dialog'] input[id*='headline'], div[role='dialog'] textarea[id*='headline'], "
                    "input[name='headline'], textarea[name='headline']"
                ).first
                if headline_input.count() > 0 and headline_input.is_visible(timeout=4000):
                    headline_input.click()
                    page.keyboard.press("Control+A")
                    headline_input.fill(headline)
                    time.sleep(1)
                    save_btn = page.locator("dialog button:has-text('Save'), div[role='dialog'] button:has-text('Save'), button:has-text('Save')").first
                    if save_btn.is_visible():
                        save_btn.click()
                        time.sleep(3)
                        print("✅ Updated LinkedIn Headline.")
                else:
                    print("⚠️ Could not locate LinkedIn Headline field inside intro editor.")

            # Dismiss any lingering dialog before editing About
            dismiss_btn = page.locator("dialog button[aria-label='Dismiss'], div[role='dialog'] button[aria-label='Dismiss']").first
            if dismiss_btn.count() > 0 and dismiss_btn.is_visible():
                dismiss_btn.click()
                time.sleep(1.5)

            # Update About section
            if about_text:
                page.goto("https://www.linkedin.com/in/me/", wait_until="domcontentloaded", timeout=25000)
                time.sleep(3)
                edit_about = page.locator("button[aria-label*='Edit about'], a[aria-label*='Edit about']").first
                if edit_about.count() > 0 and edit_about.is_visible(timeout=4000):
                    about_href = edit_about.get_attribute("href")
                    if about_href and about_href.startswith("/"):
                        page.goto(f"https://www.linkedin.com{about_href}", wait_until="domcontentloaded", timeout=25000)
                    elif about_href and about_href.startswith("http"):
                        page.goto(about_href, wait_until="domcontentloaded", timeout=25000)
                    else:
                        edit_about.click()
                    time.sleep(3)
                    about_box = page.locator("div[contenteditable='true'][aria-label='About'], dialog textarea, div[role='dialog'] textarea, textarea").first
                    if about_box.count() > 0 and about_box.is_visible(timeout=4000):
                        about_box.click()
                        page.keyboard.press("Control+A")
                        about_box.fill(about_text[:2600])
                        time.sleep(1)
                        save_btn = page.locator("dialog button:has-text('Save'), div[role='dialog'] button:has-text('Save'), button:has-text('Save')").first
                        if save_btn.is_visible():
                            save_btn.click()
                            time.sleep(3)
                            print("✅ Updated LinkedIn About section.")
                    else:
                        print("⚠️ Could not locate LinkedIn About textarea.")
            return True
        finally:
            browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LinkedIn Profile Updater")
    parser.add_argument("--option", choices=["A", "B", "C", "a", "b", "c"], default="A", help="Headline option from linkedin_profile_optimized.md")
    parser.add_argument("--live", action="store_true", help="Apply updates live to LinkedIn")
    parser.add_argument("--visible", action="store_true", help="Run browser visibly")
    args = parser.parse_args()

    ok = update_linkedin_profile(option=args.option, dry_run=not args.live, headless=not args.visible)
    sys.exit(0 if ok else 1)
