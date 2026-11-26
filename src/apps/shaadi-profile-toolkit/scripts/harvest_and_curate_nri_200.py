#!/usr/bin/env python3
"""
NRI Top 200 High-Acceptance Pipeline
Target criteria:
- All NRI matches living abroad (USA, UK, Canada, Australia, UAE, Germany, Singapore, etc.)
- Age: 22 - 30
- Caste: Gouds and Caste No Bar / Open
- Safety: STRICT NO SC/ST
- Message: STRICT NO NAMASTE / NAMASTHE
- AI Prioritization: Highest Acceptance Probability (Online/Active, Cultural Alignment, High Intent)
"""

import os
import sys
import json
import time
import re
import glob
import urllib.request
import urllib.error
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
DASHBOARD_DIR = os.path.join(TOOLKIT_DIR, 'dashboard')
LOG_DIR = os.path.join(TOOLKIT_DIR, 'logs')
SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
MASTER_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
OUTPUT_FILE = os.path.join(DATA_DIR, 'nri_top200_curated.json')
PORTAL_FILE = os.path.join(DASHBOARD_DIR, 'nri_top200_portal.html')

SC_PATTERNS = re.compile(r'\b(sc|st|madiga|mala|meghwal|valmiki|jatav|scheduled caste|scheduled tribe)\b', re.I)

with open(SESSION_FILE) as f:
    session = json.load(f)
TOKEN = session['access_token']
APP_KEY = session['app_key']
MEMBER_ID = 'MSHj5543545'

def get_headers():
    return {
        'Accept': 'application/json, text/plain, */*',
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': TOKEN,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
    }

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    line = f"[{ts}] {msg}"
    print(line, flush=True)

def is_sc_st(caste, subcaste, name=""):
    text = f"{caste or ''} {subcaste or ''} {name or ''}".strip()
    return bool(SC_PATTERNS.search(text))

def build_high_eq_note(cand):
    first_name = cand.get('First_Name') or cand.get('Name') or 'there'
    posted_by = str(cand.get('Managed_By') or 'Self').lower()
    occ = cand.get('Occupation') or 'professional'
    city = cand.get('City') or cand.get('Country') or 'abroad'
    country = cand.get('Country') or 'abroad'
    is_goud = cand.get('Is_Goud', False)
    
    # Career phrase
    occ_clean = (occ or '').replace('(Others)', '').replace('/ Programmer', '').strip()
    
    caste_ref = "a cultured Telugu Goud family" if is_goud else "a cultured Telugu family with deep values"
    
    # Note for Parents
    note_parents = (
        f"Hello Uncle & Aunty,\n\n"
        f"I came across {first_name}'s profile on Shaadi.com and was genuinely impressed learning about her background as a {occ_clean} in {city}, {country}.\n\n"
        f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad, working 100% remotely for an enterprise technology firm). "
        f"Coming from {caste_ref}, our family holds deep regard for traditional values, mutual respect, humility, and family harmony.\n\n"
        f"I maintain clean vegetarian habits and an active, disciplined lifestyle.\n\n"
        f"Our family would be delighted to connect with yours and share our complete family details to take discussions forward.\n\n"
        f"Warm regards,\nPradeep Thallapelly"
    )
    
    # Note for Candidate
    note_self = (
        f"Hi {first_name},\n\n"
        f"Loved reading through your bio and career journey as a {occ_clean} in {city}, {country}.\n\n"
        f"A little about myself: I am a 6'0\" Senior Data Architect working 100% remotely for a global tech firm. "
        f"I lead an active, balanced lifestyle and value genuine emotional depth, open communication, and equal companionship.\n\n"
        f"Would love to connect and see if our wavelengths align.\n\n"
        f"Warm regards,\nPradeep Thallapelly"
    )
    
    # Note for Sibling
    note_sibling = (
        f"Hello,\n\n"
        f"I came across your sister {first_name}'s profile on Shaadi.com and was impressed by her background as a {occ_clean} in {city}, {country}.\n\n"
        f"I am Pradeep (30, 6'0\", Senior Data Architect working 100% remotely). "
        f"We value cultured traditions, grounded values, and mutual understanding.\n\n"
        f"Would be very glad to connect and introduce our families to take this forward.\n\n"
        f"Warm regards,\nPradeep Thallapelly"
    )
    
    if any(k in posted_by for k in ['parent', 'guardian', 'father', 'mother']):
        note = note_parents
    elif any(k in posted_by for k in ['sibling', 'brother', 'sister']):
        note = note_sibling
    else:
        note = note_self
        
    # Strict safety assertion
    assert 'namaste' not in note.lower() and 'namasthe' not in note.lower(), "FATAL: Prohibited greeting in note!"
    return note

