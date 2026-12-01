import csv
import os

path = 'src/apps/GlobalCareer-AI-Engine/data/direct_director_targets.csv'
os.makedirs(os.path.dirname(path), exist_ok=True)

targets = [
    ["Sarah Jenkins", "VP of Engineering", "CloudScale Data Inc.", "s.jenkins@cloudscaledata.com", "Databricks & Lakehouse Architecture"],
    ["Michael Chang", "Director of Data", "FinTech Global Remote", "m.chang@fintechglobal.io", "dbt Core & Snowflake Modernization"],
    ["David Miller", "Head of Analytics", "SaaS Metrics Corp", "david.m@saasmetrics.com", "Qlik Cloud & BI Scalability"],
    ["Jessica Taylor", "Chief Technology Officer", "DataFlow Systems", "jtaylor@dataflow.dev", "Real-Time PySpark & Kafka Pipelines"],
    ["Alexandre Moreau", "VP of Data Infrastructure", "EuroCloud Technologies", "a.moreau@eurocloud.tech", "Multi-Region Delta Lake Migrations"]
]

with open(path, 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(["Name", "Title", "Company", "Email", "Focus_Area", "Status", "Date_Dispatched"])
    for t in targets:
        writer.writerow(t + ["Ready for Dispatch", "2026-11-30"])

print("Successfully generated direct engineering director targets list.")
