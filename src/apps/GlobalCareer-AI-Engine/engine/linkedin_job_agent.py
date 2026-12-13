#!/usr/bin/env python3
"""
LinkedIn Job Agent — search, extract HR contact, prepare application, apply.

Runs against the authenticated LinkedIn session in chrome_data.
Modes:
  --mode scout     : search jobs + extract HR/hiring-team info (read-only)
  --mode apply     : Easy Apply with resume upload + tailored answers
  --live           : actually click Submit (default is dry-run, fills + stops at submit)

Safety pacing: random human-like delays between every action, one job at a time.
"""
import os
import re
import sys
import json
import time
import random
import argparse
import logging
from datetime import datetime

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)

from playwright.sync_api import sync_playwright

LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
os.makedirs(LOG_DIR, exist_ok=True)
logger = logging.getLogger("LinkedInJobAgent")
if not logger.handlers:
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s [%(name)s] %(levelname)s %(message)s")
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    fh = logging.FileHandler(os.path.join(LOG_DIR, "linkedin_job_agent.log"), encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(sh)
    logger.addHandler(fh)

CHROME_DATA_DIR = "/home/upc/.config/chrome-automation"
RESUME_PDF = os.path.join(PROJECT_ROOT, "profile", "Pradeep_Thallapelly_Resume.pdf")
OUT_DIR = os.path.join(PROJECT_ROOT, "applications", "1CR_PLUS_HUNT", "linkedin_agents")

IGNORE_DOMAINS = ("example.com", "w3.org", "github.com", "sentry", "cloudflare",
                  "schema.org", "amazonaws", "gstatic", "googleapis", "domain.com",
                  "email.com", "sentry.io", "protection.outlook", "godaddy", "yourdomain")


def human_delay(lo=1.8, hi=4.5, label=""):
    d = random.uniform(lo, hi)
    logger.info("   😴 %s — waiting %.1fs", label or "human pacing", d)
    time.sleep(d)


def find_emails(text):
    found = re.findall(r"[A-Za-z0-9_.+\-]+@[A-Za-z0-9\-]+\.[A-Za-z0-9.\-]+", text or "")
    return [e for e in dict.fromkeys(found)
            if not any(x in e.lower() for x in IGNORE_DOMAINS)
            and not e.lower().endswith((".png", ".jpg", ".svg", ".webp"))]


def start(pw, headless=False):
    lock = os.path.join(CHROME_DATA_DIR, "SingletonLock")
    if os.path.exists(lock):
        try:
            os.unlink(lock)
        except Exception:
            pass
    ctx = pw.chromium.launch_persistent_context(
        CHROME_DATA_DIR,
        headless=headless,
        args=["--disable-dev-shm-usage", "--start-maximized"],
        no_viewport=not headless,
        user_agent=("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"),
    )
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    return ctx, page


def ensure_logged_in(page):
    page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=40000)
    time.sleep(3)
    ok = "login" not in page.url and "checkpoint" not in page.url
    logger.info("🔐 LinkedIn logged in: %s (%s)", ok, page.url[:60])
    return ok


def search_jobs(page, query, location="Worldwide", easy_apply_only=True, limit=15):
    import urllib.parse
    q = urllib.parse.quote(query)
    loc = urllib.parse.quote(location)
    url = f"https://www.linkedin.com/jobs/search/?keywords={q}&location={loc}"
    if easy_apply_only:
        url += "&f_AL=true"
    url += "&f_WT=2"
    logger.info("🔎 Searching: %s", url[:110])
    page.goto(url, wait_until="domcontentloaded", timeout=45000)
    human_delay(3, 5, "search page load")
    for _ in range(3):
        try:
            page.mouse.wheel(0, 2200)
            human_delay(1.2, 2.4, "scroll")
        except Exception:
            break
    cards = page.locator(".job-card-container, div[data-job-id]").all()
    out = []
    for card in cards[:limit]:
        try:
            title = card.locator("h3, .job-search-card__title, .base-search-card__title").first
            company = card.locator(".base-search-card__subtitle, .job-search-card__subtitle").first
            link = card.locator("a.base-card__full-link, a[href*='/jobs/view/']").first
            href = link.get_attribute("href") if link.count() else None
            out.append({
                "title": title.inner_text().strip() if title.count() else "",
                "company": company.inner_text().strip() if company.count() else "",
                "url": href.split("?")[0] if href else "",
            })
        except Exception:
            continue
    logger.info("📋 %d job cards parsed", len(out))
    return out


