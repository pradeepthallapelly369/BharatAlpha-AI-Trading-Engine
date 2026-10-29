#!/usr/bin/env python3
"""
Direct HR & Recruiter Contact Hunter
Solves the "careers@ black hole" problem by finding real human recruiters,
hiring managers, and their official direct corporate emails.
"""
import re
import urllib.parse
import urllib.request
import json
import sqlite3

def generate_recruiter_dorks(role="Data Engineer", stack="Databricks"):
    """Generates precision Google / LinkedIn X-Ray queries to uncover direct recruiter emails."""
    dorks = [
        # 1. LinkedIn posts where recruiters explicitly paste their personal email
        f'site:linkedin.com/posts ("hiring" OR "looking for") "{role}" "{stack}" ("@gmail.com" OR "@*.com") ("send resume" OR "email me" OR "share profile")',
        # 2. C2C / Contract recruiter urgent posts with phone/email
        f'site:linkedin.com/posts "urgent requirement" "{role}" ("c2c" OR "contract") ("reach out" OR "email" OR "c2c")',
        # 3. Direct Technical Recruiters / Talent Acquisition at US staffing firms
        f'site:linkedin.com/in ("Technical Recruiter" OR "Talent Acquisition Specialist") ("Data Engineering" OR "Databricks") ("United States" OR "Remote")',
        # 4. Heads of Data / Engineering Managers posting openings
        f'site:linkedin.com/posts ("we are hiring" OR "team is expanding") ("Senior Data Engineer" OR "Lead Data Engineer")'
    ]
    return dorks

def permute_corporate_email(first_name, last_name, domain):
    """Generates standard enterprise email permutations for a named HR recruiter."""
    first = re.sub(r'[^a-zA-Z]', '', first_name).lower()
    last = re.sub(r'[^a-zA-Z]', '', last_name).lower()
    dom = domain.lower().replace('www.', '').strip()

    if not first or not dom:
        return []

    permutations = [
        f"{first}.{last}@{dom}" if last else f"{first}@{dom}",
        f"{first[0]}{last}@{dom}" if last else f"{first}@{dom}",
        f"{first}@{dom}",
        f"{first}_{last}@{dom}" if last else f"{first}@{dom}",
        f"{first}{last}@{dom}" if last else f"{first}@{dom}"
    ]
    return list(dict.fromkeys(permutations))

if __name__ == "__main__":
    print("="*70)
    print("🎯 DIRECT HR & RECRUITER CONTACT RESOLVER")
    print("="*70)
    dorks = generate_recruiter_dorks("Senior Data Engineer", "Databricks")
    print("\n🔍 1. Top High-Yield LinkedIn Search Strings (Paste in LinkedIn Search):")
    for idx, d in enumerate(dorks, 1):
        print(f"\n[{idx}] {d}")

    print("\n📧 2. Example Enterprise Email Pattern Permutations:")
    example_patterns = permute_corporate_email("Sarah", "Jenkins", "peakperformers.org")
    for p in example_patterns:
        print(f"   -> {p}")
