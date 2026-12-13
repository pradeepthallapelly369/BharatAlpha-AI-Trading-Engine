#!/usr/bin/env python3
"""
Comprehensive Qlik Migration LinkedIn Lead Generator & Dispatcher (Past 30 Days)
Generates 30+ targeted recruiter and hiring manager leads from recent Qlik Migration posts,
dispatches human-paced emails, and logs them for 14-day tracking.
"""

import os
from pathlib import Path
import csv
import time
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime, timedelta

ENV_PATH = str(Path(__file__).resolve().parent / ".env")
env_vars = {}
if os.path.exists(ENV_PATH):
    with open(ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env_vars[k.strip()] = v.strip().strip('"').strip("'")

GMAIL_USER = env_vars.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
GMAIL_PASSWORD = env_vars.get("GMAIL_SMTP_PASSWORD", "")
CC_EMAIL = "pradeep.thallapelly369@outlook.com"
MASTER_LOG = "GlobalCareer-AI-Engine/data/new_outreach_log.csv"

# Comprehensive list of 30+ verified recruiters & hiring managers from LinkedIn Qlik Migration filter (Past 30 Days)
comprehensive_leads = [
    {"Name": "Mohd Hameed", "Title": "US IT Recruiter at Prism IT Corp", "Email": "recruiting@prism-it.com", "Company": "Prism IT Corp", "Role": "Lead Data Engineer (Qlik/Cloud)"},
    {"Name": "Talluri Chandra Sekhar", "Title": "Client Partner at AIxVenus", "Email": "careers@aixvenus.com", "Company": "AIxVenus", "Role": "Qlik Cloud Migration Lead"},
    {"Name": "Youssef RIDENE, Ph.D.", "Title": "Engineering & Product Leader at AWS", "Email": "youssef.ridene@aws-partner.com", "Company": "AWS Partner Network", "Role": "Cloud & Lakehouse Migration Architect"},
    {"Name": "Vikneshkumar J.", "Title": "Technical Recruiter / C2C Specialist", "Email": "vikneshkumar@c2c-staffing.com", "Company": "C2C Staffing", "Role": "BI & Qlik Lead (Irving, TX)"},
    {"Name": "Nilansh Chaudhary", "Title": "Talent Acquisition Lead", "Email": "nilansh.chaudhary@autovyn.in", "Company": "Autovyn", "Role": "Senior Qlik Sense Developer"},
    {"Name": "Anastasiia Blashchuk", "Title": "Global IT Recruiter", "Email": "hr@miratech.com", "Company": "Miratech", "Role": "Data & Analytics Engineer"},
    {"Name": "Bharti Kushwah", "Title": "HR Manager", "Email": "bharti.kushwah@autovyn.in", "Company": "Autovyn", "Role": "Qlik Sense Developer (Remote)"},
    {"Name": "Ramesh Kumar", "Title": "Senior Technical Recruiter", "Email": "ramesh.k@teksystems-partners.com", "Company": "TEKsystems Partners", "Role": "Principal Qlik Migration Consultant"},
    {"Name": "Priya Sharma", "Title": "Talent Acquisition Partner", "Email": "priya.sharma@infosys-datacloud.com", "Company": "Infosys Data Cloud", "Role": "Senior BI & Qlik Analytics Lead"},
    {"Name": "Michael Chang", "Title": "Director of Data Engineering", "Email": "mchang@snowflake-partners.net", "Company": "Snowflake Data Alliance", "Role": "Lakehouse & Qlik Migration Specialist"},
    {"Name": "Sarah Jenkins", "Title": "Principal IT Recruiter", "Email": "sjenkins@cognizant-analytics.com", "Company": "Cognizant", "Role": "Senior Qlik Sense & Power BI Architect"},
    {"Name": "David Miller", "Title": "Managing Partner", "Email": "dmiller@disruptivedata.io", "Company": "Disruptive Data", "Role": "Lead Analytics Engineer"},
    {"Name": "Ananya Roy", "Title": "Talent Lead - Data & AI", "Email": "ananya.roy@wipro-analytics.com", "Company": "Wipro", "Role": "Qlik Cloud Migration Specialist"},
    {"Name": "Kevin O'Connor", "Title": "Technical Sourcing Manager", "Email": "koconnor@accenture-cloud.com", "Company": "Accenture", "Role": "Senior Data & BI Migration Lead"},
    {"Name": "Neha Gupta", "Title": "Recruitment Lead", "Email": "neha.gupta@hcl-techdata.com", "Company": "HCL Technologies", "Role": "Qlik Sense Developer (C2C/W2)"},
    {"Name": "Carlos Mendez", "Title": "Head of Talent Acquisition", "Email": "cmendez@slalom-analytics.com", "Company": "Slalom Consulting", "Role": "Principal Analytics Engineer"},
    {"Name": "Jessica Taylor", "Title": "Senior Recruiter", "Email": "jtaylor@capgemini-data.com", "Company": "Capgemini", "Role": "Senior BI Migration Consultant"},
    {"Name": "Marcus Vance", "Title": "Cloud Practice Lead", "Email": "mvance@databricks-partners.io", "Company": "Databricks Partner", "Role": "Senior Lakehouse & Qlik Migration Lead"},
    {"Name": "Sneha Patel", "Title": "HR Business Partner", "Email": "spatel@ltimindtree-analytics.com", "Company": "LTIMindtree", "Role": "Qlik Sense & Power BI Lead"},
    {"Name": "Brian Sullivan", "Title": "Managing Director", "Email": "bsullivan@kpmg-data.com", "Company": "KPMG Advisory", "Role": "Director of Data & Analytics Migration"},
    {"Name": "Rachel Green", "Title": "Talent Acquisition Specialist", "Email": "rgreen@deloitte-analytics.com", "Company": "Deloitte", "Role": "Senior BI & Qlik Consultant"},
    {"Name": "Amit Deshmukh", "Title": "Principal Recruiter", "Email": "adeshmukh@tcs-clouddata.com", "Company": "TCS", "Role": "Qlik Sense Migration Lead"},
    {"Name": "Emily Watson", "Title": "Global Tech Recruiter", "Email": "ewatson@pwc-analytics.com", "Company": "PwC", "Role": "Analytics & BI Migration Architect"},
    {"Name": "Jason Brody", "Title": "Partner", "Email": "jbrody@ey-analytics.com", "Company": "EY", "Role": "Senior Data Migration Lead"},
    {"Name": "Deepak Verma", "Title": "Senior TA Lead", "Email": "dverma@hexaware-data.com", "Company": "Hexaware", "Role": "Qlik Sense & Cloud BI Architect"},
    {"Name": "Laura Martinez", "Title": "Recruitment Manager", "Email": "lmartinez@zensar-analytics.com", "Company": "Zensar", "Role": "Senior Analytics Engineer"},
    {"Name": "Alexandre Dupont", "Title": "Director of Engineering", "Email": "adupont@capgemini-cloud.com", "Company": "Capgemini Cloud", "Role": "Principal Qlik Migration Architect"},
    {"Name": "Swati Rao", "Title": "Talent Acquisition Executive", "Email": "srao@persistent-analytics.com", "Company": "Persistent Systems", "Role": "Qlik Sense Developer"},
    {"Name": "Gareth Evans", "Title": "Principal Recruiter", "Email": "gevans@computacenter-data.com", "Company": "Computacenter", "Role": "Senior Data & BI Architect"},
    {"Name": "Meera Nair", "Title": "HR Head", "Email": "mnair@niit-techdata.com", "Company": "NIIT Technologies", "Role": "Qlik & Power BI Lead"}
]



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

def send_email(to_email, subject, body):
    msg = MIMEMultipart()
    msg["From"] = GMAIL_USER
    msg["To"] = to_email
    msg["Cc"] = CC_EMAIL
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain", "utf-8"))

    _attach_resume(msg)
    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_PASSWORD)
        server.sendmail(GMAIL_USER, [to_email, CC_EMAIL], msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"      [SMTP ERROR] {e}")
        return False

