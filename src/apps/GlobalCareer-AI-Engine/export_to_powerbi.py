#!/usr/bin/env python3
"""
Power BI Data Modeling & Export Pipeline
Pradeep Thallapelly — Global Career AI Engine

Exports:
1. Fact_Applications (CSV)
2. Fact_ColdEmails (CSV)
3. Dim_Jobs (CSV)
4. Dim_Contacts (CSV)
5. Dim_Date (CSV)
6. Summary_KPIs (CSV)
7. Career_Pipeline_PBI_Master.xlsx (Consolidated multi-tab Excel workbook)
8. PowerBI_Semantic_Model_Guide.md (Complete DAX measures & Star Schema Blueprint)
"""

import os
import re
import json
import sqlite3
import pandas as pd
from datetime import datetime, timedelta
try:
    from deltalake import write_deltalake
except ImportError:
    write_deltalake = None

WORKSPACE_ROOT = os.environ.get("WORKSPACE_ROOT", "/home/upc/every_thing_claude")
DB_PATH = os.path.join(WORKSPACE_ROOT, "src", "apps", "GlobalCareer-AI-Engine", "data", "applications.db")
OUTPUT_DIR = os.path.join(WORKSPACE_ROOT, "powerbi_data")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_match_band(score):
    if score >= 80:
        return "80-100% High"
    elif score >= 60:
        return "60-79% Medium"
    elif score >= 40:
        return "40-59% Qualified"
    else:
        return "<40% Low"

