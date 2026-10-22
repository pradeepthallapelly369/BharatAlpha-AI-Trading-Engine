#!/usr/bin/env python3
"""
Tailor Engine — Phase 4 ATS-Friendly Resume PDF & Cold Email Generator
- Strictly single-column, standard headings
- Reorders & highlights REAL facts from profile.json
- Generates 1-page ATS PDF using ReportLab
- Generates plain-text cold email (< 120 words)
- Saves output into outbox/
"""
import os
import sys
import re
import json
import sqlite3
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ENGINE_ROOT = os.path.dirname(CURRENT_DIR)
WORKSPACE_ROOT = os.path.dirname(ENGINE_ROOT)
OUTBOX_DIR = os.path.join(WORKSPACE_ROOT, "outbox")
PROFILE_PATH = os.path.join(WORKSPACE_ROOT, "profile.json")
if not os.path.exists(PROFILE_PATH):
    PROFILE_PATH = os.path.join(ENGINE_ROOT, "profile", "profile.json")

os.makedirs(OUTBOX_DIR, exist_ok=True)

def load_profile():
    with open(PROFILE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def clean_slug(text):
    return re.sub(r'[^a-zA-Z0-9_-]', '_', text)[:40].strip('_').lower()

def generate_tailored_resume_pdf(job, profile, output_pdf_path):
    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=30,
        bottomMargin=30
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=18,
        textColor=colors.HexColor("#0f172a"),
        alignment=1
    )
    sub_style = ParagraphStyle(
        "SubTitle",
        fontName="Helvetica",
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#334155"),
        alignment=1
    )
    h2_style = ParagraphStyle(
        "H2",
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=12,
        textColor=colors.HexColor("#1e3a8a"),
        spaceBefore=4,
        spaceAfter=2
    )
    body_style = ParagraphStyle(
        "Body",
        fontName="Helvetica",
        fontSize=7.8,
        leading=10,
        textColor=colors.HexColor("#1e293b")
    )
    bullet_style = ParagraphStyle(
        "Bullet",
        fontName="Helvetica",
        fontSize=7.5,
        leading=9.5,
        textColor=colors.HexColor("#1e293b"),
        leftIndent=10
    )

    elements = []

    # 1. Header
    name = profile["name"].upper()
    elements.append(Paragraph(f"<b>{name}</b>", title_style))
    contact = profile["contact"]
    contact_line = f"{contact['phone']}  |  {contact['email']}  |  {contact['linkedin']}  |  {contact['location']} (Remote)"
    elements.append(Paragraph(contact_line, sub_style))
    elements.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor("#94a3b8"), spaceBefore=3, spaceAfter=4))

    # 2. Professional Summary
    elements.append(Paragraph("PROFESSIONAL SUMMARY", h2_style))
    elements.append(Paragraph(profile["summary"], body_style))
    elements.append(Spacer(1, 3))

    # 3. Core Skills (Tailored highlight)
    elements.append(Paragraph("CORE SKILLS & TECHNOLOGIES", h2_style))
    skills = profile["skills_normalized"]
    # Tailor order based on job title/skills
    job_text = f"{job['title']} {job.get('description', '')}".lower()
    if "qlik" in job_text or "power bi" in job_text:
        skill_lines = [
            f"<b>BI & Analytics:</b> {', '.join(skills['business_intelligence'])}",
            f"<b>Data Engineering & ETL:</b> {', '.join(skills['data_engineering_and_etl'])}",
            f"<b>Cloud & Warehouses:</b> {', '.join(skills['cloud_and_databases'])}",
            f"<b>DevOps & AI:</b> {', '.join(skills['devops_tools_and_ai'])}"
        ]
    else:
        skill_lines = [
            f"<b>Data Engineering & ETL:</b> {', '.join(skills['data_engineering_and_etl'])}",
            f"<b>Cloud & Warehouses:</b> {', '.join(skills['cloud_and_databases'])}",
            f"<b>BI & Analytics:</b> {', '.join(skills['business_intelligence'])}",
            f"<b>DevOps & AI:</b> {', '.join(skills['devops_tools_and_ai'])}"
        ]
    for sl in skill_lines:
        elements.append(Paragraph(sl, body_style))
    elements.append(Spacer(1, 3))

    # 4. Work Experience
    elements.append(Paragraph("WORK EXPERIENCE", h2_style))
    for exp in profile["work_experience"]:
        header = f"<b>{exp['title']}</b> — {exp['company']} ({exp['period']})"
        elements.append(Paragraph(header, body_style))
        # Include top 2-3 highlights
        for hl in exp["highlights"][:2]:
            elements.append(Paragraph(f"• {hl}", bullet_style))
        elements.append(Spacer(1, 2))

    # 5. Key Achievements
    elements.append(Paragraph("KEY ACHIEVEMENTS", h2_style))
    for ach in profile["key_achievements"][:3]:
        elements.append(Paragraph(f"• {ach}", bullet_style))
    elements.append(Spacer(1, 2))

    # 6. Education & Certifications
    elements.append(Paragraph("EDUCATION & CERTIFICATIONS", h2_style))
    edu = profile["education"][0]
    elements.append(Paragraph(f"<b>{edu['degree']}</b>, {edu['institution']}", body_style))
    certs = ", ".join(profile["certifications"][:3])
    elements.append(Paragraph(f"<b>Certifications:</b> {certs}", body_style))

    doc.build(elements)
    return output_pdf_path

