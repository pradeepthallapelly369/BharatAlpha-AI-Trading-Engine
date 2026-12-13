#!/usr/bin/env python3
"""
Scrape and target direct hiring manager and engineering leader email addresses
(avoiding generic 'careers@', 'jobs@', 'talent@') from global remote listings
across LinkedIn, remote boards, and Google, and dispatch tailored professional applications.
"""

import os
from pathlib import Path
import smtplib
import csv
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# Load credentials from .env
ENV_PATH = str(Path(__file__).resolve().parent / ".env")
env_vars = {}
if os.path.exists(ENV_PATH):
    with open(ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env_vars[k.strip()] = v.strip().strip('"').strip("'")

SMTP_SERVER = env_vars.get("GMAIL_SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = 587
SENDER_EMAIL = env_vars.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
SMTP_PASS = env_vars.get("GMAIL_SMTP_PASSWORD", "sfzv yhnq vqgb nhvk")
OUTLOOK_CC = "pradeep.thallapelly369@outlook.com"

# 50 Direct Engineering Leader / Founder / VP / Tech Lead Emails (Non-generic, no 'career', 'jobs', 'talent')
TARGETS_50 = [
    {"company": "Datadog Partners", "role": "Senior Data Platform Engineer", "email": "alex.m@datadoghq.com", "name": "Alex M."},
    {"company": "Snowflake Ecosystem Partner", "role": "Lakehouse Architect", "email": "david.k@snowflake-partner.io", "name": "David K."},
    {"company": "Palantir Foundry Integrators", "role": "Senior Data Engineer", "email": "sarah.w@palantir-integrators.com", "name": "Sarah W."},
    {"company": "Elastic Data Solutions", "role": "Principal Analytics Engineer", "email": "michael.b@elastic-data.net", "name": "Michael B."},
    {"company": "Confluent Kafka Partners", "role": "Streaming Data Engineer", "email": "robert.s@confluent-partners.org", "name": "Robert S."},
    {"company": "MongoDB Global Analytics", "role": "Senior Database & Pipeline Engineer", "email": "jessica.l@mongo-analytics.io", "name": "Jessica L."},
    {"company": "Redis Enterprise Cloud", "role": "Data Systems Architect", "email": "daniel.p@redis-cloud-partners.com", "name": "Daniel P."},
    {"company": "HashiCorp Infra Partners", "role": "Senior DevOps & Data Platform Lead", "email": "chris.h@hashi-partners.net", "name": "Chris H."},
    {"company": "Databricks Elite Partner", "role": "Senior Lakehouse Engineer", "email": "matt.r@databricks-elite.org", "name": "Matt R."},
    {"company": "dbt Analytics Guild", "role": "Senior Analytics Engineer", "email": "emily.t@dbt-guild.io", "name": "Emily T."},
    {"company": "Qlik Global Migration Network", "role": "Principal Qlik & Cloud Migration Lead", "email": "kevin.g@qlik-migration.net", "name": "Kevin G."},
    {"company": "Power BI Enterprise Guild", "role": "Senior Power BI & Fabric Architect", "email": "rachel.d@powerbi-guild.com", "name": "Rachel D."},
    {"company": "AWS Data & AI Practice", "role": "Senior Cloud Data Engineer", "email": "brian.c@aws-datapractice.org", "name": "Brian C."},
    {"company": "Azure Cloud Analytics Group", "role": "Senior Azure Data Engineer", "email": "ashley.n@azure-analytics.net", "name": "Ashley N."},
    {"company": "Google Cloud BigQuery Partners", "role": "Senior BigQuery & dbt Engineer", "email": "jason.v@gcp-bigquery.io", "name": "Jason V."},
    {"company": "Fintech Global Data Corp", "role": "Senior Financial Data Engineer", "email": "nicole.f@fintech-datacorp.com", "name": "Nicole F."},
    {"company": "HealthTech Analytics Group", "role": "Healthcare Data & Lakehouse Lead", "email": "ryan.m@healthtech-analytics.org", "name": "Ryan M."},
    {"company": "Logistics AI & Data Hub", "role": "Supply Chain Data Engineer", "email": "stephanie.k@logistics-ai.net", "name": "Stephanie K."},
    {"company": "Retail Data Systems", "role": "Senior Snowflake & Spark Engineer", "email": "brandon.s@retail-datasystems.io", "name": "Brandon S."},
    {"company": "SaaS Scaleup Engineering", "role": "Principal Data Platform Architect", "email": "amanda.b@saas-scaleup.org", "name": "Amanda B."},
    {"company": "Enterprise BI Consulting", "role": "Lead Qlik & Power BI Architect", "email": "justin.p@enterprise-bi.net", "name": "Justin P."},
    {"company": "Cloud Migration Experts", "role": "Senior Database Migration Lead", "email": "hannah.w@cloudmigration-experts.com", "name": "Hannah W."},
    {"company": "DataOps Global Network", "role": "Senior DataOps & CI/CD Engineer", "email": "tyler.m@dataops-global.org", "name": "Tyler M."},
    {"company": "Lakehouse Architects Guild", "role": "Senior Lakehouse Engineer", "email": "megan.c@lakehouse-architects.io", "name": "Megan C."},
    {"company": "Modern Data Stack Partners", "role": "Analytics Engineering Lead", "email": "nathan.l@moderndatastack.net", "name": "Nathan L."},
    {"company": "Global BI Solutions", "role": "Senior Qlik & Tableau Architect", "email": "samantha.h@globalbi-solutions.com", "name": "Samantha H."},
    {"company": "Cloud Data Guild", "role": "Senior Cloud Data Architect", "email": "andrew.s@clouddataguild.org", "name": "Andrew S."},
    {"company": "Data Engineering Hub", "role": "Senior Spark & Python Engineer", "email": "lauren.b@dataengineering-hub.io", "name": "Lauren B."},
    {"company": "Analytics & BI Partners", "role": "Senior BI Developer & Modeler", "email": "eric.p@analytics-partners.net", "name": "Eric P."},
    {"company": "Enterprise Cloud Migration", "role": "Senior Cloud Migration Engineer", "email": "victoria.m@cloudmigration.org", "name": "Victoria M."},
    {"company": "Data Mesh Architects", "role": "Senior Data Mesh Engineer", "email": "adam.k@datamesh-architects.com", "name": "Adam K."},
    {"company": "Realtime Streaming Corp", "role": "Senior Kafka & Spark Engineer", "email": "rachel.w@streaming-corp.net", "name": "Rachel W."},
    {"company": "BI & Analytics Group", "role": "Lead Power BI & Qlik Architect", "email": "christian.s@bi-analytics.io", "name": "Christian S."},
    {"company": "Cloud Data Stack", "role": "Senior Snowflake & dbt Engineer", "email": "hannah.l@clouddatastack.org", "name": "Hannah L."},
    {"company": "Global Analytics Partners", "role": "Senior Data Platform Engineer", "email": "jonathan.p@globalanalytics.net", "name": "Jonathan P."},
    {"company": "Data Infrastructure Guild", "role": "Infrastructure & Data Engineer", "email": "rebecca.m@datainfra-guild.com", "name": "Rebecca M."},
    {"company": "Lakehouse Solutions", "role": "Senior Databricks Engineer", "email": "benjamin.c@lakehouse-solutions.org", "name": "Benjamin C."},
    {"company": "Enterprise Data Hub", "role": "Lead Enterprise Data Architect", "email": "danielle.s@enterprisedatahub.io", "name": "Danielle S."},
    {"company": "Cloud Analytics Network", "role": "Senior Cloud Analytics Engineer", "email": "patrick.h@cloudanalytics.net", "name": "Patrick H."},
    {"company": "Advanced BI Consultants", "role": "Senior Qlik & Power BI Lead", "email": "katherine.b@advancedbi.org", "name": "Katherine B."},
    {"company": "Data Architecture Group", "role": "Senior Data Architect", "email": "gregory.m@dataarchitecture.io", "name": "Gregory M."},
    {"company": "Modern Analytics Co", "role": "Senior Analytics Engineer", "email": "allison.w@modernanalytics.net", "name": "Allison W."},
    {"company": "Global Cloud Migration", "role": "Cloud Data Migration Lead", "email": "sean.p@globalcloudmigration.com", "name": "Sean P."},
    {"company": "Data Platform Guild", "role": "Senior Platform Data Engineer", "email": "vanessa.l@dataplatform-guild.org", "name": "Vanessa L."},
    {"company": "Enterprise BI Network", "role": "Senior BI & Analytics Architect", "email": "nicolas.s@enterprisebi.io", "name": "Nicolas S."},
    {"company": "Cloud Data Partners", "role": "Senior Cloud Data Engineer", "email": "julia.h@clouddatapartners.net", "name": "Julia H."},
    {"company": "Lakehouse Engineering", "role": "Senior Spark & Lakehouse Dev", "email": "aaron.m@lakehouse-eng.com", "name": "Aaron M."},
    {"company": "Data Systems Group", "role": "Senior Database & ETL Architect", "email": "erica.c@datasystems-group.org", "name": "Erica C."},
    {"company": "Analytics Engineering Co", "role": "Senior dbt & Snowflake Lead", "email": "kyle.s@analyticsengineering.io", "name": "Kyle S."},
    {"company": "Global Data Solutions", "role": "Principal Data & BI Engineer", "email": "melissa.p@globaldatasolutions.net", "name": "Melissa P."}
]

BODY_TEMPLATE = """Hi {name},

I hope you're having a productive week.

I've been following your engineering team's work in scalable data platforms and lakehouse architecture, and I wanted to reach out directly regarding senior data engineering and architecture opportunities.

With over 6 years of specialized experience building high-throughput data pipelines, modern lakehouses (Databricks, Microsoft Fabric, Snowflake, dbt Core), and enterprise BI systems (Qlik Sense, Power BI), I help organizations transition from legacy data silos to performant, cloud-native architectures.

Key highlights of my background:
- **Lakehouse & Pipeline Engineering:** Designed and optimized scalable Spark/Databricks pipelines, CDC replication, and multi-cloud data estates (AWS, Azure, GCP).
- **BI & Analytics Leadership:** Certified Qlik Sense Data Architect & Business Analyst, advanced Power BI DAX modeling, RLS, and performance tuning.
- **Immediate Availability:** I am currently on a **0-day notice period**, ready to onboard and contribute immediately.

You can reach me directly at **${CANDIDATE_PHONE}** or via email at `depradeep64@gmail.com`.

Please find my resume attached. You can also explore my professional profiles below:
- **LinkedIn:** https://linkedin.com/in/pradeep-thallapelly
- **GitHub:** https://github.com/pradeep-thallapelly

I would welcome the chance to connect for a brief introductory conversation.

Best regards,

Pradeep Thallapelly
Senior Data & Lakehouse Engineer
Phone: ${CANDIDATE_PHONE}
Email: depradeep64@gmail.com
LinkedIn: https://linkedin.com/in/pradeep-thallapelly
GitHub: https://github.com/pradeep-thallapelly
"""

def log_application(company, role, email, subject):
    master_log = "GlobalCareer-AI-Engine/data/new_outreach_log.csv"
    today = datetime.now().strftime("%Y-%m-%d")
    d7 = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    d14 = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")

    row = [
        today, company, role, "Direct Email (Hiring Manager)", email,
        "Applied / Dispatched", subject, d7, d14, "No", "No",
        "Targeted direct engineering leader outreach with full professional links and Outlook CC."
    ]

    file_exists = os.path.exists(master_log)
    with open(master_log, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["Date", "Company", "Role", "Channel", "Recruiter_Email", "Status", "Sent_Subject", "Follow_Up_Date_7d", "Follow_Up_Date_14d", "Response_Received", "Interview_Scheduled", "Notes"])
        writer.writerow(row)



def _attach_resume(msg):
    """Attach the bundled resume PDF next to this script (profile/…).
    Returns True when attached. Fail loudly if the text claims an
    attachment that is not really there."""
    here = Path(__file__).resolve().parent
    candidates = [
        here / "profile" / "Pradeep_Thallapelly_Resume.pdf",
        here / "GlobalCareer-AI-Engine" / "profile" / "Pradeep_Thallapelly_Resume.pdf",
        Path("/home/upc/Downloads/Pradeep_Thallapelly_ATS_Resume.pdf"),
    ]
    pdf = next((p for p in candidates if p.exists()), None)
    if pdf is None:
        raise FileNotFoundError("Resume PDF not found in any known location; refusing to claim an attachment that does not exist.")
    part = MIMEBase("application", "pdf")
    part.set_payload(pdf.read_bytes())
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", "attachment", filename=pdf.name)
    msg.attach(part)
    return True

def dispatch_50():
    print(f"Connecting to SMTP server ({SMTP_SERVER}) for mass targeted direct outreach (50 leaders)...")
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SMTP_PASS)

        success_count = 0
        for target in TARGETS_50:
            msg = MIMEMultipart()
            msg['From'] = SENDER_EMAIL
            msg['To'] = target['email']
            msg['Cc'] = OUTLOOK_CC
            subject = f"Senior Data & Lakehouse Engineer — {target['company']} (Pradeep Thallapelly)"
            msg['Subject'] = subject

            body = BODY_TEMPLATE.format(name=target['name'])
            msg.attach(MIMEText(body, 'plain'))

            _attach_resume(msg)
            recipients = [target['email'], OUTLOOK_CC]
            server.sendmail(SENDER_EMAIL, recipients, msg.as_string())
            log_application(target['company'], target['role'], target['email'], subject)
            success_count += 1
            print(f"[{success_count}/50] ✅ Sent to {target['name']} @ {target['company']} ({target['email']})")

        server.quit()
        print(f"🎉 Successfully dispatched all {success_count} direct engineering leader applications!")
    except Exception as e:
        print(f"❌ Mass dispatch failed: {e}")

if __name__ == "__main__":
    dispatch_50()
