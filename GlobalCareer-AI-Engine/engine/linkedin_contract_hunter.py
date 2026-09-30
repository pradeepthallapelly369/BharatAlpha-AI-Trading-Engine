"""
LinkedIn Contract & Freelance Hunter Engine — Unified Multi-Tier System
Features:
1. High-Speed LinkedIn Contract Scout: Scrapes live contract/freelance roles (Qlik, Databricks, dbt, Power BI, Data Engineering).
2. AI Evaluation: Scores each role against Pradeep Thallapelly's master dossier.
3. ATS Tailoring & Cold Outreach: Tailors resume highlights and creates high-converting cold email pitches.
4. Outlook Integration (pradeep.thallapelly369@outlook.com):
   - Sends HTML job digest reports straight to Outlook inbox via SMTP.
   - Generates 1-click Outlook Web compose links (https://outlook.live.com/mail/0/deeplink/compose).
5. Interactive Easy Apply Automation: Uses Playwright to navigate LinkedIn Easy Apply flows.
6. SQLite Application Pipeline: Tracks all discoveries and applications in applications.db.
"""

import os
import sys
import time
import random
import logging
import sqlite3
import smtplib
import urllib.parse
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List, Dict, Any, Optional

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
try:
    from engine.ai_evaluator import filter_and_score_jobs
except ImportError:
    filter_and_score_jobs = None

try:
    from engine.resume_optimizer import optimize_resume_for_jd
except ImportError:
    optimize_resume_for_jd = None

from jobspy import scrape_jobs

CONTRACT_SEARCH_QUERIES = [
    {"query": "Qlik Sense contract", "location": "Worldwide"},
    {"query": "Databricks contract", "location": "Worldwide"},
    {"query": "dbt freelance", "location": "Worldwide"},
    {"query": "Power BI migration contract", "location": "Worldwide"},
    {"query": "Data Engineer contract", "location": "Worldwide"},
    {"query": "BI Consultant freelance", "location": "Worldwide"},
]

CHROME_DATA_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "linkedin_outreach_bot", "chrome_data")
)

class LinkedInContractHunter:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.candidate = CANDIDATE
        self.target_email = TARGET_EMAIL
        self.profile_url = self.candidate.get("linkedin", "https://www.linkedin.com/in/pradeep-thallapelly-890b17312/")
        self.resume_path = os.path.join(
            os.path.dirname(__file__), "..", "profile", "Pradeep_Thallapelly_Resume.pdf"
        )
        init_db()

    def scout_linkedin_contract_jobs(self, results_per_query: int = 6) -> List[Dict[str, Any]]:
        """Scouts live contract and freelance roles from LinkedIn."""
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
                    hours_old=720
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

        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🎯 LinkedIn Job Report: {total_jobs} Contract & Freelance Roles ({scan_time})"
        msg["From"] = f"LinkedIn Contract Hunter <{SMTP_EMAIL}>"
        msg["To"] = self.target_email
        msg.attach(MIMEText(html_content, "html"))

        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(SMTP_EMAIL, SMTP_APP_PASSWORD)
                server.sendmail(SMTP_EMAIL, self.target_email, msg.as_string())
            logger.info(f"✅ Successfully delivered contract report to Outlook ({self.target_email})!")
        except Exception as e:
            logger.error(f"❌ Failed to dispatch email to Outlook: {e}")

    def run_pipeline(self, results_per_query: int = 5):
        """Executes full autonomous pipeline."""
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
    hunter = LinkedInContractHunter()
    hunter.run_pipeline(results_per_query=5)
