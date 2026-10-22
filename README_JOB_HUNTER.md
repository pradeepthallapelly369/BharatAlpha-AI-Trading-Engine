# 🚀 Autonomous Job Hunting & Recruiter Outreach Engine
**Candidate**: Pradeep Thallapelly — Senior Data Engineer & Technical Lead (6.4+ Years Experience)  
**Location**: Hyderabad, India (IST) | **Target**: Global Remote (USD / EUR / GBP / INR Contract)

---

## 📌 Architecture & Implemented Phases

| Phase | Module | Functionality & Source of Truth |
| :--- | :--- | :--- |
| **Phase 0** | Workspace Audit | Diagnosed all pipelines, crons, DBs & Gmail IMAP metrics. Symlink `/home/upc/every_thing_claude/GlobalCareer-AI-Engine` created to fix broken cron paths. |
| **Phase 1** | [profile.json](file:///home/upc/every_thing_claude/profile.json) | Grounded exclusively in `/home/upc/Downloads/Pradeep_Thallapelly_Resume_Senior_DE.docx`. No invented skills or titles. |
| **Phase 2** | [sourcing_hub.py](file:///home/upc/every_thing_claude/src/apps/GlobalCareer-AI-Engine/engine/sourcing_hub.py) | Ingests from RemoteOK, Remotive, Himalayas, Jobicy, Arbeitnow, WeWorkRemotely, WorkingNomads, HackerNews, Greenhouse/Ashby, and IMAP email alerts. Deduplicates by URL & company+title into SQLite. |
| **Phase 3** | [matching_engine.py](file:///home/upc/every_thing_claude/src/apps/GlobalCareer-AI-Engine/engine/matching_engine.py) | Scores 0-100: 70% must-haves (dbt, Databricks, SQL, Qlik, BigQuery, Fabric), 20% title/seniority, 10% nice-to-haves. Filters out non-India restrictions & scams. Threshold >= 40. |
| **Phase 4** | [tailor_engine.py](file:///home/upc/every_thing_claude/src/apps/GlobalCareer-AI-Engine/engine/tailor_engine.py) | Generates ATS-friendly 1-page PDF resumes using ReportLab & personalized plain-text cold emails (<120 words) with 2 specific experience links. Outputs to `outbox/`. |
| **Phase 5** | [apply_dispatcher.py](file:///home/upc/every_thing_claude/src/apps/GlobalCareer-AI-Engine/engine/apply_dispatcher.py) | Dispatches emails via Gmail SMTP (`smtp.gmail.com:587`). Defaults to `DRY_RUN=true`. Enforces max 30/day, 60-180s delay, 30-day company dedupe & 5% bounce circuit breaker. Queues web forms. |
| **Phase 6** | [reply_tracker.py](file:///home/upc/every_thing_claude/src/apps/GlobalCareer-AI-Engine/engine/reply_tracker.py) | Read-only IMAP scanner. Classifies incoming replies (interview, rejection, auto-reply, bounce). Identifies 6-day silence follow-up candidates and manages opt-out blocklist. |
| **Phase 7** | [run_daily_job_hunt.sh](file:///home/upc/every_thing_claude/run_daily_job_hunt.sh) | Daily automated cron runner at 08:30 IST logging to `logs/job_hunt_*.log`. |

---

## 🛠️ How to Run

### 1. Run Complete Daily Cycle (Dry-Run / Preview Mode — Safe)
```bash
bash /home/upc/every_thing_claude/run_daily_job_hunt.sh
```
*Writes all tailored resumes and cold emails to `outbox/`. No live emails are sent.*

### 2. Run Specific Phase Manually
```bash
# Sourcing only (Phase 2)
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --phase 2

# Matching & Scoring only (Phase 3)
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --phase 3 --min-match 40

# Resume & Email Tailoring only (Phase 4)
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --phase 4 --limit 10

# Dispatch Preview only (Phase 5)
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --phase 5

# Reply Tracker & Follow-Up check (Phase 6)
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --phase 6
```

---

## 🔥 How to Switch from Dry-Run to LIVE Mode

When you are ready to send real applications:

```bash
# Option A: One-off live run via CLI
bash /home/upc/every_thing_claude/run_daily_job_hunt.sh --live

# Option B: Run master controller with live flag
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --live --limit 10
```

---

## ⏸️ How to Pause or Stop Automation

To pause or temporarily disable the daily automated cron job:

```bash
# View existing crontab
crontab -l

# Comment out the job hunter line
crontab -e
# Prefix with # :
# 30 8 * * * /home/upc/every_thing_claude/run_daily_job_hunt.sh >> /home/upc/every_thing_claude/logs/daily_job_hunt_cron.log 2>&1
```

---

## 📁 Key Directories & Databases

- **Profile Truth**: [profile.json](file:///home/upc/every_thing_claude/profile.json)
- **Application Outbox**: [outbox/](file:///home/upc/every_thing_claude/outbox/)
- **Run Logs**: [logs/](file:///home/upc/every_thing_claude/logs/)
- **SQLite Database**: [src/apps/GlobalCareer-AI-Engine/data/applications.db](file:///home/upc/every_thing_claude/src/apps/GlobalCareer-AI-Engine/data/applications.db)
