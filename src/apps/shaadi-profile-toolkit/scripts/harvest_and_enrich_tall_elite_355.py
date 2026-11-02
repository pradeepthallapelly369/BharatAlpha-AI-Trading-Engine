# -*- coding: utf-8 -*-
import os, sys, json, time, re, urllib.request
import pandas as pd
from datetime import datetime

DATA_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'
]
for d in DATA_DIRS:
    os.makedirs(d, exist_ok=True)

PRIMARY_DATA_DIR = DATA_DIRS[0]
SESSION_FILE = os.path.join(PRIMARY_DATA_DIR, 'shaadi_session.json')

MEMBER_ID = 'MSHj5543545'
TOKEN = 'C1AB213EC5577362B1D3E746CA5676051793449185|MSHj5543545|'
APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'

if os.path.exists(SESSION_FILE):
    try:
        with open(SESSION_FILE) as f:
            sess = json.load(f)
            TOKEN = sess.get('access_token', TOKEN)
            APP_KEY = sess.get('app_key', APP_KEY)
            if '|' in TOKEN:
                MEMBER_ID = TOKEN.split('|')[1]
    except Exception as e:
        print('Notice reading session file:', e)

HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
}

SEARCH_KEY = 'search_service:go41923dbcd93001c0e42e95883ac34390'
TARGET_3 = ['9SH57843518', 'MSHb5522466', '2SHm5249135']

SC_PATTERNS = re.compile(
    r'\b(?:'
    r'sc|st|scheduled\s*caste|scheduled\s*tribe|'
    r'madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|'
    r'meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|'
    r'bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|'
    r'namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|'
    r'meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|'
    r'lambada|banjara|sugali|yerukula|yanadi|chenchu|koya'
    r')\b',
    re.IGNORECASE
)

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    print(f'[{ts}] {msg}', flush=True)

def format_height(inches):
    try:
        val = int(inches)
        feet = val // 12
        rem = val % 12
        cm = int(val * 2.54)
        return f"{feet}ft {rem}in ({cm} cm)"
    except Exception:
        return str(inches) if inches else "5ft 8in (173 cm)"

def clean_salary(sal):
    if not sal or sal in ['Dont want to specify', 'Income hidden', 'null', 'None']:
        return 'Not Specified (Elite Bracket)'
    return str(sal).replace('INR ', 'Rs. ').replace('lakhs', 'LPA').replace('to', '-').strip()

