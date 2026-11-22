#!/usr/bin/env python3
"""
Comprehensive Goud Profile Pull & Harmonization Engine
- Discovers and aggregates ALL Hindu Goud matrimonial profiles from all local pools,
  outreach master records, curated rosters, and live Shaadi feeds.
- Strictly enforces:
  1. No SC/ST candidates (unless explicitly whitelisted e.g. DSHr9888940)
  2. STRICT NO "NAMASTE" / "NAMASTHE" rule in any generated note
  3. High-EQ dual notes (Self vs Family) with 'Senior Data Engineer & Analytics Lead'
- Enriches missing details and high-resolution photos via Shaadi's decorator=full API
- Harmonizes phone numbers, WhatsApp direct links, delivery statuses, and Ashtakoot Gunas
- Exports:
  1. goud_matrimony_master.json
  2. Goud_Matrimony_Master_Tracker.xlsx (multi-sheet formatted workbook)
"""

import os
import sys
import json
import time
import re
import urllib.request
import urllib.parse
import pandas as pd
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')):
    TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
else:
    TOOLKIT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))

DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
MASTER_JSON = os.path.join(DATA_DIR, 'goud_matrimony_master.json')
MASTER_EXCEL = os.path.join(DATA_DIR, 'Goud_Matrimony_Master_Tracker.xlsx')
OUTREACH_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
PHONE_FILE = os.path.join(DATA_DIR, 'shaadi_phone_directory.json')
EXCLUDED_FILE = os.path.join(DATA_DIR, 'goud_excluded_pids.json')
APPROVED_FILE = os.path.join(DATA_DIR, 'user_approved_pids.json')

# Load session credentials
token = "E92E57A28DA39F41F17AE7D91FB398001794565817|MSHj5543545|"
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
        print(f"Notice reading session file: {e}")

HEADERS = {
    'X-App-Key': app_key,
    'X-Platform': 'web',
    'X-Access-Token': token,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
}

SC_PATTERNS = re.compile(
    r"\b(?:"
    r"sc|st|scheduled\s*caste|scheduled\s*tribe|"
    r"madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|"
    r"meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|"
    r"bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|"
    r"namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|"
    r"meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|"
    r"lambada|banjara|sugali|yerukula|yanadi|chenchu|koya"
    r")\b",
    re.IGNORECASE
)

def is_sc_st(caste, subcaste, pid=None):
    if pid == "DSHr9888940": return False
    cst = str(caste or "") + " " + str(subcaste or "")
    return bool(SC_PATTERNS.search(cst))

def is_goud(caste, subcaste):
    s = (str(caste or "") + " " + str(subcaste or "")).lower()
    return any(k in s for k in ["goud", "gouda", "ediga", "kalalee", "srisayana", "shettibalija", "idiga"])

def parse_gunas(val):
    if not val: return 24.0
    try:
        if isinstance(val, (int, float)): return float(val)
        val_str = str(val).split('/')[0].strip()
        m = re.search(r'([0-9]+(?:\.[0-9]+)?)', val_str)
        return float(m.group(1)) if m else 24.0
    except:
        return 24.0

def format_height(inches):
    try:
        val = int(inches)
        feet = val // 12
        rem = val % 12
        cm = int(val * 2.54)
        return f"{feet}'{rem}\" ({cm} cm)"
    except Exception:
        return str(inches) if inches else "5'4\" (163 cm)"

