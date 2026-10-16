---
name: li-remote-hunt
description: >-
  Find unadvertised worldwide remote jobs paying in foreign currency (USD, EUR, GBP)
  and discover global tech recruiters hiring Data Engineers, Databricks Architects,
  and BI Leads. Generates precision Boolean search queries, Google X-Ray links,
  and EOR/contractor strings (Deel, Remote.com). Use whenever the user asks for
  remote jobs, foreign currency jobs, USD jobs, recruiter searches, or job hunting on LinkedIn.
---

# li-remote-hunt

Bypasses LinkedIn's restrictive local algorithm to uncover high-paying worldwide remote
roles (USD $100k-$200k+ / EUR €80k-€150k+) and the global recruiters who hire for them.

## The Strategy

Standard LinkedIn search defaults to your geographic location and hides Western-budget
remote roles. To find foreign-currency remote jobs, you use three vectors:

1. **Google X-Ray Dorking**: Searches indexed LinkedIn job pages and recruiter profiles directly.
2. **Boolean LinkedIn Search Strings**: Uses specific operator logic (AND, OR, NOT, quotes)
   filtering for international payroll keywords (Deel, Remote.com, EOR, Worldwide, B2B).
3. **Hidden Inbound Post Sourcing**: Finds posts from hiring managers (CTOs, Heads of Data,
   VP of Engineering) posting "we are hiring" before the role hits job boards.

## 1. High-Yield Boolean Job Strings

Copy and paste these directly into the LinkedIn Job Search bar or Google:

### Category A: Worldwide Remote Data & BI Roles (USD/EUR)
```text
("remote" OR "work from anywhere" OR "distributed") AND ("worldwide" OR "global" OR "anywhere") AND ("Data Engineer" OR "Databricks" OR "dbt" OR "BI Architect" OR "Qlik") AND ("USD" OR "EUR" OR "$1" OR "$2" OR "contract")
```

### Category B: International Contractor & EOR Startups (Deel / Remote.com)
```text
("Deel" OR "Remote.com" OR "Oyster" OR "B2B contractor" OR "independent contractor") AND ("Data Engineer" OR "Analytics Engineer" OR "BI Developer") AND ("remote" OR "anywhere")
```

### Category C: US & European Companies with Async / Global Teams
```text
("Series A" OR "Series B" OR "funded" OR "remote-first") AND ("Senior Data Engineer" OR "Lead BI" OR "Databricks") AND ("US" OR "UK" OR "Europe" OR "overlap")
```

## 2. Google X-Ray Search URLs (Click to Open)

These Google queries bypass LinkedIn paywalls to find unindexed global openings:

- **USD Remote Data Roles:**
  `site:linkedin.com/jobs "remote" ("worldwide" OR "anywhere") ("USD" OR "$100k" OR "$120k" OR "$150k") ("Data Engineer" OR "Databricks")`
- **European / UK Remote Roles:**
  `site:linkedin.com/jobs "remote" ("Europe" OR "UK" OR "CET" OR "GMT") ("EUR" OR "GBP" OR "competitive") ("Data Engineer" OR "Qlik" OR "dbt")`
- **Global Tech Recruiters & Talent Partners:**
  `site:linkedin.com/in ("Technical Recruiter" OR "Talent Acquisition" OR "Head of Talent") ("remote" OR "global hiring") ("Data" OR "Engineering") ("US" OR "UK" OR "Europe")`
- **Hiring Managers Posting on LinkedIn Feed:**
  `site:linkedin.com/posts ("hiring" OR "looking for") ("Data Engineer" OR "Databricks" OR "Analytics Engineer") ("remote" OR "worldwide")`

## Execution & Output

When the user runs `/li-remote-hunt`:
1. Ask what specific niche or target currency (e.g. USD contract, EUR relocation, UK contract).
2. Generate 3 tailored Boolean search strings.
3. Provide direct clickable Google X-Ray URLs.
4. Provide the exact filter configuration for LinkedIn:
   - Job Location: set to "Worldwide" or search "United States" with Remote toggle.
   - Date Posted: Past 24 hours / Past week (early applicants have 4x interview rate).
   - Experience Level: Mid-Senior / Lead.