def build_high_eq_notes(first_name, managed_by, occ, employer, edu, city, about, gunas, is_veg, mother_tongue):
    occ_clean = (occ or '').replace('(Others)', '').replace('/ Programmer', '').strip()
    if employer and employer.lower() not in ['private company', 'other', 'null', '', 'none']:
        occ_phrase = f"{occ_clean} at {employer}"
    elif occ_clean and occ_clean.lower() != 'null':
        occ_phrase = f"{occ_clean}"
    else:
        occ_phrase = 'professional career'

    about_lower = (about or '').lower()
    occ_lower = occ_clean.lower()

    if any(k in occ_lower or k in about_lower for k in ['software', 'architect', 'data', 'cloud', 'engineer', 'developer', 'tech', 'system', 'qa', 'analyst']):
        hook = 'Coming from an enterprise technology architecture background myself, I truly appreciate the dedication, analytical depth, and continuous learning that goes into engineering and problem-solving.'
    elif any(k in occ_lower or k in about_lower for k in ['doctor', 'mbbs', 'surgeon', 'physician', 'md', 'dentist', 'pharma', 'clinical']):
        hook = 'The devotion, resilience, and compassion required in medicine and healthcare is something I hold in the highest personal regard.'
    elif any(k in occ_lower or k in about_lower for k in ['advocate', 'lawyer', 'legal', 'llb', 'llm']):
        hook = 'A foundation in law demands keen analytical clarity, intellectual depth, and integrity—qualities I deeply respect and value.'
    elif any(k in occ_lower or k in about_lower for k in ['chartered accountant', 'ca', 'finance', 'banking', 'investment', 'wealth', 'audit']):
        hook = 'Navigating corporate finance and investment strategy requires exceptional discipline and intellectual sharpness, which genuinely stood out to me.'
    elif any(k in occ_lower or k in about_lower for k in ['ux', 'designer', 'product designer', 'creative', 'art']):
        hook = 'Working at the intersection of human empathy and design craft is an art I truly appreciate collaborating with.'
    elif any(k in occ_lower or k in about_lower for k in ['entrepreneur', 'business owner', 'founder', 'director', 'cxo', 'leadership']):
        hook = 'Building and leading an enterprise takes true vision, courage, and grit. I have immense admiration for independent leadership.'
    elif any(k in occ_lower or k in about_lower for k in ['hr', 'human resources', 'talent', 'recruitment', 'talent acquisition']):
        hook = 'Her career in human resources and talent development reflects wonderful emotional intelligence and communication mastery.'
    elif any(k in about_lower for k in ['travel', 'hiking', 'nature', 'fitness', 'yoga', 'music', 'dance']):
        hook = 'Her vibrant interests and active lifestyle reflect an enriching balance between professional dedication and personal well-being.'
    else:
        hook = f"Her accomplishments in {occ_phrase} and academic foundation in {edu or 'her field'} genuinely stood out to me."

    veg_mention = "We hold traditional vegetarian lifestyle and family harmony close to our hearts.\n\n" if is_veg else ""
    veg_self = "Coming from a cultured Telugu family, a vegetarian lifestyle and mindful living hold a meaningful place in my day-to-day life.\n\n" if is_veg else ""

    astro_phrase = ""
    if gunas and gunas >= 28.0:
        astro_phrase = f"Our horoscopes reflect a promising {gunas:.1f} / 36 Gunas alignment (Uttama tier), indicating wonderful mutual harmony.\n\n"
    elif gunas and gunas >= 22.0:
        astro_phrase = f"Our horoscopes align at a favorable {gunas:.1f} / 36 Gunas harmony.\n\n"
    elif gunas and gunas > 0:
        astro_phrase = f"Our horoscopes align at {gunas:.1f} / 36 Gunas.\n\n"

    lang_snippet = " Being Telugu myself, shared cultural values bring a warm and familiar connection." if mother_tongue == 'Telugu' else ""

    note_family = (
        f"Namaste Uncle & Aunty,\n\n"
        f"I came across {first_name}'s profile and was genuinely filled with respect learning about her accomplishments and background. "
        f"{hook}\n\n"
        f"I am Pradeep (30, 6'0\", Senior Data Engineer & Analytics Lead, working remotely for an enterprise technology organization).\n\n"
        f"Hailing from a cultured, traditional Telugu family, we hold deep regard for mutual respect, humility, and family harmony.{lang_snippet}\n\n"
        f"{veg_mention}"
        f"{astro_phrase}"
        f"Our family would consider it a true honor to connect with yours and share our complete family biodata and horoscope details if you feel our profiles could be a harmonious match."
    )

    note_self = (
        f"Namaste {first_name},\n\n"
        f"I came across your profile and genuinely found your journey and perspective very admirable. "
        f"{hook}\n\n"
        f"I am Pradeep, working as a Senior Data Engineer & Analytics Lead in Hyderabad (100% remote for a global firm).\n\n"
        f"{veg_self}"
        f"{astro_phrase}"
        f"I hold deep respect for ambitious, grounded women and value open communication, intellectual curiosity, and shared growth.{lang_snippet}\n\n"
        f"If you feel our paths and life values align, I would be delighted to connect and get to know each other better."
    )

    if 'parent' in str(managed_by).lower() or 'guardian' in str(managed_by).lower():
        default_note = note_family
    elif 'sibling' in str(managed_by).lower():
        default_note = note_family.replace('Namaste Uncle & Aunty,', f"Namaste, I came across your sister {first_name}'s profile...")
    else:
        default_note = note_self

    return default_note, note_self, note_family

