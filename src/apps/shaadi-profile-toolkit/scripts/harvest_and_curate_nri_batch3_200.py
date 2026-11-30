#!/usr/bin/env python3
"""
NRI Batch 3 (Top 200) High-Acceptance Pipeline
Target criteria:
- 100% NRI matches living abroad (USA, UK, Canada, Australia, UAE, Germany, Singapore, etc.)
- Age: Strictly 22 - 30
- Community: Gouds prioritized & Caste No Bar / Open
- Safety: STRICT NO SC/ST
- Message: STRICT NO NAMASTE / NAMASTHE
- AI Prioritization: Highest Acceptance Probability (Online/Active, Cultural Alignment, High Intent)
- Zero overlap with Batch 1 (200) or any previously contacted profile
"""

import os
import sys
import json
import time
import re
import glob
import urllib.request
import urllib.error
from permanent_outreach_shield import get_all_excluded_pids, is_blacklisted
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
DASHBOARD_DIR = os.path.join(TOOLKIT_DIR, 'dashboard')
LOG_DIR = os.path.join(TOOLKIT_DIR, 'logs')
SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
MASTER_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
BATCH1_STATE_FILE = os.path.join(DATA_DIR, 'dispatch_nri_top200_state.json')
BATCH1_CURATED_FILE = os.path.join(DATA_DIR, 'nri_top200_curated.json')
BATCH2_STATE_FILE = os.path.join(DATA_DIR, 'dispatch_nri_batch2_200_state.json')
BATCH2_CURATED_FILE = os.path.join(DATA_DIR, 'nri_batch2_200_curated.json')
OUTPUT_FILE = os.path.join(DATA_DIR, 'nri_batch3_200_curated.json')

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

    is_parent = any(k in posted_by for k in ['parent', 'father', 'mother', 'guardian'])
    is_sibling = any(k in posted_by for k in ['sibling', 'brother', 'sister'])

    if is_parent:
        greeting = "Hello Uncle & Aunty,"
        intro = f"I came across {first_name}'s profile on Shaadi.com and was genuinely impressed learning about her background as a {occ} in {city}, {country}."
        culture = "Coming from a cultured Telugu family with deep values, our family holds deep regard for traditional values, mutual respect, humility, and family harmony."
        if is_goud:
            culture = "Being from the Goud community with traditional Telugu family values, our family holds deep regard for cultural affinity, mutual respect, humility, and family harmony."
        closing = "Our family would be delighted to connect with yours and share our complete family details to take discussions forward."
    elif is_sibling:
        greeting = "Hello,"
        intro = f"I came across your sister {first_name}'s profile on Shaadi.com and appreciated her impressive background as a {occ} in {city}, {country}."
        culture = "Coming from a respectable, traditional Telugu family, we value progressive thinking coupled with strong cultural roots."
        if is_goud:
            culture = "Being from the Goud community with traditional Telugu roots, we value progressive thinking combined with strong cultural alignment."
        closing = "I would be glad to connect with your family to introduce ourselves and take conversations forward."
    else:
        greeting = f"Hi {first_name},"
        intro = f"I came across your profile and was really impressed by your career trajectory as a {occ} in {city}, {country}."
        culture = "I appreciate ambitious, independent partners who balance modern aspirations with warmth, mutual respect, and grounded family values."
        if is_goud:
            culture = "Sharing the same Goud / Telugu cultural heritage, I deeply value partners who balance global aspirations with warmth, mutual respect, and family values."
        closing = "Would love to connect and share more about our backgrounds if you find our profiles mutually aligned."

    pradeep_pitch = "I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad, working 100% remotely for an enterprise technology firm). I maintain clean vegetarian habits, an active fitness routine, and a grounded lifestyle."

    note = f"{greeting}\n\n{intro}\n\n{pradeep_pitch}\n\n{culture}\n\n{closing}\n\nWarm regards,\nPradeep Thallapelly"
    return note

def calculate_acceptance_score(cand):
    score = 100.0
    last_online = (cand.get('Last_Online') or '').lower()
    
    # 1. Recency & Online
    if 'online' in last_online or 'min' in last_online:
        score += 45
    elif 'hour' in last_online or 'today' in last_online:
        score += 35
    elif 'active' in last_online or 'yesterday' in last_online:
        score += 20
    elif 'days' in last_online:
        score += 10

    # 2. Community Affinity
    if cand.get('Is_Goud'):
        score += 40
    elif cand.get('Mother_Tongue') == 'Telugu':
        score += 25
    elif cand.get('Caste') in ['Mudiraj', 'Kapu', 'Munnuru Kapu', 'Reddy', 'Padmashali', 'Kamma', 'Yadava']:
        score += 20
    else:
        score += 10  # Open Caste No Bar

    # 3. Education / Career Match
    edu = (cand.get('Education') or '').lower()
    occ = (cand.get('Occupation') or '').lower()
    if any(k in edu for k in ['m.s', 'ms', 'mba', 'm.tech', 'ph.d', 'master', 'b.tech', 'b.e']):
        score += 15
    if any(k in occ for k in ['software', 'developer', 'engineer', 'architect', 'data', 'analyst', 'manager', 'consultant', 'doctor']):
        score += 15

    # 4. Age alignment (24 to 28 is peak acceptance sweet spot)
    age = cand.get('Age', 27)
    if 24 <= age <= 28:
        score += 20
    elif 22 <= age <= 29:
        score += 15
    elif age <= 30:
        score += 10

    # 5. Photos verified
    if cand.get('Photo_Count', 0) > 0:
        score += 10

    return round(score, 1)