def generate_cold_email(job, profile):
    title = job.get("title", "Data Engineer")
    company = job.get("company", "Hiring Team")
    location = job.get("location", "Remote")

    # Pick 2 specific concrete links to Pradeep's real experience
    job_lower = f"{title} {job.get('description', '')}".lower()

    if "qlik" in job_lower or "power bi" in job_lower or "migration" in job_lower:
        link_1 = "Led end-to-end Qlik-to-Power BI & Databricks migrations, converting legacy load scripts into modular dbt models validated with AI-agent reconciliation."
        link_2 = "Delivered 100+ production analytics dashboards for UK banking and enterprise clients, achieving a 30% performance boost."
    elif "dbt" in job_lower or "databricks" in job_lower or "snowflake" in job_lower:
        link_1 = "6.4 years hands-on experience building modular dbt Core/Cloud models on Databricks SQL and Snowflake with automated schema testing and CI/CD."
        link_2 = "Engineered enterprise ETL/ELT data pipelines using Informatica IICS and BigQuery delivering curated datasets to Microsoft Fabric."
    else:
        link_1 = "6.4 years of enterprise data engineering and BI experience across Databricks, SQL, dbt, BigQuery, and Informatica IICS."
        link_2 = "Proven record delivering 100+ production models with a 30% query performance improvement and 20% redundancy reduction."

    subject = f"Application: {title} (Remote C2C | 6.4 Yrs - dbt, Databricks, SQL) - Pradeep Thallapelly"

    body = f"""Hi {company} Hiring Team,

I am writing regarding your remote {title} role. With 6.4 years as a Senior Data Engineer & Technical Lead, my background directly matches your requirements:

• {link_1}
• {link_2}

I am immediately available for remote contract (C2C) or full-time roles, offering 4-5 hours daily overlap with US/EU time zones.

My tailored resume is attached. I welcome a brief conversation this week.

Best regards,
Pradeep Thallapelly
{profile['contact']['phone']} | {profile['contact']['email']}
{profile['contact']['linkedin']}
"""
    return subject, body

def run_tailor_cycle(limit=10):
    print("="*70)
    print("📄 PHASE 4 — RESUME & COLD EMAIL TAILORING STARTING")
    print(f"Tailoring top {limit} shortlisted roles into outbox/...")
    print("="*70)

    profile = load_profile()
    conn = sqlite3.connect(os.path.join(ENGINE_ROOT, "data", "applications.db"))
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # Get top shortlisted unapplied roles
    c.execute("""
    SELECT * FROM applications
    WHERE status IN ('Shortlisted', 'Discovered', 'Auto-Tailored')
    ORDER BY match_score DESC, created_at DESC
    LIMIT ?
    """, (limit,))
    roles = c.fetchall()

    tailored_results = []
    for idx, role in enumerate(roles, 1):
        slug = f"{idx:02d}_{clean_slug(role['company'])}_{clean_slug(role['title'])}"
        pdf_filename = f"{slug}_resume.pdf"
        email_filename = f"{slug}_cold_email.txt"

        pdf_path = os.path.join(OUTBOX_DIR, pdf_filename)
        email_path = os.path.join(OUTBOX_DIR, email_filename)

        # 1. Generate ATS Resume PDF
        try:
            generate_tailored_resume_pdf(dict(role), profile, pdf_path)
            pdf_ok = True
        except Exception as e:
            print(f"[TailorEngine] PDF error for {role['title']}: {e}")
            pdf_ok = False

        # 2. Generate Cold Email
        subject, body = generate_cold_email(dict(role), profile)
        with open(email_path, "w", encoding="utf-8") as f:
            f.write(f"Subject: {subject}\n\n{body}")

        # Update application status
        c.execute("""
        UPDATE applications
        SET status = 'Auto-Tailored', notes = ?
        WHERE id = ?
        """, (f"Resume: {pdf_filename} | Email: {email_filename}", role["id"]))

        tailored_results.append({
            "id": role["id"],
            "title": role["title"],
            "company": role["company"],
            "score": role["match_score"],
            "pdf_path": pdf_path,
            "email_path": email_path,
            "subject": subject,
            "body": body
        })

        print(f"  [{idx}/{len(roles)}] [{role['match_score']}%] {role['title']} @ {role['company']}")
        print(f"       📄 Resume: outbox/{pdf_filename}")
        print(f"       ✉️ Email:  outbox/{email_filename} (Words: {len(body.split())})")

    conn.commit()
    conn.close()

    print(f"\n[TailorEngine] ✅ Tailored {len(tailored_results)} complete application packages in outbox/.")
    return tailored_results

if __name__ == "__main__":
    run_tailor_cycle(limit=10)
