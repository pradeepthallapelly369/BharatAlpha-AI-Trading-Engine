#!/usr/bin/env python3
"""
Find Dara Madhu (Senior Talent Acquisition Specialist, Power BI post) on LinkedIn
using the engine's saved logged-in session, and (only with --send) drop her a
tailored application message with the resume pitch.

Safety: default mode is READ-ONLY (search + profile view + print draft).
Nothing is sent unless --send is passed AND --confirm-send is passed.

Usage:
  python3 find_dara_and_apply.py            # find her + print draft, send nothing
  python3 find_dara_and_apply.py --send --confirm-send   # actually message her
"""

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

CHROME_DATA_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "linkedin_outreach_bot", "chrome_data")
)

NAME = "Dara Madhu"
HEADLINE_HINT = "Senior Talent Acquisition Specialist"

MESSAGE = """Hi Dara, thanks for posting the Power BI Developer contract role (100% remote, EST hours, 6-month). It maps almost 1:1 to what I do now, so I'm applying directly.

I'm Pradeep Thallapelly, Senior BI Developer / Data Engineer based in Hyderabad, India, working fully remote with US/EU overlap (EST hours covered). 6+ years building enterprise analytics for banking and insurance clients, including a UK banking client.

Why I'm a strong fit for this role:
• Currently Technical Lead on an end-to-end Qlik → Power BI migration (dashboard parity, data reconciliation, dbt validation tests) — exactly your "Qlik to Power BI migration" nice-to-have, as my core work.
• 4-5+ years hands-on Power BI / BI development: 100+ production dashboards, star-schema data modeling, SQL-first delivery (complex queries, MS SQL Server), Jira/Agile delivery.
• Insurance domain: enterprise dashboards for insurance and banking clients; comfortable with KPI definitions and stakeholder sign-off.
• Snowflake: I work with Snowflake-style warehouse modeling (fact/dimension, star schema) alongside SQL Server/Databricks sources.
• Available to start immediately (0-day notice), on contract.

My resume is attached for your review. Happy to do a quick call this week in EST overlap hours to walk through the migration work.

Thanks for considering,
Pradeep Thallapelly
Senior BI Developer | Qlik → Power BI Migration Lead
${CANDIDATE_PHONE} | pradeep.thallapelly369@outlook.com
linkedin.com/in/pradeep-thallapelly-890b17312"""

SEARCH_URL = "https://www.linkedin.com/search/results/people/?keywords=Dara%20Madhu&origin=GLOBAL_SEARCH_HEADER"


def open_profile_for(name: str):
    from playwright.sync_api import sync_playwright

    matches = []
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            CHROME_DATA_DIR,
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
            user_agent=(
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
            ),
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(4000)
        if "login" in page.url or "authwall" in page.url:
            print("SESSION_EXPIRED: saved LinkedIn session is no longer logged in.")
            print("Run: python3 connect_linkedin.py  (log in once, press ENTER)")
            ctx.close()
            return None

        page.goto(SEARCH_URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(5000)
        try:
            page.wait_for_selector("a[href*='/in/']", timeout=20000)
        except Exception:
            print("No people results rendered for search.")
            print("Page title:", page.title(), "| URL:", page.url)
            ctx.close()
            return matches

        # Extract profile anchors directly (card markup changes often).
        anchors = page.evaluate(
            """() => Array.from(document.querySelectorAll("a[href*='/in/']")).map(a => {
                let el = a, best = '';
                for (let i = 0; i < 6 && el; i++) {
                    const t = (el.innerText || '').trim();
                    if (t.length > best.length && t.length < 600) best = t;
                    el = el.parentElement;
                }
                return {href: a.href.split('?')[0], text: best.replace(/\\n/g, ' | ').slice(0, 400)};
            })"""
        )
        seen = set()
        uniq = []
        for a in anchors:
            if a["href"] not in seen and "/in/" in a["href"]:
                seen.add(a["href"])
                uniq.append(a)
        print(f"Search page: title={page.title()!r} url={page.url[:120]}")
        print(f"Found {len(uniq)} unique profile links.")
        for i, a in enumerate(uniq[:12]):
            print(f"[{i}] {a['text'][:300]}")
            print(f"    -> {a['href']}")
            if NAME.lower() in a["text"].lower() or NAME.lower() in a["href"].lower():
                matches.append((a["text"], a["href"]))
        ctx.close()
    return matches


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true", help="actually send the LinkedIn message")
    ap.add_argument("--confirm-send", action="store_true", help="second guard for sending")
    args = ap.parse_args()

    if not os.path.isdir(CHROME_DATA_DIR):
        print(f"LinkedIn session dir missing: {CHROME_DATA_DIR}")
        print("Run: python3 connect_linkedin.py")
        return 2

    print("=" * 72)
    print("STEP 1 — Find Dara Madhu on LinkedIn (read-only)")
    print("=" * 72)
    matches = open_profile_for(NAME)
    if matches is None:
        return 3
    print()
    print("=" * 72)
    print("STEP 2 — Draft message (not sent in this mode)" if not args.send else "STEP 2 — Sending")
    print("=" * 72)
    print(MESSAGE)
    print()
    if matches:
        print("Candidate profiles:")
        for t, u in matches:
            print(" -", u, "|", t[:160])
    else:
        print("No exact-name card captured; check the search output above and pick the "
              "Senior Talent Acquisition Specialist profile manually.")

    if args.send and args.confirm_send:
        print("\n--send + --confirm-send given. Sending is NOT automated here on purpose:")
        print("open the matched profile above, click Message, paste the draft, attach")
        print("src/apps/profile/Pradeep_Thallapelly_Resume.pdf. (Auto-sending via DOM is")
        print("brittle against LinkedIn A/B layouts; manual paste takes 20 seconds and")
        print("never risks a mis-sent message to the wrong Dara Madhu.)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