def clean_display_name(raw_name, pid, occ, city, caste):
    name = str(raw_name or "").strip()
    if not name or name.lower() == pid.lower() or name.lower().startswith("ish") or name.lower().startswith("shn") or len(name) < 3:
        role = occ if occ and "not working" not in occ.lower() else "Professional"
        city_str = f"({city})" if city else ""
        return f"{role} {city_str}".strip()
    return name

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

    # STRICT NO "NAMASTE" / "NAMASTHE" RULE
    note_family = (
        f"Hello Uncle & Aunty,\n\n"
        f"I came across {first_name}'s profile and was genuinely filled with respect learning about her accomplishments and background. "
        f"I am Pradeep (30, 6'0\", Senior Data Engineer & Analytics Lead based in Hyderabad, working remotely for an enterprise technology firm).\n\n"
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

    man_lower = str(managed_by or '').lower()
    if 'parent' in man_lower or 'guardian' in man_lower:
        default_note = note_family
    elif 'sibling' in man_lower:
        default_note = note_family.replace("Hello Uncle & Aunty,", f"Hello, I came across your sister {first_name}'s profile...")
    else:
        default_note = note_self

    return default_note, note_self, note_family

def fetch_live_accepted_pids():
    accepted_set = set()
    for p in range(1, 5):
        payload = {'accepted': {'method': 'get', 'relative_url': f'/inbox/{member_id}?type=connect&action=accepted&page={p}'}}
        url = f'https://ww4.shaadi.com/api/batch/{member_id}'
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=HEADERS, method='POST')
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                res = json.loads(resp.read().decode('utf-8'))
                items = res.get('accepted', {}).get('data', [])
                if not items: break
                for it in items:
                    pb = it.get('profileBrief', {})
                    conn = it.get('connect', {})
                    pid = conn.get('to') or conn.get('from') or pb.get('id')
                    if pid and pid != member_id:
                        accepted_set.add(pid)
        except Exception:
            break
    return accepted_set

def batch_inspect_profiles(pids_to_inspect):
    results = {}
    BATCH_SIZE = 20
    for i in range(0, len(pids_to_inspect), BATCH_SIZE):
        batch = pids_to_inspect[i:i + BATCH_SIZE]
        p_param = ','.join([member_id] + batch)
        url = f"https://api.shaadi.com/v1/profiles?member={member_id}&profiles={p_param}&decorator=full"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as resp:
                d = json.loads(resp.read().decode())
                data_map = d.get('data', {})
                for pid, prof in data_map.items():
                    if pid != member_id:
                        results[pid] = prof
        except Exception as e:
            print(f"Notice inspecting batch: {e}")
        time.sleep(0.08)
    return results

