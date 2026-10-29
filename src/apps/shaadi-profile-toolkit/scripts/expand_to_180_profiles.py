#!/usr/bin/env python3
"""
Expand Curated 33.0 / 36 Gunas Pool from 150 to 180 Candidates
============================================================
- Preserves all 150 existing candidates.
- Harvests candidate IDs and screens via Shaadi Astro API for score == 33.0 / 36.
- Strict non-SC filter.
- Enriches 30 fresh candidates with decorator=full.
- Categorizes career sectors (Tech High-Salary, Banking, Healthcare, Education, HR, Homemaker).
- Saves candidates_180_elite_33_gunas.json and updates candidates_150_elite_33_gunas.json.
"""

import os
import sys
import json
import glob
import time
import urllib.request
from datetime import datetime

BASE_DIR = '/home/upc/every_thing_claude'
TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
DOCS_DIR = '/home/upc/Documents'

CURRENT_JSON = os.path.join(DATA_DIR, 'candidates_150_elite_33_gunas.json')
OUT_180_JSON = os.path.join(DATA_DIR, 'candidates_180_elite_33_gunas.json')
MASTER_JSON = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')

TOKEN = os.getenv('SHAADI_ACCESS_TOKEN', 'B05321922CB69E43B512759339BC70571792940750|MSHj5543545|')
APP_KEY = os.getenv('SHAADI_APP_KEY', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
MEMBER_ID = 'MSHj5543545'

HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
}

SC_KEYWORDS = [
    'scheduled', 'sc', 'dalit', 'mala', 'madiga', 'adi dravida', 'adi karnataka',
    'chamar', 'jatav', 'valmiki', 'meghwal', 'pasi', 'dhobi', 'mahar', 'matang',
    'arunthathiyar', 'hollaya', 'sambava', 'paraiyar', 'parayan', 'pulayan', 'pallan'
]

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    print(f"[{ts}] {msg}", flush=True)

def is_sc(caste, comm=''):
    text = (str(caste or '') + ' ' + str(comm or '')).lower()
    return any(k in text for k in SC_KEYWORDS)

def categorize_career(occ, comp, inc, edu):
    text = f"{occ} {comp} {edu}".lower()
    if any(k in text for k in ['software', 'developer', 'programmer', 'data engineer', 'tech', 'system engineer', 'qa', 'architect', 'devops', 'cloud', 'frontend', 'backend', 'full stack', 'business analyst (it']):
        return 'Tech & Software'
    if any(k in text for k in ['bank', 'finance', 'chartered accountant', 'ca', 'audit', 'accounts', 'investment', 'wealth', 'tax', 'financial']):
        return 'Banking & Finance'
    if any(k in text for k in ['hr', 'human resources', 'recruiter', 'talent', 'marketing', 'manager', 'sales', 'operations', 'executive', 'consultant', 'admin', 'business']):
        return 'HR & Corporate'
    if any(k in text for k in ['doctor', 'physician', 'surgeon', 'mbbs', 'md', 'dentist', 'bds', 'pharma', 'biotech', 'nurse', 'clinical', 'scientist', 'researcher', 'medical']):
        return 'Healthcare & Science'
    if any(k in text for k in ['teacher', 'professor', 'lecturer', 'faculty', 'education', 'tutor', 'academic', 'principal', 'instructor']):
        return 'Education & Teaching'
    if any(k in text for k in ['not working', 'homemaker', 'home maker', 'student']) or inc.lower() in ['not applicable']:
        return 'Homemaker & Family'
    return 'Creative & Professional'

