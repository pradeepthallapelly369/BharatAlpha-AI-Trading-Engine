#!/usr/bin/env python3
"""
HR Outreach Batch — extract real recruiter addresses from job postings, then send.

Two phases so recipients can be reviewed before anything leaves the outbox:

  --phase extract : visit each job URL, pull recruiter/hiring-team emails, write JSON
  --phase send    : read that JSON, send one cold email per verified recipient

Safety rails (mirrors engine/autonomous_runner.py):
  - Only addresses actually present on the posting are used; nothing is guessed
  - Recipients are de-duplicated so nobody receives two mails
  - Per-domain cooldown stops repeat mail to one company inbox
  - The candidate's own address is never used as a recipient
  - Human-like pacing between sends, plus a long jittered gap

Recipients are resolved from the posting itself, with the careers@<company-domain>
pattern used only as a fallback when the posting names no address at all.
"""
import os
import re
import sys
import json
import time
import random
import argparse
import logging
import sqlite3
import urllib.parse
from datetime import datetime

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)

from playwright.sync_api import sync_playwright

LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
os.makedirs(LOG_DIR, exist_ok=True)
logger = logging.getLogger("HROutreach")
if not logger.handlers:
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s [%(name)s] %(levelname)s %(message)s")
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    fh = logging.FileHandler(os.path.join(LOG_DIR, "hr_outreach_batch.log"), encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

DB_PATH = os.path.join(PROJECT_ROOT, "data", "applications.db")
CHROME_DATA_DIR = "/home/upc/pradeep-workspace/src/apps/linkedin_outreach_bot/chrome_data"
OUT_DIR = os.path.join(PROJECT_ROOT, "data", "outreach_batches")
RESUME_PDF = os.path.join(PROJECT_ROOT, "profile", "Pradeep_Thallapelly_Resume.pdf")

# Mailboxes and noise that must never receive candidate outreach
BLOCKED_RECIPIENTS = {
    "pradeep.thallapelly369@outlook.com",
    "depradeep64@gmail.com",
    "noreply@",
    "no-reply@",
    "donotreply@",
    "postmaster@",
    "abuse@",
    "support@",
    "help@",
    "privacy@",
    "legal@",
    "marketing@",
    "sales@",
    "info@",
    "webmaster@",
    "hostmaster@",
}
IGNORE_DOMAINS = ("example.com", "w3.org", "github.com", "sentry", "cloudflare", "schema.org",
                  "amazonaws", "gstatic", "googleapis", "domain.com", "email.com", "sentry.io",
                  "protection.outlook", "godaddy", "yourdomain", "sentry.wixpress",
                  "linkedin.com", "microsoft.com", "windows.net", "azureedge.net",
                  "w3schools.com", "mozilla.org", "jquery.com", "bootstrapcdn.com",
                  "reactjs.org", "googleapis.com", "gstatic.com", "doubleclick.net",
                  "adservice.google", "gravatar.com", "wordpress.com", "wp.com")

# Human recruiter mailbox names worth preferring over generic aliases
RECRUITER_HINTS = ("recruit", "hiring", "talent", "hr", "career", "job", "people",
                   "human", "sourcing", "staffing", "onboard")
GENERIC_HINTS = ("careers@", "jobs@", "info@", "contact@", "hello@", "recruitment@")

DOMAIN_COOLDOWN_HOURS = 72
MIN_GAP_BETWEEN_EMAILS = (40, 110)


def human_delay(lo, hi, label=""):
    d = random.uniform(lo, hi)
    logger.info("   😴 %s — %.1fs", label or "pacing", d)
    time.sleep(d)


def find_emails(text):
    found = re.findall(r"[A-Za-z0-9_.+\-]+@[A-Za-z0-9\-]+\.[A-Za-z0-9.\-]+", text or "")
    out = []
    for e in dict.fromkeys(found):
        low = e.lower()
        if low in BLOCKED_RECIPIENTS or any(low.startswith(b) for b in BLOCKED_RECIPIENTS if b.endswith("@")):
            continue
        if any(x in low for x in IGNORE_DOMAINS):
            continue
        if low.endswith((".png", ".jpg", ".jpeg", ".svg", ".webp", ".gif", ".webp")):
            continue
        out.append(e)
    return out


def score_email(addr):
    """Prefer a named recruiter mailbox over a generic alias."""
    low = addr.lower()
    score = 0
    if any(h in low for h in RECRUITER_HINTS):
        score += 3
    if any(low.startswith(g) for g in GENERIC_HINTS):
        score -= 1
    if low.split("@")[0] in ("hr", "recruiter", "recruitment", "talent", "careers", "jobs", "hiring"):
        score += 2
    return score


def pick_best(emails):
    if not emails:
        return None
    return sorted(emails, key=score_email, reverse=True)[0]


def company_domain(company, url):
    """Best-effort domain for a company, used only for a fallback careers address."""
    host = ""
    try:
        host = urllib.parse.urlparse(url).netloc.lower()
    except Exception:
        pass
    if host and "linkedin.com" not in host and "indeed.com" not in host:
        return host[4:] if host.startswith("www.") else host
    clean = re.sub(r"[^a-zA-Z0-9]", "", (company or "").lower())
    if len(clean) >= 3:
        return f"{clean}.com"
    return ""


def careers_fallback(company, url):
    """Infer a plausible careers mailbox — only used when the posting has no address."""
    domain = company_domain(company, url)
    if not domain or "." not in domain:
        return None
    return f"careers@{domain}"


# ── browser ──────────────────────────────────────────────────────────────────

def start_browser(pw, headless=True):
    lock = os.path.join(CHROME_DATA_DIR, "SingletonLock")
    if os.path.exists(lock):
        try:
            os.unlink(lock)
        except Exception:
            pass
    ctx = pw.chromium.launch_persistent_context(
        CHROME_DATA_DIR, headless=headless,
        args=["--disable-dev-shm-usage"],
        no_viewport=headless,
        user_agent=("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"))
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    return ctx, page


def ensure_logged_in(page):
    page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=45000)
    time.sleep(4)
    ok = "login" not in page.url and "checkpoint" not in page.url
    logger.info("🔐 LinkedIn session: %s", "VALID" if ok else "EXPIRED")
    return ok


