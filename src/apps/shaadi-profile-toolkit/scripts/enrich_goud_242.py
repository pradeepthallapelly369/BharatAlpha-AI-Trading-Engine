#!/usr/bin/env python3
import json
import urllib.request
import time
import os
import re

TOKEN = '51AE72198CEDB03A6463CC345D8C2E0A1793340246|MSHj5543545|'
APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'
MEMBER_ID = 'MSHj5543545'

HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')):
    TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
else:
    TOOLKIT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))

DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
raw_file = os.path.join(DATA_DIR, 'raw_goud_242_batch.json')
master_file = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')

contacted = set()
if os.path.exists(master_file):
    try:
        with open(master_file, 'r', encoding='utf-8') as f:
            for r in json.load(f):
                if r.get('Profile_ID'):
                    contacted.add(r['Profile_ID'])
    except Exception:
        pass

with open(raw_file, 'r', encoding='utf-8') as f:
    raw_list = json.load(f)

print(f"Enriching {len(raw_list)} raw Goud candidates...")

# 1. Fetch Astro scores in batches of 10
pids = []
for it in raw_list:
    pid = (it.get('contact', {}).get('details', {}).get('profileid') or 
           it.get('preferences', {}).get('privacy', {}).get('memberlogin') or 
           it.get('basic', {}).get('username'))
    if pid:
        pids.append(pid)

astro_map = {} # pid -> {'score': float, 'category': str}
for i in range(0, len(pids), 10):
    batch = pids[i:i+10]
    p_param = f"{MEMBER_ID}," + ','.join(batch)
    url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=astro_score_card"
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=10) as resp:
            res_data = json.loads(resp.read().decode()).get('data', {})
            for p in batch:
                if p in res_data:
                    item_data = res_data[p]
                    astro = item_data.get('astro_score', {})
                    ashtakoot = astro.get('ashtakoot', {})
                    tot = ashtakoot.get('total_score', {}).get('received')
                    if tot is not None:
                        try:
                            score_f = float(tot)
                            cat = 'Uttama (28-36)' if score_f >= 28 else ('Madhyama (18-27)' if score_f >= 18 else 'Adhama (<18)')
                            astro_map[p] = {'score': score_f, 'category': cat}
                        except Exception:
                            pass
    except Exception as e:
        print(f"Astro batch error: {e}")
    time.sleep(0.12)

print(f"Successfully mapped {len(astro_map)} astro compatibility scores!")

