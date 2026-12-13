#!/usr/bin/env python3
"""
Naukri Daily Profile Refresh & Skill-Matched Job Applier
1. Refreshes Naukri profile daily (re-uploads ATS resume & saves Resume Headline)
   so recruiters see "Updated Today" and rank the profile higher in searches.
2. Evaluates Recommended Jobs ("Handpicked for you" & "Preferences") against
   Pradeep Thallapelly's BI & Data Engineering skill profile, applying to
   matching in-portal roles up to a safe daily limit and logging to applications.db.
"""

import os
import re
import sys
import json
import time
import random
import hashlib
import sqlite3
import logging
import argparse
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)

from config.settings import CANDIDATE, DB_PATH, LOGS_DIR
from engine.application_tracker import init_db, add_job, update_status
from connect_naukri import NAUKRI_CHROME_DATA_DIR, _clear_singleton_lock

os.makedirs(LOGS_DIR, exist_ok=True)
logger = logging.getLogger("NaukriDailyActivity")
logger.setLevel(logging.INFO)
if not logger.handlers:
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    fh = logging.FileHandler(os.path.join(LOGS_DIR, "naukri_daily.log"), encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(sh)
    logger.addHandler(fh)

DEFAULT_RESUME_PATH = os.path.join(PROJECT_ROOT, "profile", "Pradeep_Thallapelly_Resume.pdf")
DEFAULT_PROFILE_JSON = os.path.join(PROJECT_ROOT, "profile", "profile.json")

DEFAULT_NAUKRI_HEADLINE = (
    "Senior BI Developer & Data Engineer | 6.4+ Yrs | "
    "Qlik Sense, QlikView, Power BI, Databricks, dbt Core, SQL, PySpark | "
    "Immediate Joiner"
)

SKILL_WEIGHTS: Dict[str, int] = {
    "qlik sense": 25,
    "qliksense": 25,
    "qlikview": 20,
    "qlik": 20,
    "power bi": 20,
    "powerbi": 20,
    "databricks": 20,
    "dbt": 20,
    "sql": 15,
    "pyspark": 15,
    "data engineer": 15,
    "business intelligence": 15,
    "bi": 12,
    "etl": 12,
    "microsoft fabric": 15,
    "bigquery": 12,
    "informatica": 12,
    "nprinting": 15,
    "data modeling": 12,
    "analytics engineer": 15,
    "python": 10,
}

MAX_MIN_EXPERIENCE_YRS = 11.0
MIN_MAX_EXPERIENCE_YRS = 2.0


def human_delay(min_sec: float = 1.5, max_sec: float = 3.5) -> None:
    time.sleep(random.uniform(min_sec, max_sec))


def load_candidate_assets() -> Tuple[Dict[str, Any], str]:
    """Loads profile metadata and verifies the resume PDF path."""
    profile_data: Dict[str, Any] = {}
    if os.path.exists(DEFAULT_PROFILE_JSON):
        with open(DEFAULT_PROFILE_JSON, "r", encoding="utf-8") as f:
            profile_data = json.load(f)
    resume_path = DEFAULT_RESUME_PATH
    if not os.path.exists(resume_path):
        raise FileNotFoundError(f"Resume PDF not found: {resume_path}")
    return profile_data, resume_path


def parse_experience_range(exp_text: str) -> Optional[Tuple[float, float]]:
    """Extracts (min_years, max_years) from Naukri experience strings like '6-10 Yrs'."""
    if not exp_text:
        return None
    m = re.search(r"(\d+(?:\.\d+)?)\s*[-–to]+\s*(\d+(?:\.\d+)?)\s*(?:yrs?|years?)", exp_text.lower())
    if m:
        return float(m.group(1)), float(m.group(2))
    m_single = re.search(r"(\d+(?:\.\d+)?)\+?\s*(?:yrs?|years?)", exp_text.lower())
    if m_single:
        val = float(m_single.group(1))
        return val, val + 3.0
    return None


def score_naukri_job(
    title: str,
    skills_text: str = "",
    snippet: str = "",
    exp_text: str = "",
) -> Tuple[int, List[str], Optional[str]]:
    """
    Scores a Naukri job posting against Pradeep's BI & Data Engineering skills.
    Returns (score, matched_skills, reject_reason).
    """
    exp_range = parse_experience_range(exp_text)
    if exp_range is not None:
        min_exp, max_exp = exp_range
        if min_exp > MAX_MIN_EXPERIENCE_YRS:
            return 0, [], f"Min experience {min_exp:g} yrs exceeds {MAX_MIN_EXPERIENCE_YRS:g} yrs"
        if max_exp < MIN_MAX_EXPERIENCE_YRS:
            return 0, [], f"Max experience {max_exp:g} yrs below {MIN_MAX_EXPERIENCE_YRS:g} yrs"

    combined = f" {title} {skills_text} {snippet} ".lower()
    matched: List[str] = []
    score = 0
    for kw, weight in SKILL_WEIGHTS.items():
        if re.search(rf"\b{re.escape(kw)}\b", combined):
            matched.append(kw)
            score += weight

    # Bonus if title itself is directly BI / Data Engineering
    title_l = title.lower()
    if any(t in title_l for t in ("qlik", "power bi", "bi ", "business intelligence", "data engineer", "databricks", "dbt", "analytics")):
        score += 15

    capped = min(100, score)
    if not matched:
        return capped, [], "No core BI/Data Engineering skill keywords matched"
    return capped, matched, None


def _is_blocked_or_logged_out(page) -> Optional[str]:
    """Detects Naukri login redirects, Akamai blocks, or CAPTCHAs."""
    url = page.url.lower()
    title = (page.title() or "").lower()
    if "access denied" in title:
        return "Akamai Access Denied on Naukri"
    if "nlogin" in url or "/login" in url:
        return "Naukri session not logged in (run ./connect_naukri.sh)"
    try:
        body_snippet = page.inner_text("body")[:1200].lower()
        if "verify you are human" in body_snippet or "captcha" in body_snippet:
            return "CAPTCHA / human verification gate detected"
    except Exception:
        pass
    return None


def _already_recorded_urls() -> set:
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT url, id FROM applications WHERE source LIKE 'Naukri%'")
    seen = set()
    for url, job_id in cur.fetchall():
        if url:
            seen.add(url.strip())
        if job_id:
            seen.add(job_id.strip())
    conn.close()
    return seen


def refresh_naukri_profile(page, resume_path: str, headline: str, dry_run: bool = False) -> Dict[str, Any]:
    """
    Visits /mnjuser/profile, re-uploads the resume PDF and refreshes the Resume Headline
    so Naukri registers 'Updated Today' for recruiter search ranking.
    """
    result = {"resume_refreshed": False, "headline_refreshed": False, "status": "skipped"}
    logger.info("📄 Opening Naukri profile for daily visibility refresh...")
    page.goto("https://www.naukri.com/mnjuser/profile", wait_until="domcontentloaded", timeout=30000)
    human_delay(3.5, 5.5)

    blocker = _is_blocked_or_logged_out(page)
    if blocker:
        logger.warning(f"⚠️ Profile refresh halted: {blocker}")
        result["status"] = blocker
        return result

    # 1. Re-upload Resume PDF
    file_input = page.locator("#attachCV, input[type='file'][id*='attach'], input[type='file']").first
    try:
        if file_input.count() > 0:
            if dry_run:
                logger.info(f"🛡️ [DRY RUN] Located resume file input; would upload {os.path.basename(resume_path)}.")
                result["resume_refreshed"] = True
            else:
                file_input.set_input_files(resume_path)
                human_delay(4.0, 6.0)
                logger.info(f"✅ Re-uploaded resume PDF: {os.path.basename(resume_path)}")
                result["resume_refreshed"] = True
        else:
            logger.warning("⚠️ Could not locate Naukri resume file input (#attachCV).")
    except Exception as e:
        logger.warning(f"⚠️ Resume re-upload failed: {e}")

    # 2. Refresh Resume Headline
    try:
        edit_headline = page.locator(
            "#lazyResumeHead .edit, .resumeHeadline .edit, "
            "div:has(> span:text-is('Resume headline')) .edit, "
            "div:has(> span:text-is('Resume headline')) [class*='edit-icon'], "
            "span[class*='edit-icon']:near(:text('Resume headline')), "
            "span.edit:near(:text('Resume headline'))"
        ).first
        if edit_headline.count() > 0 and edit_headline.is_visible(timeout=4000):
            if dry_run:
                logger.info("🛡️ [DRY RUN] Located Resume Headline edit button; skipping save.")
                result["headline_refreshed"] = True
            else:
                edit_headline.scroll_into_view_if_needed()
                human_delay(0.8, 1.5)
                edit_headline.click()
                human_delay(1.5, 2.5)

                textarea = page.locator("textarea#resumeHeadlineTxt, form textarea").first
                if textarea.count() > 0 and textarea.is_visible(timeout=4000):
                    current_val = (textarea.input_value() or "").strip()
                    target_val = headline[:250].strip()
                    # Ensure Naukri detects a state change if identical
                    if current_val == target_val:
                        target_val = target_val.rstrip(".") if target_val.endswith(".") else f"{target_val}."
                    textarea.fill(target_val[:250])
                    human_delay(1.0, 2.0)

                    save_btn = page.locator("button:has-text('Save'), button[type='submit']:has-text('Save')").first
                    if save_btn.count() > 0 and save_btn.is_visible(timeout=3000):
                        save_btn.click()
                        human_delay(2.5, 4.0)
                        logger.info("✅ Refreshed Naukri Resume Headline.")
                        result["headline_refreshed"] = True
                    else:
                        logger.warning("⚠️ Headline Save button not visible.")
                else:
                    logger.warning("⚠️ Headline textarea did not open.")
        else:
            logger.warning("⚠️ Resume Headline edit trigger not visible.")
    except Exception as e:
        logger.warning(f"⚠️ Headline refresh warning: {e}")

    result["status"] = "ok" if (result["resume_refreshed"] or result["headline_refreshed"]) else "partial"
    return result


def _extract_recommended_cards(page) -> List[Dict[str, Any]]:
    """Extracts visible job card details from /mnjuser/recommendedjobs."""
    cards: List[Dict[str, Any]] = []
    locators = page.locator("article.jobTuple, div.srp-jobtuple-wrapper, div.jobTuple")
    count = locators.count()
    for i in range(count):
        card = locators.nth(i)
        try:
            title_el = card.locator("a.title, a[class*='title']").first
            title = (title_el.inner_text() or "").strip() if title_el.count() > 0 else ""
            if not title:
                continue
            href = (title_el.get_attribute("href") or "").strip()
            if href.startswith("/"):
                href = f"https://www.naukri.com{href}"

            comp_el = card.locator("span.companyWrapper button, .companyInfo .subTitle, a.comp-name, a[class*='comp-name'], span.comp-name").first
            company = (comp_el.inner_text() or "").strip() if comp_el.count() > 0 else "Unknown"

            card_text = (card.inner_text() or "").strip()

            exp_el = card.locator("span.expwdth, span[class*='exp']").first
            exp_text = (exp_el.inner_text() or "").strip() if exp_el.count() > 0 else ""
            if not exp_text:
                m_exp = re.search(r"\b\d+(?:\.\d+)?\s*[-–to]+\s*\d+(?:\.\d+)?\s*(?:yrs?|years?)\b", card_text, re.I)
                if m_exp:
                    exp_text = m_exp.group(0)

            loc_el = card.locator("span.locWdth, span[class*='loc']").first
            location = (loc_el.inner_text() or "").strip() if loc_el.count() > 0 else "India"
            has_checkbox = card.locator("input[type='checkbox'], i.naukicon-checkbox, label.chkbox").count() > 0

            cards.append({
                "index": i,
                "title": title,
                "company": company,
                "url": href,
                "exp_text": exp_text,
                "location": location,
                "card_text": card_text,
                "has_checkbox": has_checkbox,
            })
        except Exception:
            continue
    return cards


def _record_naukri_job(job: Dict[str, Any], score: int, matched: List[str], status: str) -> None:
    raw_id = job.get("url") or f"{job['title']}_{job['company']}"
    digest = hashlib.sha1(raw_id.encode("utf-8")).hexdigest()[:16]
    job_id = f"naukri_{digest}"
    reason = f"Skills: {', '.join(matched)} | Exp: {job.get('exp_text', '')}"
    add_job({
        "id": job_id,
        "title": job["title"],
        "company": job["company"],
        "location": job["location"],
        "region": "India",
        "url": job.get("url", ""),
        "salary": "Not disclosed",
        "currency": "INR",
        "job_type": "Naukri Recommended",
        "match_score": score,
        "eval_reason": reason,
        "status": status,
        "source": "Naukri Recommended",
        "tags": ", ".join(matched),
    })
    if status == "Applied":
        update_status(job_id, "Applied", notes=reason)


def apply_recommended_jobs(
    page,
    limit: int = 12,
    min_score: int = 55,
    dry_run: bool = False,
) -> Dict[str, int]:
    """
    Scans Naukri Recommended Jobs tabs and applies to skill-matched roles in batches of up to 5.
    """
    stats = {"scanned": 0, "matched": 0, "applied": 0, "skipped_seen": 0, "skipped_mismatch": 0}
    seen_urls = _already_recorded_urls()

    logger.info("🎯 Opening Naukri Recommended Jobs...")
    page.goto("https://www.naukri.com/mnjuser/recommendedjobs", wait_until="domcontentloaded", timeout=30000)
    human_delay(4.0, 6.0)

    blocker = _is_blocked_or_logged_out(page)
    if blocker:
        logger.warning(f"⚠️ Recommended jobs halted: {blocker}")
        return stats

    tabs = ["Handpicked for you", "Preferences"]
    for tab_name in tabs:
        if stats["applied"] >= limit:
            break
        try:
            tab_el = page.locator(f"button:has-text('{tab_name}'), div[role='tab']:has-text('{tab_name}'), span:has-text('{tab_name}')").first
            if tab_el.count() > 0 and tab_el.is_visible(timeout=2500):
                tab_el.click()
                human_delay(2.5, 4.0)
        except Exception:
            pass

        for _ in range(3):
            page.mouse.wheel(0, 600)
            human_delay(1.0, 1.8)
        page.mouse.wheel(0, -1800)
        human_delay(1.0, 1.5)

        cards = _extract_recommended_cards(page)
        logger.info(f"📋 Tab '{tab_name}': found {len(cards)} recommended job cards.")

        eligible_indices: List[Tuple[Dict[str, Any], int, List[str]]] = []
        for card in cards:
            stats["scanned"] += 1
            job_key = (card.get("url") or "").strip()
            if job_key and job_key in seen_urls:
                stats["skipped_seen"] += 1
                continue

            score, matched, reject_reason = score_naukri_job(
                title=card["title"],
                skills_text=card["card_text"],
                exp_text=card["exp_text"],
            )
            if reject_reason or score < min_score:
                stats["skipped_mismatch"] += 1
                logger.debug(f"   ⏭️ Skipped '{card['title']}' ({score}%): {reject_reason}")
                continue

            stats["matched"] += 1
            eligible_indices.append((card, score, matched))

        # Apply in Naukri's multi-select batches of up to 5
        card_locators = page.locator("article.jobTuple, div.srp-jobtuple-wrapper, div.jobTuple")
        idx = 0
        while idx < len(eligible_indices) and stats["applied"] < limit:
            remaining = limit - stats["applied"]
            batch = eligible_indices[idx : idx + min(5, remaining)]
            idx += len(batch)

            selected_batch: List[Tuple[Dict[str, Any], int, List[str]]] = []
            for card, score, matched in batch:
                card_loc = card_locators.nth(card["index"])
                chk = card_loc.locator("input[type='checkbox'], i.naukicon-checkbox, label.chkbox").first
                if chk.count() > 0:
                    try:
                        chk.scroll_into_view_if_needed()
                        human_delay(0.5, 1.0)
                        if not dry_run:
                            chk.click(force=True)
                            human_delay(0.6, 1.2)
                        selected_batch.append((card, score, matched))
                        logger.info(
                            f"   ☑️ Selected [{score}%] {card['title']} @ {card['company']} "
                            f"({card['exp_text']} | {', '.join(matched[:5])})"
                        )
                    except Exception as e:
                        logger.debug(f"   ⚠️ Checkbox click error on {card['title']}: {e}")

            if not selected_batch:
                continue

            if dry_run:
                logger.info(f"🛡️ [DRY RUN] Would click multi-apply for {len(selected_batch)} selected job(s).")
                stats["applied"] += len(selected_batch)
                continue

            apply_btn = page.locator("button:has-text('Apply'), button[class*='multi-apply']").first
            if apply_btn.count() > 0 and apply_btn.is_visible(timeout=3000) and apply_btn.is_enabled():
                apply_btn.click()
                human_delay(3.5, 5.5)

                # Dismiss any follow-up chatbot/questionnaire if unfillable, or confirm submission
                for card, score, matched in selected_batch:
                    _record_naukri_job(card, score, matched, status="Applied")
                    if card.get("url"):
                        seen_urls.add(card["url"])
                stats["applied"] += len(selected_batch)
                logger.info(f"✅ Submitted Naukri multi-apply batch of {len(selected_batch)} job(s).")
            else:
                logger.warning("⚠️ Naukri multi-select Apply button not clickable; recording roles as Discovered.")
                for card, score, matched in selected_batch:
                    _record_naukri_job(card, score, matched, status="Discovered")

    return stats


def run_naukri_daily_activity(
    limit: int = 12,
    min_score: int = 55,
    skip_profile: bool = False,
    skip_apply: bool = False,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Runs the full daily Naukri visibility & recommended-job apply workflow."""
    from playwright.sync_api import sync_playwright

    _, resume_path = load_candidate_assets()
    os.makedirs(NAUKRI_CHROME_DATA_DIR, exist_ok=True)
    _clear_singleton_lock(NAUKRI_CHROME_DATA_DIR)

    logger.info("=" * 70)
    logger.info("🚀 NAUKRI DAILY PROFILE & RECOMMENDED JOBS ENGINE")
    logger.info(f"Candidate: {CANDIDATE['name']} | Mode: {'DRY RUN' if dry_run else 'LIVE'} | Limit: {limit}")
    logger.info("=" * 70)

    summary: Dict[str, Any] = {"profile": None, "apply": None}
    with sync_playwright() as p:
        # Naukri blocks HeadlessChrome via Akamai; run visibly on DISPLAY=:0
        browser = p.chromium.launch_persistent_context(
            NAUKRI_CHROME_DATA_DIR,
            headless=False,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-blink-features=AutomationControlled"],
        )
        try:
            page = browser.pages[0] if browser.pages else browser.new_page()
            if not skip_profile:
                summary["profile"] = refresh_naukri_profile(
                    page, resume_path=resume_path, headline=DEFAULT_NAUKRI_HEADLINE, dry_run=dry_run
                )
            if not skip_apply:
                summary["apply"] = apply_recommended_jobs(
                    page, limit=limit, min_score=min_score, dry_run=dry_run
                )
        finally:
            browser.close()

    logger.info(f"🏁 Naukri Daily Run Summary: {json.dumps(summary)}")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Naukri Daily Profile Refresh & Recommended Jobs Applier")
    parser.add_argument("--limit", type=int, default=12, help="Max Naukri recommended jobs to apply per run")
    parser.add_argument("--min-score", type=int, default=55, help="Minimum skill match score (0-100)")
    parser.add_argument("--skip-profile", action="store_true", help="Skip profile/resume refresh")
    parser.add_argument("--skip-apply", action="store_true", help="Skip applying to recommended jobs")
    parser.add_argument("--dry-run", action="store_true", help="Preview actions without saving or submitting")
    args = parser.parse_args()

    run_naukri_daily_activity(
        limit=args.limit,
        min_score=args.min_score,
        skip_profile=args.skip_profile,
        skip_apply=args.skip_apply,
        dry_run=args.dry_run,
    )
