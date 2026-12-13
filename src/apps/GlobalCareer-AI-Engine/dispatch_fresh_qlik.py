#!/usr/bin/env python3
"""Dispatch fresh verified Qlik contract leads — done the better way.

Pipeline per lead: dedupe against new_outreach_log.csv -> DNS/MX check ->
personalised plain-text body -> mandatory resume-attachment guard ->
Gmail SMTP send with Outlook Reply-To + CC -> CSV log row ->
human-like pacing (60-240s).

Usage:
  python3 dispatch_fresh_qlik.py --dry-run          # preview, sends nothing
  python3 dispatch_fresh_qlik.py --pilot            # send first 2 only
  python3 dispatch_fresh_qlik.py                    # send all remaining fresh
  python3 dispatch_fresh_qlik.py --company Odyssey  # send only matching company
"""
import argparse
import csv
import os
import random
import smtplib
import socket
import ssl
import sys
import time
from datetime import datetime, timedelta
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from config.settings import CANDIDATE, TARGET_EMAIL  # noqa: E402
from engine.cold_emailer import RESUME_PATH, has_resume_attachment  # noqa: E402

LEADS = HERE / "data" / "leads_qlik_contract_2026-12-11.csv"
LOG = HERE / "data" / "new_outreach_log.csv"
LOG_FIELDS = ["Date", "Company", "Role", "Channel", "Recruiter_Email", "Status",
              "Sent_Subject", "Follow_Up_Date_7d", "Follow_Up_Date_14d",
              "Response_Received", "Interview_Scheduled", "Notes"]

SENDER_NAME = CANDIDATE["name"]
FROM_ADDR = os.environ.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
SMTP_HOST = os.environ.get("GMAIL_SMTP_HOST", "smtp.gmail.com")
SMTP_PASS = os.environ.get("GMAIL_SMTP_PASSWORD", "").replace(" ", "")


def domain_resolves(email: str) -> bool:
    domain = email.rsplit("@", 1)[-1].strip().lower()
    try:
        return bool(socket.getaddrinfo(domain, 25))
    except Exception:
        return False


def seen_addresses() -> set:
    seen = set()
    if LOG.exists():
        for row in csv.DictReader(LOG.open(newline="", encoding="utf-8")):
            addr = (row.get("Recruiter_Email") or "").strip().lower()
            if "@" in addr:
                seen.add(addr)
    return seen


def role_family_company(company: str) -> str:
    """Rivago/Arkhya/Alltech are the SAME Mountain View req syndicated by
    agencies — mail only one agency address for that family."""
    if company.lower().strip() in {"rivago infotech", "arkhya tech inc"}:
        return "mountain_view_qlik_family"
    return company.lower().strip()


def body_for(lead) -> str:
    company = lead["company"]
    role = lead["role"]
    poster = (lead.get("poster_name") or "").strip()
    hello = f"Hi {poster.split()[0]}," if poster else f"Hi {company} team,"
    note = (lead.get("skills_note") or "").strip()
    jd_line = (note.split(".")[0].strip() + ".") if note else ""
    return f"""{hello}

I saw the {role} opening ({lead.get('posted_date', '')}) — {jd_line}
That is core work for me: 6+ years building Qlik Sense dashboards and load scripts with SQL-backed pipelines, plus Databricks/dbt migration experience (legacy Qlik -> Databricks SQL & dbt Core, ~30% latency reduction).

A few quick facts:
- Based in Hyderabad, India (IST); I overlap 4-5 hrs daily with US Eastern and can flex my hours for a contract.
- Available immediately (0-day notice) for remote B2B/C2C or Contract Independent (1099) work; also open to W2 via your agency (EOR) where applicable.
- Resume attached. Portfolio: {CANDIDATE['portfolio']}

Could you share the rate band, work arrangement (remote/hybrid/on-site), and engagement type (W2 / 1099 / B2B) for this role? A 10-minute call suits me any time this week.

Best regards,
{SENDER_NAME}
{CANDIDATE['title']}
Phone: {CANDIDATE['phone']} | {CANDIDATE['email']}
LinkedIn: {CANDIDATE['linkedin']}
"""


