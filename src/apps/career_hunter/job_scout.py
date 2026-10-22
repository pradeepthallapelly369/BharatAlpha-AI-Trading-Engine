import os
import sys
import re
import time
from datetime import datetime
import pandas as pd
from jobspy import scrape_jobs

sys.path.append(os.path.dirname(__file__))
import lead_store

TITLE_BASE_SCORES = {
    'senior data engineer': 50,
    'lead data engineer': 55,
    'sr data engineer': 50,
    'sr. data engineer': 50,
    'data engineer': 45,
    'bi developer': 50,
    'bi engineer': 50,
    'senior bi': 50,
    'analytics engineer': 45,
    'data platform engineer': 45,
    'data cloud engineer': 40,
    'data architect': 50
}

TECH_BONUSES = {
    'databricks': 15,
    'snowflake': 15,
    'dbt': 15,
    'qlik': 20,
    'qliksense': 20,
    'power bi': 10,
    'powerbi': 10,
    'fabric': 10,
    'bigquery': 10,
    'gcp': 10,
    'etl': 10,
    'elt': 10,
    'analytics': 10,
    'sql': 10,
    'ai': 10,
    'agent': 10,
    'python': 10,
    'spark': 10,
    'migration': 10
}

def calculate_match_score(title, description=""):
    text = f"{title} {description}".lower()
    score = 30
    matched = []

    for t_key, base in TITLE_BASE_SCORES.items():
        if t_key in text:
            score = max(score, base)
            matched.append(t_key)
            break

    for tech, bonus in TECH_BONUSES.items():
        if re.search(r'\b' + re.escape(tech) + r'\b', text):
            score += bonus
            matched.append(tech)

    final_score = min(100, score)
    return final_score, list(dict.fromkeys(matched))

def extract_emails(text):
    if not text:
        return []
    return list(set(re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)))

def scout_linkedin_jobs(hours_old=168, min_match=40):
    print(f"\n[JobScout] 🔍 Scouting LinkedIn Remote Jobs posted in the last {hours_old} hours...")
    lead_store.init_db()

    search_queries = [
        ("senior data engineer remote", "India", "india"),
        ("data engineer remote", "India", "india"),
        ("dbt databricks remote", "India", "india"),
        ("snowflake data engineer remote", "India", "india"),
        ("qlik sense remote", "India", "india"),
        ("senior data engineer remote", "United States", "usa"),
        ("lead data engineer remote", "United States", "usa")
    ]

    all_jobs_scouted = []
    new_matched_jobs = []
    seen_urls = set()

    for query, loc_label, country_code in search_queries:
        print(f"  -> Scraping: '{query}' in {loc_label}...")
        try:
            df = scrape_jobs(
                site_name=["linkedin"],
                search_term=query,
                country_linkedin=country_code,
                results_wanted=12,
                hours_old=hours_old,
                is_remote=True
            )
            if df is None or len(df) == 0:
                continue

            for _, row in df.iterrows():
                url = str(row.get("job_url", "")).strip()
                if not url or url in seen_urls:
                    continue
                seen_urls.add(url)

                title = str(row.get("title", "")).strip()
                company = str(row.get("company", "")).strip()
                location = str(row.get("location", loc_label)).strip()
                desc = str(row.get("description", ""))

                match_score, matched = calculate_match_score(title, desc)

                emails = extract_emails(desc)
                if row.get("emails"):
                    emails.extend(str(row.get("emails")).split(","))

                for em in set(emails):
                    em = em.strip().lower()
                    if em and not any(skip in em for skip in ["noreply", "support", "example", "sentry"]):
                        lead_store.add_or_update_lead({
                            "recruiter_name": company,
                            "company": company,
                            "email": em,
                            "job_title": title,
                            "location": location,
                            "match_score": match_score,
                            "required_skills": ", ".join(matched),
                            "post_snippet": desc[:500],
                            "source": "LinkedIn Job Posting",
                            "status": "collected"
                        })

                job_record = {
                    "job_id": str(row.get("id")) if row.get("id") else url.split("/")[-1].split("?")[0],
                    "title": title,
                    "company": company,
                    "location": location,
                    "job_url": url,
                    "match_score": match_score,
                    "matched_skills": ", ".join(matched),
                    "source": "LinkedIn"
                }

                lead_store.add_scouted_job(job_record)
                all_jobs_scouted.append(job_record)

                if match_score >= min_match:
                    new_matched_jobs.append(job_record)

        except Exception as e:
            print(f"  [Scout Error] Error scouting '{query}': {e}")
            continue

    new_matched_jobs.sort(key=lambda x: x["match_score"], reverse=True)
    print(f"\n[JobScout] Summary: Scouted {len(all_jobs_scouted)} total jobs across LinkedIn.")
    print(f"[JobScout] Found {len(new_matched_jobs)} jobs matching >= {min_match}% of Pradeep's skills.")
    return new_matched_jobs

