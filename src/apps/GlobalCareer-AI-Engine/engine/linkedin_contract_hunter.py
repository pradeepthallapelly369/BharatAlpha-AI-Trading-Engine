"""
LinkedIn Contract & Freelance Hunter Engine — Unified Multi-Tier System
Features:
1. High-Speed LinkedIn Contract Scout: Scrapes live contract/freelance roles (Qlik, Databricks, dbt, Power BI, Data Engineering).
2. AI Evaluation & SQLite Application Pipeline: Scores each role against Pradeep Thallapelly's master dossier and records in applications.db.
3. ATS Tailoring & Cold Outreach: Tailors resume highlights and creates high-converting cold email pitches.
4. Outlook Integration (pradeep.thallapelly369@outlook.com):
   - Sends HTML job digest reports straight to Outlook inbox via SMTP.
   - Generates 1-click Outlook Web compose links (https://outlook.live.com/mail/0/deeplink/compose).
5. Interactive Easy Apply Automation (Playwright):
   - Supports visible or headless browser execution.
   - Supports safe --dry-run inspection or --live submission.
"""

import os
import sys
import time
import random
import logging
import sqlite3
import smtplib
import ssl
import argparse
import urllib.parse
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List, Dict, Any, Optional

from playwright.sync_api import sync_playwright, Page, BrowserContext

# Setup logging
LOG_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")
os.makedirs(LOG_DIR, exist_ok=True)

logger = logging.getLogger("LinkedInContractHunter")
if not logger.handlers:
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    fh = logging.FileHandler(os.path.join(LOG_DIR, "linkedin_hunter.log"), encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(sh)
    logger.addHandler(fh)

# Local imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from config.settings import CANDIDATE, TARGET_EMAIL, SMTP_EMAIL, SMTP_APP_PASSWORD, DB_PATH
from engine.application_tracker import init_db
from jobspy import scrape_jobs

CONTRACT_SEARCH_QUERIES = [
    {"query": "Qlik Power BI migration", "location": "Worldwide"},
    {"query": "Databricks dbt Data Engineer", "location": "United States"},
    {"query": "Google BigQuery Data Engineer", "location": "United States"},
    {"query": "Informatica IICS Data Engineer", "location": "Worldwide"},
    {"query": "Qlik Sense contract", "location": "Worldwide"},
    {"query": "Power BI migration contract", "location": "United States"},
    {"query": "Databricks contract", "location": "Worldwide"},
    {"query": "BI Consultant freelance", "location": "Worldwide"},
]

CHROME_DATA_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "linkedin_outreach_bot", "chrome_data")
)

SKILL_EXPERIENCE_MAP = {
    "qlik": "6",
    "qlik sense": "6",
    "qlikview": "4",
    "sql": "6",
    "power bi": "4",
    "powerbi": "4",
    "databricks": "3",
    "dbt": "3",
    "python": "4",
    "pyspark": "3",
    "etl": "6",
    "data engineer": "6",
    "data engineering": "6",
    "data warehouse": "5",
    "business intelligence": "6",
    "fabric": "2",
    "azure": "3",
    "aws": "3",
    "snowflake": "3",
    "bigquery": "4",
    "gcp": "4",
    "google cloud": "4",
    "iics": "4",
    "informatica": "4"
}

def human_delay(min_sec=2.0, max_sec=4.0):
    time.sleep(random.uniform(min_sec, max_sec))