def build_message(lead):
    to = lead["email"].strip()
    msg = MIMEMultipart("mixed")
    msg["Subject"] = f"Application: {lead['role']} — {SENDER_NAME} (6+ yrs Qlik Sense, 0-day notice)"
    msg["From"] = f"{SENDER_NAME} <{FROM_ADDR}>"
    msg["Reply-To"] = CANDIDATE["email"]
    msg["To"] = to
    msg["Cc"] = TARGET_EMAIL
    msg.attach(MIMEText(body_for(lead), "plain", "utf-8"))
    if not RESUME_PATH or not Path(RESUME_PATH).is_file():
        raise FileNotFoundError(f"Resume PDF missing (RESUME_PATH={RESUME_PATH!r}); refusing to send.")
    part = MIMEBase("application", "pdf")
    part.set_payload(Path(RESUME_PATH).read_bytes())
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", "attachment", filename=Path(RESUME_PATH).name)
    msg.attach(part)
    if not has_resume_attachment(msg):
        raise RuntimeError("Resume attachment failed verification; refusing to send.")
    return msg, to


def log_sent(lead, subject):
    today = datetime.now().date()
    row = {
        "Date": today.isoformat(),
        "Company": lead["company"],
        "Role": lead["role"],
        "Channel": "Cold Email",
        "Recruiter_Email": lead["email"].strip(),
        "Status": "Applied",
        "Sent_Subject": subject,
        "Follow_Up_Date_7d": (today + timedelta(days=7)).isoformat(),
        "Follow_Up_Date_14d": (today + timedelta(days=14)).isoformat(),
        "Response_Received": "No",
        "Interview_Scheduled": "No",
        "Notes": f"Fresh verified lead ({lead.get('posted_date', '')}); {lead.get('apply_url', '')}",
    }
    new_file = not LOG.exists() or LOG.stat().st_size == 0
    with LOG.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if new_file:
            w.writeheader()
        w.writerow(row)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="preview only, send nothing")
    ap.add_argument("--pilot", action="store_true", help="send only the first 2 fresh leads")
    ap.add_argument("--company", default="", help="only leads matching this company (substring, case-insensitive)")
    args = ap.parse_args()

    if not args.dry_run and not SMTP_PASS:
        print("GMAIL_SMTP_PASSWORD is not set; refusing live send (use --dry-run to preview).")
        return 2

    leads = list(csv.DictReader(LEADS.open(newline="", encoding="utf-8")))
    seen = seen_addresses()
    queue, skipped = [], []
    families_mailed = set()
    for lead in leads:
        addr = lead["email"].strip()
        low = addr.lower()
        if args.company and args.company.lower() not in lead["company"].lower():
            skipped.append((addr, "company filter"))
            continue
        if low in seen:
            skipped.append((addr, "already in outreach log"))
            continue
        fam = role_family_company(lead["company"])
        if fam in families_mailed:
            skipped.append((addr, f"same req family as an earlier lead ({fam}) — one agency only"))
            continue
        if not domain_resolves(addr):
            skipped.append((addr, "domain does not resolve"))
            continue
        families_mailed.add(fam)
        queue.append(lead)
    if args.pilot:
        queue, rest = queue[:2], queue[2:]
        skipped += [(l["email"], "held for after pilot review") for l in rest]

    print(f"Leads: {len(leads)} total | fresh queue: {len(queue)} | skipped: {len(skipped)}")
    for addr, why in skipped:
        print(f"  SKIP {addr} — {why}")
    for lead in queue:
        print(f"  QUEUE {lead['email']} — {lead['company']} / {lead['role']}")

    if args.dry_run:
        for lead in queue:
            msg, to = build_message(lead)
            print(f"\n--- DRY-RUN {to} ---\nSubject: {msg['Subject']}\n{msg.get_payload()[0].get_payload(decode=True).decode('utf-8', 'replace')}")
        print("Dry-run complete. Nothing sent, nothing logged.")
        return 0

    sent = 0
    for i, lead in enumerate(queue):
        msg, to = build_message(lead)
        # Envelope recipients explicitly: To + CC(Outlook). send_message() would
        # also work, but explicit recipients keep the copy guaranteed.
        try:
            with smtplib.SMTP(SMTP_HOST, 587, timeout=30) as smtp:
                smtp.starttls(context=ssl.create_default_context())
                smtp.login(FROM_ADDR, SMTP_PASS)
                smtp.sendmail(FROM_ADDR, [to, TARGET_EMAIL], msg.as_string())
        except Exception as e:
            print(f"FAIL {to}: {e}")
            continue
        log_sent(lead, msg["Subject"])
        sent += 1
        print(f"SENT {to} ({lead['company']}) — logged, CC to {TARGET_EMAIL}")
        if i < len(queue) - 1:
            wait = random.randint(60, 240)
            print(f"Pacing: waiting {wait}s before next send...")
            time.sleep(wait)
    print(f"Done. Sent {sent}/{len(queue)}. Log: {LOG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