def extract_hiring_team(page, job_url):
    """Open a job page and pull hiring-team / recruiter details."""
    data = {"emails": [], "hiring_team": [], "description_text": ""}
    try:
        page.goto(job_url, wait_until="domcontentloaded", timeout=40000)
        human_delay(2.5, 4.5, "job page load")

        # Expand "Show more" so full description (incl. contact block) renders
        for sel in ("button.show-more-less-html__button", "button[aria-label*='Show more']",
                    "button.jobs-see-more-link"):
            try:
                el = page.locator(sel).first
                if el.count() and el.is_visible():
                    el.click()
                    human_delay(1, 2, "expand description")
                    break
            except Exception:
                continue

        html = page.content()
        data["emails"] = find_emails(html)

        # Hiring team section (LinkedIn shows posted-by people for some roles)
        try:
            cards = page.locator(".hiring-team-member, .jobs-hiring-team-card").all()
            for c in cards[:5]:
                nm = c.locator("h3, .hiring-team-member__name").first
                hd = c.locator(".hiring-team-member__subtitle, .hiring-team-member__title").first
                if nm.count():
                    data["hiring_team"].append({
                        "name": nm.inner_text().strip(),
                        "headline": hd.inner_text().strip() if hd.count() else "",
                    })
        except Exception:
            pass

        try:
            body = page.locator(".jobs-description__content, .description__text").first
            data["description_text"] = body.inner_text()[:4000] if body.count() else ""
        except Exception:
            pass

        # Contact section sometimes holds "Apply on company website" + email
        try:
            contact = page.locator(".jobs-contact-info, .contact-info").first
            if contact.count():
                data["emails"] += find_emails(contact.inner_text())
        except Exception:
            pass
        data["emails"] = list(dict.fromkeys(data["emails"]))
    except Exception as e:
        logger.warning("   ⚠️ extract failed for %s: %s", job_url[:60], e)
    return data