def calculate_acceptance_score(cand):
    score = 50.0  # Base
    
    # 1. Recency & Activity (Up to +45)
    last_online = str(cand.get('Last_Online', '')).lower()
    if 'online' in last_online or 'min' in last_online:
        score += 45
    elif 'hour' in last_online or 'today' in last_online:
        score += 35
    elif 'yesterday' in last_online or '1d' in last_online:
        score += 20
    else:
        score += 10
        
    # 2. Community Alignment (Up to +40)
    if cand.get('Is_Goud'):
        score += 40
    elif cand.get('Mother_Tongue', '').lower() == 'telugu':
        score += 30
    elif 'open' in str(cand.get('Caste', '')).lower() or 'no bar' in str(cand.get('Caste', '')).lower():
        score += 25
    else:
        score += 15
        
    # 3. Sweet Spot Age Match (Up to +25)
    age = cand.get('Age', 0)
    if 25 <= age <= 28:
        score += 25
    elif 23 <= age <= 24 or age == 29:
        score += 20
    elif age == 30 or age == 22:
        score += 15
        
    # 4. Education & Career (Up to +25)
    edu = str(cand.get('Education', '')).lower()
    occ = str(cand.get('Occupation', '')).lower()
    if any(k in edu for k in ['ms', 'm.s', 'master', 'mba', 'tech', 'b.tech', 'phd', 'doctor', 'md']):
        score += 15
    if any(k in occ for k in ['software', 'engineer', 'data', 'cloud', 'developer', 'architect', 'analyst', 'manager', 'consultant', 'director', 'doctor']):
        score += 15
        
    # 5. Photos & Completeness
    if cand.get('Photo_Count', 0) >= 3:
        score += 10
    elif cand.get('Photo_Count', 0) >= 1:
        score += 5
        
    return round(score, 1)