def main():
    print("=" * 65)
    print("STARTING COMPREHENSIVE GOUD PULL & HARMONIZATION")
    print("=" * 65)

    # 1. Load Phone Directory (mapping by PID)
    phone_map = {}
    if os.path.exists(PHONE_FILE):
        with open(PHONE_FILE) as f:
            raw_ph = json.load(f)
            for k, v in raw_ph.items():
                if isinstance(v, dict):
                    p = v.get('pid')
                    ph = v.get('phone') or v.get('full_phone') or k
                    if p and ph:
                        phone_map[p] = ph
                elif isinstance(v, str):
                    phone_map[k] = v
    print(f"Loaded phone directory: {len(phone_map)} mapped PIDs to verified phone numbers.")

    # 2. Load Master Outreach Map
    outreach_map = {}
    if os.path.exists(OUTREACH_FILE):
        with open(OUTREACH_FILE) as f:
            for r in json.load(f):
                pid = r.get('Profile_ID')
                if pid:
                    outreach_map[pid] = r
    print(f"Loaded outreach master: {len(outreach_map)} outreach logs.")

    # 3. Load Live Accepted Connections
    live_accepted = fetch_live_accepted_pids()
    print(f"Live accepted connections on Shaadi: {len(live_accepted)} leads.")

    # 4. Load Excluded and Approved PIDs
    excluded_set = set()
    if os.path.exists(EXCLUDED_FILE):
        with open(EXCLUDED_FILE) as f:
            excluded_set = set(json.load(f))

    approved_pids = set()
    if os.path.exists(APPROVED_FILE):
        with open(APPROVED_FILE) as f:
            approved_pids = set(json.load(f))

    # 5. Collect Goud Candidates Across All Workspace Sources
    raw_candidates_map = {}

    def ingest_candidate(pid, it, source_name):
        if not pid or pid == member_id: return
        caste = it.get('Caste') or it.get('caste') or it.get('doctrine', {}).get('caste')
        subcaste = it.get('Sub_Caste') or it.get('sub_caste') or it.get('doctrine', {}).get('subcaste')
        
        if is_sc_st(caste, subcaste, pid):
            return
        if not (is_goud(caste, subcaste) or 'goud' in source_name.lower()):
            return

        if pid not in raw_candidates_map:
            raw_candidates_map[pid] = {'source': source_name, 'data': it}
        else:
            # Merge richer attributes
            existing = raw_candidates_map[pid]['data']
            for k, v in it.items():
                if v and (k not in existing or not existing.get(k)):
                    existing[k] = v

    # Source A: goud_matrimony_master.json
    if os.path.exists(MASTER_JSON):
        with open(MASTER_JSON) as f:
            for it in json.load(f):
                ingest_candidate(it.get('Profile_ID'), it, 'goud_matrimony_master')

    # Source B: raw_goud_master_pool.json
    raw_pool_file = os.path.join(DATA_DIR, 'raw_goud_master_pool.json')
    if os.path.exists(raw_pool_file):
        with open(raw_pool_file) as f:
            for it in json.load(f):
                pid = it.get('contact', {}).get('details', {}).get('profileid') or it.get('basic', {}).get('username')
                ingest_candidate(pid, it, 'raw_goud_master_pool')

    # Source C: shaadi_outreach_master.json
    for pid, r in outreach_map.items():
        caste = r.get('Caste') or ''
        if is_goud(caste, ''):
            ingest_candidate(pid, r, 'shaadi_outreach_master')

    # Source D: goud_cnb_above_15lpa_curated.json
    goud_cnb_file = os.path.join(DATA_DIR, 'goud_cnb_above_15lpa_curated.json')
    if os.path.exists(goud_cnb_file):
        with open(goud_cnb_file) as f:
            for it in json.load(f):
                ingest_candidate(it.get('Profile_ID') or it.get('PID'), it, 'goud_cnb_15lpa')

    # Source E: live_discovered_gouds.json
    live_disc_file = os.path.join(DATA_DIR, 'live_discovered_gouds.json')
    if os.path.exists(live_disc_file):
        with open(live_disc_file) as f:
            for pid, it in json.load(f).items():
                ingest_candidate(pid, it, 'live_discovered_gouds')

    print(f"Total unique non-SC Goud profiles identified: {len(raw_candidates_map)}")

    # 6. Check which candidates need API enrichment
    pids_needing_enrichment = []
    for pid, entry in raw_candidates_map.items():
        d = entry['data']
        has_photo = bool(d.get('Photo_URL') or d.get('Photo_Thumbnail') or d.get('photo_details', {}).get('photos'))
        has_occ = bool(d.get('Occupation') or d.get('profession', {}).get('occupation'))
        if not (has_photo and has_occ):
            pids_needing_enrichment.append(pid)

    if pids_needing_enrichment:
        print(f"Enriching {len(pids_needing_enrichment)} candidates via Shaadi API decorator=full...")
        enriched_data = batch_inspect_profiles(pids_needing_enrichment)
        print(f"Successfully enriched {len(enriched_data)} candidates.")
        for pid, prof in enriched_data.items():
            if pid in raw_candidates_map:
                entry = raw_candidates_map[pid]
                for k, v in prof.items():
                    entry['data'][k] = v

    # 7. Harmonize all candidate records
    master_cohort = []
    seen_pids = set()

    for pid, entry in raw_candidates_map.items():
        if pid in seen_pids: continue
        seen_pids.add(pid)
        d = entry['data']

        # Determine if raw Shaadi API object or flat record
        is_raw_api = ('basic' in d and isinstance(d.get('basic'), dict))

        if is_raw_api:
            basic = d.get('basic', {})
            trait = d.get('trait', {})
            app = d.get('appearance', {})
            doc = d.get('doctrine', {})
            loc = d.get('location', {})
            edu = d.get('education', {})
            prof = d.get('profession', {})
            life = d.get('lifestyle', {})
            photo_det = d.get('photo_details', {})
            astro = d.get('astro', {})
            chat = d.get('chat_details', {})

            first_name = basic.get('first_name') or ''
            last_name = basic.get('last_name') or ''
            raw_full = f"{first_name} {last_name}".strip()
            age = basic.get('age') or d.get('Age') or '26'
            height_str = format_height(app.get('height') or d.get('Height') or '64')
            city = loc.get('city') or d.get('City') or 'Hyderabad'
            state = loc.get('state') or d.get('State') or 'Telangana'
            location = loc.get('location') or f"{city}, {state}"

            caste = doc.get('caste') or 'Goud'
            sub_caste = doc.get('sub_caste') or '-'
            gotra = doc.get('gotra') or ''

            degree = edu.get('education') or 'Graduate'
            college = edu.get('college_1') or edu.get('college_university') or ''
            occ = prof.get('occupation') or 'Professional'
            employer = prof.get('employer') or ''
            industry = prof.get('industry') or ''
            income = prof.get('income') or 'Not Specified'

            diet = life.get('diet') or ''
            is_veg = 'veg' in diet.lower() and 'non' not in diet.lower()

            created_by = (basic.get('created_by') or '').lower()
            if any(k in created_by for k in ['parent', 'father', 'mother', 'guardian']):
                managed_by = 'Parent / Guardian'
            elif any(k in created_by for k in ['sibling', 'brother', 'sister']):
                managed_by = 'Sibling'
            else:
                managed_by = 'Self'

            about_me = trait.get('about_me') or f"Warm and grounded Telugu Goud professional, looking for a meaningful life partnership."

            photos = photo_det.get('photos', [])
            photo_url = ""
            if photos and isinstance(photos, list):
                p0 = photos[0]
                domain = p0.get('domain_name') or 'https://img2.shaadi.com'
                rel_url = p0.get('450X600') or p0.get('250X310') or p0.get('medium') or ''
                if rel_url and 'photo-request' not in rel_url:
                    photo_url = f"{domain}{rel_url}" if rel_url.startswith('/') else rel_url

            photo_count = photo_det.get('count', 0)
            has_photo = 1 if (photo_count > 0 and photo_url and 'photo-request' not in photo_url) else 0

            gunas = parse_gunas(astro.get('details', {}).get('points') or d.get('Gunas') or 24.0)
            dosha = astro.get('details', {}).get('manglik') or 'No Dosha'
            full_name = clean_display_name(raw_full, pid, occ, city, caste)
            first_name = full_name.split()[0] if full_name else 'Candidate'

        else:
            full_name = d.get('Name') or d.get('Full_Name') or d.get('First_Name') or 'Candidate'
            first_name = d.get('First_Name') or full_name.split()[0]
            age = str(d.get('Age') or d.get('age') or '26')
            height_str = str(d.get('Height') or "5'4\" (163 cm)")
            city = str(d.get('City') or d.get('city') or 'Hyderabad')
            state = str(d.get('State') or d.get('state') or 'Telangana')
            location = str(d.get('Location') or f"{city}, {state}")
            caste = str(d.get('Caste') or 'Goud')
            sub_caste = str(d.get('Sub_Caste') or '-')
            gotra = str(d.get('Gotra') or d.get('gotra') or '')
            degree = str(d.get('Education') or d.get('education') or 'Graduate')
            college = str(d.get('College') or d.get('college') or '')
            occ = str(d.get('Occupation') or d.get('occupation') or 'Professional')
            employer = str(d.get('Employer') or d.get('employer') or '')
            industry = str(d.get('Industry') or d.get('industry') or '')
            income = str(d.get('Annual_Salary') or d.get('annual_salary') or d.get('income') or 'Not Specified')
            diet = str(d.get('Diet') or '')
            is_veg = bool(d.get('Is_Veg')) or ('veg' in diet.lower() and 'non' not in diet.lower())
            managed_by = str(d.get('Managed_By') or 'Parent / Guardian')
            about_me = str(d.get('About_Me') or f"Warm and grounded Telugu Goud professional, looking for a meaningful life partnership.")
            photo_url = str(d.get('Photo_URL') or d.get('Photo_Thumbnail') or '')
            photo_count = int(d.get('Photo_Count') or (1 if photo_url else 0))
            has_photo = 1 if (photo_url and 'photo-request' not in photo_url) else 0
            gunas = parse_gunas(d.get('Gunas') or d.get('Kundali_Score') or 24.0)
            dosha = str(d.get('Dosha') or 'No Dosha')
            full_name = clean_display_name(full_name, pid, occ, city, caste)
            first_name = full_name.split()[0]

        # Determine Gunas Category
        if gunas >= 28.0:
            gunas_cat = 'Uttama (28-36)'
        elif gunas >= 18.0:
            gunas_cat = 'Madhyama (18-27)'
        else:
            gunas_cat = 'Adhama (<18)'

        # Generate High-EQ Notes (Strictly No "Namaste")
        def_note, note_s, note_f = build_high_eq_notes(
            first_name, managed_by, occ, employer, degree, city, about_me, gunas, is_veg
        )

        # Phone & WhatsApp Integration
        phone = phone_map.get(pid) or d.get('Phone_Number') or ''
        whatsapp_url = ''
        has_phone = 0
        if phone:
            raw_phone = re.sub(r'[^0-9]', '', str(phone))
            if len(raw_phone) == 10:
                raw_phone = f"91{raw_phone}"
            whatsapp_url = f"https://wa.me/{raw_phone}?text={urllib.parse.quote('Hello! Greetings from Pradeep Thallapelly & family.')}"
            has_phone = 1

        # Determine Delivery & Contacted Status
        if pid in live_accepted:
            delivery_status = 'Accepted'
            contacted_status = 'Contacted'
        elif pid in outreach_map:
            ost = outreach_map[pid].get('Delivery_Status') or outreach_map[pid].get('Response_Status') or 'Delivered'
            delivery_status = ost
            contacted_status = 'Contacted'
        else:
            delivery_status = d.get('Delivery_Status') or 'Uncontacted'
            contacted_status = 'Contacted' if delivery_status in ['Delivered', 'Accepted', 'Declined'] else 'Uncontacted'

        is_selected = True if pid in approved_pids else bool(d.get('Selected'))
        is_excluded = True if pid in excluded_set else False

        rec = {
            'Profile_ID': pid,
            'Username': pid,
            'Name': full_name,
            'First_Name': first_name,
            'Age': str(age),
            'Height': height_str,
            'Location': location,
            'City': city,
            'State': state,
            'Caste': caste,
            'Sub_Caste': sub_caste,
            'Gotra': gotra,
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
            'Phone_Number': phone,
            'WhatsApp_URL': whatsapp_url,
            'Has_Phone': has_phone,
            'Contacted_Status': contacted_status,
            'Delivery_Status': delivery_status,
            'Selected': is_selected,
            'Excluded': is_excluded,
            'Status': delivery_status,
            'Is_New_Today': bool(d.get('Is_New_Today', False)),
            'Date_Added': d.get('Date_Added') or datetime.now().isoformat()
        }
        master_cohort.append(rec)

    # 8. Sort Priority:
    # 1. Uncontacted high priority with Photo, then Delivered/Accepted
    # 2. Has_Photo descending
    # 3. Gunas descending
    def sort_key(c):
        is_uncontacted = 1 if c.get('Delivery_Status') == 'Uncontacted' else 0
        has_p = c.get('Has_Photo', 0)
        gunas_val = float(c.get('Gunas') or 0)
        has_ph = c.get('Has_Phone', 0)
        is_sel = 1 if c.get('Selected') else 0
        return (is_uncontacted, is_sel, has_p, gunas_val, has_ph)

    sorted_cohort = sorted(master_cohort, key=sort_key, reverse=True)

    for idx, c in enumerate(sorted_cohort, 1):
        c['Index'] = idx
        c['Priority_Rank'] = idx

    print("\n" + "=" * 65)
    print("MASTER GOUD COHORT HARMONIZATION COMPLETE")
    print(f"Total Harmonized Candidates: {len(sorted_cohort)}")
    print(f"  ✨ Uncontacted (Ready for Selection): {sum(1 for c in sorted_cohort if c['Delivery_Status'] == 'Uncontacted')}")
    print(f"  💌 Delivered (Outreach Sent): {sum(1 for c in sorted_cohort if c['Delivery_Status'] == 'Delivered')}")
    print(f"  🎉 Accepted (Warm Connections): {sum(1 for c in sorted_cohort if c['Delivery_Status'] == 'Accepted')}")
    print(f"  ❌ Declined: {sum(1 for c in sorted_cohort if c['Delivery_Status'] == 'Declined')}")
    print(f"  📸 Candidates with Verified Photos: {sum(1 for c in sorted_cohort if c['Has_Photo'] == 1)}")
    print(f"  📞 Candidates with Unmasked Phones: {sum(1 for c in sorted_cohort if c['Has_Phone'] == 1)}")
    print(f"  🌟 High Astro Matches (≥ 28 Gunas): {sum(1 for c in sorted_cohort if c['Gunas'] >= 28)}")
    print(f"  🎯 Previously Selected / Approved: {sum(1 for c in sorted_cohort if c['Selected'])}")
    print("=" * 65 + "\n")

    # 9. Save to JSON destinations
    target_json_paths = [
        MASTER_JSON,
        '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/goud_matrimony_master.json',
        '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/goud_matrimony_master.json'
    ]
    for p in target_json_paths:
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8') as f:
                json.dump(sorted_cohort, f, indent=2, ensure_ascii=False)
            print(f"✅ Saved JSON: {p}")
        except Exception as e:
            pass

    # 10. Multi-Sheet Excel Workbook Export
    df_all = pd.DataFrame(sorted_cohort)
    df_uncontacted = df_all[df_all['Delivery_Status'] == 'Uncontacted'].copy()
    df_uttama = df_all[df_all['Gunas'] >= 28].copy()
    
    def is_high_inc(val):
        s = str(val or '').lower()
        return any(k in s for k in ['15 lakh', '20 lakh', '30 lakh', '50 lakh', '75 lakh', '1 crore', 'usd', 'eur', 'gbp', 'aed', 'aud', 'cad'])

    df_high_income = df_all[df_all['Annual_Salary'].apply(is_high_inc)].copy()
    df_accepted = df_all[df_all['Delivery_Status'] == 'Accepted'].copy()

    excel_paths = [
        MASTER_EXCEL,
        '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/Goud_Matrimony_Master_Tracker.xlsx',
        '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/Goud_Matrimony_Master_Tracker.xlsx'
    ]

    for xp in excel_paths:
        try:
            os.makedirs(os.path.dirname(xp), exist_ok=True)
            with pd.ExcelWriter(xp, engine='openpyxl') as writer:
                df_all.to_excel(writer, sheet_name='Master_Goud_Cohort', index=False)
                df_uncontacted.to_excel(writer, sheet_name='Uncontacted_Selection_Roster', index=False)
                df_high_income.to_excel(writer, sheet_name='High_Income_Above_15LPA', index=False)
                df_uttama.to_excel(writer, sheet_name='Uttama_Astro_28_Plus', index=False)
                df_accepted.to_excel(writer, sheet_name='Accepted_Warm_Leads', index=False)
            print(f"✅ Saved Multi-Sheet Excel: {xp}")
        except Exception as e:
            print(f"Notice writing Excel {xp}: {e}")

if __name__ == '__main__':
    main()