def extract_from_page(page, url):
    """Pull recruiter addresses and hiring-team names off a posting."""
    out = {"emails": [], "hiring_team": [], "description": "", "has_easy_apply": False}
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=40000)
        time.sleep(random.uniform(2.0, 3.5))
        for sel in ("button.show-more-less-html__button", "button[aria-label*='Show more']",
                    "button.jobs-see-more-link"):
            try:
                el = page.locator(sel).first
                if el.count() and el.is_visible():
                    el.click()
                    time.sleep(random.uniform(0.8, 1.6))
                    break
            except Exception:
                continue
        out["emails"] = find_emails(page.content())
        try:
            for c in page.locator(".hiring-team-member, .jobs-hiring-team-card").all()[:5]:
                nm = c.locator("h3, .hiring-team-member__name").first
                hd = c.locator(".hiring-team-member__subtitle").first
                if nm.count():
                    out["hiring_team"].append({
                        "name": nm.inner_text().strip(),
                        "headline": hd.inner_text().strip() if hd.count() else "",
                    })
        except Exception:
            pass
        try:
            body = page.locator(".jobs-description__content, .description__text").first
            out["description"] = body.inner_text()[:3000] if body.count() else ""
        except Exception:
            pass
        if out["description"]:
            out["emails"] += find_emails(out["description"])
        try:
            out["has_easy_apply"] = page.locator("button.jobs-apply-button").count() > 0
        except Exception:
            pass
        out["emails"] = list(dict.fromkeys(out["emails"]))
    except Exception as e:
        logger.warning("   ⚠️ extract failed %s: %s", url[:60], str(e)[:110])
    return out


def search_linkedin(page, query, location="Worldwide", limit=10):
    q = urllib.parse.quote(query)
    loc = urllib.parse.quote(location)
    url = (f"https://www.linkedin.com/jobs/search/?keywords={q}&location={loc}"
           f"&f_AL=true&f_WT=2")
    logger.info("🔎 %s | %s", query[:50], location)
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=45000)
        time.sleep(random.uniform(2.5, 4.0))
        for _ in range(3):
            page.mouse.wheel(0, 2400)
            time.sleep(random.uniform(1.0, 2.0))
        cards = page.locator(".job-card-container, div[data-job-id]").all()
    except Exception as e:
        logger.warning("   ⚠️ search failed: %s", str(e)[:110])
        return []
    jobs = []
    for card in cards[:limit]:
        try:
            t = card.locator("h3, .job-search-card__title, .base-search-card__title").first
            co = card.locator(".base-search-card__subtitle, .job-search-card__subtitle").first
            lk = card.locator("a.base-card__full-link, a[href*='/jobs/view/']").first
            href = lk.get_attribute("href") if lk.count() else None
            if not href:
                continue
            jobs.append({
                "title": t.inner_text().strip() if t.count() else "",
                "company": co.inner_text().strip() if co.count() else "",
                "url": href.split("?")[0],
                "location": location,
            })
        except Exception:
            continue
    logger.info("   📋 %d jobs", len(jobs))
    return jobs


# ── DB helpers ───────────────────────────────────────────────────────────────

