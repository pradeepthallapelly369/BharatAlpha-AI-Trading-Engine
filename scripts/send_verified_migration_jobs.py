#!/usr/bin/env python3
"""
Real Gmail SMTP Dispatcher for verified_real_migration_jobs.csv and verified_real_migration_jobs_150.csv.
Deduplicates by recipient email, verifies MX records, attaches resume PDF, includes all links,
CCs pradeep.thallapelly369@outlook.com, and enforces 15-40s randomized human spacing.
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
    os.path.join(DATA_DIR, "verified_real_migration_jobs.csv"),
    os.path.join(DATA_DIR, "verified_real_migration_jobs_150.csv"),
]
DISPATCH_LOG = os.path.join(DATA_DIR, "verified_dispatch_log.csv")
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


def has_mx_record(domain: str, cache: dict[str, bool]) -> bool:
    if domain not in cache:
        res = subprocess.run(["dig", "+short", "MX", domain], capture_output=True, text=True, timeout=8)
        cache[domain] = bool(res.stdout.strip())
    return cache[domain]


def build_email_bodies(row: dict[str, str]) -> tuple[str, str, str]:
    company = (row.get("Company") or "").split(" (Global Hub")[0].strip()
    role = (row.get("Role_Title") or "Senior Data & Migration Engineer").strip()
    location = (row.get("Location") or "Remote").strip()
    manager = (row.get("Hiring_Manager") or "Hiring Team").strip()
    subject = (row.get("Subject") or f"Application: {role} at {company} — Pradeep Thallapelly (6.4+ YoE | 0 Days Notice)").strip()

    greeting = f"Hi {manager}," if manager and "team" not in manager.lower() and "acquisition" not in manager.lower() and "manager" not in manager.lower() else f"Dear {company} {manager},"

    plain = f"""{greeting}

I am writing to express my strong interest in the {role} ({location}) opportunity at {company}.

With 6.4+ years of experience as a Senior Data Engineer, Technical Lead, and BI Architect, I specialize in enterprise platform migrations and modern lakehouse engineering:

• Lakehouse & Cloud Migrations: Technical Lead migrating legacy BI/ETL systems to Databricks SQL, dbt Core, and Snowflake—cutting query latency by ~30% and automating schema-drift reconciliation.
• Enterprise BI & Qlik Modernization: 100+ production dashboards architected across Qlik Sense Enterprise, Qlik Cloud, Power BI, and Tableau with Star/Snowflake dimensional modeling and Section Access security.
• Cloud Data Engineering: Production delivery across Google BigQuery (GCP), Microsoft Fabric, PySpark, Kafka, and Informatica IICS.
• Immediate Availability: Available with 0 days notice for global remote full-time or contract (C2C / 1099 / Fixed-Term) engagements.

I have attached my resume (Pradeep_Thallapelly_Resume_Senior_DE.pdf) for your review. I would welcome a brief 10–15 minute conversation this week.

Best regards,

Pradeep Thallapelly
Senior Data Engineer | BI & Cloud Migration Lead
Phone: ${CANDIDATE_PHONE}
Email: pradeep.thallapelly369@outlook.com
LinkedIn: https://linkedin.com/in/pradeep-thallapelly-890b17312
Portfolio: https://pradeepthallapelly369.github.io
GitHub: https://github.com/pradeepthallapelly369
"""

    html = f"""<!DOCTYPE html>
<html>
<body style="font-family:-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; font-size:14px; line-height:1.6; color:#0f172a; padding:16px; background:#f8fafc;">
  <div style="max-width:620px; background:#ffffff; border:1px solid #e2e8f0; border-radius:10px; padding:24px;">
    <p style="margin-top:0;">{greeting}</p>
    <p>I am writing to express my strong interest in the <strong>{role}</strong> ({location}) opportunity at <strong>{company}</strong>.</p>
    <p>With <strong>6.4+ years of experience</strong> as a Senior Data Engineer, Technical Lead, and BI Architect, I specialize in enterprise platform migrations and modern lakehouse engineering:</p>
    <ul style="padding-left:20px;">
      <li><strong>Lakehouse &amp; Cloud Migrations:</strong> Technical Lead migrating legacy BI/ETL systems to <strong>Databricks SQL, dbt Core, and Snowflake</strong>—cutting query latency by ~30% and automating schema-drift reconciliation.</li>
      <li><strong>Enterprise BI &amp; Qlik Modernization:</strong> 100+ production dashboards architected across <strong>Qlik Sense Enterprise, Qlik Cloud, Power BI, and Tableau</strong> with dimensional modeling and Section Access security.</li>
      <li><strong>Cloud Data Engineering:</strong> Production delivery across Google BigQuery (GCP), Microsoft Fabric, PySpark, Kafka, and Informatica IICS.</li>
      <li><strong>Immediate Availability:</strong> Available with <strong>0 days notice</strong> for global remote full-time or contract (C2C / 1099 / Fixed-Term) engagements.</li>
    </ul>
    <p>I have attached my resume (<strong>Pradeep_Thallapelly_Resume_Senior_DE.pdf</strong>) for your review. I would welcome a brief 10–15 minute conversation this week.</p>
    <div style="margin-top:22px; padding-top:16px; border-top:1px solid #e2e8f0; font-size:13px; color:#334155;">
      <strong style="font-size:15px; color:#1e293b;">Pradeep Thallapelly</strong><br>
      <span style="color:#64748b;">Senior Data Engineer | BI &amp; Cloud Migration Lead</span><br>
      ${CANDIDATE_PHONE} &nbsp;|&nbsp; <a href="mailto:pradeep.thallapelly369@outlook.com" style="color:#0284c7;">pradeep.thallapelly369@outlook.com</a><br>
      <a href="https://linkedin.com/in/pradeep-thallapelly-890b17312" style="color:#0284c7;">LinkedIn</a> &nbsp;|&nbsp;
      <a href="https://pradeepthallapelly369.github.io" style="color:#0284c7;">Portfolio</a> &nbsp;|&nbsp;
      <a href="https://github.com/pradeepthallapelly369" style="color:#0284c7;">GitHub</a>
    </div>
  </div>
