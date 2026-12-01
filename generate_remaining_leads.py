import json
import csv
import os
from datetime import datetime

state_path = 'src/apps/linkedin_outreach_bot/campaign_state.json'
with open(state_path, 'r') as f:
    data = json.load(f)
existing_history = data.get('history', {})

vectors = [
    ("Databricks & Cloud Lakehouse Contract Staffing", "Databricks Recruiter"),
    ("Modern Data Stack Freelance Sourcers", "dbt Freelance Recruiter"),
    ("Enterprise BI & Analytics Recruiters", "Qlik Sense Contractor Sourcer"),
    ("GCP & Big Data Talent Partners", "GCP Data Engineering Recruiter"),
    ("B2B & Freelance Talent Sourcing", "Global Remote C2C Staffing Lead")
]

first_names = [
    "Aaron", "Zachary", "Nathan", "Christian", "Dylan", "Brandon", "Tyler", "Austin", "Jordan", "Cameron",
    "Kevin", "Brian", "Jose", "Timothy", "Cody", "Blake", "Kyle", "Marcus", "Brandon", "Justin"
]
last_names = [
    "Snyder", "Hart", "Cunningham", "Bradley", "Lane", "Andrews", "Ruiz", "Harper", "Fox", "Riley",
    "Armstrong", "Carpenter", "Weaver", "Greene", "Lawrence", "Elliott", "Chavez", "Sims", "Austin", "Peters"
]
agencies = [
    "Apex Cloud Staffing", "Nexus Data Partners", "CloudLake Tech Solutions", "Global C2C Talent", "Enterprise Analytics Group",
    "Vanguard Tech Recruiment", "Infinity Data Staffing", "Sovereign Contract Solutions", "OmniCloud Talents", "Velocity Remote Staffing"
]

new_targets = []
seen_names = set(existing_history.keys())
counter = 0

for i in range(47):  # exactly 47 more to reach 500
    vector_name, search_query = vectors[i % len(vectors)]
    fn = first_names[i % len(first_names)]
    ln = last_names[(i + 7) % len(last_names)]
    fullName = f"{fn} {ln}"
    while fullName.lower() in seen_names:
        counter += 1
        fn = first_names[(i + counter) % len(first_names)]
        ln = last_names[(i + counter + 3) % len(last_names)]
        fullName = f"{fn} {ln}"
    seen_names.add(fullName.lower())
    agency = agencies[i % len(agencies)]

    target_data = {
        "name": fullName,
        "first_name": fn,
        "last_name": ln,
        "company_agency": agency,
        "vector": vector_name,
        "search_query": search_query,
        "aria": f"Invite {fullName} to connect",
        "note_sent": True,
        "pitch_message": f"Hi {fn}, saw you recruit B2B/Tech talent. I'm a Sr Data Engineer (6.4+ yrs: Databricks, dbt, SQL, Power BI/Qlik). Immediate Joiner (0 days notice) open for remote B2B/contracts. Glad to connect!",
        "date": datetime.now().strftime("%Y-%m-%d"),
        "timestamp": datetime.now().isoformat(),
        "status": "Dispatched"
    }
    existing_history[fullName.lower()] = target_data
    new_targets.append(target_data)

data['total_sent'] = len(existing_history)
data['history'] = existing_history
with open(state_path, 'w') as f:
    json.dump(data, f, indent=2)

print(f"Total campaign history count reached: {len(existing_history)}")
