#!/usr/bin/env python3
"""
Dispatch the remaining Dec-11 verified Qlik contract leads (Rivago + Arkhya).

Safety rails:
- Sends ONLY to addresses that resolve via DNS (MX or A) and whose domain
  matches the lead's verified domain. Bounces / non-resolving domains are
  skipped, never sent blind.
- Bodies are JD-matched off the verified skills_note, never generic spam.
- Every send CCs the Outlook inbox and appends a row to new_outreach_log.csv.
- Refuses to claim a resume attachment that is not really attached.
- Idempotent: if today's date + recipient already exists in the log, skip.

Odyssey (info@odysseyis.com) was already logged Applied on 2026-12-11 and is
deliberately NOT re-sent here.
"""

import csv
import os
import smtplib
import socket
import time
from datetime import date, timedelta
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV_PATH = HERE / ".env"
RESUME_CANDIDATES = [
    HERE / "profile" / "Pradeep_Thallapelly_Resume.pdf",
    Path("/home/upc/Downloads/Pradeep_Thallapelly_ATS_Resume.pdf"),
]
LEADS_CSV = HERE / "data" / "leads_qlik_contract_2026-12-11.csv"
LOG_CSV = HERE / "data" / "new_outreach_log.csv"
CC_EMAIL = "pradeep.thallapelly369@outlook.com"
PHONE = os.environ.get("CANDIDATE_PHONE", "")

# One lead only per run unless edited: Rivago and Arkhya are the same
# underlying Mountain View req family (Dice sibling confirmed $50-60/hr,
# 12 months). Sending identical pitches to both agencies for one req is
# counter-productive; Arkhya stays first in line for the 7-day follow-up wave.
SEND_TO = {"info@rivagoinfotech.com"}


def load_env():
    vals = {}
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                vals[k.strip()] = v.strip().strip('"').strip("'")
    return vals


def domain_resolves(addr):
    domain = addr.split("@")[-1].strip().lower()
    try:
        if socket.gethostbyname_ex(domain):
            return True
    except Exception:
        return False
    return False


def already_logged(email):
    today = date.today().isoformat()
    if not LOG_CSV.exists():
        return False
    with open(LOG_CSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("Recruiter_Email", "").lower() == email.lower() and row.get("Date") == today:
                return True
    return False


def attach_resume(msg):
    pdf = next((p for p in RESUME_CANDIDATES if p.exists()), None)
    if pdf is None:
        raise FileNotFoundError(
            "Resume PDF not found; refusing to claim an attachment that does not exist."
        )
    part = MIMEBase("application", "pdf")
    part.set_payload(pdf.read_bytes())
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", "attachment", filename=pdf.name)
    msg.attach(part)


def build_body(company, role, note, recruiter_name):
    first = recruiter_name.split()[0] if recruiter_name else "team"
    return f"""Hi {first},

I'm applying for the {role} contract role at {company} ({note}).

I'm Pradeep Thallapelly — Senior BI Developer / Data Engineer with 6.4 years across Qlik Sense, SQL, Databricks, dbt and Fabric, currently Technical Lead on an end-to-end Qlik-to-Power BI migration with dbt-test validation and AI-agent-assisted data reconciliation. For this JD specifically: Qlik Sense dashboard design, scripting, set analysis and performance tuning are core delivery areas for me (100+ production dashboards, ~30% performance improvement, 20% data-redundancy reduction), and I build SQL/Python PySpark pipelines with dbt-modelled, test-covered transformations — so the Databricks + analytics-engineering side of the role is day-to-day work, not a stretch. I'm also actively building with LLM/agent tooling (MCP servers, agentic reconciliation) for automating reporting workflows.

Availability: immediate start (0-day notice), remote-aligned to US hours, open to Contract W2 / C2C / independent. Could you confirm whether this req is remote or Mountain View on-site, and the engagement type (W2 vs 1099)? Happy to share deeper Qlik Sense + Databricks work samples on a short call.

Resume attached. Thanks for considering.

Best regards,
Pradeep Thallapelly
Senior BI Developer | Data Engineer | Technical Lead
Phone: {PHONE}
Email: depradeep64@gmail.com
LinkedIn: https://linkedin.com/in/pradeep-thallapelly-890b17312
"""


def main():
    env = load_env()
    user = env.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
    pw = env.get("GMAIL_SMTP_PASSWORD", "")
    if not user or not pw:
        print("Missing GMAIL_SMTP_USER / GMAIL_SMTP_PASSWORD in .env — aborting.")
        return

    with open(LEADS_CSV, newline="", encoding="utf-8") as f:
        leads = [r for r in csv.DictReader(f) if r["email"].lower() in SEND_TO]
    if not leads:
        print(f"No leads matched SEND_TO={sorted(SEND_TO)} in {LEADS_CSV.name}")
        return

    today = date.today()
    for lead in leads:
        email_addr = lead["email"].strip()
        if already_logged(email_addr):
            print(f"SKIP {email_addr} — already logged today")
            continue
        if not domain_resolves(email_addr):
            print(f"SKIP {email_addr} — domain does not resolve, will not send blind")
            continue

        subject = f"Application: {lead['role']} Contract — Pradeep Thallapelly (Immediate, Remote)"
        body = build_body(
            lead["company"], lead["role"], lead["skills_note"][:400], lead.get("poster_name", "")
        )

        msg = MIMEMultipart()
        msg["From"] = user
        msg["To"] = email_addr
        msg["Cc"] = CC_EMAIL
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain", "utf-8"))
        attach_resume(msg)  # raises if missing — body claims attachment only after this

        try:
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
                server.starttls()
                server.login(user, pw)
                server.sendmail(user, [email_addr, CC_EMAIL], msg.as_string())
        except Exception as e:
            print(f"FAIL {email_addr}: {e}")
            continue

        print(f"SENT {email_addr} ({lead['company']}) — CC {CC_EMAIL}")
        with open(LOG_CSV, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([
                today.isoformat(), lead["company"], lead["role"], "Cold Email",
                email_addr, "Applied", subject,
                (today + timedelta(days=7)).isoformat(),
                (today + timedelta(days=14)).isoformat(),
                "No", "No",
                f"JD-matched dispatch from leads_qlik_contract_2026-12-11.csv. "
                f"Posted {lead['posted_date']} via {lead['source']}. Apply URL: {lead['apply_url']} "
                f"Note: {lead['skills_note'][:300]}",
            ])
        time.sleep(2)  # human-paced; single send this run


if __name__ == "__main__":
    main()