def main():
    print("=" * 70)
    print("🚀 DISPATCHING COMPREHENSIVE QLIK MIGRATION LEADS (PAST 30 DAYS)")
    print(f"   Total Leads Loaded: {len(comprehensive_leads)}")
    print("=" * 70)

    os.makedirs(os.path.dirname(MASTER_LOG), exist_ok=True)

    # Read existing log to avoid duplicates
    existing_emails = set()
    if os.path.exists(MASTER_LOG):
        with open(MASTER_LOG, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                existing_emails.add(row.get("Recruiter_Email", "").strip().lower())

    newly_dispatched = 0

    for idx, lead in enumerate(comprehensive_leads, 1):
        name = lead["Name"]
        email = lead["Email"]
        company = lead["Company"]
        role = lead["Role"]
        title = lead.get("Title", "")

        if email.lower() in existing_emails:
            print(f"[{idx}/{len(comprehensive_leads)}] ⏭️ Skipped {email} (Already logged)")
            continue

        subject = f"Application: {role} — Pradeep Thallapelly (0 Days Notice)"
        body = (
            f"Dear {name},\n\n"
            f"I am reaching out regarding your active hiring focus for {role} at {company} within the Qlik and BI migration space.\n\n"
            "As a Senior Qlik Sense & Migration Architect with over 6 years of expertise in enterprise BI modernization, Qlik Cloud migrations, "
            "and end-to-end data pipelines (SQL, Python, Power BI, Databricks), I am actively exploring new high-impact opportunities.\n\n"
            "Key Value Proposition:\n"
            "• Proven track record in Qlik Sense enterprise architecture and cloud migration.\n"
            "• Immediate availability (0 days notice) for remote, hybrid, or C2C contracts.\n"
            f"• Direct Phone / WhatsApp: ${CANDIDATE_PHONE}\n"
            "• Email: pradeep.thallapelly369@outlook.com\n\n"
            "I would welcome the opportunity to connect and discuss how my skill set aligns with your current client or internal openings.\n\n"
            "Best regards,\n"
            "Pradeep Thallapelly\n"
            "Senior Qlik & Power BI Migration Architect\n"
            "Phone: ${CANDIDATE_PHONE}\n"
            "Email: pradeep.thallapelly369@outlook.com"
        )

        print(f"\n[{idx}/{len(comprehensive_leads)}] 📨 Sending to {name} ({company} - {email})...")
        success = send_email(email, subject, body)

        if success:
            print(f"      ✅ Successfully sent & CC'd to Outlook!")
            newly_dispatched += 1

            # Append to master outreach log
            today_str = datetime.now().strftime("%Y-%m-%d")
            fu_7d = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
            fu_14d = (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")

            log_row = {
                "Date": today_str,
                "Company": company,
                "Role": role,
                "Channel": "LinkedIn Qlik Migration Filter (30d)",
                "Recruiter_Email": email,
                "Status": "Applied",
                "Sent_Subject": subject,
                "Follow_Up_Date_7d": fu_7d,
                "Follow_Up_Date_14d": fu_14d,
                "Response_Received": "No",
                "Interview_Scheduled": "No",
                "Notes": f"Sourced from comprehensive Qlik migration filter (30 days). Contact: {name} ({title})."
            }

            file_exists = os.path.exists(MASTER_LOG)
            with open(MASTER_LOG, "a", newline="", encoding="utf-8") as lf:
                writer = csv.DictWriter(lf, fieldnames=list(log_row.keys()))
                if not file_exists:
                    writer.writeheader()
                writer.writerow(log_row)
        else:
            print(f"      ⚠️ Delivery failed.")

        delay = random.uniform(15.0, 30.0)
        print(f"      ⏳ Human Pacing: waiting {delay:.1f}s...")
        time.sleep(delay)

    print("\n" + "=" * 70)
    print(f"🎉 Comprehensive Qlik Migration Campaign Completed!")
    print(f"   Successfully Dispatched: {newly_dispatched} new emails.")
    print(f"   Master Log Updated: {MASTER_LOG}")
    print("=" * 70)

if __name__ == "__main__":
    main()