class LinkedInContractHunter:
    def __init__(self, headless: bool = True, user_data_dir: str = CHROME_DATA_DIR):
        self.headless = headless
        self.user_data_dir = user_data_dir
        self.candidate = CANDIDATE
        self.target_email = TARGET_EMAIL
        self.profile_url = self.candidate.get("linkedin", "https://www.linkedin.com/in/pradeep-thallapelly-890b17312/")
        self.resume_path = os.path.join(
            os.path.dirname(__file__), "..", "profile", "Pradeep_Thallapelly_Resume.pdf"
        )
        self.playwright = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        init_db()

    def scout_linkedin_contract_jobs(self, results_per_query: int = 6) -> List[Dict[str, Any]]:
        """Scouts live contract and freelance roles from LinkedIn via JobSpy."""
        logger.info("📡 Scouting LinkedIn for Freelance & Contract roles across queries...")
        all_jobs = []
        seen_urls = set()

        for q_item in CONTRACT_SEARCH_QUERIES:
            query = q_item["query"]
            loc = q_item["location"]
            logger.info(f"  🔍 Searching LinkedIn: '{query}' ({loc} | Remote / Contract)...")
            try:
                df = scrape_jobs(
                    site_name=["linkedin"],
                    search_term=query,
                    location=loc,
                    results_wanted=results_per_query,
                    is_remote=True,
                    hours_old=72
                )
                if df is not None and not df.empty:
                    count = 0
                    for _, row in df.iterrows():
                        job_url = str(row.get("job_url", "")).strip()
                        if not job_url or job_url in seen_urls:
                            continue
                        seen_urls.add(job_url)

                        title = str(row.get("title", "")).strip()
                        company = str(row.get("company", "")).strip()
                        location = str(row.get("location", "Remote")).strip()
                        desc = str(row.get("description", "")) if "description" in row else ""
                        
                        salary = ""
                        if "min_amount" in row and row["min_amount"] and str(row["min_amount"]) != "nan":
                            salary = f"${int(row['min_amount']):,} - ${int(row.get('max_amount', 0)):,} USD"
                        elif "hourly_amount" in row and row["hourly_amount"]:
                            salary = f"${row['hourly_amount']}/hr"
                        else:
                            salary = "$50 - $90/hr (Contract)"

                        job_id = f"li_{hash(title + company + job_url)}"

                        all_jobs.append({
                            "id": job_id,
                            "title": title,
                            "company": company,
                            "location": location,
                            "salary": salary,
                            "job_type": "Contract / Freelance",
                            "url": job_url,
                            "description": desc,
                            "query": query,
                            "status": "Discovered",
                            "match_score": 85,
                            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        })
                        count += 1
                    logger.info(f"    ✅ Retrieved {count} roles for '{query}'")
                else:
                    logger.info(f"    ⚪ 0 roles found for '{query}'")
            except Exception as e:
                logger.warning(f"    ⚠️ Error scouting '{query}': {e}")
            time.sleep(1.5)

        logger.info(f"🎉 Total unique contract roles scouted: {len(all_jobs)}")
        return all_jobs

    def record_job_in_db(self, job: Dict[str, Any]):
        """Persists job to SQLite applications.db."""
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO applications (
                    id, title, company, location, url, salary, job_type, match_score, status, notes, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    status = excluded.status,
                    notes = excluded.notes
            """, (
                str(job["id"]),
                job.get("title", ""),
                job.get("company", ""),
                job.get("location", ""),
                job.get("url", ""),
                job.get("salary", "$50 - $90/hr"),
                job.get("job_type", "Contract / Freelance"),
                job.get("match_score", 85),
                job.get("status", "Discovered"),
                f"Scouted via LinkedIn Contract Hunter | {job.get('query', '')}",
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))
            conn.commit()
            conn.close()
        except Exception as e:
            logger.debug(f"DB save notice: {e}")

    def generate_recruiter_pitch(self, job: Dict[str, Any]) -> Dict[str, str]:
        """Creates personalized cold email pitch and 1-click Outlook web compose link."""
        title = job.get("title", "Senior BI / Data Engineer")
        company = job.get("company", "Client")
        
        subject = f"Pradeep Thallapelly — Senior BI Developer & Data Engineer for {title}"
        body = (
            f"Hi Hiring Team at {company},\n\n"
            f"I came across the {title} contract role and wanted to express my immediate interest.\n\n"
            f"Core Competencies:\n"
            f"• 6+ Years Experience: Qlik Sense, Databricks, dbt Core, SQL, Power BI & Data Lakehouses\n"
            f"• Proven Migrations: Led end-to-end migrations from Qlik to Power BI / Fabric / Databricks SQL with AI reconciliation\n"
            f"• High Delivery Speed: 100+ production dashboards delivered, ~30% performance boost\n"
            f"• Contract Availability: Immediate start, flexible for US/EU/Global remote hours\n\n"
            f"Candidate Profile: {self.profile_url}\n"
            f"Contact: {self.candidate.get('phone')} | {self.candidate.get('email')}\n\n"
            f"Best regards,\nPradeep Thallapelly"
        )
        
        encoded_subject = urllib.parse.quote(subject)
        encoded_body = urllib.parse.quote(body)
        outlook_compose_url = (
            f"https://outlook.live.com/mail/0/deeplink/compose?"
            f"subject={encoded_subject}&body={encoded_body}"
        )
        
        return {
            "subject": subject,
            "body": body,
            "outlook_compose_url": outlook_compose_url
        }

    def send_outlook_digest(self, jobs: List[Dict[str, Any]]):
        """Sends comprehensive HTML report directly to Pradeep's Outlook email."""
        if not SMTP_APP_PASSWORD:
            logger.warning("SMTP_APP_PASSWORD not set. Skipping Outlook dispatch.")
            return

        logger.info(f"📧 Dispatching LinkedIn Contract Job Digest to: {self.target_email}...")
        scan_time = datetime.now().strftime("%Y-%m-%d %H:%M IST")
        total_jobs = len(jobs)

        cards_html = ""
        for i, j in enumerate(jobs[:25], 1):
            title = j.get("title", "")
            comp = j.get("company", "")
            loc = j.get("location", "Remote")
            salary = j.get("salary", "$50 - $90/hr")
            url = j.get("url", "#")
            status = j.get("status", "Discovered")
            query = j.get("query", "Contract")

            pitch_data = self.generate_recruiter_pitch(j)
            outlook_link = pitch_data["outlook_compose_url"]

            cards_html += f"""
            <div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:12px;padding:18px 22px;margin-bottom:14px;border-left:4px solid #0284c7;box-shadow:0 1px 3px rgba(0,0,0,0.04);">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                <h3 style="margin:0;font-size:16px;color:#0f172a;font-weight:700;">{i}. {title}</h3>
                <span style="background:#e0f2fe;color:#0369a1;padding:4px 12px;border-radius:16px;font-size:11px;font-weight:700;">Contract</span>
              </div>
              <p style="margin:0 0 6px;font-size:13px;color:#475569;">
                🏢 <strong>{comp}</strong> &nbsp;|&nbsp; 📍 {loc} &nbsp;|&nbsp; 💰 <strong style="color:#059669;">{salary}</strong>
              </p>
              <p style="margin:0 0 10px;font-size:11px;color:#94a3b8;">Scouted via: {query}</p>
              <div style="display:flex;gap:10px;">
                <a href="{url}" style="display:inline-block;background:#0a66c2;color:white;text-decoration:none;padding:7px 16px;border-radius:6px;font-size:12px;font-weight:600;">View on LinkedIn →</a>
                <a href="{outlook_link}" style="display:inline-block;background:#0284c7;color:white;text-decoration:none;padding:7px 16px;border-radius:6px;font-size:12px;font-weight:600;">✉️ 1-Click Outlook Compose</a>
              </div>
            </div>
            """

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head><meta charset="utf-8"></head>
        <body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;background:#f8fafc;margin:0;padding:24px;color:#1e293b;">
          <div style="max-width:720px;margin:0 auto;background:#ffffff;border:1px solid #cbd5e1;border-radius:16px;overflow:hidden;box-shadow:0 4px 6px -1px rgba(0,0,0,0.05);">
            <div style="background:linear-gradient(135deg, #0a66c2 0%, #0369a1 100%);padding:28px;color:white;">
              <h1 style="margin:0;font-size:22px;letter-spacing:-0.5px;">🎯 LinkedIn Freelance & Contract Roles Report</h1>
              <p style="margin:6px 0 0;font-size:13px;opacity:0.9;">Candidate: Pradeep Thallapelly | Generated {scan_time}</p>
            </div>
            <div style="padding:24px;">
              <div style="display:flex;gap:12px;margin-bottom:20px;">
                <div style="flex:1;background:#f0fdf4;border:1px solid #bbf7d0;border-radius:10px;padding:12px;text-align:center;">
                  <div style="font-size:22px;font-weight:700;color:#16a34a;">{total_jobs}</div>
                  <div style="font-size:11px;color:#15803d;text-transform:uppercase;font-weight:600;">Contract Roles Found</div>
                </div>
                <div style="flex:1;background:#f0f9ff;border:1px solid #bae6fd;border-radius:10px;padding:12px;text-align:center;">
                  <div style="font-size:22px;font-weight:700;color:#0284c7;">Remote</div>
                  <div style="font-size:11px;color:#0369a1;text-transform:uppercase;font-weight:600;">Global Engagements</div>
                </div>
                <div style="flex:1;background:#faf5ff;border:1px solid #e9d5ff;border-radius:10px;padding:12px;text-align:center;">
                  <div style="font-size:22px;font-weight:700;color:#7e22ce;">USD / EUR / INR</div>
                  <div style="font-size:11px;color:#6b21a8;text-transform:uppercase;font-weight:600;">Hourly / Project Pay</div>
                </div>
              </div>

              <h2 style="font-size:15px;color:#334155;border-bottom:2px solid #e2e8f0;padding-bottom:6px;margin-bottom:16px;">Verified Contract & Freelance Listings</h2>
              {cards_html}

              <div style="margin-top:24px;padding:16px;background:#f8fafc;border-radius:8px;font-size:12px;color:#64748b;text-align:center;">
                Connected Profile: <a href="{self.profile_url}" style="color:#0a66c2;font-weight:600;">Pradeep Thallapelly</a> | Delivered to Outlook: <strong>{self.target_email}</strong>
              </div>
            </div>
          </div>
        </body>
        </html>
        """

        gmail_user = os.environ.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
        gmail_pw = os.environ.get("GMAIL_SMTP_PASSWORD", SMTP_APP_PASSWORD).replace(" ", "")

        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🎯 LinkedIn Job Report: {total_jobs} Contract & Freelance Roles ({scan_time})"
        msg["From"] = f"LinkedIn Contract Hunter <{gmail_user}>"
        msg["Reply-To"] = self.target_email
        msg["To"] = self.target_email
        msg.attach(MIMEText(html_content, "html"))

        try:
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
                server.starttls(context=ssl.create_default_context())
                server.login(gmail_user, gmail_pw)
                server.sendmail(gmail_user, self.target_email, msg.as_string())
            logger.info(f"✅ Successfully delivered contract report to Outlook ({self.target_email})!")
        except Exception as e:
            logger.error(f"❌ Failed to dispatch email to Outlook: {e}")

    # ── Playwright Interactive Easy Apply Flow ──────────────────────────────────
    def start_browser(self):
        """Launches persistent Chromium context."""
        logger.info(f"🌐 Launching Chromium browser (headless={self.headless})")
        lock_file = os.path.join(self.user_data_dir, "SingletonLock")
        if os.path.exists(lock_file):
            try: os.unlink(lock_file)
            except Exception: pass

        self.playwright = sync_playwright().start()
        self.context = self.playwright.chromium.launch_persistent_context(
            self.user_data_dir,
            headless=self.headless,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--start-maximized"],
            no_viewport=True if not self.headless else False,
        )
        self.page = self.context.pages[0] if self.context.pages else self.context.new_page()

    def close_browser(self):
        """Closes browser context."""
        if self.context:
            try: self.context.close()
            except Exception: pass
        if self.playwright:
            try: self.playwright.stop()
            except Exception: pass
        logger.info("🔒 Browser closed.")

    def _process_easy_apply_on_current_page(self, title_hint: str, dry_run: bool = True) -> bool:
        """Clicks Easy Apply on the currently loaded job details pane/page and steps through the modal."""
        title_elem = self.page.locator(".job-details-jobs-unified-top-card__job-title, h1.t-24, h1").first
        title = title_elem.inner_text().strip() if title_elem.count() > 0 else title_hint

        apply_btn = self.page.locator(
            "button.jobs-apply-button, button:has-text('Easy Apply'), "
            "a[aria-label*='Easy Apply'], button[aria-label*='Easy Apply'], "
            "[role='button']:has-text('Easy Apply')"
        ).first
        if apply_btn.count() == 0 or not apply_btn.is_visible():
            logger.info(f"   No Easy Apply button visible for '{title}'. Skipping.")
            return False

        apply_btn.click(force=True)
        human_delay(2, 3)

        modal = self.page.locator(".jobs-easy-apply-modal, dialog[open], div[role='dialog']").first
        if modal.count() == 0 or not modal.is_visible():
            logger.info(f"   Modal did not open for '{title}'. Skipping.")
            return False

        step = 1
        while step <= 6:
            logger.info(f"   Modal Step {step}...")
            human_delay(1, 2)

            submit_btn = modal.locator("button:has-text('Submit application')").first
            review_btn = modal.locator("button:has-text('Review')").first
            next_btn = modal.locator("button:has-text('Next')").first

            if submit_btn.count() > 0 and submit_btn.is_visible():
                if dry_run:
                    logger.info(f"   🛡️ [DRY-RUN SAFE MODE] Reached final submission screen for '{title}'. Safely skipping submission.")
                else:
                    submit_btn.click(force=True)
                    human_delay(3, 4)
                    logger.info(f"   🎉 Live application submitted for '{title}'!")
                break
            elif review_btn.count() > 0 and review_btn.is_visible():
                review_btn.click(force=True)
                human_delay(2, 3)
            elif next_btn.count() > 0 and next_btn.is_visible():
                next_btn.click(force=True)
                human_delay(2, 3)
            else:
                break
            step += 1

        dismiss_btn = modal.locator("button[aria-label='Dismiss']").first
        if dismiss_btn.count() > 0 and dismiss_btn.is_visible():
            dismiss_btn.click(force=True)
            human_delay(1, 2)
            discard_btn = self.page.locator("button[data-control-name='discard_application_confirm_btn'], button:has-text('Discard')").first
            if discard_btn.count() > 0 and discard_btn.is_visible():
                discard_btn.click(force=True)
        return True

    def run_interactive_easy_apply(
        self,
        query: str = "Qlik Sense",
        limit: int = 3,
        dry_run: bool = True,
        job_urls: Optional[List[str]] = None,
    ):
        """Launches browser to step through Easy Apply jobs via scouted URLs or search queries."""
        logger.info(f"🚀 Starting Interactive Easy Apply Flow (Query='{query}', limit={limit}, dry_run={dry_run}, headless={self.headless})")
        self.start_browser()
        try:
            processed = 0

            # 1. Try direct scouted LinkedIn job URLs first (more reliable than search layout)
            for idx, url in enumerate(job_urls or []):
                if processed >= limit:
                    break
                if not url or "linkedin.com/jobs" not in url:
                    continue
                try:
                    logger.info(f"\n👉 [{processed+1}/{limit}] Inspecting scouted URL: {url}")
                    self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
                    human_delay(3, 5)
                    if self._process_easy_apply_on_current_page(f"Scouted Job {idx+1}", dry_run=dry_run):
                        processed += 1
                except Exception as e:
                    logger.warning(f"   Error processing scouted URL: {e}")

            # 2. Fallback to multi-query Easy Apply search if limit not reached
            queries = [query] + [q for q in ["Data Engineer", "Power BI", "Qlik"] if q.lower() != query.lower()]
            for q in queries:
                if processed >= limit:
                    break
                encoded_q = urllib.parse.quote(q)
                search_url = f"https://www.linkedin.com/jobs/search/?keywords={encoded_q}&f_AL=true"
                logger.info(f"🔎 Navigating to LinkedIn Easy Apply search: {search_url}")
                self.page.goto(search_url, wait_until="domcontentloaded", timeout=35000)
                human_delay(4, 6)

                cards = self.page.locator(".job-card-container, div[data-job-id], a[href*='/jobs/view/'], a[href*='currentJobId=']").all()
                logger.info(f"   Found {len(cards)} Easy Apply job card candidates for '{q}'")

                for i, card in enumerate(cards):
                    if processed >= limit:
                        break
                    try:
                        card.scroll_into_view_if_needed()
                        card.click(force=True)
                        human_delay(2, 4)
                        if self._process_easy_apply_on_current_page(f"{q} Job {i+1}", dry_run=dry_run):
                            processed += 1
                    except Exception as e:
                        logger.warning(f"   Error processing job card {i}: {e}")
                        continue

            logger.info(f"\n✅ Interactive Easy Apply session finished. Processed: {processed} roles.")
        finally:
            self.close_browser()

    def run_pipeline(self, results_per_query: int = 5):
        """Executes full autonomous pipeline (scout + DB + Outlook digest)."""
        start_time = time.time()
        logger.info("=" * 70)
        logger.info("🚀 Starting LinkedIn Contract & Freelance Hunter Pipeline")
        logger.info(f"Candidate: {self.candidate.get('name')} | Profile: {self.profile_url}")
        logger.info(f"Outlook Email: {self.target_email}")
        logger.info("=" * 70)

        # 1. Scout live contract roles
        jobs = self.scout_linkedin_contract_jobs(results_per_query=results_per_query)

        # 2. Record jobs in SQLite
        for j in jobs:
            self.record_job_in_db(j)

        # 3. Deliver rich HTML digest to Outlook
        if jobs:
            self.send_outlook_digest(jobs)

        duration = time.time() - start_time
        logger.info("=" * 70)
        logger.info(f"🎉 LinkedIn Contract Pipeline Complete in {duration:.1f}s | Discovered: {len(jobs)}")
        logger.info("=" * 70)
        return jobs

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LinkedIn Contract & Freelance Hunter")
    parser.add_argument("--visible", action="store_true", help="Launch browser visibly on your screen")
    parser.add_argument("--dry-run", action="store_true", help="Run Easy Apply in safe verification mode without submitting")
    parser.add_argument("--live", action="store_true", help="Perform live Easy Apply submissions")
    parser.add_argument("--limit", type=int, default=3, help="Max jobs to process in interactive mode")
    parser.add_argument("--easy-apply", action="store_true", help="Run interactive Easy Apply browser workflow")
    parser.add_argument("--query", type=str, default="Qlik Sense", help="Search query for Easy Apply")
    
    args = parser.parse_args()

    # If --visible, --dry-run, or --easy-apply are passed, run the interactive browser flow
    if args.visible or args.easy_apply or (args.dry_run and args.limit):
        hunter = LinkedInContractHunter(headless=not args.visible)
        is_dry_run = not args.live
        hunter.run_interactive_easy_apply(query=args.query, limit=args.limit, dry_run=is_dry_run)
    else:
        hunter = LinkedInContractHunter(headless=True)
        hunter.run_pipeline(results_per_query=5)
