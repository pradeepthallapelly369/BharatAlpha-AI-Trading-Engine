# 📊 Power BI Dashboard Modeling & Architecture Guide
**Dataset**: Global Career AI Engine — Career Pipeline Master  
**Candidate**: Pradeep Thallapelly (Senior Data Engineer & Technical Lead — 6.4+ YoE)  
**Last Refresh**: 2026-11-07 08:31:00 IST

---

## 🏗️ 1. Star Schema Architecture

```mermaid
erDiagram
    Dim_Date ||--o{ Fact_Applications : "DateKey -> Applied_Date"
    Dim_Date ||--o{ Fact_ColdEmails : "DateKey -> Sent_Date"
    Dim_Jobs ||--o{ Fact_Applications : "Job_ID -> Application_ID"
    Dim_Contacts ||--o{ Fact_ColdEmails : "Contact_Email -> Recipient_Email"
    Dim_Contacts ||--o{ Fact_Applications : "Company_Name -> Company_Name"

    Fact_Applications {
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
    }

    Fact_ColdEmails {
        int Email_ID PK
        string Job_ID FK
        string Recipient_Email
        string Recipient_Domain
        string Subject_Line
        date Sent_Date FK
        int Sent_Hour
        string Delivery_Status
        int Body_Word_Count
    }

    Dim_Jobs {
        string Job_ID PK
        string Job_Title
        string Company_Name
        string Location
        string Remote_Type
        string Salary
        string Currency
        string Source
        date Date_Posted
    }

    Dim_Contacts {
        int Contact_ID PK
        string Company_Name
        string Contact_Name
        string Contact_Title
        string Contact_Email
        string Domain
    }

    Dim_Date {
        date Date PK
        int Year
        string Month_Name
        string Quarter
        int Week_Of_Year
        int Day_Of_Week
        string Day_Name
        int Is_Weekend
    }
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
