#!/usr/bin/env python3
"""
Daily Qlik Contract Outreach Engine — Last-14-Days Only.

Design (built 2026-12-11):
  - Reads a leads CSV (default: data/qlik_contract_14d_leads.csv)
    Columns: company,role,poster_name,poster_title,email,email_confidence,
             location_type,posted_date,apply_url,skills_note,source
    email_confidence: verified | pattern-guessed | careers-inbox
  - Filters to posts on/after (today - 14 days). Rows with blank/old dates
    are SKIPPED unless --include-unknown-date is passed.
  - Dedupes against data/new_outreach_log.csv (same email+company already
    sent in last 45 days -> skip) and against itself within the run.
  - Personalizes per poster: US IT recruiter / B2B delivery consultant /
    Qlik partner / generic careers inbox.
  - Human-paced sending: random 90-240s between emails (configurable),
    max-per-run cap (default 12) to stay under Gmail daily limits and
    look human. Dry-run by default? NO — explicit --dry-run prints drafts.
  - Logs every send to data/new_outreach_log.csv with 7d/14d follow-up dates.
  - Attaches resume PDF if present (src/apps/profile/Pradeep_Thallapelly_Resume.pdf
    relative to repo root, or $RESUME_PATH).

Usage:
  python3 daily_qlik_outreach.py --dry-run
  python3 daily_qlik_outreach.py --limit 12
  python3 daily_qlik_outreach.py --leads data/qlik_contract_14d_leads.csv --limit 12

Daily automation: see run_daily_qlik.sh (cron 09:00 IST) which runs this
with --limit 12. The AGENT side (finding fresh LinkedIn posts daily) is
driven by scheduling this prompt daily in Claude — the script alone
cannot scrape LinkedIn (login-walled). The script sends + logs; the
agent refreshes the leads CSV each morning.
"""

import argparse
import csv
import os
import random
import smtplib
import sys
import time
from datetime import date, timedelta
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

# Reuse the central sender's markdown-aware HTML converter so every outreach
# path renders identical, safe HTML (escaped body, linkified URLs, bullets).
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from engine.cold_emailer import body_to_html  # noqa: E402
except Exception:  # pragma: no cover - fallback keeps script runnable standalone
    def body_to_html(body):  # type: ignore
        import html as _h
        return "<div>" + _h.escape(body).replace("\n", "<br>") + "</div>"

HERE = Path(__file__).resolve().parent
# HERE resolves through the GlobalCareer-AI-Engine symlink to
# <repo>/src/apps/GlobalCareer-AI-Engine — repo root is 3 levels up.
REPO_ROOT = HERE.parents[2]
ENV_PATH = HERE / ".env"
LOG_PATH = HERE / "data" / "new_outreach_log.csv"
DEFAULT_LEADS = HERE / "data" / "qlik_contract_14d_leads.csv"
CC_RECIPIENT = "pradeep.thallapelly369@outlook.com"

# --- Candidate constants (single source of truth, from send_xoriant_reply.py) ---
CANDIDATE = {
    "full_name": "Pradeep Thallapelly",
    "first_name": "Pradeep",
    "experience": "6+ Years",
    "email": "depradeep64@gmail.com",
    "phone": os.environ.get("CANDIDATE_PHONE", ""),
    "location": "Hyderabad, Telangana - 500081",
    "notice": "0 Days (Immediate Joiner)",
    "linkedin": "https://linkedin.com/in/pradeep-thallapelly",
    "github": "https://github.com/pradeep-thallapelly",
    "stack": "Qlik Sense, QlikView, Qlik Cloud, SQL, Python, PySpark, Databricks, AWS",
}


