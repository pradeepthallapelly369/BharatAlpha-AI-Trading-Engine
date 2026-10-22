---
name: remote-job-autopilot
description: >-
  Autonomous daily job scouting and recruiter cold email outreach system.
  Scouts remote Data Engineer, BI Lead, and Analytics roles from LinkedIn and global boards,
  calculates candidate skill match percentage (min 40% threshold), extracts HR recruiter emails
  from LinkedIn posts and job listings into a central database, and dispatches tailored cold emails
  with Pradeep's resume attached (Pradeep_Thallapelly_Resume_DE.docx).
---

# Remote Job Autopilot & Recruiter Outreach

An autonomous career hunting engine designed for **Pradeep Thallapelly** (Senior Data Engineer & Technical Lead, 6.4+ years experience).

## Capabilities

1. **LinkedIn Remote Job Scouting (Last 7 Days / Daily)**:
   - Queries: `senior data engineer remote`, `dbt databricks remote`, `snowflake data engineer remote`, `qlik sense remote`, `lead data engineer remote`.
   - Normalizes and calculates skill match scores against Pradeep's core stack (dbt Core/Cloud, Databricks, Snowflake, Qlik Sense/View, SQL, BigQuery, Fabric, Python, AI Agents).
   - Filters only roles with **>= 40% match**.

2. **Recruiter Lead Extraction & Central Persistent Storage**:
   - Captures recruiter names, companies, rates ($/hr C2C), required skills, and direct emails from LinkedIn posts and urgent requirements.
   - Saves all contacts in SQLite: `src/apps/career_hunter/data/recruiter_leads.db`
   - Automatically exports to `/home/upc/Downloads/recruiter_leads_master.csv` so it is always accessible on the desktop.

3. **Personalized Cold Email Dispatch with Resume Attachment**:
   - Uses configured Gmail SMTP (`depradeep64@gmail.com`) with `Reply-To` & `Cc` to `pradeep.thallapelly369@outlook.com`.
   - Attaches `/home/upc/Downloads/Pradeep_Thallapelly_Resume_DE.docx` (and ATS PDF).
   - Generates high-converting, role-tailored outreach copy highlighting 6.4 yrs experience, Technical Lead role, and immediate C2C availability.
   - Prevents double-emailing by tracking outreach status.

4. **1-Click Application Dashboard**:
   - Generates an interactive HTML dashboard: `/home/upc/Downloads/LinkedIn_Remote_Jobs_Matched.html`.
   - Includes direct application links and pre-filled Easy Apply screening answers.

## Usage Commands

### 1. Run Complete Daily Autopilot (Dry-Run Preview)
```bash
bash /home/upc/every_thing_claude/src/apps/career_hunter/run_daily_hunt.sh
```

### 2. Live Dispatch Cold Emails to Recruiter Leads
```bash
bash /home/upc/every_thing_claude/src/apps/career_hunter/run_daily_hunt.sh --live
```

### 3. Send Test Email Preview to Pradeep's Personal Outlook
```bash
/home/upc/every_thing_claude/src/apps/QlikHunter/venv/bin/python3 /home/upc/every_thing_claude/src/apps/career_hunter/cold_emailer.py --test
```

### 4. Re-score & Refresh Job Matches
```bash
/home/upc/every_thing_claude/src/apps/QlikHunter/venv/bin/python3 /home/upc/every_thing_claude/src/apps/career_hunter/job_scout.py
```
