#!/usr/bin/env python3
"""
Send outreach emails from expanded_50_direct_targets.csv and expanded_50_hr_targets.csv
via Gmail SMTP with Outlook CC, resume attachment, verified links, MX validation,
and 15-40s randomized human spacing.
"""

import argparse
import csv
import os
import random
import smtplib
import ssl
import subprocess
import time
from datetime import datetime
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import dotenv_values

WORKSPACE_ROOT = "/home/upc/globalcareer-worktree"
ENGINE_ROOT = os.path.join(WORKSPACE_ROOT, "src", "apps", "GlobalCareer-AI-Engine")
DATA_DIR = os.path.join(ENGINE_ROOT, "data")
CSV_FILES = [
    os.path.join(DATA_DIR, "expanded_50_direct_targets.csv"),
    os.path.join(DATA_DIR, "expanded_50_hr_targets.csv"),
]
OUTREACH_LOG = os.path.join(DATA_DIR, "expanded_dispatch_log.csv")
RESUME_PDF_PATH = "/home/upc/Downloads/Pradeep_Thallapelly_Resume_Senior_DE.pdf"

cfg = dotenv_values(os.path.join(ENGINE_ROOT, ".env"))
GMAIL_USER = cfg.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
GMAIL_PASS = (
    (cfg.get("SMTP_APP_PASSWORD") or cfg.get("GMAIL_SMTP_PASSWORD") or "")
    .strip()
    .replace(" ", "")
    .replace('"', "")
    .replace("'", "")
)
TARGET_CC = cfg.get("TARGET_EMAIL", "pradeep.thallapelly369@outlook.com")

VERIFIED_LINKEDIN = "https://linkedin.com/in/pradeep-thallapelly-890b17312"
VERIFIED_GITHUB = "https://github.com/pradeepthallapelly369"
VERIFIED_PORTFOLIO = "https://pradeepthallapelly369.github.io"


def has_mx_record(domain: str, cache: dict[str, bool]) -> bool:
    if domain not in cache:
        res = subprocess.run(
            ["dig", "+short", "MX", domain],
            capture_output=True,
            text=True,
            timeout=8,
        )
        cache[domain] = bool(res.stdout.strip())
    return cache[domain]


def normalize_links(body: str) -> str:
    body = body.replace("https://www.linkedin.com/in/pradeep-thallapelly", VERIFIED_LINKEDIN)
    body = body.replace("https://linkedin.com/in/pradeep-thallapelly", VERIFIED_LINKEDIN)
    body = body.replace("https://github.com/pradeep-thallapelly", VERIFIED_GITHUB)
    if VERIFIED_PORTFOLIO not in body:
        body = body.replace(
            VERIFIED_GITHUB,
            f"{VERIFIED_GITHUB}\n• Portfolio: {VERIFIED_PORTFOLIO}",
        )
    return body


def build_message(to_email: str, subject: str, body: str) -> MIMEMultipart:
    msg = MIMEMultipart("mixed")
    msg["From"] = f"Pradeep Thallapelly <{GMAIL_USER}>"
    msg["To"] = to_email
    msg["Cc"] = TARGET_CC
    msg["Reply-To"] = TARGET_CC
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain", "utf-8"))

    with open(RESUME_PDF_PATH, "rb") as f:
        part = MIMEBase("application", "pdf")
        part.set_payload(f.read())
    encoders.encode_base64(part)
    part.add_header(
        "Content-Disposition",
        f'attachment; filename="{os.path.basename(RESUME_PDF_PATH)}"',
    )
    msg.attach(part)
    return msg


def main() -> None:
    parser = argparse.ArgumentParser(description="Send expanded CSV targets via Gmail SMTP")
    parser.add_argument("--dry-run", action="store_true", help="Validate without sending")
    parser.add_argument("--include-no-mx", action="store_true", help="Also attempt domains without MX")
    parser.add_argument("--min-delay", type=float, default=15.0)
    parser.add_argument("--max-delay", type=float, default=40.0)
    args = parser.parse_args()

    if not os.path.exists(RESUME_PDF_PATH):
        raise FileNotFoundError(f"Resume not found: {RESUME_PDF_PATH}")

    rows = []
    for fp in CSV_FILES:
        with open(fp, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                r["_source"] = os.path.basename(fp)
                rows.append(r)

    mx_cache: dict[str, bool] = {}
    sent_count = 0
    skipped_count = 0
    failed_count = 0
    log_rows = []

    for idx, r in enumerate(rows, 1):
        to_email = (r.get("Email") or "").strip()
        name = (r.get("Name") or "").strip()
        company = (r.get("Company") or "").strip()
        subject = (r.get("Subject") or "").strip()
        body = normalize_links((r.get("Body") or "").strip())
        domain = to_email.split("@", 1)[1].lower() if "@" in to_email else ""

        if not domain or (not args.include_no_mx and not has_mx_record(domain, mx_cache)):
            skipped_count += 1
            log_rows.append([datetime.now().isoformat(), r["_source"], name, company, to_email, "SKIPPED_NO_MX"])
            continue

        if args.dry_run:
            print(f"[DRY-RUN {idx}/{len(rows)}] Would send to {to_email} (CC: {TARGET_CC}) | {subject}")
            sent_count += 1
            log_rows.append([datetime.now().isoformat(), r["_source"], name, company, to_email, "DRY_RUN"])
            continue

        msg = build_message(to_email, subject, body)
        try:
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
                server.starttls(context=ssl.create_default_context())
                server.login(GMAIL_USER, GMAIL_PASS)
                server.sendmail(GMAIL_USER, [to_email, TARGET_CC], msg.as_string())
            sent_count += 1
            print(f"[{idx}/{len(rows)}] ✅ Sent to {to_email} (CC: {TARGET_CC}) | {company}")
            log_rows.append([datetime.now().isoformat(), r["_source"], name, company, to_email, "SENT"])
            delay = random.uniform(args.min_delay, args.max_delay)
            print(f"    ⏳ Pacing pause: {delay:.1f}s...")
            time.sleep(delay)
        except Exception as exc:
            failed_count += 1
            print(f"[{idx}/{len(rows)}] ❌ Failed {to_email}: {exc}")
            log_rows.append([datetime.now().isoformat(), r["_source"], name, company, to_email, f"FAILED: {exc}"])

    with open(OUTREACH_LOG, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "source_csv", "name", "company", "email", "status"])
        writer.writerows(log_rows)

    print(f"Done: sent={sent_count}, skipped_no_mx={skipped_count}, failed={failed_count}. Log: {OUTREACH_LOG}")


if __name__ == "__main__":
    main()