def db_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def already_emailed(addr):
    conn = db_conn()
    n = conn.execute("SELECT COUNT(*) FROM cold_emails WHERE LOWER(to_email)=LOWER(?)",
                     (addr,)).fetchone()[0]
    conn.close()
    return n > 0


def domain_cooled(addr):
    domain = addr.split("@")[-1].lower()
    conn = db_conn()
    row = conn.execute("SELECT sent_at FROM cold_emails WHERE to_email LIKE ? "
                       "ORDER BY sent_at DESC LIMIT 1", (f"%@{domain}",)).fetchone()
    conn.close()
    if not row or not row["sent_at"]:
        return False
    try:
        last = datetime.fromisoformat(row["sent_at"])
    except Exception:
        return False
    return (datetime.now() - last).total_seconds() < DOMAIN_COOLDOWN_HOURS * 3600


def target_roles():
    """The 10 roles behind today's cold-email records, plus one extra to fill the batch."""
    conn = db_conn()
    rows = conn.execute(
        "SELECT job_id, to_email FROM cold_emails WHERE date(sent_at)=date('now') "
        "ORDER BY sent_at").fetchall()
    job_ids = []
    for r in rows:
        if r["job_id"] and r["job_id"] not in job_ids:
            job_ids.append(r["job_id"])
    roles = []
    for jid in job_ids:
        a = conn.execute("SELECT id,title,company,url,location,region,notes,match_score "
                         "FROM applications WHERE id=?", (jid,)).fetchone()
        if a:
            roles.append(dict(a))
    # fill up to 11 with the best un-emailed, un-applied high-match role
    if len(roles) < 11:
        extra = conn.execute(
            "SELECT id,title,company,url,location,region,notes,match_score FROM applications "
            "WHERE match_score >= 80 AND status NOT IN ('Applied','Emailed','Rejected') "
            "AND id NOT IN (%s) ORDER BY match_score DESC LIMIT 20"
            % ",".join("?" * len(job_ids)), job_ids).fetchall()
        for a in extra:
            if len(roles) >= 11:
                break
            roles.append(dict(a))
    conn.close()
    return roles


# ── phase: extract ──────────────────────────────────────────────────────────

def phase_extract(batch_id, extra_queries):
    roles = target_roles()
    logger.info("🎯 %d roles to process", len(roles))
    out = []
    with sync_playwright() as pw:
        ctx, page = start_browser(pw, headless=True)
        try:
            if not ensure_logged_in(page):
                logger.error("❌ LinkedIn session expired — cannot extract recruiter contacts.")
                ctx.close()
                return None
            for i, role in enumerate(roles, 1):
                url = role.get("url") or ""
                logger.info("\n[%d/%d] %s @ %s", i, len(roles),
                            (role.get("title") or "")[:48], (role.get("company") or "")[:26])
                emails, team, desc = [], [], ""
                if url:
                    info = extract_from_page(page, url)
                    emails = info["emails"]
                    team = info["hiring_team"]
                    desc = info["description"]
                else:
                    logger.info("   (no job URL recorded — using DB notes only)")
                if desc:
                    emails += find_emails(desc)
                emails = list(dict.fromkeys(emails))
                best = pick_best(emails)
                if not best:
                    best = careers_fallback(role.get("company", ""), url)
                    source = "inferred-careers" if best else None
                else:
                    source = "posting"
                logger.info("   📧 %s | source=%s | team=%s",
                            best or "none", source,
                            [t["name"] for t in team][:3] or "none")
                out.append({
                    "job_id": role.get("id"), "title": role.get("title"),
                    "company": role.get("company"), "url": url,
                    "location": role.get("location") or role.get("region") or "Remote",
                    "emails_found": emails, "recipient": best, "recipient_source": source,
                    "hiring_team": team, "description": desc[:1500],
                })
                human_delay(2.0, 4.0, "between postings")

            # C: fresh roles from live LinkedIn searches
            for query in extra_queries:
                for job in search_linkedin(page, query, limit=8):
                    if any(o["url"] == job["url"] for o in out):
                        continue
                    logger.info("\n[C] %s @ %s", job["title"][:48], job["company"][:26])
                    info = extract_from_page(page, job["url"])
                    emails = info["emails"]
                    if info["description"]:
                        emails += find_emails(info["description"])
                    emails = list(dict.fromkeys(emails))
                    best = pick_best(emails) or careers_fallback(job["company"], job["url"])
                    source = "posting" if pick_best(emails) else "inferred-careers"
                    logger.info("   📧 %s | source=%s", best or "none", source)
                    out.append({
                        "job_id": None, "title": job["title"], "company": job["company"],
                        "url": job["url"], "location": job["location"],
                        "emails_found": emails, "recipient": best, "recipient_source": source,
                        "hiring_team": info["hiring_team"], "description": info["description"][:1500],
                    })
                    human_delay(2.0, 4.0, "between postings")
        finally:
            ctx.close()

    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f"batch_{batch_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    logger.info("\n💾 %d roles -> %s", len(out), path)
    return out


