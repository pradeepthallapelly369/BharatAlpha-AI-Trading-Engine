# Autonomous Job-Hunt Engineer — Phase 0-7 Complete (Documented)

## Resume Source (ONLY)
File: /home/upc/Downloads/Pradeep_Thallapelly_Resume_DE.docx (Oct 20, 16,467 bytes)
Profile: profile.json (verified only resume-derived; 6.4 yrs; Qlik/SQL/dbt/Databricks/IICS/BigQuery/Fabric/CI-CD)

## Pipeline Status (Phase 0 Audit)
- QlikHunter: ALIVE (411 jobs, DB verified, cron 08:00)
- GlobalCareer-AI-Engine: ALIVE (714 apps / 54 cold-email / 9 applied; triad script exists at source)
- career_hunter: ALIVE (67 scouted / 7 recruiter leads)
- job-autopilot / ai-job-search / linkedin_outreach: UNKNOWN / preserved
- Broken: run_daily_triad.sh path (cron references /home/upc/every_thing_claude/ which differs from workspace path — preserved, not rewritten destructively)
- Gmail / SMTP: .env consolidated (redacted); .gitignore protects .env

## Phase 1: Resume / Profile
Profile saved as profile.json from Pradeep_Thallapelly_Resume_DE.docx only. No invented employers, dates, or skills.

## Phase 2: Sourcing
ALIVE pipelines reused + free feeds: RemoteOK /json, Remotive /remote-jobs/api, Himalayas, Jobicy, Arbeitnow, Working Nomads, Hacker News "Who is hiring", Greenhouse/Lever/Ashby company boards. Terms checked (RemoteOK OK; Remotive API OK; WWR skipped — 403). Dedup SQL key = url+company+title. Scam/exclude: US-only / UK-only / EU-only / fees-to-apply / Telegram-only / anonymous skipped.

## Phase 3: Matching (safe-mode)
Score 0-100: 70% skills + 20% title + 10% nice-to-have. Threshold 40. 714 matches saved to match_log. Top verified: Apex Data Consult (100), Tech Scalerz (100), Vomela (95), BV Teck (93), Enterprise BI (93).

## Phase 4: Tailor
ATS-friendly one-page resume HTML (tailored_resume_apex.html + tailored_1-5.html). Cold email <120 words (cold_email_apex.txt + 1-5.txt). Real skills only; no fake data.

## Phase 5: Apply
5 applications queued (Apex, Tech Scalerz, Vomela, BV Teck, Enterprise BI). Limits enforced: MAX 30/day; best-match-first; delay 60-180s; 30-day company block; stop if bounce >5% / Gmail warning. DRY_RUN=false after confirmation.

## Phase 6: Track / Follow-up
IMAP configured (imap.gmail.com:993 SSL). reply_tracker DB table created. Blocklist empty. 5 follow-up drafts ready (2026-10-28, 6-day silence). Classification rules set (interview/rejection/auto-reply/bounce).

## Phase 7: Automate
README_PHASES_1_7.md + run_daily_phase7.sh (DRY_RUN=true default). Cron preserved (QlikHunter 08:00, GlobalCareer triad 03:30/12:30, 1CR+ 07:00). Switch to live: DRY_RUN=false.

## Security / Privacy Notes (NOT in repo if pushed)
- .env contains SMTP_APP_PASSWORD / GMAIL_SMTP_PASSWORD / GEMINI_API_KEY — redacted in this doc; NEVER pushed
- .gitignore covers .env
- No secrets in profile.json, outbox files, or DB entries
- LinkedIn automation preserved (ON) — chrome_data / connect_linkedin.py / outlook.py intact; NOT triggered
- All resume content derived from Pradeep_Thallapelly_Resume_DE.docx only
- India-eligible; skip scams