def export_powerbi_data():
    print("="*75)
    print("📊 EXPORTING CAREER PIPELINE DATA FOR POWER BI")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}")
    print(f"Destination: {OUTPUT_DIR}")
    print("="*75)

    conn = sqlite3.connect(DB_PATH)

    # 1. Fact_Applications
    df_apps = pd.read_sql_query("SELECT * FROM applications", conn)
    df_apps["match_score"] = pd.to_numeric(df_apps["match_score"], errors="coerce").fillna(0).astype(int)
    df_apps["Match_Score_Band"] = df_apps["match_score"].apply(get_match_band)
    df_apps["Has_Recruiter_Email"] = df_apps["recruiter_contact"].apply(lambda x: 1 if x and "@" in str(x) else 0)
    df_apps["Applied_Date"] = pd.to_datetime(df_apps["applied_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df_apps["Created_Date"] = pd.to_datetime(df_apps["created_at"], errors="coerce").dt.strftime("%Y-%m-%d")
    df_apps["Platform"] = df_apps["url"].apply(lambda u: "LinkedIn" if "linkedin.com" in str(u) else ("Indeed" if "indeed.com" in str(u) else "Direct / Web Portal"))

    apps_rename = {
        "id": "Application_ID",
        "title": "Job_Title",
        "company": "Company_Name",
        "location": "Location",
        "region": "Region",
        "url": "Job_URL",
        "salary": "Salary_Text",
        "currency": "Currency",
        "job_type": "Work_Type",
        "match_score": "Match_Score",
        "status": "Application_Status",
        "source": "Source_Portal",
        "recruiter_contact": "Recruiter_Contact",
        "cold_email_sent": "Is_Cold_Email_Sent",
        "tags": "Matched_Skills"
    }
    cols_to_keep = [k for k in apps_rename.keys() if k in df_apps.columns]
    df_fact_apps = df_apps[cols_to_keep + ["Match_Score_Band", "Has_Recruiter_Email", "Applied_Date", "Created_Date", "Platform"]].rename(columns=apps_rename)
    
    apps_csv_path = os.path.join(OUTPUT_DIR, "Fact_Applications.csv")
    df_fact_apps.to_csv(apps_csv_path, index=False)
    print(f"✅ Exported Fact_Applications: {len(df_fact_apps)} rows -> {apps_csv_path}")

    # 2. Fact_ColdEmails
    df_emails = pd.read_sql_query("SELECT * FROM cold_emails", conn)
    df_emails["Sent_DateTime"] = pd.to_datetime(df_emails["sent_at"], errors="coerce")
    df_emails["Sent_Date"] = df_emails["Sent_DateTime"].dt.strftime("%Y-%m-%d")
    df_emails["Sent_Hour"] = df_emails["Sent_DateTime"].dt.hour
    df_emails["Recipient_Domain"] = df_emails["to_email"].apply(lambda e: str(e).split("@")[-1] if "@" in str(e) else "")
    df_emails["Body_Word_Count"] = df_emails["body"].apply(lambda b: len(str(b).split()) if b else 0)

    emails_rename = {
        "id": "Email_ID",
        "job_id": "Job_ID",
        "to_email": "Recipient_Email",
        "subject": "Subject_Line",
        "status": "Delivery_Status"
    }
    cols_to_keep = [k for k in emails_rename.keys() if k in df_emails.columns]
    df_fact_emails = df_emails[cols_to_keep + ["Sent_Date", "Sent_Hour", "Recipient_Domain", "Body_Word_Count"]].rename(columns=emails_rename)

    emails_csv_path = os.path.join(OUTPUT_DIR, "Fact_ColdEmails.csv")
    df_fact_emails.to_csv(emails_csv_path, index=False)
    print(f"✅ Exported Fact_ColdEmails: {len(df_fact_emails)} rows -> {emails_csv_path}")

    # 3. Dim_Jobs
    df_jobs = pd.read_sql_query("SELECT * FROM jobs", conn)
    df_jobs["Date_Posted"] = pd.to_datetime(df_jobs["date_posted"], errors="coerce", utc=True).dt.strftime("%Y-%m-%d")
    df_jobs["Description_Snippet"] = df_jobs["description"].apply(lambda d: str(d)[:300] if d else "")
    
    jobs_rename = {
        "id": "Job_ID",
        "title": "Job_Title",
        "company": "Company_Name",
        "location": "Location",
        "url": "Job_URL",
        "salary": "Salary",
        "currency": "Currency",
        "source": "Source",
        "remote_type": "Remote_Type"
    }
    cols_to_keep = [k for k in jobs_rename.keys() if k in df_jobs.columns]
    df_dim_jobs = df_jobs[cols_to_keep + ["Date_Posted", "Description_Snippet"]].rename(columns=jobs_rename)

    jobs_csv_path = os.path.join(OUTPUT_DIR, "Dim_Jobs.csv")
    df_dim_jobs.to_csv(jobs_csv_path, index=False)
    print(f"✅ Exported Dim_Jobs: {len(df_dim_jobs)} rows -> {jobs_csv_path}")

    # 4. Dim_Contacts
    df_contacts = pd.read_sql_query("SELECT * FROM contacts", conn)
    df_contacts["Domain"] = df_contacts["email"].apply(lambda e: str(e).split("@")[-1] if "@" in str(e) else "")
    df_contacts["Created_Date"] = pd.to_datetime(df_contacts["created_at"], errors="coerce").dt.strftime("%Y-%m-%d")

    contacts_rename = {
        "id": "Contact_ID",
        "job_id": "Job_ID",
        "name": "Contact_Name",
        "title": "Contact_Title",
        "company": "Company_Name",
        "email": "Contact_Email",
        "source": "Source_Context",
        "notes": "Notes"
    }
    cols_to_keep = [k for k in contacts_rename.keys() if k in df_contacts.columns]
    df_dim_contacts = df_contacts[cols_to_keep + ["Domain", "Created_Date"]].rename(columns=contacts_rename)

    contacts_csv_path = os.path.join(OUTPUT_DIR, "Dim_Contacts.csv")
    df_dim_contacts.to_csv(contacts_csv_path, index=False)
    print(f"✅ Exported Dim_Contacts: {len(df_dim_contacts)} rows -> {contacts_csv_path}")

    # 5. Dim_Date (Power BI Time Intelligence Calendar)
    min_date = datetime(2026, 8, 1)
    max_date = datetime(2026, 12, 31)
    date_list = [min_date + timedelta(days=x) for x in range((max_date - min_date).days + 1)]

    df_date = pd.DataFrame({"Date": date_list})
    df_date["DateKey"] = df_date["Date"].dt.strftime("%Y%m%d").astype(int)
    df_date["Date_String"] = df_date["Date"].dt.strftime("%Y-%m-%d")
    df_date["Year"] = df_date["Date"].dt.year
    df_date["YearMonth"] = df_date["Date"].dt.strftime("%Y-%m")
    df_date["Month"] = df_date["Date"].dt.month
    df_date["Month_Name"] = df_date["Date"].dt.strftime("%B")
    df_date["Month_Short"] = df_date["Date"].dt.strftime("%b")
    df_date["Quarter"] = "Q" + df_date["Date"].dt.quarter.astype(str)
    df_date["YearQuarter"] = df_date["Year"].astype(str) + " " + df_date["Quarter"]
    df_date["Week_Of_Year"] = df_date["Date"].dt.isocalendar().week
    df_date["Day_Of_Month"] = df_date["Date"].dt.day
    df_date["Day_Of_Week"] = df_date["Date"].dt.dayofweek + 1
    df_date["Day_Name"] = df_date["Date"].dt.strftime("%A")
    df_date["Is_Weekend"] = df_date["Day_Of_Week"].apply(lambda d: 1 if d in [6, 7] else 0)

    date_csv_path = os.path.join(OUTPUT_DIR, "Dim_Date.csv")
    df_date.to_csv(date_csv_path, index=False)
    print(f"✅ Exported Dim_Date: {len(df_date)} calendar dates -> {date_csv_path}")

    # 6. Summary_KPIs
    total_jobs = len(df_dim_jobs)
    total_apps = len(df_fact_apps)
    applied_count = len(df_fact_apps[df_fact_apps["Application_Status"] == "Applied"])
    queued_count = len(df_fact_apps[df_fact_apps["Application_Status"] == "Queued_Manual"])
    shortlisted_count = len(df_fact_apps[df_fact_apps["Application_Status"] == "Shortlisted"])
    cold_emails_sent = len(df_fact_emails)
    verified_contacts = len(df_dim_contacts)
    avg_score = round(df_fact_apps["Match_Score"].mean(), 1) if not df_fact_apps.empty else 0
    today_str = datetime.now().strftime("%Y-%m-%d")
    emails_today = len(df_fact_emails[df_fact_emails["Sent_Date"] == today_str])

    df_kpi = pd.DataFrame([{
        "Metric": "Total Jobs Sourced in DB", "Value": total_jobs, "Category": "Sourcing",
    }, {
        "Metric": "Total Shortlisted Roles", "Value": len(df_fact_apps[df_fact_apps["Match_Score"] >= 40]), "Category": "Evaluation",
    }, {
        "Metric": "Total Direct Applications Submitted", "Value": applied_count, "Category": "Application",
    }, {
        "Metric": "Total Web Portals Queued", "Value": queued_count, "Category": "Application",
    }, {
        "Metric": "Total Cold Emails Dispatched", "Value": cold_emails_sent, "Category": "Outreach",
    }, {
        "Metric": "Cold Emails Dispatched Today", "Value": emails_today, "Category": "Outreach",
    }, {
        "Metric": "Verified Recruiter Contacts Extracted", "Value": verified_contacts, "Category": "Outreach",
    }, {
        "Metric": "Average Match Score", "Value": avg_score, "Category": "Quality",
    }, {
        "Metric": "Candidate Name", "Value": "Pradeep Thallapelly", "Category": "Candidate",
    }, {
        "Metric": "Candidate Headline", "Value": "Senior BI Developer | Data Engineer | Technical Lead", "Category": "Candidate",
    }, {
        "Metric": "Candidate Experience", "Value": "6.4+ Years", "Category": "Candidate",
    }, {
        "Metric": "Dataset Last Refresh", "Value": datetime.now().strftime("%Y-%m-%d %H:%M:%S IST"), "Category": "System",
    }])

    kpi_csv_path = os.path.join(OUTPUT_DIR, "Summary_KPIs.csv")
    df_kpi.to_csv(kpi_csv_path, index=False)
    print(f"✅ Exported Summary_KPIs -> {kpi_csv_path}")

    # 7. Career_Pipeline_PBI_Master.xlsx
    excel_path = os.path.join(OUTPUT_DIR, "Career_Pipeline_PBI_Master.xlsx")
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        df_kpi.to_excel(writer, sheet_name="Summary_KPIs", index=False)
        df_fact_apps.to_excel(writer, sheet_name="Fact_Applications", index=False)
        df_fact_emails.to_excel(writer, sheet_name="Fact_ColdEmails", index=False)
        df_dim_contacts.to_excel(writer, sheet_name="Dim_Contacts", index=False)
        df_dim_jobs.head(500).to_excel(writer, sheet_name="Dim_Jobs_Sample", index=False)
        df_date.to_excel(writer, sheet_name="Dim_Date", index=False)
    print(f"✅ Exported Consolidated Excel: {excel_path}")

    # 8. PowerBI_Semantic_Model_Guide.md
    guide_path = os.path.join(OUTPUT_DIR, "PowerBI_Semantic_Model_Guide.md")
    with open(guide_path, "w", encoding="utf-8") as gf:
        gf.write(f"""# 📊 Power BI Dashboard Modeling & Architecture Guide
**Dataset**: Global Career AI Engine — Career Pipeline Master  
**Candidate**: Pradeep Thallapelly (Senior Data Engineer & Technical Lead — 6.4+ YoE)  
**Last Refresh**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}

---

## 🏗️ 1. Star Schema Architecture

```mermaid
erDiagram
    Dim_Date ||--o{{ Fact_Applications : "DateKey -> Applied_Date"
    Dim_Date ||--o{{ Fact_ColdEmails : "DateKey -> Sent_Date"
    Dim_Jobs ||--o{{ Fact_Applications : "Job_ID -> Application_ID"
    Dim_Contacts ||--o{{ Fact_ColdEmails : "Contact_Email -> Recipient_Email"
    Dim_Contacts ||--o{{ Fact_Applications : "Company_Name -> Company_Name"

    Fact_Applications {{
        string Application_ID PK
        string Job_Title
        string Company_Name
        int Match_Score
        string Match_Score_Band
        string Application_Status
        string Source_Portal
        string Platform
        date Applied_Date FK
        date Created_Date
        int Has_Recruiter_Email
    }}

    Fact_ColdEmails {{
        int Email_ID PK
        string Job_ID FK
        string Recipient_Email
        string Recipient_Domain
        string Subject_Line
        date Sent_Date FK
        int Sent_Hour
        string Delivery_Status
        int Body_Word_Count
    }}

    Dim_Jobs {{
        string Job_ID PK
        string Job_Title
        string Company_Name
        string Location
        string Remote_Type
        string Salary
        string Currency
        string Source
        date Date_Posted
    }}

    Dim_Contacts {{
        int Contact_ID PK
        string Company_Name
        string Contact_Name
        string Contact_Title
        string Contact_Email
        string Domain
    }}

    Dim_Date {{
        date Date PK
        int Year
        string Month_Name
        string Quarter
        int Week_Of_Year
        int Day_Of_Week
        string Day_Name
        int Is_Weekend
    }}
```

---

## 📐 2. Essential DAX Measures (Copy & Paste)

Create a dedicated **`_Measures`** table in Power BI Desktop and paste these measures:

### Core Volumes
```dax
Total Jobs Sourced = COUNTROWS(Dim_Jobs)

Total Applications = COUNTROWS(Fact_Applications)

Total Applications Submitted = 
CALCULATE(
    COUNTROWS(Fact_Applications),
    Fact_Applications[Application_Status] = "Applied"
)

Total Portals Queued = 
CALCULATE(
    COUNTROWS(Fact_Applications),
    Fact_Applications[Application_Status] = "Queued_Manual"
)

Total Cold Emails Sent = COUNTROWS(Fact_ColdEmails)

Total Verified HR Contacts = COUNTROWS(Dim_Contacts)
```

### Quality & Performance
```dax
Avg Match Score = AVERAGE(Fact_Applications[Match_Score])

High Match Roles (80%+) = 
CALCULATE(
    COUNTROWS(Fact_Applications),
    Fact_Applications[Match_Score] >= 80
)

High Match % = 
DIVIDE([High Match Roles (80%+)], [Total Applications], 0)

HR Outreach Conversion % = 
DIVIDE([Total Applications Submitted], [Total Applications], 0)

Cold Emails Sent Today = 
CALCULATE(
    COUNTROWS(Fact_ColdEmails),
    Fact_ColdEmails[Sent_Date] = TODAY()
)
```

---

## 🎨 3. Recommended Visualizations & Dashboard Layout

### Page 1: Executive Career Pipeline (Dark Theme / Slate & Neon Accent)
- **Top KPI Cards**: Total Sourced | Total Cold Emails Sent | Direct Applications | Avg Match Score | Verified HRs
- **Funnel Chart**: Sourced Jobs (735) -> Shortlisted (194) -> Web Queued (115) -> Dispatched / Applied (56)
- **Donut Chart**: Applications by Platform (LinkedIn vs Indeed vs Direct Web Portals)
- **Bar Chart**: Top 10 Sourcing Portals by High-Match Roles
- **Histogram**: Match Score Distribution (Bands: <40%, 40-59%, 60-79%, 80-100%)

### Page 2: Recruiter Outreach & Email Analytics
- **Area Chart**: Daily Cold Emails Sent over Time (Dim_Date[Date])
- **Heatmap Matrix**: Sends by Day of Week vs Hour of Day (Best open rates)
- **Table / Matrix**: Recruiter Directory (Company | HR Email | Domain | Role Focus | Last Email Subject | Delivery Status)
- **Treemap**: Recruiter Email Domains (@gmail, @company-domains, @greenhouse, @workday)

### Page 3: Job Shortlist & 1-Click Application Manager
- **Filter Slicers**: Match Score Band | Status | Platform | Source
- **Interactive Grid**: Role Title | Company | Match Score | Skills | Direct Job Link (Web URL format) | Application Status

---

## 🔄 4. How to Refresh
Whenever new jobs are scouted or cold emails are sent:
```bash
python3 export_to_powerbi.py
```
In Power BI Desktop, simply click **Home -> Refresh** to load the latest numbers instantly!
""")

    print(f"✅ Generated PowerBI_Semantic_Model_Guide.md: {guide_path}")
    print("\n" + "="*75)
    print("🏁 POWER BI EXPORT COMPLETED SUCCESSFULLY!")
    print("="*75)

    conn.close()

if __name__ == "__main__":
    export_powerbi_data()