def main():
    log("🚀 Starting NRI Batch 3 (Top 200) Harvest & Curation Engine")
    
    # 1. Load Already-Contacted Profiles
    contacted = set()
    if os.path.exists(MASTER_FILE):
        try:
            with open(MASTER_FILE) as f:
                data = json.load(f)
                for x in (data if isinstance(data, list) else data.values()):
                    if isinstance(x, dict):
                        pid = x.get('PID') or x.get('Profile_ID') or x.get('profile_id')
                        if pid: contacted.add(pid)
        except Exception:
            pass

    if os.path.exists(BATCH1_STATE_FILE):
        try:
            with open(BATCH1_STATE_FILE) as f:
                st = json.load(f)
                for p in st.get('dispatched', []):
                    contacted.add(p)
        except Exception:
            pass

    if os.path.exists(BATCH1_CURATED_FILE):
        try:
            with open(BATCH1_CURATED_FILE) as f:
                b1 = json.load(f)
                for c in b1.get('candidates', []):
                    contacted.add(c.get('Profile_ID'))
        except Exception:
            pass

    if os.path.exists(BATCH2_STATE_FILE):
        try:
            with open(BATCH2_STATE_FILE) as f:
                st = json.load(f)
                for p in st.get('dispatched', []):
                    contacted.add(p)
        except Exception:
            pass

    if os.path.exists(BATCH2_CURATED_FILE):
        try:
            with open(BATCH2_CURATED_FILE) as f:
                b2 = json.load(f)
                for c in b2.get('candidates', []):
                    contacted.add(c.get('Profile_ID'))
        except Exception:
            pass

    # Incorporate full Permanent Exclusion Registry & Blacklist
    contacted.update(get_all_excluded_pids())
    log(f"Loaded {len(contacted)} already-contacted/curated/blacklisted profiles to STRICTLY exclude.")

    # 2. Collect NRI Candidate PIDs
    pool_pids = set()
    feed_online_map = {}

    # A. Search Feeds via Shaadi API
    log("\nQuerying Live Shaadi API Search Feeds for fresh NRI candidates...")
    feeds = [
        ('preferred', 8),
        ('most_preferred', 8),
        ('broader_preferred', 8),
        ('discovery_premium', 5),
        ('discovery_newly_joined', 5),
        ('discovery_recently_active', 5)
    ]

    for feed, max_pages in feeds:
        for page in range(1, max_pages + 1):
            url = f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type={feed}&page={page}&limit_per_page=40'
            try:
                req = urllib.request.Request(url, headers=get_headers())
                with urllib.request.urlopen(req, timeout=10) as resp:
                    data = json.loads(resp.read().decode())
                    items = data.get('data', [])
                    for it in items:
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
                pass
            time.sleep(0.04)

    log(f"Gathered {len(pool_pids)} candidate PIDs from live search feeds.")

    # B. Local Pool Scan (618+ candidate pool)
    for fpath in glob.glob(os.path.join(DATA_DIR, '*.json')):
        if 'batch2' in fpath: continue
        try:
            with open(fpath, 'r', errors='ignore') as f:
                data = json.load(f)
                items = data if isinstance(data, list) else (data.get('candidates') or data.get('data') or list(data.values()))
                for it in items:
                    if not isinstance(it, dict): continue
                    pid = it.get('Profile_ID') or it.get('profile_id') or it.get('pid') or it.get('PID')
                    if not pid or pid in contacted or pid == MEMBER_ID: continue
                    country = str(it.get('Country') or it.get('country') or '').lower()
                    loc = str(it.get('Location') or it.get('location') or it.get('City') or '').lower()
                    is_nri = (country and country not in ['india', 'in']) or any(c in loc for c in ['usa', 'united states', 'canada', 'uk', 'united kingdom', 'london', 'australia', 'sydney', 'melbourne', 'dubai', 'uae', 'singapore', 'germany', 'texas', 'california', 'new york', 'seattle', 'toronto', 'dallas', 'chicago', 'boston', 'atlanta', 'mississauga', 'brampton', 'auckland'])
                    if is_nri:
                        caste = str(it.get('Caste') or it.get('caste') or '')
                        if not SC_PATTERNS.search(caste):
                            pool_pids.add(pid)
        except Exception:
            pass

    log(f"Total Unique Uncontacted NRI Candidates Pool: {len(pool_pids)} candidates.")

    # 3. Decorate Profiles via Shaadi Full Decorator API
    log(f"\nDecorating candidate profiles via Shaadi API in batches of 20...")
    pid_list = list(pool_pids)
    decorated = {}
    batch_size = 20
    
    # We need at least ~300 to filter down to best 200
    for i in range(0, min(len(pid_list), 400), batch_size):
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

    log(f"✓ Decorated {len(decorated)} profiles with full demographic, education, and photo metadata.")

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

        # Gender: Female only
        gender = str(basic.get('gender') or '').lower()
        if gender and gender not in ['female', 'f']:
            continue

        # Age Filter: Strictly 22 - 30
        try:
            age = int(basic.get('age', 0))
        except (ValueError, TypeError):
            continue
        if age < 22 or age > 30:
            continue

        # NRI Filter: Living abroad (Country != India)
        country = loc.get('country') or ''
        city = loc.get('city') or loc.get('state') or country
        country_lower = country.lower()
        city_lower = city.lower()
        
        is_nri = (country_lower and country_lower not in ['india', 'in']) or any(
            c in city_lower for c in ['usa', 'united states', 'canada', 'uk', 'united kingdom', 'london', 'australia', 'sydney', 'melbourne', 'dubai', 'uae', 'singapore', 'germany', 'texas', 'california', 'new york', 'seattle', 'toronto', 'mississauga', 'dallas', 'atlanta']
        )
        if not is_nri:
            continue

        # Strict SC/ST Gate
        caste = doctrine.get('caste') or ''
        sub_caste = doctrine.get('sub_caste') or ''
        name = basic.get('first_name') or ''
        if is_sc_st(caste, sub_caste, name):
            log(f"⚠️ SAFETY GATE: Filtered SC/ST profile {pid}")
            continue

        is_goud = 'goud' in caste.lower() or 'gowda' in caste.lower()
        
        # High-res Photos Extraction from photo_details
        pdetails = d.get('photo_details', {})
        raw_photos = pdetails.get('photos', [])
        real_photos = []
        for ph in raw_photos:
            if not isinstance(ph, dict): continue
            dom = ph.get('domain_name') or ph.get('domain_name_nb') or 'https://img3.shaadi.com'
            rel = (
                ph.get('450X600') or 
                ph.get('400X500') or 
                ph.get('750X1004') or 
                ph.get('250X310') or 
                ph.get('semilarge') or 
                ph.get('large') or 
                ph.get('medium') or ''
            )
            if rel and 'photo-request' not in rel and 'no-border' not in rel:
                full_url = dom + rel if rel.startswith('/') else rel
                real_photos.append(full_url)

        main_photo = real_photos[0] if real_photos else 'https://img2.shaadi.com/imgs/profiles/450-photo-request-female.png'

        cand = {
            'Profile_ID': pid,
            'Name': f"{basic.get('first_name', '')} {basic.get('last_name', '')}".strip() or basic.get('display_name') or 'Candidate',
            'First_Name': basic.get('first_name') or 'there',
            'Age': age,
            'Height': str(d.get('appearance', {}).get('height', 63)) + ' in',
            'Country': country,
            'City': city,
            'Location': f"{city}, {country}".strip(', '),
            'Caste': caste or 'Caste No Bar',
            'Sub_Caste': sub_caste,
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
            'Photo_Count': len(real_photos),
            'Main_Photo': main_photo,
            'Photos': real_photos,
            'Shaadi_URL': f"https://my.shaadi.com/profile?profileid={pid}"
        }

        # Calculate Acceptance Probability Score & Note
        cand['Acceptance_Score'] = calculate_acceptance_score(cand)
        cand['Personalized_Note'] = build_high_eq_note(cand)
        curated.append(cand)

    log(f"\n✓ Profiles passing ALL strict filters (Age 22-30, NRI abroad, Female, No SC/ST): {len(curated)}")

    # Sort descending by Acceptance Score
    curated.sort(key=lambda x: x['Acceptance_Score'], reverse=True)

    # Take Top 200
    top_200 = curated[:200]
    log(f"Selected Top {len(top_200)} highest acceptance probability NRI candidates!")

    # Output dataset
    out_data = {
        'batch': 'Batch 3 (NRI 200)',
        'curated_at': datetime.now().isoformat(),
        'total_candidates': len(top_200),
        'criteria': {
            'target_region': 'NRI (Living Abroad)',
            'age_range': '22 - 30',
            'caste_preference': 'Gouds & Caste No Bar',
            'sc_st_exclusion': True,
            'anti_namaste_strictly_enforced': True
        },
        'candidates': top_200
    }

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(out_data, f, indent=2, ensure_ascii=False)

    for mdir in ['/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data',
                 '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data']:
        try:
            os.makedirs(mdir, exist_ok=True)
            with open(os.path.join(mdir, 'nri_batch3_200_curated.json'), 'w', encoding='utf-8') as f:
                json.dump(out_data, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    log(f"✅ Successfully written Batch 2 dataset to: {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
