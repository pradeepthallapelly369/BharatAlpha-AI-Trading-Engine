#!/usr/bin/env python3
"""
LinkedIn AI Copilot & Foreign Currency Remote Career Engine
Designed for Pradeep Thallapelly — Senior Data Engineer & BI Technical Lead
"""

import os
import sys
import json
import argparse
import subprocess
import urllib.parse
from datetime import datetime

# Local paths
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
SKILLS_DIR = os.path.expanduser("~/.claude/skills")
VOICE_PATH = os.path.expanduser("~/.claude/linkedin/voice.md")
SLOP_JSON = os.path.join(SKILLS_DIR, "li-human", "slop.json")
HUMANIZE_PY = os.path.join(SKILLS_DIR, "li-human", "humanize.py")
DETECT_PY = os.path.join(SKILLS_DIR, "li-human", "detect.py")

# ==============================================================================
# 1. SCOUTING ENGINE: GOOGLE X-RAY & BOOLEAN STRINGS
# ==============================================================================
def get_remote_scout_queries():
    queries = {
        "Worldwide Remote Data Engineer (USD $100k-$180k)": {
            "type": "Google X-Ray",
            "dork": 'site:linkedin.com/jobs "remote" ("worldwide" OR "anywhere" OR "global") ("USD" OR "$100k" OR "$120k" OR "$150k") ("Data Engineer" OR "Databricks" OR "dbt")',
            "url": "https://www.google.com/search?q=" + urllib.parse.quote('site:linkedin.com/jobs "remote" ("worldwide" OR "anywhere" OR "global") ("USD" OR "$100k" OR "$120k" OR "$150k") ("Data Engineer" OR "Databricks" OR "dbt")')
        },
        "EOR & International Contractor Friendly Startups (Deel/Remote)": {
            "type": "LinkedIn Search",
            "dork": '("Deel" OR "Remote.com" OR "Oyster" OR "B2B contractor") ("Data Engineer" OR "BI Architect" OR "Databricks") "remote"',
            "url": "https://www.linkedin.com/search/results/content/?keywords=" + urllib.parse.quote('("Deel" OR "Remote.com" OR "Oyster" OR "B2B contractor") ("Data Engineer" OR "BI Architect" OR "Databricks") "remote"')
        },
        "European & UK Remote (EUR €70k-€140k / GBP £70k-£110k)": {
            "type": "Google X-Ray",
            "dork": 'site:linkedin.com/jobs "remote" ("Europe" OR "UK" OR "CET" OR "GMT") ("EUR" OR "GBP" OR "competitive") ("Data Engineer" OR "Qlik" OR "dbt")',
            "url": "https://www.google.com/search?q=" + urllib.parse.quote('site:linkedin.com/jobs "remote" ("Europe" OR "UK" OR "CET" OR "GMT") ("EUR" OR "GBP" OR "competitive") ("Data Engineer" OR "Qlik" OR "dbt")')
        },
        "Global Tech Recruiters Sourcing Data Talent": {
            "type": "Google X-Ray",
            "dork": 'site:linkedin.com/in ("Technical Recruiter" OR "Head of Talent" OR "Talent Partner") ("remote" OR "global hiring") ("Data" OR "Engineering") ("US" OR "UK" OR "Europe")',
            "url": "https://www.google.com/search?q=" + urllib.parse.quote('site:linkedin.com/in ("Technical Recruiter" OR "Head of Talent" OR "Talent Partner") ("remote" OR "global hiring") ("Data" OR "Engineering") ("US" OR "UK" OR "Europe")')
        },
        "Hiring Managers Posting 'We Are Hiring' in Feed": {
            "type": "LinkedIn Feed Search",
            "dork": '("hiring" OR "looking for") ("Data Engineer" OR "Databricks" OR "Analytics Engineer") ("remote" OR "worldwide")',
            "url": "https://www.linkedin.com/search/results/content/?keywords=" + urllib.parse.quote('("hiring" OR "looking for") ("Data Engineer" OR "Databricks" OR "Analytics Engineer") ("remote" OR "worldwide")')
        }
    }
    return queries

