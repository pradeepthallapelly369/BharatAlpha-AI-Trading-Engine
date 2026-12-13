#!/usr/bin/env python3
"""
Send a tailored application email to Dara Madhu, Senior Talent Acquisition
Specialist at Strategic Resources International (SRI USA), for her Power BI
Developer contract role (100% remote, EST hours, 6-month).

Recipient verified from her own LinkedIn Contact info: madhud@sriusa.com
Sender: engine Gmail SMTP (.env GMAIL_SMTP_*). CC: candidate Outlook.
Attaches the master resume PDF. Refuses to claim an attachment that is missing.

Usage:
  python3 send_dara_application.py            # dry-run: print, send nothing
  python3 send_dara_application.py --send     # send for real
"""

import argparse
import os
import smtplib
import sys
from datetime import datetime
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV_PATH = HERE / ".env"
RESUME_CANDIDATES = [
    HERE.parent / "profile" / "Pradeep_Thallapelly_Resume.pdf",          # src/apps/profile/...
    HERE / "profile" / "Pradeep_Thallapelly_Resume.pdf",                  # engine copy
    Path("/home/upc/Downloads/Pradeep_Thallapelly_ATS_Resume.pdf"),
]
LOG_CSV = HERE / "data" / "outreach_tracking.csv"

RECIPIENT = "madhud@sriusa.com"
RECIPIENT_NAME = "Dara Madhu"
CC = "pradeep.thallapelly369@outlook.com"
SUBJECT = "Application: Power BI Developer (Contract, EST Remote) — Qlik to Power BI Migration Lead, 6+ Years"

BODY = """Hi Dara,

I hope you're doing well. I'm applying for your Power BI Developer contract role (100% remote, EST hours, 6-month) posted for the healthcare insurance client. It maps almost 1:1 to what I do today, so I wanted to reach out directly.

I'm Pradeep Thallapelly, a Senior BI Developer / Data Engineer based in Hyderabad, India, working fully remote with regular US/EU overlap — I'm set up to work EST business hours. I have 6+ years building enterprise analytics for banking and insurance clients, including a UK banking client, and I'm available to start immediately (0-day notice) on contract.

How I match the role:

1) Qlik to Power BI migration (your key nice-to-have — my core work)
I'm currently Technical Lead on an end-to-end Qlik → Power BI migration: rebuilding dashboards and semantic models in Power BI, validating parity through data reconciliation and dbt tests, and documenting every cutover for stakeholder sign-off. This is the exact scope of the insurance migration you described.

2) Hands-on BI development, 4-5+ years
I've delivered 100+ production dashboards (Qlik Sense and Power BI), with ~30% performance improvement and 20% data-redundancy reduction across banking/insurance estates. Strong star-schema data modeling (fact/dimension design), KPI definition, and executive/stakeholder reporting are my day-to-day.

3) SQL + Jira delivery (must-haves)
SQL-first delivery: complex queries, stored procedures and performance tuning on MS SQL Server (also Oracle/Databricks sources), plus modular dbt models with schema/data-quality tests. Delivery tracked in Jira with Agile (Scrum/Kanban), Confluence documentation, and Git/GitHub version control.

4) Healthcare insurance context
Enterprise dashboards for insurance and banking clients — enrollment/claims-style KPI packs, finance and ops reporting — with the documentation discipline (BRD/FRS, UAT support, sign-off) your team will expect.

5) Snowflake
I work with Snowflake-style warehouse modeling (star schema, fact/dimension) alongside SQL Server and Databricks sources, and I'm comfortable waiting on / consuming curated marts for Power BI semantic models.

My resume is attached. I'm happy to do a quick call this week during EST overlap hours to walk through the Qlik → Power BI migration work — feel free to suggest a time, or reply to this email.

Thank you for your consideration.

Best regards,
Pradeep Thallapelly
Senior BI Developer | Data Engineer | Qlik → Power BI Migration Lead
${CANDIDATE_PHONE} | pradeep.thallapelly369@outlook.com
LinkedIn: linkedin.com/in/pradeep-thallapelly-890b17312
"""


def load_env() -> dict:
    env = {}
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def find_resume() -> Path:
    for p in RESUME_CANDIDATES:
        if p.exists():
            return p
    raise FileNotFoundError(
        "Resume PDF not found in any known location; refusing to send an "
        "email that claims an attachment which does not exist."
    )


def build_message(sender: str, resume: Path) -> MIMEMultipart:
    msg = MIMEMultipart()
    msg["From"] = formataddr(("Pradeep Thallapelly", sender))
    msg["To"] = formataddr((RECIPIENT_NAME, RECIPIENT))
    msg["Cc"] = CC
    msg["Subject"] = SUBJECT
    msg.attach(MIMEText(BODY, "plain", "utf-8"))

    part = MIMEBase("application", "pdf")
    part.set_payload(resume.read_bytes())
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", "attachment", filename=resume.name)
    msg.attach(part)
    return msg


def log_send(status: str, detail: str = ""):
    try:
        LOG_CSV.parent.mkdir(parents=True, exist_ok=True)
        new = not LOG_CSV.exists()
        with open(LOG_CSV, "a", encoding="utf-8") as f:
            if new:
                f.write("timestamp,recipient,name,role,subject,status,detail\n")
            import csv, io
            buf = io.StringIO()
            w = csv.writer(buf)
            w.writerow([datetime.now().isoformat(timespec="seconds"), RECIPIENT,
                        RECIPIENT_NAME, "Power BI Developer (Contract, EST Remote)",
                        SUBJECT, status, detail])
            f.write(buf.getvalue())
    except Exception as e:  # logging must never mask a send result
        print(f"(log write failed: {e})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true", help="actually send (default: dry-run)")
    args = ap.parse_args()

    env = load_env()
    sender = env.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
    password = env.get("GMAIL_SMTP_PASSWORD", "")
    host = env.get("GMAIL_SMTP_HOST", "smtp.gmail.com")

    if not password:
        print("ERROR: GMAIL_SMTP_PASSWORD not set in .env — cannot send.")
        return 2

    resume = find_resume()
    print(f"Resume: {resume} ({resume.stat().st_size // 1024} KB)")

    if not args.send:
        print("\n--- DRY RUN (nothing will be sent) ---")
        print(f"From: {sender}\nTo: {RECIPIENT}\nCc: {CC}\nSubject: {SUBJECT}\n")
        print(BODY[:1200])
        print("\nRe-run with --send to deliver.")
        return 0

    msg = build_message(sender, resume)
    try:
        with smtplib.SMTP(host, 587, timeout=30) as server:
            server.starttls()
            server.login(sender, password)
            refused = server.send_message(msg, to_addrs=[RECIPIENT, CC])
    except Exception as e:
        print(f"SEND FAILED: {type(e).__name__}: {e}")
        log_send("FAILED", f"{type(e).__name__}: {e}"[:200])
        return 1

    if refused:
        print(f"PARTIAL: refused recipients: {refused}")
        log_send("PARTIAL", str(refused)[:200])
        return 1

    print(f"SENT OK -> {RECIPIENT} (cc {CC})")
    log_send("SENT", f"resume={resume.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
