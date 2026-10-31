#!/usr/bin/env python3
"""
Master Goud Cohort Harmonizer and Enricher
- Ingests raw_goud_master_pool.json (660 unique Goud candidates)
- Preserves all historical curation, notes, and statuses from goud_242_curated.json
- Enriches all newly discovered profiles with Shaadi Astro Ashtakoot scores in batches
- Generates tailored dual High-EQ notes (Self / Family) with 'Senior Data Engineer' designation
- Maps unmasked phone numbers and outreach statuses
- Marks newly discovered profiles with is_new_today = True
- Exports goud_matrimony_master.json and Goud_Matrimony_Master_Tracker.xlsx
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
if os.path.exists(os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')):
    TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
else:
    TOOLKIT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))

DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
RAW_POOL_FILE = os.path.join(DATA_DIR, 'raw_goud_master_pool.json')
CURATED_242_FILE = os.path.join(DATA_DIR, 'goud_242_curated.json')
MASTER_OUTREACH_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
PHONE_DIR_FILE = os.path.join(DATA_DIR, 'shaadi_phone_directory.json')

OUTPUT_MASTER_JSON = os.path.join(DATA_DIR, 'goud_matrimony_master.json')
OUTPUT_MASTER_EXCEL = os.path.join(DATA_DIR, 'Goud_Matrimony_Master_Tracker.xlsx')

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
        print(f"Notice reading session file: {e}")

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

    # Family Note
    note_family = (
        f"Namaste Uncle & Aunty,\n\n"
        f"I came across {first_name}'s profile and was genuinely filled with respect learning about her accomplishments and background. "
        f"I am Pradeep (30, 6'0\", Senior Data Engineer based in Hyderabad, working remotely for an enterprise technology firm).\n\n"
        f"Hailing from a cultured Telugu Goud family, we hold deep regard for traditional values, mutual respect, humility, and family harmony.\n\n"
        f"{veg_mention}"
        f"{astro_phrase}"
        f"Our family would consider it a true honor to connect with yours and share our complete family biodata and horoscope details if you feel our profiles could be a harmonious match."
    )

    # Self Note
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

    # Default chosen note based on managed_by
    if 'parent' in managed_by.lower() or 'guardian' in managed_by.lower():
        default_note = note_family
    elif 'sibling' in managed_by.lower():
        default_note = note_family.replace("Namaste Uncle & Aunty,", f"Namaste, I came across your sister {first_name}'s profile...")
    else:
        default_note = note_self

    return default_note, note_self, note_family

def main():
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Starting Master Goud Cohort Harmonizer...")
    
    # 1. Load Phone Directory
    phone_map = {}
    if os.path.exists(PHONE_DIR_FILE):
        try:
            with open(PHONE_DIR_FILE) as f:
                phones = json.load(f)
                if isinstance(phones, dict):
                    for phone_key, p_info in phones.items():
                        if isinstance(p_info, dict):
                            pid = p_info.get('pid') or p_info.get('profile_id') or p_info.get('profileid')
                            num = p_info.get('full_phone') or p_info.get('phone') or str(phone_key)
                            if pid and num:
                                phone_map[pid] = num
                elif isinstance(phones, list):
                    for p in phones:
                        pid = p.get('pid') or p.get('profile_id') or p.get('profileid') or p.get('username')
                        num = p.get('phone') or p.get('mobile') or p.get('contact')
                        if pid and num:
                            phone_map[pid] = num
            print(f"Loaded {len(phone_map)} unmasked phone mappings.")
        except Exception as e:
            print(f"Phone directory load notice: {e}")

    # 2. Load Outreach Master Statuses
    outreach_map = {}
    if os.path.exists(MASTER_OUTREACH_FILE):
        try:
            with open(MASTER_OUTREACH_FILE) as f:
                master_records = json.load(f)
                for r in master_records:
                    pid = r.get('Profile_ID')
                    if pid:
                        outreach_map[pid] = {
                            'Delivery_Status': r.get('Delivery_Status') or r.get('Status') or 'Delivered',
                            'Sent_Timestamp': r.get('Sent_Timestamp') or '',
                            'Contacted_Status': 'Contacted'
                        }
        except Exception as e:
            print(f"Outreach master load notice: {e}")

    # 3. Load Existing Curated 242 candidates
    existing_curated = {}
    if os.path.exists(CURATED_242_FILE):
        try:
            with open(CURATED_242_FILE) as f:
                c_list = json.load(f)
                for c in c_list:
                    pid = c.get('Profile_ID')
                    if pid:
                        existing_curated[pid] = c
            print(f"Loaded {len(existing_curated)} historically curated candidates from 242 cohort.")
        except Exception as e:
            print(f"Notice reading curated 242: {e}")

    # 4. Load Raw Master Pool (660 profiles)
    if not os.path.exists(RAW_POOL_FILE):
        print(f"Error: {RAW_POOL_FILE} not found! Run harvest first.")
        sys.exit(1)

    with open(RAW_POOL_FILE) as f:
        raw_pool = json.load(f)
    print(f"Loaded {len(raw_pool)} profiles from raw master pool.")

    # 5. Identify profiles needing Astro scores
    pids_needing_astro = []
    for it in raw_pool:
        pid = (it.get('contact', {}).get('details', {}).get('profileid') or 
               it.get('preferences', {}).get('privacy', {}).get('memberlogin') or 
               it.get('basic', {}).get('username'))
        if pid and pid != member_id:
            if pid not in existing_curated or not existing_curated[pid].get('Gunas'):
                pids_needing_astro.append(pid)

    print(f"Total newly discovered profiles needing Astro scores: {len(pids_needing_astro)}")

    # 6. Fetch Astro scores in batches of 15
    astro_scores = {}
    batch_size = 15
    for i in range(0, len(pids_needing_astro), batch_size):
        batch = pids_needing_astro[i:i+batch_size]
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
                            astro_scores[p] = {
                                'score': score_f, 
                                'category': cat,
                                'dosha': astro.get('dosha', {}).get('status', 'No Dosha'),
                                'gunas_breakdown': ashtakoot.get('gunas', {})
                            }
                        except Exception:
                            pass
        except Exception as e:
            print(f"Astro batch error at index {i}: {e}")
        time.sleep(0.12)
        if (i // batch_size) % 5 == 0 and i > 0:
            print(f"  Astro progress: {i}/{len(pids_needing_astro)} evaluated ({len(astro_scores)} scores mapped)...")

    print(f"Completed Astro evaluation. Successfully fetched {len(astro_scores)} new Astro scores.")

    # 7. Merge, Harmonize and Enrich into Final Master Cohort
    master_cohort = []
    processed_pids = set()

    for it in raw_pool:
        pid = (it.get('contact', {}).get('details', {}).get('profileid') or 
               it.get('preferences', {}).get('privacy', {}).get('memberlogin') or 
               it.get('basic', {}).get('username'))
        if not pid or pid == member_id or pid in processed_pids:
            continue
        processed_pids.add(pid)

        # Check if we have existing curated record
        if pid in existing_curated:
            rec = dict(existing_curated[pid])
            rec['Is_New_Today'] = False
            rec['Date_Added'] = rec.get('Date_Added') or '2026-10-30T23:00:00'
        else:
            # Build fresh enriched candidate record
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

            # Photo resolution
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

            # Astro score
            astro_info = astro_scores.get(pid, {})
            gunas = astro_info.get('score', 18.0)
            gunas_cat = astro_info.get('category', 'Madhyama (18-27)')
            dosha = astro_info.get('dosha', 'No Dosha')

            # Build High-EQ Notes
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
                'Date_Added': datetime.now().isoformat()
            }

        # Apply phone directory mapping
        if pid in phone_map:
            rec['Phone_Number'] = phone_map[pid]
            raw_phone = re.sub(r'[^0-9]', '', str(phone_map[pid]))
            if len(raw_phone) == 10:
                raw_phone = f"91{raw_phone}"
            rec['WhatsApp_URL'] = f"https://wa.me/{raw_phone}?text={urllib.parse.quote('Namaste! Greetings from Pradeep Thallapelly & family.')}"
            rec['Has_Phone'] = 1
        else:
            rec['Phone_Number'] = rec.get('Phone_Number') or ''
            rec['WhatsApp_URL'] = rec.get('WhatsApp_URL') or ''
            rec['Has_Phone'] = 1 if rec.get('Phone_Number') else 0

        # Apply outreach master delivery status
        if pid in outreach_map:
            rec['Delivery_Status'] = outreach_map[pid]['Delivery_Status']
            rec['Sent_Timestamp'] = outreach_map[pid]['Sent_Timestamp']
            rec['Contacted_Status'] = 'Contacted'
            rec['Status'] = rec['Delivery_Status']
        else:
            rec['Delivery_Status'] = rec.get('Delivery_Status') or 'Uncontacted'
            rec['Contacted_Status'] = rec.get('Contacted_Status') or 'Uncontacted'
            rec['Status'] = rec['Delivery_Status']

        master_cohort.append(rec)

    # 8. Sort Priority:
    # 1. Uncontacted high priority with Photo, then Delivered
    # 2. Has_Photo descending
    # 3. Last_Online_Time descending
    # 4. Gunas descending
    def sort_key(c):
        has_p = c.get('Has_Photo', 0)
        online = c.get('Last_Online_Time', 0)
        gunas = float(c.get('Gunas') or 0)
        is_new = 1 if c.get('Is_New_Today') else 0
        return (has_p, is_new, gunas, online)

    sorted_cohort = sorted(master_cohort, key=sort_key, reverse=True)

    for idx, c in enumerate(sorted_cohort, 1):
        c['Index'] = idx
        c['Priority_Rank'] = idx

    print(f"\n=======================================================")
    print(f"MASTER GOUD COHORT HARMONIZATION COMPLETE")
    print(f"Total Candidates in Master: {len(sorted_cohort)}")
    print(f"Candidates with Photos: {sum(1 for c in sorted_cohort if c['Has_Photo'] == 1)}")
    print(f"Candidates with Phones: {sum(1 for c in sorted_cohort if c.get('Has_Phone') == 1)}")
    print(f"High Astro Matches (≥28 Gunas): {sum(1 for c in sorted_cohort if c.get('Gunas', 0) >= 28)}")
    print(f"Delivered / Contacted: {sum(1 for c in sorted_cohort if c.get('Delivery_Status') == 'Delivered')}")
    print(f"New Candidates Tagged Today: {sum(1 for c in sorted_cohort if c.get('Is_New_Today'))}")
    print(f"=======================================================\n")

    # 9. Save master JSON
    with open(OUTPUT_MASTER_JSON, 'w', encoding='utf-8') as f:
        json.dump(sorted_cohort, f, indent=2, ensure_ascii=False)
    print(f"Saved: {OUTPUT_MASTER_JSON}")

    # Also sync to every_thing_claude
    dest_json = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/goud_matrimony_master.json'
    with open(dest_json, 'w', encoding='utf-8') as f:
        json.dump(sorted_cohort, f, indent=2, ensure_ascii=False)

    # 10. Export Excel
    df = pd.DataFrame(sorted_cohort)
    df.to_excel(OUTPUT_MASTER_EXCEL, index=False)
    df.to_excel('/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/Goud_Matrimony_Master_Tracker.xlsx', index=False)
    print(f"Saved Excel: {OUTPUT_MASTER_EXCEL}")

if __name__ == '__main__':
    main()
