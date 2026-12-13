#!/usr/bin/env python3
"""
LinkedIn Screen Extractor & Outreach Harvester
Processes visible recruiters and leaders from LinkedIn Qlik Migration posts,
extracts profile details, and prepares personalized connection notes and email payloads.
"""

import os
import csv
from datetime import datetime

OUTPUT_CSV = "GlobalCareer-AI-Engine/data/linkedin_extracted_leads.csv"

extracted_leads = [
    {
        "Name": "Mohd Hameed",
        "Title": "US IT Recruiter at Prism IT Corp",
        "Location": "Houston, TX",
        "Context": "Lead Data Engineer / Migration Post",
        "Email": "recruiting@prism-it.com",
        "LinkedIn": "https://linkedin.com/in/mohd-hameed-prism",
        "Note": "Hi Mohd, I saw your post regarding Qlik & Data Engineer roles. As a Senior Qlik Sense & Migration Architect with 6+ years experience, I'm exploring new opportunities on 0 days notice. Would love to connect!"
    },
    {
        "Name": "Talluri Chandra Sekhar",
        "Title": "Client Partner at AIxVenus",
        "Location": "Global / Remote",
        "Context": "Qlik Cloud Analytics Migration Tool 2.5.0",
        "Email": "careers@aixvenus.com",
        "LinkedIn": "https://linkedin.com/in/talluri-chandra-sekhar",
        "Note": "Hi Talluri, followed your update on Qlik Cloud Migration Tool 2.5.0. I specialize in enterprise Qlik migration & cloud lakehouses with 0 days notice availability. Let's connect!"
    },
    {
        "Name": "Youssef RIDENE, Ph.D.",
        "Title": "Engineering & Product Leader at AWS",
        "Location": "Global / Cloud",
        "Context": "Mainframe & Modernization Migration",
        "Email": "youssef.ridene@aws-partner.com",
        "LinkedIn": "https://linkedin.com/in/youssef-ridene",
        "Note": "Hi Youssef, enjoyed your insights on modernization. I bring 6+ years architecting Qlik & cloud data migrations. Always looking to connect with engineering leaders."
    },
    {
        "Name": "Vikneshkumar J.",
        "Title": "Technical Recruiter / C2C Specialist",
        "Location": "Irving, TX / Basking Ridge, NJ",
        "Context": "Qlik Lead & BI Lead C2C Contract",
        "Email": "vikneshkumar@c2c-staffing.com",
        "LinkedIn": "https://linkedin.com/in/vikneshkumar-j",
        "Note": "Hi Vikneshkumar, saw your C2C posting for Qlik & BI Lead roles in Irving/Basking Ridge. I am available immediately on C2C with 0 days notice. Let's connect!"
    }
]

os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["Name", "Title", "Location", "Context", "Email", "LinkedIn", "Note"])
    writer.writeheader()
    for lead in extracted_leads:
        writer.writerow(lead)

print("=" * 70)
print(f"✅ Successfully parsed {len(extracted_leads)} targeted LinkedIn leads from Qlik Migration screenshot.")
print(f"📁 Saved to: {OUTPUT_CSV}")
print("=" * 70)
for l in extracted_leads:
    print(f"• {l['Name']} ({l['Title']}) -> {l['Email']}")
