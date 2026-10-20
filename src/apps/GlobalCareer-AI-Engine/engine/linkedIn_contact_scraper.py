"""Scrape recruiter/contact emails from LinkedIn job pages using your live chrome_data session.
Only runs in dry-run or with explicit --live approval. Uses Playwright (verified installed)."""
import os, sys, time, logging
sys.path.insert(0, os.path.dirname(__file__))
from playwright.sync_api import sync_playwright
logger = logging.getLogger("LI_scraper")
CHROME_DATA_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "linkedin_outreach_bot", "chrome_data"))

def scrape_job_page_email(url: str, dry_run: bool = True) -> str:
    if dry_run:
        logger.info("DRY: would visit %s (no scrape executed)", url[:70])
        return ""
    try:
        with sync_playwright() as p:
            ctx = p.chromium.launch_persistent_context(CHROME_DATA_DIR, headless=True,
                args=["--no-sandbox","--disable-dev-shm-usage"])
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            # Look for email-like text near apply/contact sections
            frozen = page.content()
            import re
            matches = set(re.findall(r"[\w.+\-]+@[\w\-]+\.[\w.\-]+", frozen))
            matches = {m for m in matches if not any(x in m.lower() for x in ["example.com","w3.org","github.com","sentry","cloudflare"])}
            ctx.close()
            return ",".join(sorted(matches)[:3])
    except Exception as e:
        logger.warning("Scrape failed for %s: %s", url[:50], e)
        return ""
