#!/usr/bin/env python3
"""Open the three candidate Dara Madhu profile URLs read-only; report which one
is the Senior Talent Acquisition Specialist in Parlin, NJ, whether a Message
button exists, and employer info visible on the profile."""

import os

CHROME_DATA_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "linkedin_outreach_bot", "chrome_data")
)
URLS = [
    "https://www.linkedin.com/in/madhudara/",
    "https://www.linkedin.com/in/madhu-dara-695b71116/",
    "https://www.linkedin.com/in/dava-madhu-1666b3325/",
]

JS = """() => {
  const t = document.body.innerText || '';
  const btns = Array.from(document.querySelectorAll('button, a')).map(b => (b.innerText||'').trim()).filter(x => x);
  return {
    title: document.title,
    url: location.href.split('?')[0],
    messageButtons: btns.filter(x => /message/i.test(x)).slice(0,5),
    connectButtons: btns.filter(x => /connect|follow|pending/i.test(x)).slice(0,5),
    has732: t.includes('732-835-2263'),
    snippet: t.slice(0, 2500)
  };
}"""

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
        for u in URLS:
            print("=" * 78)
            print("TRY:", u)
            try:
                page.goto(u, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(6000)
                d = page.evaluate(JS)
            except Exception as e:
                print("ERR", type(e).__name__, str(e)[:200])
                continue
            print("landed:", d["url"], "| title:", d["title"])
            print("has732:", d["has732"], "| messageButtons:", d["messageButtons"], "| connect:", d["connectButtons"])
            sn = d["snippet"].replace("\n", " | ")
            print("snippet:", sn[:1400])
            # Top hits win: talent headline + phone + message button
            if d["has732"] and d["messageButtons"]:
                print(">>> MATCH: this is her profile and she is messageable.")
        ctx.close()

if __name__ == "__main__":
    main()
