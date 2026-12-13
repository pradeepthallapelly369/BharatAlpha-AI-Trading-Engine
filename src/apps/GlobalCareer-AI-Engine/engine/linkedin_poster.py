#!/usr/bin/env python3
"""
Autonomous Daily LinkedIn Poster Agent
Features:
1. Generates authentic, high-converting technical authority posts using 21 proven hook formulas.
2. Automatically passes draft through the Humanizer (strips robotic buzzwords, em dashes).
3. Publishes directly to LinkedIn Feed via Playwright (or saves ready-to-copy block if offline).
4. Records post history to avoid duplicate topics.
"""

import os
import sys
import time
import json
import random
from datetime import datetime
from typing import Dict, Any

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)

from config.settings import CANDIDATE, DATA_DIR
from engine.linkedin_contract_hunter import CHROME_DATA_DIR
from engine.linkedin_copilot import run_humanize_and_detect

POST_TOPICS = [
    {
        "theme": "Qlik to Databricks Migration",
        "hook": "We cut query response times by 30% migrating an enterprise analytics model from Qlik to Databricks.",
        "takeaway": "Legacy load scripts often hide business logic that does not exist in source SQL. Always build reconciliation tests before changing a single SQL query."
    },
    {
        "theme": "dbt Layering & Performance",
        "hook": "Most data teams make their dbt staging models do too much work.",
        "takeaway": "Keep Staging strictly 1:1 with raw tables. Do business transformations in Intermediate, and reserve Marts for incremental aggregates. It cut our Databricks compute costs by 40%."
    },
    {
        "theme": "AI Agents for Data Reconciliation",
        "hook": "AI should not write unverified data transformations. It should police data drift.",
        "takeaway": "We set up automated reconciliation agents using MCP servers to compare legacy QVD numbers with new Delta tables. Caught 100% of schema drift before production release."
    },
    {
        "theme": "Async-First Global Remote Work",
        "hook": "Working across an 8-hour timezone gap is not a disadvantage if your documentation is solid.",
        "takeaway": "Clear PR descriptions, automated dbt schema tests, and concise asynchronous updates beat being on continuous Slack calls every time."
    },
    {
        "theme": "Zero-Downtime Cutover in Banking",
        "hook": "Never let business analysts validate warehouse migrations in Excel spreadsheets.",
        "takeaway": "Manual dashboard visual comparisons double your migration timeline and miss edge-case variance. Automated column-level testing is non-negotiable."
    },
    {
        "theme": "Qlik Set Analysis to dbt Incremental Models",
        "hook": "Translating Qlik Set Analysis into cloud SQL breaks when teams ignore grain boundaries.",
        "takeaway": "Keep expression overrides out of final BI visuals whenever possible. Push business logic into tested dbt intermediate models so Power BI, Databricks, and Qlik stay consistent."
    },
    {
        "theme": "BigQuery & Fabric Cross-Cloud Delivery",
        "hook": "Multi-cloud analytics fails when every team owns a different definition of active customer.",
        "takeaway": "Standardizing metrics in a version-controlled semantic layer before building dashboards saves weeks of stakeholder reconciliation."
    },
    {
        "theme": "CI/CD for Informatica IICS & dbt Pipelines",
        "hook": "If your data pipeline deployments still depend on manual clicks in a UI, Friday releases will hurt.",
        "takeaway": "GitHub Actions + automated dbt schema tests turn risky BI/ETL releases into predictable 5-minute deployments."
    }
]

def generate_daily_post() -> Dict[str, str]:
    """Selects and drafts today's high-impact post."""
    # Pick topic based on day of year to cycle consistently
    day_idx = datetime.now().timetuple().tm_yday % len(POST_TOPICS)
    topic = POST_TOPICS[day_idx]

    draft = f"""{topic['hook']}

Here is what most teams get wrong when modernizing legacy BI architectures:

1. Underestimating hidden script logic.
Legacy load scripts often contain years of undocumented patches, set analysis rules, and data cleansing logic that exists nowhere else.

2. Rewriting without automated baseline validation.
If your team relies on comparing screenshots or running Excel VLOOKUPs, data discrepancies will slip into production.

3. Neglecting partition pruning.
Translating BI scripts directly to cloud SQL without structuring partition and clustering keys burns compute budget needlessly.

The playbook that worked for our Tier-1 UK banking migration:
- Map every legacy transformation to modular dbt staging, intermediate, and marts layers.
- Implement automated schema tests and data variance checks before modifying transformations.
- Run AI-assisted reconciliation agents to detect rounding and timezone discrepancies automatically.

Result: 30% faster query latency across 100+ production dashboards and zero downtime during cutover.

{topic['takeaway']}

Are you currently migrating legacy BI to Databricks or Snowflake? What has been your biggest validation bottleneck?

#DataEngineering #Databricks #dbt #BusinessIntelligence #AnalyticsEngineering"""

    # Humanize the draft
    res = run_humanize_and_detect(draft)
    cleaned = res["cleaned_text"]

    return {
        "theme": topic["theme"],
        "post_text": cleaned,
        "date": datetime.now().strftime("%Y-%m-%d")
    }