def easy_apply(page, job_url, live=False, resume_path=RESUME_PDF):
    """Open Easy Apply modal, upload resume, answer questions. Submit only if live."""
    result = {"status": "skipped", "steps": [], "questions": []}
    try:
        page.goto(job_url, wait_until="domcontentloaded", timeout=40000)
        human_delay(2.5, 4.5, "job page load")

        apply_btn = page.locator("button.jobs-apply-button, a.jobs-apply-button").first
        if not apply_btn.count() or not apply_btn.is_visible():
            result["status"] = "no-easy-apply"
            return result
        apply_btn.click()
        human_delay(2.5, 4, "open modal")

        modal = page.locator(".jobs-easy-apply-modal, div[role='dialog']").first
        if not modal.count() or not modal.is_visible():
            result["status"] = "modal-not-open"
            return result

        for step in range(8):
            human_delay(1.5, 3, "modal step")

            # Resume upload
            try:
                file_input = modal.locator("input[type='file']").first
                if file_input.count() and os.path.exists(resume_path):
                    file_input.set_input_files(resume_path)
                    logger.info("   📎 Resume uploaded")
                    result["steps"].append("resume_uploaded")
                    human_delay(1.5, 2.5, "resume upload")
            except Exception:
                pass

            # Answer visible text questions with sensible defaults
            try:
                fields = modal.locator("input[type='text'], input[type='number'], textarea").all()
                for f in fields[:12]:
                    if not f.count() or not f.is_visible():
                        continue
                    label = f.get_attribute("aria-label") or f.get_attribute("placeholder") or ""
                    val = f.input_value()
                    if val:
                        continue
                    low = label.lower()
                    if "phone" in low:
                        f.fill(os.environ.get("CANDIDATE_PHONE", ""))
                    elif "year" in low and "experience" in low:
                        f.fill("6")
                    elif "email" in low:
                        f.fill("pradeep.thallapelly369@outlook.com")
                    elif "name" in low:
                        f.fill("Pradeep Thallapelly")
                    elif "linkedin" in low:
                        f.fill("https://linkedin.com/in/pradeep-thallapelly-890b17312")
                    elif "location" in low or "city" in low:
                        f.fill("Hyderabad, India")
                    elif "current" in low and "employer" in low:
                        f.fill("IFINGlobal Group")
                    else:
                        continue
                    result["questions"].append({"label": label, "answered": f.input_value()})
                    human_delay(0.6, 1.4, "answer question")
            except Exception:
                pass

            submit = modal.locator("button:has-text('Submit application')").first
            review = modal.locator("button:has-text('Review')").first
            nextb = modal.locator("button:has-text('Next'), button:has-text('Continue')").first

            if submit.count() and submit.is_visible():
                if live:
                    submit.click()
                    human_delay(3, 5, "submit")
                    result["status"] = "submitted"
                    logger.info("   🎉 SUBMITTED")
                else:
                    result["status"] = "dry-run-ready-at-submit"
                    logger.info("   🛡️ [DRY-RUN] At submit screen — not clicking (use --live to submit)")
                break
            if review.count() and review.is_visible():
                review.click()
                human_delay(2, 3, "review")
                continue
            if nextb.count() and nextb.is_visible():
                nextb.click()
                human_delay(2, 3, "next")
                continue
            result["status"] = "stuck"
            break
    except Exception as e:
        logger.warning("   ⚠️ easy apply error: %s", e)
        result["status"] = f"error: {e}"
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["scout", "apply"], default="scout")
    ap.add_argument("--query", default="Data Migration Engineer Qlik Databricks remote visa sponsorship")
    ap.add_argument("--location", default="Worldwide")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--headless", action="store_true")
    ap.add_argument("--live", action="store_true", help="ACTUALLY SUBMIT applications")
    ap.add_argument("--send-emails", action="store_true", help="Send cold email to verified extracted addresses")
    args = ap.parse_args()

    os.makedirs(OUT_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    logger.info("=" * 72)
    logger.info("🔗 LINKEDIN JOB AGENT — mode=%s live=%s query=%s limit=%d",
                args.mode, args.live, args.query[:50], args.limit)
    logger.info("=" * 72)

    with sync_playwright() as pw:
        ctx, page = start(pw, headless=args.headless)
        try:
            if not ensure_logged_in(page):
                logger.error("❌ Not logged in — run ./connect_linkedin.sh first")
                return

            jobs = search_jobs(page, args.query, args.location, True, args.limit)
            results = []

            for i, job in enumerate(jobs, 1):
                if not job["url"]:
                    continue
                logger.info("\n[%d/%d] %s @ %s", i, len(jobs), job["title"][:50], job["company"][:30])
                info = extract_hiring_team(page, job["url"])
                logger.info("   📧 emails: %s", info["emails"][:3] or "none")
                if info["hiring_team"]:
                    logger.info("   👥 hiring team: %s",
                                [(h["name"], h["headline"][:30]) for h in info["hiring_team"][:3]])

                entry = dict(job)
                entry.update({"emails": info["emails"], "hiring_team": info["hiring_team"],
                              "description": info["description_text"][:1500]})

                if args.mode == "apply":
                    res = easy_apply(page, job["url"], live=args.live)
                    entry["apply_result"] = res
                    logger.info("   → apply: %s", res["status"])
                    if args.live and res["status"] == "submitted":
                        human_delay(180, 420, "post-submit cooldown (avoid burst pattern)")

                results.append(entry)
                human_delay(2, 4.5, "between jobs")

            out_file = os.path.join(OUT_DIR, f"linkedin_{args.mode}_{stamp}.json")
            with open(out_file, "w", encoding="utf-8") as f:
                json.dump(results, f, indent=2)
            logger.info("\n💾 Saved %d results -> %s", len(results), out_file)

            with_email = [r for r in results if r.get("emails")]
            logger.info("📧 %d/%d roles have extracted recruiter emails", len(with_email), len(results))
            for r in with_email:
                logger.info("   %s | %s | %s", r["company"][:24], r["title"][:40], r["emails"][:2])
        finally:
            ctx.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
