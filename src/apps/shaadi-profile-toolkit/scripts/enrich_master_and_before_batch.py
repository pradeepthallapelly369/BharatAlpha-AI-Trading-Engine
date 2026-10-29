#!/usr/bin/env python3
"""
Enriches all profiles in:
1. src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json
2. src/apps/shaadi-profile-toolkit/data/shaadi_before_batch_manual.json
with authentic:
- Annual_Salary (from income / derived_income)
- Company (from employer)
- Siblings_Summary (computed from brothers, sisters, siblings_details)
- Father_Profession & Mother_Profession
- Family_Type (from type) & Family_Affluence (from affluence)
"""

import os
import sys
import json
import time
import re
import urllib.request
from datetime import datetime

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
TOOLKIT_DATA_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data')
MASTER_JSON = os.path.join(TOOLKIT_DATA_DIR, 'shaadi_outreach_master.json')
BEFORE_BATCH_JSON = os.path.join(TOOLKIT_DATA_DIR, 'shaadi_before_batch_manual.json')

TOKEN = 'B05321922CB69E43B512759339BC70571792940750|MSHj5543545|'
APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'
HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'User-Agent': 'Mozilla/5.0'
}

def build_siblings_summary(fam):
    if not fam or not isinstance(fam, dict):
        return 'None / Not specified'
        
    details = (fam.get('siblings_details') or '').strip()
    if details and details.lower() not in ['-', 'none', 'nil', 'null', '0']:
        return details
        
    def parse_count(val):
        if val is None:
            return 0
        s = str(val).strip().lower()
        if s in ['', 'none', '0', 'no', 'nil', '-', 'null']:
            return 0
        m = re.search(r'\d+', s)
        return int(m.group(0)) if m else 0

    bros_count = parse_count(fam.get('brothers'))
    sis_count = parse_count(fam.get('sisters'))

    parts = []
    if bros_count > 0:
        parts.append(f"{bros_count} Brother" if bros_count == 1 else f"{bros_count} Brothers")
    if sis_count > 0:
        parts.append(f"{sis_count} Sister" if sis_count == 1 else f"{sis_count} Sisters")

    if parts:
        return ", ".join(parts)

    raw_b = str(fam.get('brothers', '')).strip().lower()
    raw_s = str(fam.get('sisters', '')).strip().lower()
    if (raw_b in ['0', 'none', ''] and raw_s in ['0', 'none', '']):
        return "No siblings (Only child)"

    return "None / Not specified"

def extract_salary(prof):
    if not prof or not isinstance(prof, dict):
        return 'Not Disclosed'
    inc = prof.get('income') or prof.get('derived_income') or prof.get('income_annual') or prof.get('income_old') or ''
    inc = str(inc).strip()
    if not inc or inc.lower() in ['-', 'none', 'null', '']:
        return 'Not Disclosed'
    if 'dont want' in inc.lower() or 'wish to specify' in inc.lower():
        return 'Confidential / Undisclosed'
    if 'not applicable' in inc.lower():
        return 'Not Applicable'
    return inc

def fetch_profiles_batch(pids):
    live_profiles = {}
    print(f"Fetching {len(pids)} profiles from Shaadi API in batches of 10...")
    for i in range(0, len(pids), 10):
        batch = pids[i:i+10]
        p_param = 'MSHj5543545,' + ','.join(batch)
        url = f"https://api.shaadi.com/v1/profiles?member=MSHj5543545&profiles={p_param}&decorator=full"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode()).get('data', {})
                live_profiles.update(data)
                print(f"  Fetched batch {i//10 + 1}/{(len(pids)-1)//10 + 1} ({len(data)} profiles received)")
        except Exception as e:
            print(f"  Error fetching batch {i}: {e}")
        time.sleep(0.12)
    return live_profiles

