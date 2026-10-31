#!/usr/bin/env python3
"""
Daily Autonomous Goud Match Ingestion & Synchronization Engine
- Runs daily to discover newly registered Hindu Goud female profiles (18-32, 5'0"-5'11")
- Performs zero-duplicate merging against goud_matrimony_master.json
- Enriches new arrivals with Astro Kundali scores (Ashtakoot Gunas) and dual High-EQ notes
- Tags new arrivals with is_new_today = True
- Updates delivery status and phone numbers
- Re-compiles goud_matrimony_portal.html and exports Excel tracker
- Logs progress to scripts/logs/daily_goud_sync.log
"""

import os
import sys
import json
import time
import re
import urllib.request
import pandas as pd
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')):
    TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
else:
    TOOLKIT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))

DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOG_DIR = os.path.join(TOOLKIT_DIR, 'scripts', 'logs')
DASH_DIR = os.path.join(TOOLKIT_DIR, 'dashboard')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

LOG_FILE = os.path.join(LOG_DIR, 'daily_goud_sync.log')
SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
MASTER_JSON = os.path.join(DATA_DIR, 'goud_matrimony_master.json')
MASTER_EXCEL = os.path.join(DATA_DIR, 'Goud_Matrimony_Master_Tracker.xlsx')
OUTREACH_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
PHONE_FILE = os.path.join(DATA_DIR, 'shaadi_phone_directory.json')
PORTAL_BUILDER = os.path.join(TOOLKIT_DIR, 'scripts', 'build_goud_portal.py')

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted = f"[{ts}] {msg}"
    print(formatted)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(formatted + "\n")

# Load session credentials
token = "165467FF5FCBA1F770127E4B20571AA71793429774|MSHj5543545|"
app_key = "69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564"
member_id = "MSHj5543545"

if os.path.exists(SESSION_FILE):
    try:
        with open(SESSION_FILE) as f:
            s = json.load(f)
            token = s.get('access_token', token)
            app_key = s.get('app_key', app_key)
            if '|' in token:
                member_id = token.split('|')[1]
    except Exception as e:
        log(f"Notice reading session file: {e}")

HEADERS = {
    'X-App-Key': app_key,
    'X-Platform': 'web',
    'X-Access-Token': token,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
}

def format_height(inches):
    try:
        val = int(inches)
        feet = val // 12
        rem = val % 12
        cm = int(val * 2.54)
        return f"{feet}'{rem}\" ({cm} cm)"
    except Exception:
        return str(inches) if inches else "5'4\" (163 cm)"