def rescore_existing_db(min_match=40):
    conn = lead_store.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT job_id, title, company, location, job_url FROM job_applications")
    rows = cur.fetchall()
    matched_jobs = []
    for j_id, title, company, loc, url in rows:
        match_score, matched = calculate_match_score(title)
        cur.execute("UPDATE job_applications SET match_score = ?, matched_skills = ? WHERE job_id = ?",
                    (match_score, ", ".join(matched), j_id))
        if match_score >= min_match:
            matched_jobs.append({
                "job_id": j_id,
                "title": title,
                "company": company,
                "location": loc,
                "job_url": url,
                "match_score": match_score,
                "matched_skills": ", ".join(matched)
            })
    conn.commit()
    conn.close()
    matched_jobs.sort(key=lambda x: x["match_score"], reverse=True)
    return matched_jobs

def generate_markdown_report(matched_jobs):
    date_str = datetime.now().strftime("%Y-%m-%d")
    report_file = os.path.join(os.path.dirname(__file__), f"jobs_matched_{date_str}.md")

    md = f"""# 🎯 Remote Data Engineer Job Applications ({date_str})
**Target Candidate:** Pradeep Thallapelly (6.4+ Yrs | Senior Data Engineer / Technical Lead)  
**Match Threshold:** Min 40% Skills Alignment  
**Total Matched Jobs Found:** {len(matched_jobs)}  

---

## 🚀 Priority 1-Click Application Queue (LinkedIn Easy Apply / Direct)

| # | Match % | Role Title | Company | Location | Skills Matched | Direct Apply Link |
|---|:---:|---|---|---|---|:---:|
"""
    for i, j in enumerate(matched_jobs, 1):
        score_badge = f"🔥 **{j['match_score']}%**" if j['match_score'] >= 70 else f"✅ **{j['match_score']}%**"
        md += f"| {i} | {score_badge} | **{j['title']}** | {j['company']} | {j['location']} | `{j['matched_skills']}` | [Apply Here →]({j['job_url']}) |\n"

    md += """
---

## 📋 Standard Easy Apply Cheat-Sheet for Pradeep
When applying on LinkedIn UI, use these pre-filled answers:
- **Full Name:** Pradeep Thallapelly
- **Phone:** +91-8886551138
- **Email:** pradeep.thallapelly369@outlook.com
- **Current Location:** Hyderabad, India (Remote Ready)
- **Notice Period:** Immediate / 15 Days
- **Total Relevant Experience:** 6.4 Years
- **Years with SQL:** 6.4 Years
- **Years with dbt / Databricks:** 4 Years
- **Years with Snowflake:** 3.5 Years
- **Years with Qlik Sense / Power BI:** 6 Years
- **Authorized to work remotely:** Yes (C2C / 1099 / Fixed-Term Contract / Full-Time)
"""
    with open(report_file, "w") as f:
        f.write(md)
    print(f"[JobScout] Report generated: {report_file}")
    return report_file, md

if __name__ == "__main__":
    matched_jobs = rescore_existing_db(min_match=40)
    print(f"Rescored existing DB: Found {len(matched_jobs)} matched jobs.")
    generate_markdown_report(matched_jobs)