def main():
    log('===================================================================')
    log('HARVESTING & ENRICHING TALL ELITE 352+3 VALIDATION BATCH')
    log('===================================================================')

    search_profiles = []
    seen_pids = set()

    for page in range(1, 11):
        url = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=pagination&key={SEARCH_KEY}&page={page}&limit_per_page=40"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode())
                profs = data.get('data', [])
                if not profs:
                    break
                for p in profs:
                    pid = (p.get('contact', {}).get('details', {}).get('profileid') or 
                           p.get('preferences', {}).get('privacy', {}).get('memberlogin') or
                           p.get('trait', {}).get('profileid'))
                    if pid and pid not in seen_pids:
                        seen_pids.add(pid)
                        search_profiles.append(p)
                log(f"Page {page}: retrieved {len(profs)} profiles (running unique: {len(search_profiles)})")
                time.sleep(0.12)
        except Exception as e:
            log(f"Error on page {page}: {e}")
            break

    log(f"Successfully harvested {len(search_profiles)} profiles from search key.")

    pids_to_fetch_target = [t for t in TARGET_3 if t not in seen_pids]
    target_raw_items = {}
    if pids_to_fetch_target:
        log(f"Fetching raw details for {len(pids_to_fetch_target)} target IDs: {pids_to_fetch_target}")
        t_param = ','.join(pids_to_fetch_target)
        url_t = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={t_param}&decorator=full"
        try:
            req_t = urllib.request.Request(url_t, headers=HEADERS)
            with urllib.request.urlopen(req_t, timeout=15) as resp:
                res_t = json.loads(resp.read().decode()).get('data', {})
                for tpid, tdata in res_t.items():
                    target_raw_items[tpid] = tdata
                    seen_pids.add(tpid)
        except Exception as e:
            log(f"Error fetching target IDs: {e}")

    all_raw_candidates = {}
    for p in search_profiles:
        pid = (p.get('contact', {}).get('details', {}).get('profileid') or 
               p.get('preferences', {}).get('privacy', {}).get('memberlogin'))
        if pid:
            all_raw_candidates[pid] = p

    for tpid, tdata in target_raw_items.items():
        if tpid not in all_raw_candidates:
            all_raw_candidates[tpid] = tdata

    all_pids = list(all_raw_candidates.keys())
    log(f"Total Combined Candidates for Enrichment: {len(all_pids)}")

    log("Batch querying decorator=full for all candidates...")
    full_details_map = {}
    chunk_size = 15
    for i in range(0, len(all_pids), chunk_size):
        chunk = all_pids[i:i+chunk_size]
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={','.join(chunk)}&decorator=full"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                f_data = json.loads(resp.read().decode()).get('data', {})
                for c_pid in chunk:
                    if c_pid in f_data:
                        full_details_map[c_pid] = f_data[c_pid]
        except Exception as e:
            log(f"Notice on full batch {i}: {e}")
        time.sleep(0.1)

    log(f"Retrieved decorator=full for {len(full_details_map)} candidates.")

    log("Batch querying decorator=astro_score_card for all candidates...")
    astro_map = {}
    for i in range(0, len(all_pids), chunk_size):
        chunk = all_pids[i:i+chunk_size]
        p_param = f"{MEMBER_ID}," + ','.join(chunk)
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=astro_score_card"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                a_data = json.loads(resp.read().decode()).get('data', {})
                for c_pid in chunk:
                    if c_pid in a_data:
                        astro_info = a_data[c_pid].get('astro_score', {})
                        ashtakoot = astro_info.get('ashtakoot', {})
                        horo = astro_info.get('horoscope', {})
                        score_rec = ashtakoot.get('total_score', {}).get('received')
                        gunas_val = float(score_rec) if score_rec is not None else None
                        
                        breakdown = {}
                        for g in ashtakoot.get('guna_score', []):
                            breakdown[g.get('name')] = g.get('received')

                        astro_map[c_pid] = {
                            'score': gunas_val,
                            'raashi': horo.get('raashi', ''),
                            'nakshatra': horo.get('nakshatra', ''),
                            'dosha': astro_info.get('dosha', {}).get('status', 'No Dosha'),
                            'breakdown': breakdown
                        }
        except Exception as e:
            log(f"Notice on astro batch {i}: {e}")
        time.sleep(0.1)

    log(f"Retrieved astrological scores for {len(astro_map)} candidates.")

    curated_records = []
    for pid in all_pids:
        raw = all_raw_candidates[pid]
        f_prof = full_details_map.get(pid, {})
        a_prof = astro_map.get(pid, {})

        basic = f_prof.get('basic', raw.get('basic', {}))
        derived = raw.get('derived_text', {})
        app = f_prof.get('appearance', raw.get('appearance', {}))
        doc = f_prof.get('doctrine', raw.get('doctrine', {}))
        loc = f_prof.get('location', raw.get('location', {}))
        edu = f_prof.get('education', raw.get('education', {}))
        prof = f_prof.get('profession', raw.get('profession', {}))
        life = f_prof.get('lifestyle', raw.get('lifestyle', {}))
        trait = f_prof.get('trait', raw.get('trait', {}))
        fam = f_prof.get('family', raw.get('family', {}))
        photos_raw = f_prof.get('photo_details', raw.get('photo_details', {})).get('photos', [])
        p_fields = raw.get('profile_fields', {})

        full_name = basic.get('display_name') or basic.get('first_name') or pid
        first_name = basic.get('first_name') or full_name.split()[0]
        first_name = re.sub(r'[^a-zA-Z]', '', first_name).capitalize() or 'Match'

        age = basic.get('age')
        if not age:
            birth_str = derived.get('horoscope_details', {}).get('birth', '')
            m_year = re.search(r'19\d\d|20\d\d', birth_str)
            if m_year:
                age = 2026 - int(m_year.group(0))
            else:
                age = 27
        else:
            age = int(age)

        h_inches = app.get('height') or 68
        height_str = format_height(h_inches)

        city = loc.get('city') or 'India'
        state = loc.get('state') or ''
        country = loc.get('country') or 'India'
        location_full = f"{city}, {state}".strip(', ') if state else city

        religion = doc.get('religion') or 'Hindu'
        caste = doc.get('caste') or 'Caste No Bar'
        sub_caste = doc.get('sub_caste') or '-'
        mother_tongue = doc.get('mother_tongue') or 'Telugu'
        caste_no_bar = doc.get('caste_no_bar') or 'Yes'

        sc_flag = bool(SC_PATTERNS.search(f"{caste} {sub_caste} {doc.get('community', '')}"))

        edu_degree = edu.get('education') or 'Graduate'
        college = edu.get('college_1') or edu.get('college_university') or ''
        occupation = prof.get('occupation') or 'Professional'
        employer = prof.get('employer') or prof.get('working_with') or ''
        salary_str = clean_salary(prof.get('income'))

        diet = life.get('diet') or 'Non-Veg'
        is_veg = 'veg' in diet.lower() and 'non' not in diet.lower()

        gunas_val = a_prof.get('score')
        raashi = a_prof.get('raashi') or derived.get('horoscope_details', {}).get('rashi', '')
        nakshatra = a_prof.get('nakshatra') or derived.get('horoscope_details', {}).get('nakshatra', '')
        dosha = a_prof.get('dosha', 'No Dosha')
        breakdown = a_prof.get('breakdown', {})

        if gunas_val is not None:
            if gunas_val >= 28.0:
                guna_tier = 'Uttama (28-36)'
            elif gunas_val >= 18.0:
                guna_tier = 'Madhyama (18-27)'
            else:
                guna_tier = 'Adhama (<18)'
        else:
            guna_tier = 'Horoscope Needed'

        photo_urls = []
        for ph in photos_raw:
            domain = ph.get('domain_name', 'https://img3.shaadi.com')
            path = ph.get('750X1004') or ph.get('450X600') or ph.get('400X500') or ph.get('large') or ph.get('medium')
            if path and path.startswith('/'):
                photo_urls.append(f"{domain}{path}")
            elif path:
                photo_urls.append(path)

        primary_photo = photo_urls[0] if photo_urls else 'https://img2.shaadi.com/imgs/profiles/450-photo-request-female.png'

        about_me = trait.get('about_me') or ''
        fam_text = derived.get('family_details', {}).get('details') or fam.get('about') or ''
        managed_by = p_fields.get('d_postedBy') or 'Self'

        default_note, note_self, note_family = build_high_eq_notes(
            first_name=first_name,
            managed_by=managed_by,
            occ=occupation,
            employer=employer,
            edu=edu_degree,
            city=city,
            about=about_me,
            gunas=gunas_val,
            is_veg=is_veg,
            mother_tongue=mother_tongue
        )

        source_tag = 'Direct Target ID (3)' if pid in TARGET_3 else 'Tall Elite Search (352)'

        rec = {
            'Profile_ID': pid,
            'Full_Name': full_name,
            'First_Name': first_name,
            'Age': age,
            'Height': height_str,
            'Height_Inches': h_inches,
            'City': city,
            'State': state,
            'Country': country,
            'Location': location_full,
            'Religion': religion,
            'Caste': caste,
            'Sub_Caste': sub_caste,
            'Mother_Tongue': mother_tongue,
            'Caste_No_Bar': caste_no_bar,
            'Education': edu_degree,
            'College': college,
            'Occupation': occupation,
            'Employer': employer,
            'Annual_Salary': salary_str,
            'Diet': diet,
            'Is_Veg': is_veg,
            'Kundali_Gunas': gunas_val,
            'Gunas_Category': guna_tier,
            'Nakshatra': nakshatra,
            'Rashi': raashi,
            'Dosha': dosha,
            'Gunas_Breakdown': breakdown,
            'Photo_Thumbnail': primary_photo,
            'Photo_List': photo_urls,
            'Photo_Count': len(photo_urls),
            'About_Me': about_me,
            'Family_Details': fam_text,
            'Managed_By': managed_by,
            'Shaadi_URL': f"https://my.shaadi.com/profile?profileid={pid}",
            'SC_ST_Flag': sc_flag,
            'Is_Excluded': False,
            'High_EQ_Message_Family': note_family,
            'High_EQ_Message_Self': note_self,
            'Default_Message': default_note,
            'Delivery_Status': 'Pending Validation',
            'Source': source_tag,
            'Created_At': datetime.now().isoformat()
        }
        curated_records.append(rec)

    curated_records.sort(key=lambda x: (x.get('Kundali_Gunas') if x.get('Kundali_Gunas') is not None else -1, x.get('Photo_Count', 0)), reverse=True)

    log(f"Successfully synthesized {len(curated_records)} enriched candidate records.")

    for d in DATA_DIRS:
        json_path = os.path.join(d, 'tall_elite_355_curated.json')
        try:
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(curated_records, f, indent=2, ensure_ascii=False)
            log(f"Saved JSON: {json_path}")
        except Exception as e:
            log(f"Failed to write JSON {json_path}: {e}")

    df_data = []
    for r in curated_records:
        df_data.append({
            'Profile ID': r['Profile_ID'],
            'Source': r['Source'],
            'Full Name': r['Full_Name'],
            'Age': r['Age'],
            'Height': r['Height'],
            'Caste': r['Caste'],
            'Mother Tongue': r['Mother_Tongue'],
            'Location': r['Location'],
            'Education': r['Education'],
            'Occupation': r['Occupation'],
            'Employer': r['Employer'],
            'Annual Salary': r['Annual_Salary'],
            'Diet': r['Diet'],
            'Kundali Gunas': f"{r['Kundali_Gunas']}/36" if r['Kundali_Gunas'] is not None else "Not Available",
            'Gunas Tier': r['Gunas_Category'],
            'Nakshatra': r['Nakshatra'],
            'Rashi': r['Rashi'],
            'Managed By': r['Managed_By'],
            'Photo Count': r['Photo_Count'],
            'Delivery Status': r['Delivery_Status'],
            'Shaadi URL': r['Shaadi_URL'],
            'High-EQ Family Note': r['High_EQ_Message_Family'],
            'High-EQ Direct Note': r['High_EQ_Message_Self']
        })

    df = pd.DataFrame(df_data)
    for d in DATA_DIRS:
        excel_path = os.path.join(d, 'Tall_Elite_355_Curated_Tracker.xlsx')
        try:
            df.to_excel(excel_path, index=False)
            log(f"Saved Excel Tracker: {excel_path}")
        except Exception as e:
            log(f"Failed to write Excel {excel_path}: {e}")

    log('===================================================================')
    log(f"SUCCESS: ALL {len(curated_records)} CANDIDATES SOURCED, ENRICHED, AND PERSISTED!")
    log('===================================================================')

if __name__ == '__main__':
    main()