# ==============================================================================
# 2. PITCH GENERATOR: 200-CHAR NOTES & HIGH-CONVERTING INMAILS
# ==============================================================================
def generate_recruiter_pitch(company="Tech Corp", role="Senior Data Engineer", lead_name="Alex", focus="Databricks"):
    invite_note = f"Saw your search for a {role} at {company}. Cut query latency by 30% migrating Qlik to {focus} for a UK bank. Would love to connect and follow along."
    char_count = len(invite_note)
    
    first_dm = f"""Hi {lead_name},

Thanks for connecting! Noticed {company} is scaling its {focus} & data platform stack.

When teams scale modern data pipelines, legacy SQL conversion and data validation usually burn 25-30% of engineering bandwidth. On my recent engagement for a Tier-1 UK banking client, we migrated 100+ legacy models to {focus} and dbt Core, cutting query latency by 30% and using automated AI reconciliation agents to prevent schema drift.

I partner with global teams via direct B2B contracting (USD/EUR, seamless via Wise or Deel with zero tax/visa friction on your side) and maintain 4-5 hours daily overlap with US Eastern (or full UK/CET).

If you are looking for senior hands to accelerate your data pipeline deliverables, happy to send over our migration architecture breakdown. Worth a quick look?

Best,
Pradeep Thallapelly"""

    followup_1 = f"""Hi {lead_name} — quick follow-up: put together a 1-page dbt schema & data reconciliation testing template that our team used to prevent production rollbacks during data warehouse migrations. Happy to send it over if useful for your data engineers."""

    followup_2 = f"""Hi {lead_name} — know you are busy scaling the team. Will assume the timing is not right and step back. Feel free to reach out if you ever need senior {focus}/dbt execution in the future."""

    return {
        "invite_note": invite_note,
        "char_count": char_count,
        "first_dm": first_dm,
        "followup_1": followup_1,
        "followup_2": followup_2
    }

# ==============================================================================
# 3. RATE NEGOTIATION & CURRENCY CONVERTER
# ==============================================================================
def calculate_rate_metrics(hourly_usd=75, exchange_rate=87.0):
    annual_hours = 2000  # 40 hrs/wk * 50 wks
    annual_usd = hourly_usd * annual_hours
    annual_inr = annual_usd * exchange_rate
    monthly_inr = annual_inr / 12
    lakhs_per_year = annual_inr / 100000
    
    # Tax under Section 44ADA (50% presumptive)
    presumptive_taxable_inr = annual_inr * 0.5
    # Approx tax calculation
    tax_approx_inr = (presumptive_taxable_inr - 1500000) * 0.3 + 150000 if presumptive_taxable_inr > 1500000 else presumptive_taxable_inr * 0.15
    in_hand_lakhs = (annual_inr - tax_approx_inr) / 100000
    
    return {
        "hourly_usd": hourly_usd,
        "annual_usd": f"${annual_usd:,.0f}",
        "annual_inr": f"₹{lakhs_per_year:.2f} Lakhs",
        "monthly_inr": f"₹{monthly_inr/100000:.2f} Lakhs/mo",
        "section_44ada_taxable": f"₹{presumptive_taxable_inr/100000:.2f} Lakhs (50% tax exempt)",
        "net_in_hand_approx": f"₹{in_hand_lakhs:.2f} Lakhs/year"
    }

# ==============================================================================
# 4. HUMANIZER & DETECTOR RUNNER
# ==============================================================================
def run_humanize_and_detect(draft_text):
    temp_in = "/tmp/li_draft_in.txt"
    temp_out = "/tmp/li_draft_out.txt"
    with open(temp_in, "w", encoding="utf-8") as f:
        f.write(draft_text)
        
    cleaned_text = draft_text
    report = ""
    detect_output = ""
    
    if os.path.exists(HUMANIZE_PY):
        res = subprocess.run([sys.executable, HUMANIZE_PY, temp_in, "-o", temp_out, "--report"], capture_output=True, text=True)
        report = res.stderr
        if os.path.exists(temp_out):
            with open(temp_out, "r", encoding="utf-8") as f:
                cleaned_text = f.read()
                
    if os.path.exists(DETECT_PY) and os.path.exists(temp_out):
        res2 = subprocess.run([sys.executable, DETECT_PY, temp_out], capture_output=True, text=True)
        detect_output = res2.stdout
        
    return {
        "cleaned_text": cleaned_text,
        "report": report.strip(),
        "detect_output": detect_output.strip()
    }

