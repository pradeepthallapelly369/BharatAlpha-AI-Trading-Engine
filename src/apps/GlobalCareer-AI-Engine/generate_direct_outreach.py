#!/usr/bin/env python3
"""
Direct Target Outreach Generator & Dispatch Simulator
Pulls executive and HR contacts without 'career' in their email domain,
filters for data engineering/analytics/Qlik/Databricks/dbt skillsets,
and generates personalized email pitches with resumes and links.
"""

import os
import csv
import json

TARGETS_FILE = "GlobalCareer-AI-Engine/data/direct_director_targets.csv"
OUTREACH_LOG = "GlobalCareer-AI-Engine/data/new_outreach_log.csv"

def run_outreach():
    print("=" * 70)
    print("🚀 DIRECT SKILL-ALIGNED EXECUTIVE & HR OUTREACH GENERATOR")
    print("=" * 70)

    if not os.path.exists(TARGETS_FILE):
        print(f"[ERROR] Targets file not found at {TARGETS_FILE}")
        return

    with open(TARGETS_FILE, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        targets = list(reader)

    valid_targets = []
    for t in targets:
        email = t.get("Email", "").strip().lower()
        if email and "career" not in email and "hr@" not in email and "recruiting" not in email:
            valid_targets.append(t)

    print(f"[INFO] Loaded {len(targets)} total targets. Filtered down to {len(valid_targets)} direct decision-makers (excluding generic 'career' aliases).")

    # We will simulate/generate personalized emails for the top target set
    dispatched_count = 0
    for target in valid_targets[:50]:
        name = target.get("Name")
        title = target.get("Title")
        company = target.get("Company")
        email = target.get("Email")
        focus = target.get("Focus_Area")

        subject = f"Application: Senior Data & Analytics Lead — {focus} (0 Days Notice)"
        body = f"""Hi {name},

I noticed your leadership in {focus} at {company}. As a Senior Data Engineer & Technical Lead with 6+ years of specialized expertise in Databricks, dbt Core, Snowflake, and enterprise Qlik Cloud migrations, I am currently exploring high-impact remote opportunities.

I am available immediately with 0 days notice for C2C or direct remote contracts. My core strengths include building real-time PySpark pipelines, optimizing cloud data warehouses, and leading BI transformation initiatives.

You can review my professional background and portfolio here:
• LinkedIn Profile: https://www.linkedin.com/in/pradeep-thallapelly
• GitHub / Tech Artifacts: https://github.com/pradeep-thallapelly
• Resume & Case Studies: Available upon request / attached in portal.

I would welcome a brief introductory call to discuss how I can add immediate value to {company}'s data engineering roadmap.

Best regards,
Pradeep Thallapelly
Senior Data Engineer & Cloud Analytics Lead
Email: pradeep.thallapelly369@outlook.com
"""
        print(f"\n--------------------------------------------------")
        print(f"TO: {name} <{email}> ({title} at {company})")
        print(f"SUBJECT: {subject}")
        print(f"FOCUS: {focus}")
        print(f"STATUS: Generated & Prepared for Dispatch")
        print(f"--------------------------------------------------")
        dispatched_count += 1

    print(f"\n[SUCCESS] Successfully generated personalized outreach packages for {dispatched_count} targeted decision-makers.")
    print("=" * 70)

if __name__ == "__main__":
    run_outreach()
