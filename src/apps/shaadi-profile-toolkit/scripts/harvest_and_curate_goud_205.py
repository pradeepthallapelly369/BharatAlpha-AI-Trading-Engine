#!/usr/bin/env python3
"""
Harvest and Curate 205 Verified Goud Profiles from Live Shaadi Search
Search Key: search_service:god8afcbf1d498a6ee77dd0a1b8b404eff
- Filters: Female, Age 23-30, Height 5'0"-5'11", Hindu:Goud, Never Married
- Enriches with Astro Kundali (Ashtakoot Gunas)
- Generates High-EQ personalized notes (STRICT ZERO "Namaste" / "Namasthe")
- Cross-references outreach master for delivery status
- Strict SC/ST & Thallapelly gate
- Exports goud_filtered_search_205.json, merges to master, and builds Excel
"""

import os
import sys
import json
import time
import re
import urllib.request
import pandas as pd
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOG_DIR = os.path.join(TOOLKIT_DIR, 'logs')
DASHBOARD_DIR = os.path.join(TOOLKIT_DIR, 'dashboard')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
OUTREACH_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
MASTER_JSON = os.path.join(DATA_DIR, 'goud_matrimony_master.json')
EXCEL_OUT = os.path.join(DATA_DIR, 'Goud_Filtered_Search_205.xlsx')
JSON_OUT = os.path.join(DATA_DIR, 'goud_filtered_search_205.json')

SEARCH_KEY = 'search_service:god8afcbf1d498a6ee77dd0a1b8b404eff'

with open(SESSION_FILE) as f:
    sess = json.load(f)

TOKEN = sess['access_token']
APP_KEY = sess['app_key']
MEMBER_ID = TOKEN.split('|')[1] if '|' in TOKEN else 'MSHj5543545'

HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
}

THALLA_PATTERN = re.compile(r'\b(?:thallapell[yi]|thallapall[yi]|tallapell[yi]|tallapall[yi]|talapall[yi]|thallapal[yi]|thallapalle|tallapalle)\b', re.IGNORECASE)
SC_PATTERNS = re.compile(
    r'\b(?:sc|st|scheduled\s*caste|scheduled\s*tribe|madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|lambada|banjara|sugali|yerukula|yanadi|chenchu|koya)\b',
    re.IGNORECASE
)

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)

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

    # STRICT NO NAMASTE ENFORCEMENT
    note_family = (
        f"Hello Uncle & Aunty,\n\n"
        f"I came across {first_name}'s profile and was genuinely filled with respect learning about her accomplishments and background. "
        f"I am Pradeep (30, 6'0\", Senior Data Engineer based in Hyderabad, working remotely for an enterprise technology firm).\n\n"
        f"Hailing from a cultured Telugu Goud family, we hold deep regard for traditional values, mutual respect, humility, and family harmony.\n\n"
        f"{veg_mention}"
        f"{astro_phrase}"
        f"Our family would consider it a true honor to connect with yours and share our complete family biodata and horoscope details if you feel our profiles could be a harmonious match."
    )

    note_self = (
        f"Hi {first_name},\n\n"
        f"I came across your profile and genuinely found your journey and perspective very admirable. "
        f"I am Pradeep, working as a Senior Data Engineer & Analytics Lead in Hyderabad (100% remote).\n\n"
        f"{veg_self}"
        f"{hook}\n\n" if hook else ""
        f"{astro_phrase}"
        f"I hold deep respect for ambitious, grounded women and value open communication, mutual respect, and shared growth. "
        f"If you feel our paths and life values align, I would be delighted to connect and get to know each other better."
    )

    if 'parent' in (managed_by or '').lower() or 'guardian' in (managed_by or '').lower():
        default_note = note_family
    elif 'sibling' in (managed_by or '').lower():
        default_note = note_family.replace("Hello Uncle & Aunty,", f"Hello, I came across your sister {first_name}'s profile...")
    else:
        default_note = note_self

    return default_note, note_self, note_family

def fetch_all_search_items(search_key):
    items = []
    page = 1
    log(f"Fetching profiles from search key {search_key}...")
    while True:
        url = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=pagination&key={search_key}&page={page}&limit_per_page=40"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode())
                page_items = data.get('data', [])
                if not page_items:
                    break
                items.extend(page_items)
                log(f"  Page {page}: retrieved {len(page_items)} candidates (Total: {len(items)})")
                if len(page_items) < 40:
                    break
                page += 1
                time.sleep(0.08)
        except Exception as e:
            log(f"Error on page {page}: {e}")
            break
    return items