curated_candidates = []
for idx, it in enumerate(raw_list, 1):
    pid = (it.get('contact', {}).get('details', {}).get('profileid') or 
           it.get('preferences', {}).get('privacy', {}).get('memberlogin') or 
           it.get('basic', {}).get('username'))
    basic = it.get('basic', {})
    loc = it.get('location', {})
    doc = it.get('doctrine', {})
    prof = it.get('profession', {})
    edu = it.get('education', {})
    life = it.get('lifestyle', {})
    trait = it.get('trait', {})
    derived = it.get('derived_text', {})
    photo_det = it.get('photo_details', {})
    
    full_name = basic.get('display_name') or basic.get('username') or pid
    parts = full_name.split()
    first_name = parts[-1] if len(parts) > 1 and len(parts[0]) <= 2 else parts[0]
    first_name = re.sub(r'[^a-zA-Z]', '', first_name).capitalize() or 'Candidate'
    
    diet = life.get('diet') or ''
    is_veg = 'veg' in diet.lower() and 'non' not in diet.lower()
    
    created_by = (basic.get('created_by') or '').lower()
    if any(k in created_by for k in ['parent', 'father', 'mother', 'guardian']):
        managed_by = 'Parent / Guardian'
    elif any(k in created_by for k in ['sibling', 'brother', 'sister']):
        managed_by = 'Sibling'
    elif 'self' in created_by:
        managed_by = 'Self'
    else:
        about = trait.get('about_me', '').lower()
        if any(k in about for k in ['my daughter', 'our daughter', 'my sister', 'our sister']):
            managed_by = 'Parent / Guardian'
        else:
            managed_by = 'Self'

    income_str = prof.get('income') or derived.get('income') or 'Not Specified'
    
    photos = photo_det.get('photos', [])
    photo_url = ''
    domain = photo_det.get('domain_name') or 'https://img3.shaadi.com'
    if photos and isinstance(photos, list) and len(photos) > 0:
        p0 = photos[0]
        rel_url = p0.get('semilarge') or p0.get('250X310') or p0.get('medium') or p0.get('profile') or ''
        if rel_url:
            photo_url = rel_url if rel_url.startswith('http') else f"{domain}{rel_url}"
            
    astro_info = astro_map.get(pid, {'score': 18.0, 'category': 'Madhyama (18-27)'})
    score_val = astro_info['score']
    score_cat = astro_info['category']

    # Generate Self Note
    veg_line_self = "Coming from a traditional Telugu family, vegetarian lifestyle and mindful values hold a meaningful place in my day-to-day life.\n\n" if is_veg else ""
    note_self = (
        f"Namaste {first_name},\n\n"
        f"I came across your profile and genuinely found your journey and perspective very admirable. "
        f"I am Pradeep, working as a Senior Data Architect & Analytics Lead in Hyderabad (100% remote).\n\n"
        f"{veg_line_self}"
        f"I hold deep respect for ambitious, grounded women and value open communication, mutual respect, and shared growth. "
        f"If you feel our paths and life values align, I would be delighted to connect and get to know each other better."
    )
    
    # Generate Family Note
    veg_line_family = "We value traditional vegetarian principles and family harmony above all.\n\n" if is_veg else ""
    note_family = (
        f"Namaste Uncle & Aunty,\n\n"
        f"I came across {first_name}'s profile and was genuinely filled with respect learning about her accomplishments and background. "
        f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad, working remotely for an enterprise technology firm).\n\n"
        f"Hailing from a cultured Telugu Goud family, we hold deep regard for traditional values, mutual respect, humility, and family harmony.\n\n"
        f"{veg_line_family}"
        f"Our family would consider it a true honor to connect with yours and share our complete family biodata and horoscope details if you feel our profiles could be a harmonious match."
    )
    
    note_default = note_family if managed_by != 'Self' else note_self

    curated_candidates.append({
        'Index': idx,
        'Profile_ID': pid,
        'Username': basic.get('username') or pid,
        'Name': full_name,
        'First_Name': first_name,
        'Age': basic.get('age') or 26,
        'Height': basic.get('height') or "5'4\" (163 cm)",
        'Location': f"{loc.get('city', 'Hyderabad')}, {loc.get('state', 'Telangana')}",
        'City': loc.get('city') or 'Hyderabad',
        'State': loc.get('state') or 'Telangana',
        'Caste': doc.get('caste') or 'Goud',
        'Sub_Caste': doc.get('sub_caste') or '-',
        'Education': edu.get('education') or '',
        'College': edu.get('college') or '',
        'Occupation': prof.get('occupation') or 'Professional',
        'Employer': prof.get('employer') or '',
        'Industry': prof.get('industry') or '',
        'Annual_Salary': income_str,
        'Income_Tier': income_str,
        'Managed_By': managed_by,
        'About_Me': trait.get('about_me') or '',
        'Diet': diet or 'Not Specified',
        'Is_Veg': is_veg,
        'Photo_URL': photo_url,
        'Photo_Count': len(photos),
        'Gunas': score_val,
        'Gunas_Category': score_cat,
        'Personalized_High_EQ_Note': note_default,
        'Personalized_High_EQ_Note_Self': note_self,
        'Personalized_High_EQ_Note_Family': note_family,
        'Contacted_Status': 'Contacted' if pid in contacted else 'Uncontacted',
        'Delivery_Status': 'Contacted' if pid in contacted else 'Pending Validation',
        'Selected': True
    })

print(f"Successfully compiled {len(curated_candidates)} curated candidates!")
out_path = os.path.join(DATA_DIR, 'goud_242_curated.json')
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(curated_candidates, f, indent=2, ensure_ascii=False)
print(f"Saved curated JSON to {out_path}")

# Export to Excel
try:
    import pandas as pd
    df = pd.DataFrame(curated_candidates)
    excel_path = os.path.join(DATA_DIR, 'Telugu_Goud_242_Curated_Tracker.xlsx')
    df.to_excel(excel_path, index=False)
    print(f"Saved Excel tracker to {excel_path}")
except Exception as e:
    print(f"Excel export notice: {e}")