# ==============================================================================
# MAIN CLI DISPATCHER
# ==============================================================================
def main():
    parser = argparse.ArgumentParser(description="LinkedIn AI Copilot & Foreign Remote Hunter")
    subparsers = parser.add_subparsers(dest="command")
    
    # Subcommand: scout
    subparsers.add_parser("scout", help="Generate Boolean & Google X-Ray URLs for USD/EUR remote jobs")
    
    # Subcommand: pitch
    p_pitch = subparsers.add_parser("pitch", help="Generate recruiter connection note and cold DM")
    p_pitch.add_argument("--company", default="Fintech Corp", help="Target company name")
    p_pitch.add_argument("--role", default="Senior Data Engineer", help="Target job title")
    p_pitch.add_argument("--name", default="Hiring Manager", help="Recruiter or Lead name")
    p_pitch.add_argument("--tech", default="Databricks", help="Core tech stack")
    
    # Subcommand: rate
    p_rate = subparsers.add_parser("rate", help="Calculate foreign currency B2B rates and Indian tax")
    p_rate.add_argument("--usd", type=float, default=75.0, help="Hourly rate in USD")
    
    # Subcommand: test-human
    p_human = subparsers.add_parser("human", help="Run humanizer and detector on text")
    p_human.add_argument("text", help="Text to humanize and test")
    
    args = parser.parse_args()
    
    if args.command == "scout":
        print("\n" + "="*70)
        print("🌐 LINKEDIN & GOOGLE X-RAY GLOBAL REMOTE SCOUT (USD / EUR)")
        print("="*70 + "\n")
        queries = get_remote_scout_queries()
        for title, info in queries.items():
            print(f"🔹 {title} [{info['type']}]")
            print(f"   Dork/String: {info['dork']}")
            print(f"   Click URL:   {info['url']}\n")
            
    elif args.command == "pitch":
        pitch_data = generate_recruiter_pitch(args.company, args.role, args.name, args.tech)
        print("\n" + "="*70)
        print(f"💼 COLD RECRUITER OUTREACH FOR: {args.company} ({args.role})")
        print("="*70 + "\n")
        print(f"📌 1. THE 200-CHAR INVITE NOTE [{pitch_data['char_count']}/200 chars]:")
        print("-" * 50)
        print(pitch_data["invite_note"])
        print("-" * 50 + "\n")
        print("📌 2. THE FIRST VALUE-FIRST DM (Send 12-24h post-acceptance):")
        print("-" * 50)
        print(pitch_data["first_dm"])
        print("-" * 50 + "\n")
        print("📌 3. STRATEGIC FOLLOW-UP 1 (+4 days):")
        print("-" * 50)
        print(pitch_data["followup_1"])
        print("-" * 50 + "\n")
        print("📌 4. STRATEGIC FOLLOW-UP 2 (+10 days - Close the loop):")
        print("-" * 50)
        print(pitch_data["followup_2"])
        print("-" * 50 + "\n")
        
    elif args.command == "rate":
        metrics = calculate_rate_metrics(args.usd)
        print("\n" + "="*70)
        print(f"💰 FOREIGN CURRENCY B2B CONTRACTOR RATE BENCHMARK (${args.usd:.2f}/hr)")
        print("="*70 + "\n")
        for k, v in metrics.items():
            print(f"  • {k.replace('_', ' ').title()}: {v}")
        print("\n💡 Key Benefits:")
        print("  - Zero GST under Export of Services (File simple online LUT).")
        print("  - 50% Presumptive Tax deduction under Section 44ADA.")
        print("  - Receive native USD via Wise Business with real mid-market exchange rate.\n")
        
    elif args.command == "human":
        res = run_humanize_and_detect(args.text)
        print("\n" + "="*70)
        print("🧬 THE HUMANIZER & DETECTOR REPORT")
        print("="*70 + "\n")
        print("CLEANED TEXT:")
        print(res["cleaned_text"])
        print("\nHUMANIZER MODIFICATIONS:")
        print(res["report"] or "No machine artefacts found.")
        print("\nDETECTOR 5-CHECK PANEL:")
        print(res["detect_output"] or "Detector ran.")
        print("\n" + "="*70)
        
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