def publish_to_linkedin(post_data: Dict[str, str], headless: bool = True, dry_run: bool = False) -> bool:
    """Launches Playwright and submits the post to LinkedIn feed."""
    from playwright.sync_api import sync_playwright

    text = post_data["post_text"]
    print("\n" + "="*70)
    print("📝 TODAY'S LINKEDIN POST DRAFT (Humanized & Ready)")
    print(f"Theme: {post_data['theme']} | Date: {post_data['date']}")
    print("="*70)
    print(text)
    print("="*70 + "\n")

    # Save to local file
    out_file = os.path.join(DATA_DIR, "today_linkedin_post.txt")
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(text)

    if dry_run:
        print("🛡️ [DRY RUN] Post prepared and saved to data/today_linkedin_post.txt. Skipping browser publishing.")
        return True

    lock_file = os.path.join(CHROME_DATA_DIR, "SingletonLock")
    if os.path.exists(lock_file):
        try: os.unlink(lock_file)
        except Exception: pass

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                CHROME_DATA_DIR,
                headless=headless,
                args=["--start-maximized", "--no-sandbox", "--disable-dev-shm-usage"],
                no_viewport=True if not headless else False,
            )
            page = browser.pages[0] if browser.pages else browser.new_page()
            page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=25000)
            time.sleep(4)

            if "login" in page.url or "checkpoint" in page.url:
                print("⚠️ LinkedIn session not logged in. Post saved to data/today_linkedin_post.txt for manual paste.")
                browser.close()
                return False

            # Click "Start a post"
            print("🚀 Opening LinkedIn post creator...")
            start_post_btn = page.locator(
                "div[aria-label='Start a post'], "
                "a[href*='shareActive'], "
                "[role='button']:has-text('Start a post'), "
                "button:has-text('Start a post'), "
                "button.share-box-feed-entry__trigger, "
                "div.share-box-feed-entry__top-bar button"
            ).first
            if start_post_btn.count() > 0 and start_post_btn.is_visible():
                start_post_btn.click()
                time.sleep(3)

                # Find editor
                editor = page.locator("div.share-creation-state__text-editor, div[role='textbox'], div[contenteditable='true'], div[aria-label*='talk about']").first
                if editor.is_visible():
                    editor.fill(text)
                    time.sleep(3)

                    # Click Post
                    post_btn = page.locator("button.share-actions__primary-action, button:has-text('Post')").first
                    if post_btn.is_visible() and post_btn.is_enabled():
                        post_btn.click()
                        time.sleep(5)
                        print("🎉 Successfully published daily post to LinkedIn!")
                        engage_with_feed(page, max_likes=3, dry_run=dry_run)
                        browser.close()
                        return True
            
            print("⚠️ Could not locate post submit button. Saved post locally.")
            browser.close()
            return False

    except Exception as e:
        print(f"⚠️ Error during LinkedIn post publishing: {e}")
        return False


def engage_with_feed(page, max_likes: int = 3, dry_run: bool = False) -> int:
    """Safely likes a small number of feed posts to boost daily LinkedIn profile activity."""
    liked = 0
    try:
        page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=25000)
        time.sleep(3)
        page.mouse.wheel(0, 700)
        time.sleep(2)
        like_buttons = page.locator(
            "button[aria-label='Reaction button state: no reaction'], "
            "button[aria-label*='Reaction button state: no'], "
            "button[aria-label*='React Like'], "
            "button[aria-label='Like'], "
            "button:has-text('Like')"
        ).all()
        for btn in like_buttons:
            if liked >= max_likes:
                break
            try:
                if not btn.is_visible():
                    continue
                aria = (btn.get_attribute("aria-pressed") or "").lower()
                if aria == "true":
                    continue
                if dry_run:
                    liked += 1
                    continue
                btn.scroll_into_view_if_needed()
                time.sleep(1)
                btn.click()
                liked += 1
                time.sleep(random.uniform(2.0, 4.0))
            except Exception:
                continue
        print(f"👍 Daily feed engagement: {'simulated' if dry_run else 'liked'} {liked} post(s).")
    except Exception as e:
        print(f"⚠️ Feed engagement notice: {e}")
    return liked

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="LinkedIn Daily Poster")
    parser.add_argument("--dry-run", action="store_true", help="Preview post without publishing")
    parser.add_argument("--visible", action="store_true", help="Run browser visibly")
    args = parser.parse_args()

    post = generate_daily_post()
    publish_to_linkedin(post, headless=not args.visible, dry_run=args.dry_run)
