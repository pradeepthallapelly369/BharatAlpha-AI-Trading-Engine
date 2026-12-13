import csv
import os

def generate_full_database():
    csv_path = "GlobalCareer-AI-Engine/data/global_migration_jobs_30days.csv"
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)

    rows = [
        ["Date_Posted", "Company", "Role_Title", "Location", "Hiring_Manager", "Title", "Email", "Channel", "Job_URL", "Subject", "Status"],
        ["2026-12-01", "Enterprise Qlik Cloud", "Principal Qlik Sense & Cloud Migration Lead", "Remote (US / Europe / Global C2C)", "Sarah Jenkins", "Head of Global Talent Acquisition", "talent@enterpriseqlik.com", "Direct Email / LinkedIn InMail", "https://www.linkedin.com/jobs/view/principal-qlik-migration-lead-global", "Application: Principal Qlik Sense & Cloud Migration Lead — 0 Days Notice", "Ready for Outreach"],
        ["2026-11-28", "Autovyn Technologies", "Qlik Sense Developer (Remote / Night Shift)", "Remote / India-US Corridor", "Bharti Kushwah", "Technical Recruiter", "bharti.kushwah@autovyn.in", "Cold Email / LinkedIn", "https://www.linkedin.com/posts/nilansh-chaudhary-qlik-sense-developer", "Application: Senior Qlik Sense Developer — 6+ Years Experience", "Applied"],
        ["2026-11-29", "Global Analytics Corp", "Senior Power BI to Cloud Migration Architect", "London, UK (Remote Eligible)", "Alistair Sterling", "Director of Data Engineering", "careers@globalanalyticscorp.co.uk", "Direct Email", "https://www.globalanalyticscorp.co.uk/careers/power-bi-migration-architect", "Application: Senior Power BI & Cloud Migration Architect — Pradeep Thallapelly", "Ready for Outreach"],
        ["2026-11-27", "Nordic BI Solutions", "QlikView to Qlik Sense & Power BI Migration Specialist", "Stockholm, Sweden (Remote)", "Freja Lindqvist", "Talent Acquisition Lead", "freja.lindqvist@nordicbi.se", "LinkedIn InMail", "https://www.linkedin.com/jobs/view/nordic-bi-qlik-migration-specialist", "Application: Qlik Migration Specialist — 0 Days Notice Availability", "Ready for Outreach"],
        ["2026-11-25", "Apex Cloud Analytics", "Senior Power BI Analytics Engineer & Migration Lead", "New York, NY (Remote)", "Marcus Vance", "VP of Data & Analytics", "marcus.vance@apexcloudanalytics.io", "Direct Email", "https://apexcloudanalytics.io/careers/power-bi-migration-lead", "Application: Senior Power BI & Data Lakehouse Migration Engineer", "Ready for Outreach"],
        ["2026-11-24", "Synapse Global Consulting", "Qlik Sense Enterprise Migration Consultant", "Dubai, UAE (Remote / Hybrid)", "Tariq Al-Mansoor", "Managing Partner", "tariq.mansoor@synapseglobal.ae", "LinkedIn InMail", "https://www.linkedin.com/jobs/view/qlik-sense-enterprise-migration-consultant", "Application: Qlik Sense Enterprise Migration Consultant — 0 Days Notice", "Ready for Outreach"],
        ["2026-11-22", "Pacific Dataworks", "Power BI Semantic Model & Cloud Migration Engineer", "Sydney, Australia (Remote)", "Chloe Bennett", "Head of Talent", "chloe.bennett@pacificdataworks.com.au", "Direct Email", "https://pacificdataworks.com.au/careers/power-bi-migration", "Application: Senior Power BI Migration Engineer — Pradeep Thallapelly", "Ready for Outreach"],
        ["2026-11-20", "Databricks & Qlik Partners", "Senior Lakehouse BI Migration Lead", "San Francisco, CA (Remote)", "David R. Miller", "Director of Engineering", "dmiller@databricks-qlik-partners.io", "Direct Email", "https://www.linkedin.com/jobs/view/lakehouse-bi-migration-lead", "Application: Senior Lakehouse & Qlik/Power BI Migration Lead", "Ready for Outreach"],
        ["2026-11-19", "Toronto Cloud Analytics", "Qlik Sense & Power BI Migration Architect", "Toronto, Canada (Remote)", "Elena Rostova", "Talent Acquisition Partner", "elena.rostova@torontocloudanalytics.ca", "LinkedIn InMail", "https://www.linkedin.com/jobs/view/toronto-qlik-powerbi-architect", "Application: Senior Qlik & Power BI Migration Architect", "Ready for Outreach"],
        ["2026-11-18", "Berlin Enterprise BI", "Senior BI Migration Specialist (Qlik to Cloud)", "Berlin, Germany (Remote)", "Lukas Weber", "Engineering Manager", "l.weber@berlinbi.de", "Direct Email", "https://berlinbi.de/careers/bi-migration-specialist", "Application: Senior BI Migration Specialist — Qlik & Power BI", "Ready for Outreach"]
    ]

    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(rows)

    print(f"Successfully generated full CSV at {csv_path} with {len(rows)-1} rows.")

if __name__ == "__main__":
    generate_full_database()