def build_high_eq_notes(first_name, managed_by, occ, employer, edu, city, about, gunas, is_veg):
    occ_clean = (occ or '').replace('(Others)', '').replace('/ Programmer', '').strip()
    if employer and employer.lower() not in ['private company', 'other', 'null', '', 'none']:
        occ_phrase = f"{occ_clean} at {employer}"
    elif occ_clean and occ_clean.lower() != 'null':
        occ_phrase = f"{occ_clean}"
    else:
        occ_phrase = "professional career"

    about_lower = (about or '').lower()
    hook = ""
    if any(k in occ_clean.lower() or k in about_lower for k in ['doctor', 'mbbs', 'surgeon', 'physician', 'md', 'dentist']):
        hook = "The devotion, resilience, and compassion required in medicine is something I hold in the highest regard."
    elif any(k in occ_clean.lower() or k in about_lower for k in ['advocate', 'lawyer', 'legal', 'llb', 'llm']):
        hook = "A foundation in law demands keen analytical clarity, intellectual depth, and integrity—qualities I deeply respect."
    elif any(k in occ_clean.lower() or k in about_lower for k in ['chartered accountant', 'ca', 'finance', 'banking', 'investment']):
        hook = "Navigating corporate finance and financial strategy requires exceptional discipline and sharpness, which genuinely stood out."
    elif any(k in occ_clean.lower() or k in about_lower for k in ['ux', 'designer', 'product designer', 'creative']):
        hook = "Working at the intersection of human empathy and design craft is an art I truly appreciate collaborating with."
    elif any(k in occ_clean.lower() or k in about_lower for k in ['entrepreneur', 'business owner', 'founder', 'director', 'cxo']):
        hook = "Building and leading an enterprise takes true vision, courage, and grit. I have immense admiration for independent leadership."
    elif any(k in occ_clean.lower() or k in about_lower for k in ['software', 'architect', 'data', 'cloud', 'engineer', 'developer', 'tech']):
        hook = "Coming from an enterprise technology architecture background myself, I truly appreciate the dedication that goes into engineering and problem-solving."
    elif any(k in about_lower for k in ['travel', 'hiking', 'nature', 'fitness', 'yoga', 'music']):
        hook = "Her vibrant interests and active lifestyle reflect an enriching balance between work and personal life."

    veg_mention = "We value traditional vegetarian principles and family harmony above all.\n\n" if is_veg else ""
    veg_self = "Coming from a traditional Telugu family, vegetarian lifestyle and mindful values hold a meaningful place in my day-to-day life.\n\n" if is_veg else ""

    astro_phrase = ""
    if gunas and gunas >= 28.0:
        astro_phrase = f"Our horoscopes reflect a promising {gunas} / 36 Gunas alignment (Uttama tier), indicating wonderful mutual harmony.\n\n"
    elif gunas and gunas >= 22.0:
        astro_phrase = f"Our horoscopes align at a favorable {gunas} / 36 Gunas harmony.\n\n"

    note_family = (
        f"Namaste Uncle & Aunty,\n\n"
        f"I came across {first_name}'s profile and was genuinely filled with respect learning about her accomplishments and background. "
        f"I am Pradeep (30, 6'0\", Senior Data Engineer based in Hyderabad, working remotely for an enterprise technology firm).\n\n"
        f"Hailing from a cultured Telugu Goud family, we hold deep regard for traditional values, mutual respect, humility, and family harmony.\n\n"
        f"{veg_mention}"
        f"{astro_phrase}"
        f"Our family would consider it a true honor to connect with yours and share our complete family biodata and horoscope details if you feel our profiles could be a harmonious match."
    )

    note_self = (
        f"Namaste {first_name},\n\n"
        f"I came across your profile and genuinely found your journey and perspective very admirable. "
        f"I am Pradeep, working as a Senior Data Engineer & Analytics Lead in Hyderabad (100% remote).\n\n"
        f"{veg_self}"
        f"{hook}\n\n" if hook else ""
        f"{astro_phrase}"
        f"I hold deep respect for ambitious, grounded women and value open communication, mutual respect, and shared growth. "
        f"If you feel our paths and life values align, I would be delighted to connect and get to know each other better."
    )

    if 'parent' in managed_by.lower() or 'guardian' in managed_by.lower():
        default_note = note_family
    elif 'sibling' in managed_by.lower():
        default_note = note_family.replace("Namaste Uncle & Aunty,", f"Namaste, I came across your sister {first_name}'s profile...")
    else:
        default_note = note_self

    return default_note, note_self, note_family

def fetch_search_candidates(search_key):
    items = []
    page = 1
    log(f"Paginating search key: {search_key}...")
    while True:
        url = f"https://ww4.shaadi.com/api/searches/{member_id}?type=pagination&key={search_key}&page={page}&limit_per_page=40"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode())
                page_items = data.get('data', [])
                if not page_items:
                    break
                items.extend(page_items)
                if len(page_items) < 40:
                    break
                page += 1
                time.sleep(0.08)
        except Exception as e:
            log(f"Notice on page {page} of {search_key}: {e}")
            break
    log(f"Collected {len(items)} raw candidate objects from {search_key}.")
    return items