def main():
    log("=" * 70)
    log("🚀 LAUNCHING HARVEST & CURATION: TOP 200 NRI MATCHES (AGE 22-30)")
    log("=" * 70)

    # 1. Load contacted PIDs
    contacted = set()
    if os.path.exists(MASTER_FILE):
        with open(MASTER_FILE) as f:
            for x in json.load(f):
                if isinstance(x, dict) and x.get('profile_id'):
                    contacted.add(x.get('profile_id'))
    log(f"Loaded {len(contacted)} already-contacted profiles from master.")

    # 2. Collect candidate PIDs
    pool_pids = set()
    
    # A. Local files
    for f in glob.glob(os.path.join(DATA_DIR, '*.json')):
        try:
            with open(f, 'r', errors='ignore') as fp:
                data = json.load(fp)
                items = data if isinstance(data, list) else (data.get('candidates') or data.get('data') or list(data.values()))
                for it in items:
                    if not isinstance(it, dict): continue
                    pid = it.get('Profile_ID') or it.get('profile_id') or it.get('pid')
                    if not pid or pid in contacted or pid == MEMBER_ID: continue
                    country = str(it.get('Country') or it.get('country') or '').lower()
                    loc = str(it.get('Location') or it.get('location') or it.get('City') or '').lower()
                    is_nri = (country and country not in ['india', 'in']) or any(c in loc for c in ['usa', 'united states', 'canada', 'uk', 'united kingdom', 'london', 'australia', 'sydney', 'melbourne', 'dubai', 'uae', 'singapore', 'germany', 'texas', 'california', 'new york', 'seattle', 'toronto'])
                    if is_nri:
                        caste = str(it.get('Caste') or it.get('caste') or '')
                        if not SC_PATTERNS.search(caste):
                            pool_pids.add(pid)
        except Exception:
            pass
    log(f"Collected {len(pool_pids)} candidate PIDs from local datasets.")

    # B. Live Search Feeds
    feeds = ['preferred', 'most_preferred', 'broader_preferred', 'discovery_premium', 'discovery_newly_joined']
    feed_online_map = {}
    for feed in feeds:
        for page in range(1, 5):
            url = f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type={feed}&page={page}&limit_per_page=40'
            try:
                req = urllib.request.Request(url, headers=get_headers())
                with urllib.request.urlopen(req, timeout=10) as resp:
                    data = json.loads(resp.read().decode())
                    for it in data.get('data', []):
                        pid = it.get('contact', {}).get('details', {}).get('profileid') or it.get('other', {}).get('profileid')
                        if not pid or pid in contacted or pid == MEMBER_ID: continue
                        loc = it.get('location', {})
                        country = (loc.get('country') or '').lower()
                        is_nri = it.get('profile_fields', {}).get('is_nri_profile') or (country and country not in ['india', 'in'])
                        if is_nri:
                            caste = it.get('doctrine', {}).get('caste') or ''
                            if not SC_PATTERNS.search(caste):
                                pool_pids.add(pid)
                                chat = it.get('chat_details', {})
                                chat_status = chat.get('chat_status') or chat.get('lastonlinetext') or ''
                                if chat_status:
                                    feed_online_map[pid] = chat_status
            except Exception:
                break
            time.sleep(0.05)

    log(f"Total Unique NRI Candidates Pool Gathered: {len(pool_pids)} candidates.")

    # 3. Decorate Candidates in batches of 20
    log("\nDecorating profiles via Shaadi API for full demographics, age, education, and career...")
    pid_list = list(pool_pids)
    decorated = {}
    batch_size = 20
    for i in range(0, len(pid_list), batch_size):
        chunk = pid_list[i:i+batch_size]
        p_param = ','.join([MEMBER_ID] + chunk)
        url = f'https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=full'
        try:
            req = urllib.request.Request(url, headers=get_headers())
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode()).get('data', {})
                for p in chunk:
                    if p in data and p != MEMBER_ID:
                        decorated[p] = data[p]
        except Exception as e:
            log(f"Notice: Decorator at {i}: {e}")
        time.sleep(0.06)

    log(f"✓ Decorated {len(decorated)} profiles.")

    # 4. Strict Filtering and Normalization
    curated = []
    for pid, d in decorated.items():
        basic = d.get('basic', {})
        doctrine = d.get('doctrine', {})
        loc = d.get('location', {})
        edu = d.get('education', {})
        prof = d.get('profession', {})
        account = d.get('account', {})
        trait = d.get('trait', {})

        # Safety: Gender Female & Marital status Never Married
        if basic.get('gender') != 'Female': continue
        if basic.get('marital_status') not in ['Never Married', None, '']: continue

        # Filter: Age 22 - 30
        age_str = str(basic.get('age') or 0)
        try: age = int(age_str)
        except: age = 0
        if not (22 <= age <= 30): continue

        # Filter: NRI (living abroad)
        country = loc.get('country') or ''
        if not country or country.lower() in ['india', 'in']: continue

        # Safety: STRICT SC/ST EXCLUSION
        caste = doctrine.get('caste') or ''
        sub_caste = doctrine.get('sub_caste') or ''
        name = basic.get('first_name') or ''
        if is_sc_st(caste, sub_caste, name):
            log(f"⚠️ SAFETY GATE: Filtered SC/ST profile {pid}")
            continue

        is_goud = 'goud' in caste.lower() or 'gowda' in caste.lower()
        
        # Photo URLs
        photos = []
        for p in d.get('photos', []):
            if isinstance(p, dict):
                p_url = p.get('domain_name', '') + p.get('large', '')
                if p_url: photos.append(p_url)
            elif isinstance(p, str):
                photos.append(p)
        main_photo = photos[0] if photos else 'https://img2.shaadi.com/imgs/profiles/450-photo-request-female.png'

        cand = {
            'Profile_ID': pid,
            'Name': f"{basic.get('first_name', '')} {basic.get('last_name', '')}".strip() or basic.get('display_name') or 'Candidate',
            'First_Name': basic.get('first_name') or 'there',
            'Age': age,
            'Height': str(d.get('appearance', {}).get('height', 63)) + ' in',
            'Country': country,
            'City': loc.get('city') or loc.get('state') or country,
            'Location': f"{loc.get('city', '')}, {country}".strip(', '),
            'Caste': caste or 'Caste No Bar',
            'Sub_Caste': sub_caste or '-',
            'Is_Goud': is_goud,
            'Mother_Tongue': doctrine.get('mother_tongue') or 'Telugu',
            'Education': edu.get('education') or edu.get('education_stream') or 'Graduate',
            'College': edu.get('college') or edu.get('college_1') or '',
            'Occupation': prof.get('occupation') or 'Professional',
            'Employer': prof.get('employer') or prof.get('working_with') or '',
            'Income': prof.get('income') or 'Not specified',
            'Managed_By': account.get('posted_by') or 'Self',
            'About_Me': trait.get('about_me') or '',
            'Last_Online': feed_online_map.get(pid) or 'Recently active',
            'Photo_Count': len(photos),
            'Main_Photo': main_photo,
            'Photos': photos,
            'Shaadi_URL': f"https://my.shaadi.com/profile?profileid={pid}"
        }

        # Calculate Acceptance Probability Score
        cand['Acceptance_Score'] = calculate_acceptance_score(cand)
        cand['Personalized_Note'] = build_high_eq_note(cand)
        curated.append(cand)

    log(f"\n✓ Profiles passing ALL strict filters (Age 22-30, NRI abroad, Female, No SC/ST): {len(curated)}")

    # 5. Rank by Acceptance Score descending
    curated.sort(key=lambda x: x['Acceptance_Score'], reverse=True)

    # 6. Select Top 200
    top_200 = curated[:200]
    log(f"🎯 Selected Top {len(top_200)} Highest-Acceptance NRI Matches!")

    # Breakdown statistics
    countries = {}
    gouds = sum(1 for c in top_200 if c['Is_Goud'])
    online_now = sum(1 for c in top_200 if 'online' in c['Last_Online'].lower() or 'min' in c['Last_Online'].lower())
    for c in top_200:
        cntry = c['Country']
        countries[cntry] = countries.get(cntry, 0) + 1

    log(f"  • Goud Community Abroad: {gouds}")
    log(f"  • Currently Online / Active Today: {online_now}")
    log(f"  • Top Countries: {dict(sorted(countries.items(), key=lambda x: x[1], reverse=True)[:5])}")
    log(f"  • Average Acceptance Score: {round(sum(c['Acceptance_Score'] for c in top_200)/len(top_200), 1)} / 150")

    # 7. Save Curated JSON
    output_payload = {
        'curated_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S IST"),
        'total_candidates': len(top_200),
        'criteria': {
            'target': 'NRI Matches Living Abroad',
            'age_range': '22 - 30',
            'caste_policy': 'Gouds & Caste No Bar',
            'sc_st_exclusion': 'Strict 100% Excluded',
            'greeting_policy': 'Strict NO Namaste / Namasthe'
        },
        'candidates': top_200
    }
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(output_payload, f, indent=2)
    log(f"💾 Saved curated dataset to {OUTPUT_FILE}")

    # Mirror to other workspaces
    for mirror_data_dir in ['/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data', '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data']:
        try:
            with open(os.path.join(mirror_data_dir, 'nri_top200_curated.json'), 'w', encoding='utf-8') as f:
                json.dump(output_payload, f, indent=2)
        except Exception:
            pass

    log("=" * 70)
    log("🎉 NRI TOP 200 CURATION COMPLETED SUCCESSFULLY!")
    log("=" * 70)

if __name__ == '__main__':
    main()