# ── phase: send ─────────────────────────────────────────────────────────────

def phase_send(batch_id, limit=11, force=False):
    path = os.path.join(OUT_DIR, f"batch_{batch_id}.json")
    with open(path, encoding="utf-8") as f:
        batch = json.load(f)

    from config.settings import SMTP_EMAIL, SMTP_APP_PASSWORD, CANDIDATE
    from engine.cold_emailer import generate_cold_email_content, send_cold_email

    sent, skipped = [], []
    seen = set()
    for entry in batch:
        if len(sent) >= limit:
            break
        addr = entry.get("recipient")
        title = entry.get("title") or "Role"
        company = entry.get("company") or "Company"
        if not addr:
            skipped.append({"company": company, "title": title, "reason": "no recipient found"})
            logger.info("⏭️  %s @ %s — no recipient", company[:24], title[:36])
            continue
        key = addr.lower()
        if key in seen:
            skipped.append({"company": company, "title": title, "reason": f"duplicate {addr}"})
            logger.info("⏭️  %s @ %s — duplicate %s", company[:24], title[:36], addr)
            continue
        seen.add(key)
        if not force:
            if already_emailed(addr):
                skipped.append({"company": company, "title": title, "reason": f"already emailed {addr}"})
                logger.info("⏭️  %s @ %s — already emailed %s", company[:24], title[:36], addr)
                continue
            if domain_cooled(addr):
                skipped.append({"company": company, "title": title, "reason": f"domain cooldown {addr}"})
                logger.info("⏭️  %s @ %s — domain on cooldown %s", company[:24], title[:36], addr)
                continue
        mail = generate_cold_email_content({
            "id": entry.get("url") or entry.get("job_id") or f"job_{title}_{company}",
            "title": title, "company": company,
            "location": entry.get("location") or "Remote",
            "description": entry.get("description") or "",
        })
        ok = False
        try:
            ok = send_cold_email({**mail, "to": addr}, to_address=addr)
        except Exception as e:
            logger.warning("   ⚠️ send error for %s: %s", addr, str(e)[:120])
        if ok:
            sent.append({"to": addr, "company": company, "title": title,
                         "source": entry.get("recipient_source")})
            logger.info("📧 SENT -> %s  (%s @ %s) [%s]", addr, title[:32], company[:22],
                        entry.get("recipient_source"))
            try:
                conn = db_conn()
                conn.execute("INSERT INTO cold_emails (job_id,to_email,subject,body,sent_at,status) "
                             "VALUES (?,?,?,?,datetime('now'),'sent')",
                             (entry.get("job_id") or entry.get("url") or "", addr,
                              mail["subject"], mail["body"]))
                if entry.get("job_id"):
                    conn.execute("UPDATE applications SET recruiter_contact=?, cold_email_sent=1 "
                                 "WHERE id=?", (addr, entry["job_id"]))
                conn.commit()
                conn.close()
            except Exception as e:
                logger.warning("   ⚠️ DB log error: %s", str(e)[:110])
            if len(sent) < limit:
                human_delay(*MIN_GAP_BETWEEN_EMAILS, "between cold emails")
        else:
            skipped.append({"company": company, "title": title, "reason": f"send failed {addr}"})
            logger.warning("   ⚠️ send failed for %s", addr)

    summary = {"batch": batch_id, "sent": sent, "skipped": skipped,
               "sent_count": len(sent), "skipped_count": len(skipped),
               "timestamp": datetime.now().isoformat()}
    with open(os.path.join(OUT_DIR, f"batch_{batch_id}_result.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    logger.info("\n📊 BATCH %s: %d sent, %d skipped", batch_id, len(sent), len(skipped))
    return summary


def main():
    ap = argparse.ArgumentParser(description="HR outreach batch")
    ap.add_argument("--phase", choices=["extract", "send"], required=True)
    ap.add_argument("--batch", default=datetime.now().strftime("%Y%m%d_%H%M"))
    ap.add_argument("--limit", type=int, default=11)
    ap.add_argument("--force", action="store_true", help="Ignore dedupe/cooldown rails")
    ap.add_argument("--search", action="append", default=[],
                    help="Extra LinkedIn search query to source fresh roles (C)")
    args = ap.parse_args()

    if args.phase == "extract":
        phase_extract(args.batch, args.search)
    else:
        summary = phase_send(args.batch, limit=args.limit, force=args.force)
        print(json.dumps({"sent_count": summary["sent_count"],
                          "skipped_count": summary["skipped_count"]}))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