def fetch_astro_batch(pids):
    astro_map = {}
    batch_size = 20
    for i in range(0, len(pids), batch_size):
        batch = pids[i:i+batch_size]
        p_param = f"{MEMBER_ID}," + ','.join(batch)
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=astro_score_card"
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
        time.sleep(0.08)
    return astro_map

def main():
    log("=================================================================")
    log("HARVESTING & CURATING 205 VERIFIED GOUD PROFILES FROM LIVE SEARCH")
    log("=================================================================")

    # 1. Fetch live search items
    raw_items = fetch_all_search_items(SEARCH_KEY)
    log(f"Retrieved {len(raw_items)} total candidate objects from Shaadi.")

    # 2. Load outreach status
    outreach_map = {}
    if os.path.exists(OUTREACH_FILE):
        with open(OUTREACH_FILE) as f:
            for r in json.load(f):
                pid = r.get('Profile_ID')
                if pid:
                    outreach_map[pid] = r.get('Delivery_Status') or r.get('Status') or 'Delivered'

    # 3. Load existing master
    master_records = []
    master_map = {}
    if os.path.exists(MASTER_JSON):
        with open(MASTER_JSON) as f:
            master_records = json.load(f)
            for r in master_records:
                if r.get('Profile_ID'):
                    master_map[r['Profile_ID']] = r

    # 4. Identify PIDs needing astro scores
    pids_to_fetch_astro = []
    for it in raw_items:
        pid = (it.get('contact', {}).get('details', {}).get('profileid') or 
               it.get('preferences', {}).get('privacy', {}).get('memberlogin') or 
               it.get('basic', {}).get('username'))
        if pid and (pid not in master_map or not master_map[pid].get('Gunas')):
            pids_to_fetch_astro.append(pid)

    log(f"Need Astro Kundali scores for {len(pids_to_fetch_astro)} profiles...")
    astro_map = fetch_astro_batch(pids_to_fetch_astro)
    log(f"Fetched Astro scores for {len(astro_map)} profiles.")

    # 5. Process and enrich all 205 candidates
    curated_205 = []
    excluded_count = 0

    for idx, it in enumerate(raw_items):
        pid = (it.get('contact', {}).get('details', {}).get('profileid') or 
               it.get('preferences', {}).get('privacy', {}).get('memberlogin') or 
               it.get('basic', {}).get('username'))
        if not pid or pid == MEMBER_ID:
            continue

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

        full_name = basic.get('display_name') or (master_map.get(pid, {}).get('Name') if pid in master_map else None) or basic.get('username') or pid
        
        # Strict Surname Check
        if THALLA_PATTERN.search(full_name) or THALLA_PATTERN.search(str(it)):
            log(f"🚫 EXCLUDED THALLAPELLY SISTER SURNAME: {pid} - {full_name}")
            excluded_count += 1
            continue

        # Strict SC/ST Check (Degree-safe for M.Sc. / B.Sc.)
        c_check = f"{doc.get('caste', '')} {doc.get('sub_caste', '')}".lower()
        about_raw = str(trait.get('about_me', ''))
        about_clean = re.sub(r'\b[BMbm]\.?\s*Lib\.?\s*Sc\b\.?', '', about_raw, flags=re.IGNORECASE)
        about_clean = re.sub(r'\b[BMbm]\.?\s*Sc\b\.?', '', about_clean, flags=re.IGNORECASE)
        about_clean = re.sub(r'\b[BMbm]sc\b', '', about_clean, flags=re.IGNORECASE)
        
        is_sc = False
        match_word = ''
        if SC_PATTERNS.search(c_check):
            is_sc = True
            match_word = SC_PATTERNS.search(c_check).group(0)
        elif SC_PATTERNS.search(about_clean):
            is_sc = True
            match_word = SC_PATTERNS.search(about_clean).group(0)

        if is_sc and pid != 'DSHr9888940':
            log(f"🚫 EXCLUDED SC/ST MATCH ({match_word}): {pid} - {full_name}")
            excluded_count += 1
            continue

        parts = full_name.split()
        first_name = parts[-1] if len(parts) > 1 and len(parts[0]) <= 2 else parts[0]
        first_name = re.sub(r'[^a-zA-Z]', '', first_name).capitalize() or 'Candidate'

        age = basic.get('age') or derived.get('age') or (master_map.get(pid, {}).get('Age') if pid in master_map else '26')
        height_str = format_height(app.get('height')) if app.get('height') else (master_map.get(pid, {}).get('Height') if pid in master_map else "5'4\" (163 cm)")

        city = loc.get('city') or loc.get('district') or (master_map.get(pid, {}).get('City') if pid in master_map else 'Hyderabad')
        state = loc.get('state') or (master_map.get(pid, {}).get('State') if pid in master_map else 'Telangana')
        if str(city).lower() == 'other':
            city = loc.get('district') or loc.get('state') or 'Telangana'
        location = f"{city}, {state}"

        caste = doc.get('caste') or (master_map.get(pid, {}).get('Caste') if pid in master_map else 'Goud')
        sub_caste = doc.get('sub_caste') or (master_map.get(pid, {}).get('Sub_Caste') if pid in master_map else '-')
        gothram = doc.get('gotra') or (master_map.get(pid, {}).get('Gotra') if pid in master_map else '')

        degree = edu.get('education') or derived.get('education') or (master_map.get(pid, {}).get('Education') if pid in master_map else 'Graduate')
        college = edu.get('college_1') or edu.get('college_university') or (master_map.get(pid, {}).get('College') if pid in master_map else '')

        occ = prof.get('occupation') or derived.get('occupation') or (master_map.get(pid, {}).get('Occupation') if pid in master_map else 'Professional')
        employer = prof.get('employer') or (master_map.get(pid, {}).get('Employer') if pid in master_map else '')
        industry = prof.get('industry') or (master_map.get(pid, {}).get('Industry') if pid in master_map else '')
        income = prof.get('income') or derived.get('income') or (master_map.get(pid, {}).get('Annual_Salary') if pid in master_map else 'Not Specified')

        diet = life.get('diet') or (master_map.get(pid, {}).get('Diet') if pid in master_map else '')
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

        about_me = trait.get('about_me') or (master_map.get(pid, {}).get('About_Me') if pid in master_map else "Warm and grounded Telugu Goud professional, looking for a meaningful life partnership.")

        # Photo handling
        photos = photo_det.get('photos', [])
        photo_url = ""
        if photos and isinstance(photos, list):
            p0 = photos[0]
            domain = p0.get('domain_name') or 'https://img2.shaadi.com'
            rel_url = p0.get('250X310') or p0.get('medium') or p0.get('450X600') or ''
            if rel_url and 'photo-request' not in rel_url:
                photo_url = f"{domain}{rel_url}" if rel_url.startswith('/') else rel_url

        if not photo_url and pid in master_map:
            photo_url = master_map[pid].get('Photo_URL', '')

        photo_count = photo_det.get('count', 0) or (master_map.get(pid, {}).get('Photo_Count', 0) if pid in master_map else 0)
        has_photo = 1 if (photo_count > 0 and photo_url and 'photo-request' not in photo_url) else 0

        # Astro Score
        if pid in astro_map:
            gunas = astro_map[pid]['score']
            gunas_cat = astro_map[pid]['category']
        elif pid in master_map and master_map[pid].get('Gunas'):
            try:
                gunas = float(master_map[pid]['Gunas'])
                gunas_cat = master_map[pid].get('Gunas_Category', 'Madhyama (18-27)')
            except Exception:
                gunas = 18.0
                gunas_cat = 'Madhyama (18-27)'
        else:
            gunas = 18.0
            gunas_cat = 'Madhyama (18-27)'

        def_note, note_s, note_f = build_high_eq_notes(
            first_name, managed_by, occ, employer, degree, city, about_me, gunas, is_veg
        )

        # Status
        delivery_status = outreach_map.get(pid) or (master_map.get(pid, {}).get('Delivery_Status') if pid in master_map else None) or 'Uncontacted'
        contacted_status = 'Contacted' if delivery_status in ['Delivered', 'Sent', 'Accepted'] else 'Uncontacted'

        cand = {
            'Index': idx + 1,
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
            'Personalized_High_EQ_Note': def_note,
            'Personalized_High_EQ_Note_Self': note_s,
            'Personalized_High_EQ_Note_Family': note_f,
            'Contacted_Status': contacted_status,
            'Delivery_Status': delivery_status,
            'Selected': 0,
            'Shaadi_URL': f"https://my.shaadi.com/profile?profileid={pid}",
            'Date_Added': datetime.now().strftime("%Y-%m-%d")
        }

        curated_205.append(cand)

    log(f"Total curated candidates matching search: {len(curated_205)}")
    uncontacted_list = [c for c in curated_205 if c['Delivery_Status'] == 'Uncontacted']
    delivered_list = [c for c in curated_205 if c['Delivery_Status'] in ['Delivered', 'Sent']]
    accepted_list = [c for c in curated_205 if c['Delivery_Status'] == 'Accepted']
    log(f"  ✨ Uncontacted (Ready to Send): {len(uncontacted_list)}")
    log(f"  💌 Delivered (Already Sent): {len(delivered_list)}")
    log(f"  🎉 Accepted: {len(accepted_list)}")

    # Save to goud_filtered_search_205.json
    payload_205 = {
        'search_key': SEARCH_KEY,
        'timestamp': datetime.now().isoformat(),
        'total_matching': len(curated_205),
        'uncontacted_count': len(uncontacted_list),
        'delivered_count': len(delivered_list),
        'accepted_count': len(accepted_list),
        'all_pids': [c['Profile_ID'] for c in curated_205],
        'uncontacted_pids': [c['Profile_ID'] for c in uncontacted_list],
        'all_matching_candidates': curated_205
    }

    # Write to primary and mirror data dirs
    all_data_dirs = [
        DATA_DIR,
        '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data',
        '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data'
    ]

    for dd in set(all_data_dirs):
        os.makedirs(dd, exist_ok=True)
        with open(os.path.join(dd, 'goud_filtered_search_205.json'), 'w', encoding='utf-8') as f:
            json.dump(payload_205, f, indent=2, ensure_ascii=False)

    log(f"Saved goud_filtered_search_205.json to all workspace data directories.")

    # Export to Excel
    df_rows = []
    for c in curated_205:
        df_rows.append({
            'Index': c['Index'],
            'Profile ID': c['Profile_ID'],
            'Name': c['Name'],
            'Age': c['Age'],
            'Height': c['Height'],
            'City': c['City'],
            'State': c['State'],
            'Caste': c['Caste'],
            'Sub Caste': c['Sub_Caste'],
            'Gotra': c['Gotra'],
            'Education': c['Education'],
            'College': c['College'],
            'Occupation': c['Occupation'],
            'Employer': c['Employer'],
            'Annual Salary': c['Annual_Salary'],
            'Managed By': c['Managed_By'],
            'Gunas (Astro)': c['Gunas'],
            'Gunas Tier': c['Gunas_Category'],
            'Status': c['Delivery_Status'],
            'Profile URL': c['Shaadi_URL'],
            'Personalized Message': c['Personalized_High_EQ_Note']
        })

    df = pd.DataFrame(df_rows)
    for dd in set(all_data_dirs):
        excel_path = os.path.join(dd, 'Goud_Filtered_Search_205.xlsx')
        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Search_205_Candidates', index=False)
            df[df['Status'] == 'Uncontacted'].to_excel(writer, sheet_name='Uncontacted_63_Ready', index=False)
            df[df['Status'] == 'Delivered'].to_excel(writer, sheet_name='Delivered_142_AlreadySent', index=False)

    # Also export to workspace root so user can easily open it
    root_excel = '/home/upc/shaadi-worktree/Goud_Filtered_Search_205.xlsx'
    with pd.ExcelWriter(root_excel, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Search_205_Candidates', index=False)
        df[df['Status'] == 'Uncontacted'].to_excel(writer, sheet_name='Uncontacted_63_Ready', index=False)
        df[df['Status'] == 'Delivered'].to_excel(writer, sheet_name='Delivered_142_AlreadySent', index=False)

    log(f"Exported Excel file: {root_excel} and {EXCEL_OUT}")

    # Merge newly discovered profiles into master
    new_in_master = 0
    updated_in_master = 0
    for c in curated_205:
        pid = c['Profile_ID']
        if pid in master_map:
            # Update photo, astro, status if missing
            if not master_map[pid].get('Photo_URL') and c.get('Photo_URL'):
                master_map[pid]['Photo_URL'] = c['Photo_URL']
                master_map[pid]['Has_Photo'] = c['Has_Photo']
            if not master_map[pid].get('Gunas') or master_map[pid].get('Gunas') == 18.0:
                master_map[pid]['Gunas'] = c['Gunas']
                master_map[pid]['Gunas_Category'] = c['Gunas_Category']
            master_map[pid]['Delivery_Status'] = c['Delivery_Status']
            updated_in_master += 1
        else:
            c['Is_New_Today'] = True
            c['Date_Added'] = datetime.now().strftime("%Y-%m-%d")
            master_records.append(c)
            master_map[pid] = c
            new_in_master += 1

    log(f"Master Database Sync: {new_in_master} new records added, {updated_in_master} updated. Total master: {len(master_records)}")

    for dd in set(all_data_dirs):
        with open(os.path.join(dd, 'goud_matrimony_master.json'), 'w', encoding='utf-8') as f:
            json.dump(master_records, f, indent=2, ensure_ascii=False)

    log("Successfully synced master database across all directories.")
    log("=================================================================")

if __name__ == '__main__':
    main()