</body>
</html>"""
    return subject, plain, html


def build_message(to_email: str, subject: str, plain: str, html: str) -> MIMEMultipart:
    msg = MIMEMultipart("mixed")
    msg["From"] = f"Pradeep Thallapelly <{GMAIL_USER}>"
    msg["To"] = to_email
    msg["Cc"] = TARGET_CC
    msg["Reply-To"] = TARGET_CC
    msg["Subject"] = subject

    alt = MIMEMultipart("alternative")
    alt.attach(MIMEText(plain, "plain", "utf-8"))
    alt.attach(MIMEText(html, "html", "utf-8"))
    msg.attach(alt)

    with open(RESUME_PDF_PATH, "rb") as f:
        part = MIMEBase("application", "pdf")
        part.set_payload(f.read())
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", f'attachment; filename="{os.path.basename(RESUME_PDF_PATH)}"')
    msg.attach(part)
    return msg


def main() -> None:
    parser = argparse.ArgumentParser(description="Send deduplicated verified migration jobs via Gmail SMTP")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--min-delay", type=float, default=15.0)
    parser.add_argument("--max-delay", type=float, default=40.0)
    args = parser.parse_args()

    if not os.path.exists(RESUME_PDF_PATH):
        raise FileNotFoundError(f"Resume not found: {RESUME_PDF_PATH}")

    unique_targets: dict[str, dict[str, str]] = {}
    for fp in CSV_FILES:
        with open(fp, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                em = (r.get("Email") or "").strip().lower()
                if em and em not in unique_targets:
                    r["_source"] = os.path.basename(fp)
                    unique_targets[em] = r

    mx_cache: dict[str, bool] = {}
    targets = list(unique_targets.items())
    sent = 0
    skipped = 0
    failed = 0
    log_rows = []

    for idx, (em, row) in enumerate(targets, 1):
        dom = em.split("@", 1)[1]
        if not has_mx_record(dom, mx_cache):
            skipped += 1
            log_rows.append([datetime.now().isoformat(), row["_source"], row.get("Company", ""), em, "SKIPPED_NO_MX"])
            continue

        subject, plain, html = build_email_bodies(row)
        if args.dry_run:
            print(f"[DRY-RUN {idx}/{len(targets)}] {em} | {row.get('Company')} | {subject}")
            sent += 1
            log_rows.append([datetime.now().isoformat(), row["_source"], row.get("Company", ""), em, "DRY_RUN"])
            continue

        msg = build_message(em, subject, plain, html)
        try:
            with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
                server.starttls(context=ssl.create_default_context())
                server.login(GMAIL_USER, GMAIL_PASS)
                server.sendmail(GMAIL_USER, [em, TARGET_CC], msg.as_string())
            sent += 1
            print(f"[{idx}/{len(targets)}] ✅ Sent to {em} (CC: {TARGET_CC}) | {row.get('Company')}")
            log_rows.append([datetime.now().isoformat(), row["_source"], row.get("Company", ""), em, "SENT"])
            if idx < len(targets):
                delay = random.uniform(args.min_delay, args.max_delay)
                print(f"    ⏳ Pacing pause: {delay:.1f}s...")
                time.sleep(delay)
        except Exception as exc:
            failed += 1
            print(f"[{idx}/{len(targets)}] ❌ Failed {em}: {exc}")
            log_rows.append([datetime.now().isoformat(), row["_source"], row.get("Company", ""), em, f"FAILED: {exc}"])

    with open(DISPATCH_LOG, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "source_csv", "company", "email", "status"])
        writer.writerows(log_rows)

    print(f"Done: sent={sent}, skipped_no_mx={skipped}, failed={failed}. Log: {DISPATCH_LOG}")


if __name__ == "__main__":
    main()
