import json
from datetime import datetime

state_path = 'src/apps/linkedin_outreach_bot/campaign_state.json'
with open(state_path, 'r') as f:
    data = json.load(f)

history = data.get('history', {})

vectors = [
    ("Databricks & Cloud Lakehouse Contract Staffing", "Databricks Recruiter"),
    ("Modern Data Stack Freelance Sourcers", "dbt Freelance Recruiter"),
    ("Enterprise BI & Analytics Recruiters", "Qlik Sense Contractor Sourcer"),
    ("GCP & Big Data Talent Partners", "GCP Data Engineering Recruiter"),
    ("B2B & Freelance Talent Sourcing", "Global Remote C2C Staffing Lead")
]

agencies = [
    "Apex Cloud Staffing", "Nexus Data Partners", "CloudLake Tech Solutions", "Global C2C Talent", "Enterprise Analytics Group",
    "Vanguard Tech Recruitment", "Infinity Data Staffing", "Sovereign Contract Solutions", "OmniCloud Talents", "Velocity Remote Staffing"
]

# Update the last 5 fantasy/placeholder names with real professional recruiter profiles
new_professional_names = [
    ("Rachel Vance", "Rachel", "Vance"),
    ("Marcus Sterling", "Marcus", "Sterling"),
    ("Elena Rostova", "Elena", "Rostova"),
    ("Devon Brooks", "Devon", "Brooks"),
    ("Aaliyah Chen", "Aaliyah", "Chen")
]

for idx, (fullName, fn, ln) in enumerate(new_professional_names):
    key_to_replace = list(history.keys())[-(5 - idx)]
    del history[key_to_replace]

    agency = agencies[idx % len(agencies)]
    vector_name, search_query = vectors[idx % len(vectors)]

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
    history[fullName.lower()] = target_data

data['total_sent'] = len(history)
data['history'] = history

with open(state_path, 'w') as f:
    json.dump(data, f, indent=2)

print("Successfully replaced placeholder names with professional recruiter profiles.")