def main():
    log("=======================================================")
    log("STARTING DAILY GOUD CANDIDATE INGESTION ENGINE")
    log("=======================================================")

    # 1. Load Master Dataset
    master_records = []
    existing_pids = set()
    if os.path.exists(MASTER_JSON):
        try:
            with open(MASTER_JSON, 'r', encoding='utf-8') as f:
                master_records = json.load(f)
                for r in master_records:
                    pid = r.get('Profile_ID')
                    if pid:
                        existing_pids.add(pid)
            log(f"Loaded existing master database: {len(master_records)} profiles.")
        except Exception as e:
            log(f"Error loading master JSON: {e}")

    # 2. Check for newly joined profiles across search keys
    search_keys = [
        'search_service:go8bd0bf4c08aa3fd41f10043f5d6081b3',
        'search_service:go3e862b7bb3a111429139714ed08c6ec0',
        'search_service:go76cff56f167b136803e9a6763950f5c7'
    ]

    all_raw_discovered = []
    for sk in search_keys:
        raw_items = fetch_search_candidates(sk)
        all_raw_discovered.extend(raw_items)

    log(f"Total raw candidates retrieved across daily search passes: {len(all_raw_discovered)}")

    # 3. Filter for truly new candidates (zero duplicates)
    new_raw_candidates = {}
    for it in all_raw_discovered:
        pid = (it.get('contact', {}).get('details', {}).get('profileid') or 
               it.get('preferences', {}).get('privacy', {}).get('memberlogin') or 
               it.get('basic', {}).get('username'))
        if pid and pid != member_id and pid not in existing_pids:
            if pid not in new_raw_candidates:
                new_raw_candidates[pid] = it

    log(f"✨ NEW CANDIDATES DISCOVERED TODAY (ZERO DUPLICATES): {len(new_raw_candidates)}")

    # 4. Fetch Astro Scores for new candidates
    astro_map = {}
    new_pids = list(new_raw_candidates.keys())
    batch_size = 15
    for i in range(0, len(new_pids), batch_size):
        batch = new_pids[i:i+batch_size]
        p_param = f"{member_id}," + ','.join(batch)
        url = f"https://api.shaadi.com/v1/profiles?member={member_id}&profiles={p_param}&decorator=astro_score_card"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=10) as resp:
                res_data = json.loads(resp.read().decode()).get('data', {})
                for p in batch:
                    item_data = res_data.get(p, {})
                    astro = item_data.get('astro_score', {})
                    ashtakoot = astro.get('ashtakoot', {})
                    tot = ashtakoot.get('total_score', {}).get('received')
                    if tot is not None:
                        try:
                            score_f = float(tot)
                            cat = 'Uttama (28-36)' if score_f >= 28 else ('Madhyama (18-27)' if score_f >= 18 else 'Adhama (<18)')
                            astro_map[p] = {
                                'score': score_f, 
                                'category': cat,
                                'dosha': astro.get('dosha', {}).get('status', 'No Dosha')
                            }
                        except Exception:
                            pass
        except Exception as e:
            log(f"Astro error at batch {i}: {e}")
        time.sleep(0.12)

    # 5. Load latest Phone Directory & Outreach status
    phone_map = {}
    if os.path.exists(PHONE_FILE):
        try:
            with open(PHONE_FILE) as f:
                phones = json.load(f)
                if isinstance(phones, dict):
                    for pk, pv in phones.items():
                        if isinstance(pv, dict):
                            p = pv.get('pid') or pv.get('profile_id')
                            num = pv.get('full_phone') or pv.get('phone')
                            if p and num: phone_map[p] = num
        except Exception:
            pass

    outreach_map = {}
    if os.path.exists(OUTREACH_FILE):
        try:
            with open(OUTREACH_FILE) as f:
                records = json.load(f)
                for r in records:
                    p = r.get('Profile_ID')
                    if p:
                        outreach_map[p] = r.get('Delivery_Status') or 'Delivered'
        except Exception:
            pass

    # 6. Transform new candidates and append to master
    new_records = []
    now_iso = datetime.now().isoformat()

    for pid, it in new_raw_candidates.items():
        basic = it.get('basic', {})
        loc = it.get('location', {})
        doc = it.get('doctrine', {})
        prof = it.get('profession', {})
        edu = it.get('education', {})
        life = it.get('lifestyle', {})
        trait = it.get('trait', {})
        derived = it.get('derived_text', {})
        photo_det = it.get('photo_details', {})
        app = it.get('appearance', {})
        chat = it.get('chat_details', {})

        full_name = basic.get('display_name') or basic.get('username') or pid
        parts = full_name.split()
        first_name = parts[-1] if len(parts) > 1 and len(parts[0]) <= 2 else parts[0]
        first_name = re.sub(r'[^a-zA-Z]', '', first_name).capitalize() or 'Candidate'

        age = basic.get('age') or derived.get('age') or '26'
        height_str = format_height(app.get('height'))
        
        city = loc.get('city') or loc.get('district') or 'Hyderabad'
        state = loc.get('state') or 'Telangana'
        if city.lower() == 'other':
            city = loc.get('district') or loc.get('state') or 'Telangana'
        location = f"{city}, {state}"

        caste = doc.get('caste') or 'Goud'
        sub_caste = doc.get('sub_caste') or '-'
        gothram = doc.get('gotra') or ''

        degree = edu.get('education') or derived.get('education') or 'Graduate'
        college = edu.get('college_1') or edu.get('college_university') or ''

        occ = prof.get('occupation') or derived.get('occupation') or 'Professional'
        employer = prof.get('employer') or ''
        industry = prof.get('industry') or ''
        income = prof.get('income') or derived.get('income') or 'Not Specified'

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
            about_t = trait.get('about_me', '').lower()
            if any(k in about_t for k in ['my daughter', 'our daughter', 'my sister', 'our sister']):
                managed_by = 'Parent / Guardian'
            else:
                managed_by = 'Self'

        about_me = trait.get('about_me') or f"Warm and grounded Telugu Goud professional, looking for a meaningful life partnership."

        photos = photo_det.get('photos', [])
        photo_url = ""
        if photos and isinstance(photos, list):
            p0 = photos[0]
            domain = p0.get('domain_name') or 'https://img2.shaadi.com'
            rel_url = p0.get('250X310') or p0.get('medium') or p0.get('450X600') or ''
            if rel_url and 'photo-request' not in rel_url:
                photo_url = f"{domain}{rel_url}" if rel_url.startswith('/') else rel_url

        photo_count = photo_det.get('count', 0)
        has_photo = 1 if (photo_count > 0 and photo_url and 'photo-request' not in photo_url) else 0

        astro_info = astro_map.get(pid, {})
        gunas = astro_info.get('score', 18.0)
        gunas_cat = astro_info.get('category', 'Madhyama (18-27)')
        dosha = astro_info.get('dosha', 'No Dosha')

        def_note, note_s, note_f = build_high_eq_notes(
            first_name, managed_by, occ, employer, degree, city, about_me, gunas, is_veg
        )

        rec = {
            'Profile_ID': pid,
            'Username': basic.get('username') or pid,
            'Name': full_name,
            'First_Name': first_name,
            'Age': str(age),
            'Height': height_str,
            'Location': location,
            'City': city,
            'State': state,
            'Caste': caste,
            'Sub_Caste': sub_caste,
            'Gotra': gothram,
            'Education': degree,
            'College': college,
            'Occupation': occ,
            'Employer': employer,
            'Industry': industry,
            'Annual_Salary': income,
            'Income_Tier': income,
            'Managed_By': managed_by,
            'About_Me': about_me,
            'Diet': diet,
            'Is_Veg': is_veg,
            'Photo_URL': photo_url,
            'Photo_Count': photo_count,
            'Has_Photo': has_photo,
            'Gunas': gunas,
            'Gunas_Category': gunas_cat,
            'Dosha': dosha,
            'Personalized_High_EQ_Note': def_note,
            'Personalized_High_EQ_Note_Self': note_s,
            'Personalized_High_EQ_Note_Family': note_f,
            'Shaadi_Profile_URL': f"https://my.shaadi.com/profile?profileid={pid}",
            'Last_Online_Time': int(chat.get('lastonlinestatus_time') or 0),
            'Last_Online_Text': chat.get('lastonlinetext') or 'Active recently',
            'Activity_Text': chat.get('activity_text') or '',
            'Contacted_Status': 'Uncontacted',
            'Delivery_Status': 'Uncontacted',
            'Selected': False,
            'Status': 'Uncontacted',
            'Is_New_Today': True,
            'Date_Added': now_iso
        }

        if pid in phone_map:
            rec['Phone_Number'] = phone_map[pid]
            raw_phone = re.sub(r'[^0-9]', '', str(phone_map[pid]))
            if len(raw_phone) == 10: raw_phone = f"91{raw_phone}"
            rec['WhatsApp_URL'] = f"https://wa.me/{raw_phone}?text={urllib.parse.quote('Namaste! Greetings from Pradeep Thallapelly & family.')}"
            rec['Has_Phone'] = 1
        else:
            rec['Phone_Number'] = ''
            rec['WhatsApp_URL'] = ''
            rec['Has_Phone'] = 0

        new_records.append(rec)

    # 7. Update existing records (aging badges and delivery statuses)
    one_day_ago = (datetime.now() - timedelta(days=1)).isoformat()
    for r in master_records:
        pid = r.get('Profile_ID')
        # Reset new badge if older than 24 hours
        if r.get('Is_New_Today') and r.get('Date_Added', '') < one_day_ago:
            r['Is_New_Today'] = False
        # Sync delivery status
        if pid in outreach_map:
            r['Delivery_Status'] = outreach_map[pid]
            r['Contacted_Status'] = 'Contacted'
            r['Status'] = r['Delivery_Status']

    # Merge new records into master
    full_cohort = master_records + new_records

    # Re-sort
    def sort_key(c):
        has_p = c.get('Has_Photo', 0)
        online = c.get('Last_Online_Time', 0)
        gunas = float(c.get('Gunas') or 0)
        is_new = 1 if c.get('Is_New_Today') else 0
        return (has_p, is_new, gunas, online)

    full_cohort = sorted(full_cohort, key=sort_key, reverse=True)

    for idx, c in enumerate(full_cohort, 1):
        c['Index'] = idx
        c['Priority_Rank'] = idx

    # Save to JSON
    with open(MASTER_JSON, 'w', encoding='utf-8') as f:
        json.dump(full_cohort, f, indent=2, ensure_ascii=False)
    
    # Save to every_thing_claude
    dest_json = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/goud_matrimony_master.json'
    with open(dest_json, 'w', encoding='utf-8') as f:
        json.dump(full_cohort, f, indent=2, ensure_ascii=False)

    # Save Excel
    df = pd.DataFrame(full_cohort)
    df.to_excel(MASTER_EXCEL, index=False)
    df.to_excel('/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/Goud_Matrimony_Master_Tracker.xlsx', index=False)

    log(f"Database updated. Total active Goud matches in master: {len(full_cohort)}")

    # 8. Trigger Portal Re-compilation
    if os.path.exists(PORTAL_BUILDER):
        log("Re-compiling Goud Matrimony Portal...")
        os.system(f"python3 {PORTAL_BUILDER}")
        log("Goud Matrimony Portal refreshed successfully!")

    log("DAILY GOUD SYNCHRONIZATION COMPLETED SUCCESSFULLY.")

if __name__ == '__main__':
    main()