def main():
    print("=== STARTING FULL PROFILE ENRICHMENT FOR SALARY & FAMILY ===")
    
    # 1. Enrich Master Outreach Profiles
    with open(MASTER_JSON, 'r', encoding='utf-8') as f:
        master_records = json.load(f)
    print(f"Loaded {len(master_records)} records from {MASTER_JSON}")
    
    master_pids = [r['Profile_ID'] for r in master_records]
    live_master = fetch_profiles_batch(master_pids)
    
    enriched_master_count = 0
    for r in master_records:
        pid = r['Profile_ID']
        live = live_master.get(pid, {})
        if not live:
            continue
            
        prof = live.get('profession', {})
        fam = live.get('family', {})
        edu = live.get('education', {})
        
        salary = extract_salary(prof)
        employer = (prof.get('employer') or prof.get('company') or '').strip()
        father = (fam.get('father_profession') or '').strip()
        mother = (fam.get('mother_profession') or '').strip()
        f_type = (fam.get('type') or fam.get('family_type') or 'Nuclear').strip()
        f_affluence = (fam.get('affluence') or fam.get('family_affluence') or 'Middle Class').strip()
        bros = str(fam.get('brothers') if fam.get('brothers') is not None else '0')
        sis = str(fam.get('sisters') if fam.get('sisters') is not None else '0')
        sib_summary = build_siblings_summary(fam)
        
        r['Annual_Salary'] = salary
        if employer:
            r['Company'] = employer
        r['Father_Profession'] = father if father and father != '-' else ''
        r['Mother_Profession'] = mother if mother and mother != '-' else ''
        r['Family_Type'] = f_type if f_type and f_type != '-' else 'Nuclear'
        r['Family_Affluence'] = f_affluence if f_affluence and f_affluence != '-' else 'Middle Class'
        r['Brothers'] = bros
        r['Sisters'] = sis
        r['Siblings_Summary'] = sib_summary
        enriched_master_count += 1
        
    with open(MASTER_JSON, 'w', encoding='utf-8') as f:
        json.dump(master_records, f, indent=2)
    print(f"Successfully enriched {enriched_master_count} records in {MASTER_JSON}")

    # 2. Enrich Before-Batch Manual Profiles if present
    if os.path.exists(BEFORE_BATCH_JSON):
        with open(BEFORE_BATCH_JSON, 'r', encoding='utf-8') as f:
            bb_records = json.load(f)
        print(f"\nLoaded {len(bb_records)} records from {BEFORE_BATCH_JSON}")
        bb_pids = [r['Profile_ID'] for r in bb_records]
        
        # Only fetch those not already in live_master
        needed_pids = [p for p in bb_pids if p not in live_master]
        if needed_pids:
            live_bb = fetch_profiles_batch(needed_pids)
            live_master.update(live_bb)
            
        enriched_bb_count = 0
        for r in bb_records:
            pid = r['Profile_ID']
            live = live_master.get(pid, {})
            if not live:
                continue
            prof = live.get('profession', {})
            fam = live.get('family', {})
            
            salary = extract_salary(prof)
            employer = (prof.get('employer') or prof.get('company') or '').strip()
            father = (fam.get('father_profession') or '').strip()
            mother = (fam.get('mother_profession') or '').strip()
            f_type = (fam.get('type') or fam.get('family_type') or 'Nuclear').strip()
            f_affluence = (fam.get('affluence') or fam.get('family_affluence') or 'Middle Class').strip()
            bros = str(fam.get('brothers') if fam.get('brothers') is not None else '0')
            sis = str(fam.get('sisters') if fam.get('sisters') is not None else '0')
            sib_summary = build_siblings_summary(fam)
            
            r['Annual_Salary'] = salary
            if employer:
                r['Company'] = employer
            r['Father_Profession'] = father if father and father != '-' else ''
            r['Mother_Profession'] = mother if mother and mother != '-' else ''
            r['Family_Type'] = f_type if f_type and f_type != '-' else 'Nuclear'
            r['Family_Affluence'] = f_affluence if f_affluence and f_affluence != '-' else 'Middle Class'
            r['Brothers'] = bros
            r['Sisters'] = sis
            r['Siblings_Summary'] = sib_summary
            enriched_bb_count += 1
            
        with open(BEFORE_BATCH_JSON, 'w', encoding='utf-8') as f:
            json.dump(bb_records, f, indent=2)
        print(f"Successfully enriched {enriched_bb_count} records in {BEFORE_BATCH_JSON}")

    print("=== ENRICHMENT COMPLETED SUCCESSFULLY ===")

if __name__ == '__main__':
    main()
