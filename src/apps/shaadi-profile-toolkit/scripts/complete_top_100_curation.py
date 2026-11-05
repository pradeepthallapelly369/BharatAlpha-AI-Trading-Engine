#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Enrich additional candidates to reach exact Top 100 Elite Profiles
and build the Interactive Validation Portal.
"""

import os, sys, json, time, re, urllib.request
import pandas as pd
from datetime import datetime

DATA_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data'
]
PRIMARY_DATA_DIR = DATA_DIRS[0]
SESSION_FILE = os.path.join(PRIMARY_DATA_DIR, 'shaadi_session.json')

MEMBER_ID = 'MSHj5543545'
APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'
TOKEN = 'C1AB213EC5577362B1D3E746CA5676051793449185|MSHj5543545|'

if os.path.exists(SESSION_FILE):
    try:
        with open(SESSION_FILE) as f:
            sess = json.load(f)
            TOKEN = sess.get('access_token', TOKEN)
            APP_KEY = sess.get('app_key', APP_KEY)
            if '|' in TOKEN:
                MEMBER_ID = TOKEN.split('|')[1]
    except Exception as e:
        print('Error reading session file:', e)

HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
}

SC_ST_KEYWORDS = [
    'scheduled caste', 'scheduled tribe', 'sc', 'st', 'madiga', 'mala', 'mahar',
    'chamar', 'valmiki', 'adi dravida', 'adi andhra', 'meghwal', 'koli', 'paswan',
    'jatav', 'dhobi', 'pasi', 'dusadh', 'khatik'
]

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)

def parse_height_inches(h):
    if not h: return 64.0
    s = str(h).lower()
    m = re.search(r'(\d+)\s*ft\s*(\d+)?', s)
    if m:
        ft = int(m.group(1))
        inch = int(m.group(2)) if m.group(2) else 0
        return ft * 12 + inch
    m2 = re.search(r'(\d+)\s*cm', s)
    if m2:
        return float(m2.group(1)) / 2.54
    try:
        val = float(s)
        return val if val < 100 else val / 2.54
    except:
        return 64.0

def parse_income_val(inc):
    if not inc: return 0.0
    s = str(inc).lower()
    if 'not applicable' in s or 'dont' in s or 'no income' in s or 'unspecified' in s:
        return 0.0
    if 'crore' in s or '1 cr' in s or 'cr' in s:
        return 100.0
    m = re.search(r'(\d+)\s*lakh', s)
    if m:
        return float(m.group(1))
    m2 = re.search(r'(\d+)\s*to\s*(\d+)\s*lakh', s)
    if m2:
        return float(m2.group(1))
    return 0.0

def is_sc_st(caste, sub_caste):
    text = f"{caste} {sub_caste}".lower()
    for kw in SC_ST_KEYWORDS:
        if kw in text:
            return True
    return False

def generate_high_eq_note(first_name, occupation, managed_by, location):
    clean_occ = occupation if occupation and occupation != 'Not working' else 'career'
    
    # STRICT NO NAMASTE / NO NAMASTHE RULE
    note_family = (
        f"Hello Uncle & Aunty,\n\n"
        f"I came across {first_name}'s profile on Shaadi.com and was very impressed reading about her background in {clean_occ}. "
        f"A brief background about me: I am based in Hyderabad/Bengaluru working as a Lead Data & AI Engineer, and our family is rooted in Telangana with grounded cultural values. "
        f"We feel our families would connect wonderfully and would love to take this conversation forward."
    )

    note_self = (
        f"Hi {first_name},\n\n"
        f"I came across your profile and really appreciated your focus on {clean_occ} as well as your balanced perspective on life and work. "
        f"I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. "
        f"If you feel our paths and wavelengths align, I'd love to connect and chat casually!"
    )

    if 'parent' in str(managed_by).lower() or 'guardian' in str(managed_by).lower():
        return note_family
    elif 'sibling' in str(managed_by).lower():
        return f"Hello, I came across your sister {first_name}'s profile on Shaadi.com and was very impressed reading about her background in {clean_occ}. We would love to connect family-to-family."
    else:
        return note_self

def main():
    # Load current 94 qualified
    cur_file = 'src/apps/shaadi-profile-toolkit/data/elite_100_high_income_curated.json'
    qualified = []
    if os.path.exists(cur_file):
        with open(cur_file) as f:
            qualified = json.load(f)
    log(f"Starting with {len(qualified)} pre-qualified candidates.")

    # Contacted / Excluded registry
    with open('src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json') as f:
        master = json.load(f)
    contacted_pids = set()
    for m in master:
        pid = m.get('Profile_ID') or m.get('profile_id')
        if pid:
            contacted_pids.add(pid)
            contacted_pids.add(''.join(c for c in pid if c.isdigit()))

    with open('src/apps/shaadi-profile-toolkit/data/goud_excluded_pids.json') as f:
        excluded = set(json.load(f))

    existing_pids = set(c['Profile_ID'] for c in qualified)

    # Load more PIDs
    with open('src/apps/shaadi-profile-toolkit/data/more_pids.json') as f:
        more_pids = json.load(f)

    # Filter uncontacted
    uncontacted_more = [p for p in more_pids if p not in contacted_pids and p not in excluded and p not in existing_pids]
    log(f"Uncontacted additional PIDs to test: {len(uncontacted_more)}")

    chunk_size = 20
    for i in range(0, min(len(uncontacted_more), 200), chunk_size):
        if len(qualified) >= 120:
            break
        chunk = uncontacted_more[i:i+chunk_size]
        p_param = ','.join(chunk)
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={MEMBER_ID},{p_param}&decorator=full"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode()).get('data', {})
                for pid, p in data.items():
                    if pid == MEMBER_ID or not p: continue
                    b = p.get('basic', {})
                    caste = p.get('doctrine', {}).get('caste', '')
                    sub_caste = p.get('doctrine', {}).get('sub_caste', '')
                    if is_sc_st(caste, sub_caste): continue

                    ht_inches = parse_height_inches(p.get('appearance', {}).get('height'))
                    if ht_inches > 66.2: continue # NOT TALL rule

                    inc_str = p.get('profession', {}).get('income', '')
                    inc_val = parse_income_val(inc_str)
                    if inc_val < 10.0: continue # >10L rule

                    photo_details = p.get('photo_details', {})
                    p_count = photo_details.get('count', 0)
                    p_status = photo_details.get('status', '')
                    if p_count < 1 or p_status == 'blurred': continue # PUBLIC PHOTO rule

                    comp = p.get('appearance', {}).get('complexion', '')
                    mother_tongue = p.get('doctrine', {}).get('mother_tongue', '')
                    occ = p.get('profession', {}).get('occupation', '')
                    city = p.get('location', {}).get('city', '')
                    state = p.get('location', {}).get('state', '')
                    age = int(b.get('age', 28))
                    managed_by = p.get('account', {}).get('posted_by', 'Self')
                    first_name = b.get('first_name', '') or b.get('display_name', 'Candidate').split(' ')[0]

                    # Extract photos
                    photos = photo_details.get('photos', [])
                    photo_urls = []
                    domain = photo_details.get('photos', [{}])[0].get('domain_name', 'https://img3.shaadi.com') if photos else 'https://img3.shaadi.com'
                    for ph in photos:
                        large = ph.get('large') or ph.get('400X500') or ph.get('250X310')
                        if large:
                            full_url = large if large.startswith('http') else f"{domain}{large}"
                            photo_urls.append(full_url)
                    primary_photo = photo_urls[0] if photo_urls else 'https://img2.shaadi.com/imgs/silhouette/female_150X200.png'

                    # Statistical Fit Scoring
                    score = 50.0
                    c_lower = caste.lower()
                    if 'goud' in c_lower: score += 35.0
                    elif any(k in c_lower for k in ['kamma', 'kunbi', 'vishwakarma', 'yadav', 'naidu', 'reddy']): score += 25.0
                    elif any(k in c_lower for k in ['maratha', 'patel', 'bunt', 'billava', 'ezhava']): score += 15.0
                    else: score += 10.0

                    mt_lower = mother_tongue.lower()
                    if 'telugu' in mt_lower: score += 25.0
                    elif 'marathi' in mt_lower: score += 18.0
                    elif any(k in mt_lower for k in ['kannada', 'tamil', 'malayalam']): score += 15.0
                    else: score += 5.0

                    occ_lower = occ.lower()
                    if any(k in occ_lower for k in ['software', 'developer', 'engineer', 'lead', 'architect', 'data', 'cloud', 'tech']): score += 20.0
                    elif any(k in occ_lower for k in ['manager', 'director', 'banking', 'finance', 'analyst', 'product', 'hr']): score += 18.0
                    else: score += 10.0

                    if inc_val >= 30.0: score += 15.0
                    elif inc_val >= 20.0: score += 12.0
                    elif inc_val >= 15.0: score += 10.0
                    else: score += 8.0

                    if 62.0 <= ht_inches <= 65.0: score += 10.0
                    elif ht_inches < 62.0: score += 8.0
                    else: score += 5.0

                    if 27 <= age <= 30: score += 10.0
                    elif age == 31 or age == 26: score += 8.0
                    else: score += 5.0

                    loc_text = f"{city} {state}".lower()
                    if 'hyderabad' in loc_text or 'telangana' in loc_text: score += 15.0
                    elif 'bengaluru' in loc_text or 'bangalore' in loc_text or 'karnataka' in loc_text: score += 12.0
                    elif 'andhra' in loc_text or 'pune' in loc_text or 'mumbai' in loc_text: score += 10.0
                    else: score += 5.0

                    if 'very fair' in comp.lower() or 'fair' in comp.lower(): score += 5.0

                    prob_pct = min(round((score / 175.0) * 100.0, 1), 96.5)
                    note = generate_high_eq_note(first_name, occ, managed_by, f"{city}, {state}")

                    ft = int(ht_inches // 12)
                    inch = int(ht_inches % 12)
                    ht_fmt = f"{ft}ft {inch}in ({int(ht_inches * 2.54)} cm)"

                    rec = {
                        'Profile_ID': pid,
                        'Full_Name': b.get('display_name', pid),
                        'First_Name': first_name,
                        'Age': age,
                        'Height': ht_fmt,
                        'Height_Inches': ht_inches,
                        'Income': inc_str,
                        'Income_Val_Lakhs': inc_val,
                        'Occupation': occ,
                        'Education': p.get('education', {}).get('education', ''),
                        'Caste': caste,
                        'Sub_Caste': sub_caste,
                        'Mother_Tongue': mother_tongue,
                        'City': city,
                        'State': state,
                        'Location': f"{city}, {state}".strip(', '),
                        'Complexion': comp if comp else 'Fair / Clear',
                        'Photo_Count': p_count,
                        'Primary_Photo': primary_photo,
                        'All_Photos': photo_urls,
                        'Managed_By': managed_by,
                        'Fit_Score_Pct': prob_pct,
                        'High_EQ_Note': note,
                        'Profile_URL': f"https://my.shaadi.com/profile?profileid={pid}",
                        'Delivery_Status': 'Pending Validation'
                    }
                    if pid not in existing_pids:
                        existing_pids.add(pid)
                        qualified.append(rec)
            log(f"Batch {i//chunk_size + 1}: Total qualified so far: {len(qualified)}")
            time.sleep(0.08)
        except Exception as e:
            log(f"Error fetching batch {i}: {e}")

    # Sort and trim to exact Top 100
    qualified.sort(key=lambda x: (x['Fit_Score_Pct'], x['Income_Val_Lakhs']), reverse=True)
    top_100 = qualified[:100]

    # Assign rank 1 to 100
    for idx, c in enumerate(top_100, 1):
        c['Rank'] = idx

    log(f"Curated final Top {len(top_100)} Elite Profiles!")

    # Save to JSON
    with open('src/apps/shaadi-profile-toolkit/data/elite_100_high_income_curated.json', 'w', encoding='utf-8') as f:
        json.dump(top_100, f, indent=2)
    with open('/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/elite_100_high_income_curated.json', 'w', encoding='utf-8') as f:
        json.dump(top_100, f, indent=2)

    # Save to Excel
    df = pd.DataFrame(top_100)
    df.drop(columns=['All_Photos', 'High_EQ_Note'], errors='ignore').to_excel('exports/excel/Elite_100_High_Income_Tracker.xlsx', index=False)
    df.drop(columns=['All_Photos', 'High_EQ_Note'], errors='ignore').to_excel('/home/upc/pradeep-workspace/Elite_100_High_Income_Tracker.xlsx', index=False)

    log("Saved updated JSON and Excel trackers.")

if __name__ == '__main__':
    main()
