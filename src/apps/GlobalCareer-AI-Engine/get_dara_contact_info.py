#!/usr/bin/env python3
"""Click Dara Madhu's 'Contact info' on her profile (read-only session) and
report emails/phones/websites shown there. Public info she chose to display
on her own profile; nothing is sent."""

import os
import re

CHROME_DATA_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "linkedin_outreach_bot", "chrome_data")
)
PROFILE = "https://www.linkedin.com/in/madhudara/"

def main():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            CHROME_DATA_DIR, headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
            user_agent=("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                        "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"),
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(PROFILE, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(6000)
        try:
            page.get_by_role("link", name=re.compile(r"Contact info", re.I)).first.click(timeout=10000)
            page.wait_for_timeout(3000)
        except Exception as e:
            print("click-failed:", type(e).__name__, str(e)[:160])
        data = page.evaluate("""() => {
          const dlg = document.querySelector('[role=dialog]');
          const root = dlg || document.body;
          const emails = Array.from(root.querySelectorAll("a[href^='mailto:']")).map(a => a.getAttribute('href'));
          const links = Array.from(root.querySelectorAll('a[href]')).map(a => a.href).filter(h => !h.includes('linkedin.com'));
          return {emails, links: links.slice(0,10), text: (root.innerText||'').slice(0,2500)};
        }""")
        print("emails:", data["emails"])
        print("links:", data["links"])
        print("--- dialog text ---")
        print(data["text"][:2500])
        ctx.close()

if __name__ == "__main__":
    main()