def load_env():
    env = {}
    if ENV_PATH.exists():
        with open(ENV_PATH, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def find_resume():
    env_path = os.environ.get("RESUME_PATH")
    candidates = []
    if env_path:
        candidates.append(Path(env_path))
    candidates += [
        REPO_ROOT / "src" / "apps" / "profile" / "Pradeep_Thallapelly_Resume.pdf",
        HERE / "Pradeep_Thallapelly_Resume.pdf",
        HERE / "assets" / "Pradeep_Thallapelly_Resume.pdf",
    ]
    # also search shallowly next to repo root
    candidates.append(Path.cwd() / "src" / "apps" / "profile" / "Pradeep_Thallapelly_Resume.pdf")
    for c in candidates:
        if c.exists():
            return c
    return None


COLUMN_ALIASES = {
    "email": ["email", "Email", "Recruiter_Email", "recruiter_email", "contact_email"],
    "company": ["company", "Company"],
    "role": ["role", "Role", "Role_Title", "role_title", "title_role"],
    "poster_name": ["poster_name", "Hiring_Manager", "hiring_manager", "Name", "name", "recruiter_name"],
    "poster_title": ["poster_title", "Title", "title", "poster_role"],
    "posted_date": ["posted_date", "Date_Posted", "date_posted", "posted", "date"],
    "apply_url": ["apply_url", "Job_URL", "job_url", "url", "link"],
    "location_type": ["location_type", "Location", "location"],
    "skills_note": ["skills_note", "skills", "notes", "Notes"],
    "source": ["source", "Channel", "channel"],
    "email_confidence": ["email_confidence", "confidence"],
}


def normalize_row(r):
    """Map legacyagent column names onto the canonical lead schema."""
    out = dict(r)
    for canonical, aliases in COLUMN_ALIASES.items():
        if (out.get(canonical) or "").strip():
            continue
        for alias in aliases:
            if alias in r and str(r.get(alias) or "").strip():
                out[canonical] = r.get(alias)
                break
    return out


def parse_iso(d):
    try:
        return date.fromisoformat(str(d).strip())
    except Exception:
        return None


def load_sent_keys():
    """Return set of (email_lower, company_lower) already contacted.

    Checks ALL three dispatch logs (the audit found zero dedupe in the
    older scripts, and sends were recorded in three files):
      - new_outreach_log.csv       (Recruiter_Email / Company)
      - expanded_dispatch_log.csv  (email / company)
      - verified_dispatch_log.csv  (email / company)
    Company matching is fuzzy: also index bare email, so a re-send to the
    same inbox under a slightly different company name is still blocked.
    """
    keys = set()
    emails_only = set()
    log_specs = [
        (LOG_PATH, "Recruiter_Email", "Company"),
        (HERE / "data" / "expanded_dispatch_log.csv", "email", "company"),
        (HERE / "data" / "verified_dispatch_log.csv", "email", "company"),
    ]
    for path, email_col, company_col in log_specs:
        if not path.exists():
            continue
        try:
            with open(path, newline="", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    em = (row.get(email_col) or "").strip().lower()
                    co = (row.get(company_col) or "").strip().lower()
                    if em:
                        keys.add((em, co))
                        emails_only.add(em)
        except Exception as e:
            print(f"⚠️ Could not read dedupe log {path.name}: {e}")
    return keys, emails_only


def poster_first_name(name):
    parts = [p for p in (name or "").split() if p]
    return parts[0] if parts else "there"


def classify(row):
    blob = " ".join(str(row.get(k, "")) for k in ("poster_title", "role", "company", "skills_note")).lower()
    if "us it" in blob or "recruiter" in blob and "us" in blob:
        return "us_it_recruiter"
    if "delivery consultant" in blob or "b2b" in blob:
        return "b2b_delivery"
    if (row.get("email_confidence") or "").strip().lower() == "careers-inbox":
        return "careers_inbox"
    return "direct_poster"


def build_email(row):
    """Return (subject, body) personalized to poster + role."""
    company = (row.get("company") or "your team").strip()
    role = (row.get("role") or "Qlik Sense Developer").strip()
    poster = (row.get("poster_name") or "").strip()
    hi = f"Hi {poster_first_name(poster)}," if poster else "Hi team,"
    loc = (row.get("location_type") or "Remote / Contract").strip()
    kind = classify(row)
    c = CANDIDATE

    subject = f"Application: {role} ({loc}) — Pradeep Thallapelly, {c['experience']} Qlik, 0-Day Notice"

    if kind == "us_it_recruiter":
        opener = (
            f"I saw your post for the {role} role at {company} and would like to apply. "
            f"I'm a {c['experience']} Qlik Sense / BI developer currently available for immediate "
            f"contract engagement (0-day notice), comfortable with EST/US overlap hours."
        )
        ctc_line = "- Rate / CTC: As per industry standard — open to discuss for the right contract"
    elif kind == "b2b_delivery":
        opener = (
            f"I saw your post — {company}'s {role} opening ({loc}, B2B contract). "
            f"I'm a {c['experience']} Qlik developer with hands-on Qlik Sense dashboard development, "
            f"performance optimization on large datasets, and Qlik administration/architecture experience — "
            f"and I'm available to start immediately on a B2B contract."
        )
        ctc_line = "- Rate: B2B contract rate negotiable — happy to share on a short call"
    elif kind == "careers_inbox":
        opener = (
            f"I'm applying for the {role} position at {company} ({loc}). "
            f"I'm a {c['experience']} Qlik Sense developer specializing in dashboard development, "
            f"data modeling, and performance tuning, available to join with 0-day notice."
        )
        ctc_line = "- Current / Expected CTC: As per industry standard / Negotiable"
    else:
        opener = (
            f"I saw your post about the {role} opportunity at {company} ({loc}) "
            f"and would like to be considered. I'm a {c['experience']} Qlik Sense developer "
            f"with strong dashboard, data-modeling, and large-dataset performance experience, "
            f"available immediately (0-day notice)."
        )
        ctc_line = "- Current / Expected CTC: As per industry standard / Negotiable"

    body = f"""{hi}

{opener}

Why I'm a strong fit:
- {c['experience']} hands-on Qlik Sense dashboard development & data visualization (plus QlikView / Qlik Cloud)
- Strong SQL + Python/PySpark for data pipelines feeding Qlik apps; Databricks/AWS lakehouse background
- Performance optimization on large datasets, set analysis, incremental/reload tuning
- Qlik administration & architecture basics (security rules, reload scheduling)

Candidate details:
- Full Legal Name: {c['full_name']}
- Experience: {c['experience']} (Qlik Sense, QlikView, Qlik Cloud, SQL, Python, Databricks)
- Email: {c['email']} / {CC_RECIPIENT}
- Phone: {c['phone']}
{ctc_line}
- Notice Period: {c['notice']}
- Current Location: {c['location']}
- Preferred: {loc} / Remote / B2B Contract
- LinkedIn: {c['linkedin']}
- GitHub: {c['github']}
- Interview Availability: Monday–Friday, 9:00 AM – 7:00 PM IST (flexible for your timezone)

My resume is attached for your review. Happy to do a quick screening call today — thanks for your time!

Best regards,
{c['full_name']}
Senior Qlik Sense Developer | {c['stack']}
Phone: {c['phone']} | Email: {c['email']}
LinkedIn: {c['linkedin']}"""
    return subject, body


def log_send(row, subject, status="Applied"):
    today = date.today()
    new_row = {
        "Date": today.isoformat(),
        "Company": (row.get("company") or "").strip(),
        "Role": (row.get("role") or "").strip(),
        "Channel": "Cold Email - Qlik Contract 14d",
        "Recruiter_Email": (row.get("email") or "").strip(),
        "Status": status,
        "Sent_Subject": subject,
        "Follow_Up_Date_7d": (today + timedelta(days=7)).isoformat(),
        "Follow_Up_Date_14d": (today + timedelta(days=14)).isoformat(),
        "Response_Received": "No",
        "Interview_Scheduled": "No",
        "Notes": (
            f"Daily Qlik outreach. Poster: {(row.get('poster_name') or 'n/a').strip()} | "
            f"{(row.get('poster_title') or '').strip()} | Posted: {(row.get('posted_date') or '').strip()} | "
            f"EmailConfidence: {(row.get('email_confidence') or '').strip()} | Source: {(row.get('source') or '').strip()} | "
            f"ApplyURL: {(row.get('apply_url') or '').strip()}"
        ),
    }
    fieldnames = list(new_row.keys())
    write_header = not LOG_PATH.exists()
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_PATH, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            w.writeheader()
        w.writerow(new_row)


def main():
    ap = argparse.ArgumentParser(description="Daily Qlik contract outreach (last 14 days)")
    ap.add_argument("--leads", default=str(DEFAULT_LEADS))
    ap.add_argument("--limit", type=int, default=12)
    ap.add_argument("--dry-run", action="store_true", help="Print drafts, send nothing")
    ap.add_argument("--include-unknown-date", action="store_true")
    ap.add_argument("--include-pattern-guessed", action="store_true",
                    help="Also send to guessed-pattern emails (bounce risk)")
    ap.add_argument("--min-delay", type=int, default=90)
    ap.add_argument("--max-delay", type=int, default=240)
    args = ap.parse_args()

    leads_path = Path(args.leads)
    if not leads_path.exists():
        print(f"❌ Leads file not found: {leads_path}")
        print("   The agent must first write data/qlik_contract_14d_leads.csv")
        return 1

    today = date.today()
    cutoff = today - timedelta(days=14)
    print(f"📅 Today {today} | 14-day cutoff {cutoff} (inclusive)")

    with open(leads_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"📥 Loaded {len(rows)} leads from {leads_path.name}")

    sent_keys, sent_emails = load_sent_keys()
    print(f"🧾 Dedupe index: {len(sent_keys)} (email,company) pairs, {len(sent_emails)} emails")
    eligible, skipped = [], []
    seen_this_run = set()
    for r in rows:
        # Normalize tolerant column names (agents/legacy files vary).
        r = normalize_row(r)
        email = (r.get("email") or "").strip().lower()
        company_key = (r.get("company") or "").strip().lower()
        if not email or "@" not in email:
            skipped.append((r, "no email")); continue
        conf = (r.get("email_confidence") or "").strip().lower()
        if conf == "pattern-guessed" and not args.include_pattern_guessed:
            skipped.append((r, "pattern-guessed email (pass --include-pattern-guessed)")); continue
        posted = parse_iso(r.get("posted_date"))
        if posted is None:
            if not args.include_unknown_date:
                skipped.append((r, "unknown post date")); continue
        elif posted < cutoff:
            skipped.append((r, f"posted {posted} before cutoff")); continue
        key = (email, company_key)
        if key in sent_keys or email in sent_emails:
            skipped.append((r, "already contacted (in dispatch logs)")); continue
        if key in seen_this_run or email in {e for e, _ in seen_this_run}:
            skipped.append((r, "duplicate in leads file")); continue
        seen_this_run.add(key)
        eligible.append(r)

    print(f"✅ Eligible: {len(eligible)} | ⏭️ Skipped: {len(skipped)}")
    for r, why in skipped:
        print(f"   skip: {(r.get('company') or '?')} / {(r.get('role') or '?')} — {why}")

    eligible = eligible[: args.limit]
    if not eligible:
        print("Nothing to send. Refresh leads (agent job) or check skips above.")
        return 0

    env = load_env()
    # NO hardcoded credential fallback (the audit found literal app-password
    # defaults in the older scripts — fail loudly instead).
    smtp_server = env.get("GMAIL_SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(env.get("GMAIL_SMTP_PORT", "587"))
    sender = env.get("GMAIL_SMTP_USER", "")
    smtp_pass = env.get("GMAIL_SMTP_PASSWORD", "")
    if not args.dry_run and (not sender or not smtp_pass):
        print("❌ GMAIL_SMTP_USER / GMAIL_SMTP_PASSWORD missing in .env — aborting.")
        return 1
    if not sender:
        sender = CANDIDATE["email"]
    resume = find_resume()
    print(f"📎 Resume: {resume if resume else 'NOT FOUND (sending without attachment)'}")

    server = None
    if not args.dry_run:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender, smtp_pass)
        print(f"🔌 Connected to {smtp_server}:{smtp_port} as {sender}")

    sent = failed = 0
    try:
        for i, row in enumerate(eligible, 1):
            subject, body = build_email(row)
            to_addr = (row.get("email") or "").strip()
            print(f"\n--- [{i}/{len(eligible)}] {row.get('company')} → {to_addr} ---")
            print(f"Subject: {subject}")
            if args.dry_run:
                print(body[:1200] + "\n...[truncated]")
                continue

            msg = MIMEMultipart()
            msg["From"] = sender
            msg["To"] = to_addr
            msg["Cc"] = CC_RECIPIENT
            msg["Subject"] = subject
            # Plain + markdown-aware HTML alternative (single body, safe HTML)
            alt = MIMEMultipart("alternative")
            alt.attach(MIMEText(body, "plain"))
            alt.attach(MIMEText(body_to_html(body), "html"))
            msg.attach(alt)
            # Resume attachment is MANDATORY — refuse to send without it.
            if not resume:
                print(f"❌ Refusing to send to {to_addr}: resume PDF not found. Skipping.")
                failed += 1
                continue
            with open(resume, "rb") as fh:
                part = MIMEApplication(fh.read(), _subtype="pdf")
                part.add_header("Content-Disposition", "attachment", filename=resume.name)
                msg.attach(part)
            try:
                server.sendmail(sender, [to_addr, CC_RECIPIENT], msg.as_string())
                log_send(row, subject)
                sent += 1
                print(f"✅ Sent + logged ({row.get('company')})")
            except Exception as e:
                failed += 1
                print(f"❌ FAILED {to_addr}: {e}")
                log_send(row, subject, status="Failed")

            if i < len(eligible):
                wait = random.randint(args.min_delay, args.max_delay)
                print(f"⏳ Human-paced pause {wait}s before next email...")
                time.sleep(wait)
    finally:
        if server:
            server.quit()

    print(f"\n🏁 Done. Sent: {sent} | Failed: {failed} | Dry-run: {args.dry_run}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