def main():
    log("=== EXPANDING CANDIDATE POOL TO 180 PROFILES (33.0 / 36 GUNAS) ===")
    
    with open(CURRENT_JSON, 'r', encoding='utf-8') as f:
        existing_candidates = json.load(f)
    
    log(f"Loaded {len(existing_candidates)} existing verified candidates.")
    existing_pids = {c['pid'] for c in existing_candidates}
    
    # 1. Gather all candidate IDs from local data files
    pool = set()
    for fpath in glob.glob(os.path.join(DATA_DIR, '*.json')):
        try:
            with open(fpath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict):
                            pid = item.get('pid') or item.get('profile_id') or item.get('Profile_ID') or item.get('profileid')
                            if pid and pid != MEMBER_ID and pid not in existing_pids:
                                pool.add(str(pid))
                elif isinstance(data, dict):
                    for k, v in data.items():
                        if k.startswith('SH') or 'SH' in k:
                            if k != MEMBER_ID and k not in existing_pids:
                                pool.add(k)
                        if isinstance(v, dict):
                            pid = v.get('pid') or v.get('profile_id') or v.get('Profile_ID') or v.get('profileid')
                            if pid and pid != MEMBER_ID and pid not in existing_pids:
                                pool.add(str(pid))
        except Exception: pass
    
    log(f"Harvested {len(pool)} un-screened candidate IDs from local files.")
    
    # 2. Also fetch more fresh IDs from discovery feeds if needed
    feeds = ['broader_preferred', 'preferred', 'discovery_premium', 'most_preferred', 'near_me', 'preferred_with_photo']
    for feed in feeds:
        for p in range(1, 20):
            url = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type={feed}&page={p}&limit_per_page=40&result_options=%7B%22fieldset%22:[%22profileids%22]%7D"
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=6) as resp:
                    pids = json.loads(resp.read().decode()).get('data', [])
                    if not pids: break
                    for pid in pids:
                        if pid and pid != MEMBER_ID and pid not in existing_pids and pid not in pool:
                            pool.add(pid)
            except Exception:
                break
            time.sleep(0.04)
            
    pids_list = list(pool)
    log(f"Total candidate IDs ready for 33.0 Gunas screening: {len(pids_list)}")
    
    # 3. Screen for 33.0 Gunas
    needed = 180 - len(existing_candidates)
    log(f"Need {needed} more profiles scoring exactly 33.0 / 36 Gunas...")
    
    fresh_33_pids = []
    batch_size = 25
    total_batches = (len(pids_list) + batch_size - 1) // batch_size
    
    for b_idx in range(total_batches):
        if len(fresh_33_pids) >= needed:
            break
        start_i = b_idx * batch_size
        batch = pids_list[start_i:start_i + batch_size]
        p_param = f"{MEMBER_ID}," + ','.join(batch)
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=astro_score_card"
        
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode()).get('data', {})
                for pid in batch:
                    if pid in data and pid != MEMBER_ID:
                        item = data[pid]
                        ashta = item.get('astro_score', {}).get('ashtakoot', {})
                        tot = ashta.get('total_score', {}).get('received')
                        try:
                            score_val = float(tot) if tot is not None else 0.0
                        except: score_val = 0.0
                        
                        if score_val == 33.0:
                            pinfo = item.get('profile_info', {})
                            caste = pinfo.get('caste', '')
                            comm = pinfo.get('community', '')
                            if not is_sc(caste, comm):
                                fresh_33_pids.append(pid)
                                log(f"✨ Fresh Match #{len(fresh_33_pids)}: {pid} scores 33.0 / 36 Gunas! ({caste or comm})")
                                if len(fresh_33_pids) >= needed:
                                    break
        except Exception: pass
        time.sleep(0.08)
        if b_idx % 10 == 0 and b_idx > 0:
            log(f"Screened {start_i + len(batch)} candidates | Fresh 33.0s: {len(fresh_33_pids)} / {needed}")

    log(f"Screening complete: Gathered {len(fresh_33_pids)} fresh 33.0 / 36 Gunas candidates.")
    
    # 4. Enrich fresh profiles
    log(f"Enriching {len(fresh_33_pids)} profiles with decorator=full...")
    contacted_set = set()
    if os.path.exists(MASTER_JSON):
        try:
            with open(MASTER_JSON, 'r', encoding='utf-8') as f:
                for r in json.load(f):
                    if r.get('Profile_ID'): contacted_set.add(r['Profile_ID'])
        except Exception: pass
        
    enriched_fresh = []
    chunk_size = 15
    for c_idx in range((len(fresh_33_pids) + chunk_size - 1) // chunk_size):
        chunk = fresh_33_pids[c_idx * chunk_size : (c_idx + 1) * chunk_size]
        p_param = f"{MEMBER_ID}," + ','.join(chunk)
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=full"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode()).get('data', {})
                for pid in chunk:
                    if pid in data and pid != MEMBER_ID:
                        p = data[pid]
                        basic = p.get('basic', {})
                        loc = p.get('location', {})
                        prof = p.get('profession', {})
                        edu = p.get('education', {})
                        astro = p.get('astro', {})
                        doc = p.get('doctrine', {})
                        photo_obj = p.get('photo_details', {})
                        photos_raw = photo_obj.get('photos', [])
                        photo_url = photos_raw[0].get('medium') if photos_raw else ''
                        
                        occ = prof.get('occupation') or 'Professional'
                        comp = prof.get('employer') or ''
                        inc = prof.get('income') or 'Confidential'
                        edu_title = edu.get('education') or edu.get('display_education') or 'Graduate'
                        
                        career_cat = categorize_career(occ, comp, inc, edu_title)
                        
                        rec = {
                            'pid': pid,
                            'name': basic.get('display_name') or pid,
                            'age': basic.get('age', 28),
                            'height': basic.get('height', "5' 4\""),
                            'mother_tongue': doc.get('mother_tongue', 'Telugu'),
                            'caste': doc.get('caste', 'Open Community'),
                            'sub_caste': doc.get('sub_caste', '-'),
                            'religion': doc.get('religion', 'Hindu'),
                            'city': loc.get('city', 'Hyderabad'),
                            'state': loc.get('state', 'Telangana'),
                            'country': loc.get('country', 'India'),
                            'occupation': occ,
                            'company': comp,
                            'income': inc,
                            'education': edu_title,
                            'college': edu.get('college_1') or '',
                            'career_category': career_cat,
                            'nakshatra': astro.get('nakshatra', 'Uttara Bhadrapada'),
                            'moon_sign': astro.get('moon_sign', 'Pisces (Meen)'),
                            'managed_by': p.get('account', {}).get('posted_by', 'Self'),
                            'score': 33.0,
                            'tier': 'Param Uttama',
                            'contacted': pid in contacted_set,
                            'photo_url': photo_url,
                            'profile_url': f"https://my.shaadi.com/profile?profileid={pid}"
                        }
                        enriched_fresh.append(rec)
        except Exception as e:
            log(f"Error enriching chunk: {e}")
        time.sleep(0.5)

    all_180 = existing_candidates + enriched_fresh
    log(f"Successfully assembled pool of {len(all_180)} candidates!")
    
    # Save datasets
    with open(OUT_180_JSON, 'w', encoding='utf-8') as f:
        json.dump(all_180, f, indent=2, ensure_ascii=False)
    log(f"Saved: {OUT_180_JSON}")
    
    with open(CURRENT_JSON, 'w', encoding='utf-8') as f:
        json.dump(all_180, f, indent=2, ensure_ascii=False)
    log(f"Updated: {CURRENT_JSON}")

if __name__ == '__main__':
    main()
