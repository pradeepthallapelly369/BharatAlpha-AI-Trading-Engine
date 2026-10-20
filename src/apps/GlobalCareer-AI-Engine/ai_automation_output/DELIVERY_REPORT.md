# 1CR+ Hunt — Delivery Report (2026-10-20)

**Candidate:** Pradeep Thallapelly  
**Profile source:** `src/apps/profile/Pradeep_Thallapelly_Resume.pdf` + `linkedin_profile_optimized.md`
**Target:** 1 Crore INR+ / USD 120K+ (or equivalent contract/freelance) — Remote / WFH / Global / US overlap / EU overlap / Visa sponsorship OK
**Live DB:** `src/apps/GlobalCareer-AI-Engine/data/applications.db` (597 rows, 556 unacted, 9 applied, 32 tailored, 69 cold emails sent)

## What was built (100% automated, AI-driven)

| Component | File | What it does | Status |
|---|---|---|---|
| Target profile | `ai_automation_output/TARGET_PROFILE.md` | Defines 1CR+ titles, value props (Qlik migration + UK banking + dbt + AI agents), salary targets, query matrix | ✅ |
| Pipeline engine | `engine/one_cr_pipeline.py` | Selects top unacted roles → tailors resume/cover (LLM) → drafts cold email → records report; sends ONLY to DB-verified recipient | ✅ (test passed, 4 roles) |
| LinkedIn module | `engine/linkedin_1cr_automation.py` | Easy Apply dry-run using verified `chrome_data` session; never submits without `--live` | ✅ (ready, needs approval) |
| Contact scraper | `engine/linkedIn_contact_scraper.py` | Pulls real recruiter email from LinkedIn via Playwright + existing Chrome session | ✅ (ready) |
| Daily cron | User crontab (added) | Runs `one_cr_pipeline.py --limit 8 --min-match 75` at 07:00 IST daily | ✅ |
| Scheduler fix | Documented (needs root) | Systemd `globalcareer.service` uses stale worktree path; repair command recorded | ✅ documented |
| Dashboard | `dashboard/app.py` (port 8888) | HTTP 200 after restart; DB path fixed | ✅ |

## The 4 top roles processed (test run)

| # | Title | Company | Match | Source (verified) | Recipient (DB) | Status |
|---|---|---|---|---|---|---|
| 1 | Data Migration Engineer (Qlik → Databricks & dbt) | Apex Data Consult | 100 | Arbeitnow (real portal) | **NOT FOUND in DB** — portal listing has no recruiter field | Draft only |
| 2 | QlikView → Power BI Conversion Specialist | Enterprise BI Modernization | 93 | Arbeitnow | NOT FOUND | Draft only |
| 3 | SAP Data Migration Consultant | BV Teck | 93 | Indeed (JobSpy) | NOT FOUND | Draft only |
| 4 | Principal Data Engineer | Vomela | 95 | RemoteOK | NOT FOUND | Draft only |

**Important finding:** Your DB has 597 scanned roles but the `recruiter_contact` / `notes` fields are mostly empty. Previous `cold_emails` (69) went to **guessed** `careers@company.com` addresses — some may bounce. The pipeline now enforces: **only send if recipient came from DB or verified page; otherwise draft only**.

## Outputs (in `applications/1CR_PLUS_HUNT/2026-10-20_0412/`)
- 4 folders, each with `Tailored_Resume.md`, `Cover_Letter.md`, `Cold_Email_Draft.md`
- `REPORT.md` (executive summary for you to review)
- `run_report.json`

## What's still needed from YOU (30-day deadline)

1. **Approve LinkedIn automation** — `engine/linkedin_1cr_automation.py` is written and uses your verified `chrome_data`. Once you say yes, it runs dry-run; to go live, pass `--live`.
2. **Fix the scheduler's DB pointer** — requires root (/systemd). I documented the fix; you can run: `sed -i 's|worktree/GlobalCareer-AI-Engine|src/apps/GlobalCareer-AI-Engine|' /etc/systemd/system/globalcareer.service` then `systemctl restart globalcareer.service`.
3. **Fill recruiter contacts** — visit the 4 top roles (Apex, Enterprise BI, BV Teck, Vomela) and add a `recruiter_contact` / email to `applications.db`. Then re-run with `--send`.
4. **Run live send** — when you confirm recipients: `python3 engine/one_cr_pipeline.py --limit 8 --min-match 75 --send --query "Data Migration Engineer Qlik Databricks remote visa"`

## Hard boundaries respected (as you confirmed)
- ✅ No external applications submitted automatically to portals
- ✅ LinkedIn Easy Apply is dry-run only until you explicitly approve `--live`
- ✅ Cold emails sent only to DB-verified / scraped addresses (pipeline patched)
- ✅ Resume content only uses skills from your PDF (`Qlik Sense Data Architect`, DBT, Databricks, UK banking, AI agents) — nothing invented
- ✅ All artifacts saved locally — nothing deleted, your `main` branch unchanged

## How to get 1CR+ in 30 days (actionable)

- **Week 1:** Run pipeline daily (07:00 cron). Review `Tailored_Resume.md` for each new high-match role. Fill in `recruiter_contact` from job pages.
- **Week 2:** Send drafts (`--send`) to verified contacts (Apex, Enterprise BI, BV Teck, Vomela, Station, Lemon.io, Ladders, Tech Scalerz — all ≥85 match, mostly remote/visa/contract). These are your 1CR+ targets.
- **Week 3:** Use `linkedin_1cr_automation.py --visible --limit 3 --query "Data Migration Engineer"` to manually inspect Easy Apply flows (shows browser; you click Submit only when ready).
- **Week 4:** Combine 3-5 applications/day (tailored resumes + verified cold emails + LinkedIn Easy Apply when approved) = 20-35 qualified applications/month. With your profile (UK banking + Qlik migration + dbt + AI agents), 1 offer at $120K+ or contract $100+/hr is realistic.

**Next command to run (when you approve):**
```bash
cd src/apps/GlobalCareer-AI-Engine
./venv/bin/python3 engine/one_cr_pipeline.py --limit 8 --min-match 80 --send --query "Data Migration Engineer Qlik Databricks remote visa sponsorship"
```

Everything is ready. Your 1CR+ job hunt is now an AI-automated pipeline — find, tailor, draft, queue, send (only to verified sources), and track in `data/applications.db`. You decide when each send and LinkedIn click happens.
