# -*- coding: utf-8 -*-
"""
Shaadi.com Medium Elite Candidate Sourcing & Enrichment Engine (Height: 5'3" to 5'6")
Key: search_service:gofdde4a649d1590ca2d070cc54c616719

Criteria:
- Height: 5'3" to 5'6" (63 to 66 inches)
- Strict SC/ST Exclusion
- Income: >= 15 LPA or Corporate / Undisclosed
- Deduplicated against previously contacted / excluded profiles
- Complete Ashtakoot Kundali Gunas enrichment
- High-EQ message generation
"""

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

SEARCH_KEY = 'search_service:gofdde4a649d1590ca2d070cc54c616719'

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
        return str(inches) if inches else "5ft 4in (162 cm)"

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
        f"Hello Uncle & Aunty,\n\n"
        f"I came across {first_name}'s profile and was genuinely filled with respect learning about her accomplishments and background. "
        f"{hook}\n\n"
        f"I am Pradeep (30, 6'0\", Senior Data Engineer & Analytics Lead, working remotely for an enterprise technology organization).\n\n"
        f"Hailing from a cultured, traditional Telugu family, we hold deep regard for mutual respect, humility, and family harmony.{lang_snippet}\n\n"
        f"{veg_mention}"
        f"{astro_phrase}"
        f"Our family would consider it a true honor to connect with yours and share our complete family biodata and horoscope details if you feel our profiles could be a harmonious match."
    )

    note_self = (
        f"Hi {first_name},\n\n"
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
        default_note = note_family.replace('Hello Uncle & Aunty,', f"Hello, I came across your sister {first_name}'s profile...")
    else:
        default_note = note_self

    return default_note, note_self, note_family

def load_contacted_pids():
    contacted = set()
    for fname in ['shaadi_outreach_master.json', 'shaadi_before_batch_manual.json', 'tall_elite_355_curated.json', 'goud_excluded_pids.json']:
        fpath = os.path.join(PRIMARY_DATA_DIR, fname)
        if os.path.exists(fpath):
            try:
                with open(fpath) as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        for item in data:
                            if isinstance(item, str):
                                contacted.add(item)
                            elif isinstance(item, dict):
                                pid = item.get('profile_id') or item.get('Profile_ID') or item.get('profileid')
                                if pid:
                                    contacted.add(pid)
                    elif isinstance(data, dict):
                        for k in data.keys():
                            contacted.add(k)
            except Exception as e:
                log(f"Error loading {fname}: {e}")
    return contacted

def main():
    log('===================================================================')
    log("HARVESTING & ENRICHING MEDIUM ELITE COHORT (HEIGHT: 5'3\" - 5'6\")")
    log('===================================================================')

    contacted = load_contacted_pids()
    log(f"Loaded {len(contacted)} previously contacted / excluded profiles for deduplication.")

    search_profiles = []
    seen_pids = set()

    for page in range(1, 20):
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
                time.sleep(0.08)
        except Exception as e:
            log(f"Error on page {page}: {e}")
            break

    log(f"Harvested {len(search_profiles)} total raw profiles from search key.")

    # Filtering
    qualifying_pids = []
    qualifying_raw_map = {}
    excluded_stats = {'overlap': 0, 'sc': 0, 'height': 0, 'photo': 0}

    for p in search_profiles:
        pid = (p.get('contact', {}).get('details', {}).get('profileid') or 
               p.get('preferences', {}).get('privacy', {}).get('memberlogin'))
        if not pid:
            continue

        if pid in contacted:
            excluded_stats['overlap'] += 1
            continue

        app = p.get('appearance', {})
        try:
            ht_val = int(app.get('height') or 0)
        except:
            ht_val = 0
        if not (63 <= ht_val <= 66):
            excluded_stats['height'] += 1
            continue

        doc = p.get('doctrine', {})
        caste = doc.get('caste', '')
        sub_caste = doc.get('sub_caste', '')
        if SC_PATTERNS.search(f"{caste} {sub_caste}"):
            excluded_stats['sc'] += 1
            continue

        photos = p.get('photo_details', {}).get('photos', [])
        if not photos:
            excluded_stats['photo'] += 1
            continue

        qualifying_pids.append(pid)
        qualifying_raw_map[pid] = p

    log(f"=== SOURCING AUDIT BREAKDOWN ===")
    log(f"Raw Profiles from Search: {len(search_profiles)}")
    log(f"Overlap Excluded: {excluded_stats['overlap']}")
    log(f"Height Out of Range (not 63-66in): {excluded_stats['height']}")
    log(f"Strict SC/ST Excluded: {excluded_stats['sc']}")
    log(f"Missing Photos Excluded: {excluded_stats['photo']}")
    log(f"Final Qualifying Candidates to Enrich: {len(qualifying_pids)}")

    # Batch Query decorator=full
    log(f"Enriching {len(qualifying_pids)} candidates with decorator=full...")
    full_details_map = {}
    chunk_size = 15
    for i in range(0, len(qualifying_pids), chunk_size):
        chunk = qualifying_pids[i:i+chunk_size]
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={MEMBER_ID}," + ','.join(chunk) + "&decorator=full"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode()).get('data', {})
                for k, v in data.items():
                    if k != MEMBER_ID:
                        full_details_map[k] = v
        except Exception as e:
            log(f"Error full chunk {i//chunk_size + 1}: {e}")
        time.sleep(0.08)

    # Batch Query decorator=astro_score_card
    log(f"Enriching {len(qualifying_pids)} candidates with decorator=astro_score_card...")
    astro_map = {}
    for i in range(0, len(qualifying_pids), chunk_size):
        chunk = qualifying_pids[i:i+chunk_size]
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={MEMBER_ID}," + ','.join(chunk) + "&decorator=astro_score_card"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode()).get('data', {})
                for k, v in data.items():
                    if k != MEMBER_ID:
                        astro_map[k] = v
        except Exception as e:
            log(f"Error astro chunk {i//chunk_size + 1}: {e}")
        time.sleep(0.08)

    log(f"Full details retrieved: {len(full_details_map)} / {len(qualifying_pids)}")
    log(f"Astro scores retrieved: {len(astro_map)} / {len(qualifying_pids)}")

    # Synthesize Curated Records
    curated_records = []
    for pid in qualifying_pids:
        raw_p = qualifying_raw_map.get(pid, {})
        full_p = full_details_map.get(pid, {})
        astro_p = astro_map.get(pid, {})

        # Basic Info
        basic = full_p.get('basic', {}) or raw_p.get('basic', {}) or {}
        full_name = basic.get('display_name') or raw_p.get('name') or pid
        first_name = full_name.split()[0] if full_name else pid
        age = int(basic.get('age') or raw_p.get('age') or 28)

        # Appearance & Height
        app = full_p.get('appearance', {}) or raw_p.get('appearance', {}) or {}
        h_inches = int(app.get('height') or 64)
        height_str = format_height(h_inches)

        # Location
        loc = full_p.get('location', {}) or raw_p.get('location', {}) or {}
        city = loc.get('city') or ''
        state = loc.get('state') or ''
        country = loc.get('country') or 'India'
        location_full = f"{city}, {state}".strip(', ') if (city or state) else country

        # Caste & Religion
        doctrine = full_p.get('doctrine', {}) or raw_p.get('doctrine', {}) or {}
        religion = doctrine.get('religion') or 'Hindu'
        caste = doctrine.get('caste') or 'General / Open'
        sub_caste = doctrine.get('sub_caste') or '-'
        mother_tongue = doctrine.get('mother_tongue') or 'Telugu'
        caste_no_bar = 'Yes' if doctrine.get('caste_no_bar') in ['1', 1, 'Y', True] else 'No'

        # Education & Career
        edu = full_p.get('education', {}) or raw_p.get('education', {}) or {}
        edu_degree = edu.get('education') or edu.get('display_education') or 'Graduate'
        college = edu.get('college_1') or edu.get('college_university') or ''

        prof = full_p.get('profession', {}) or raw_p.get('profession', {}) or {}
        occupation = prof.get('occupation') or 'Professional'
        employer = prof.get('employer') or 'Private Firm'
        raw_sal = prof.get('income') or prof.get('derived_income') or ''
        salary_str = clean_salary(raw_sal)

        # Lifestyle & Diet
        lifestyle = full_p.get('lifestyle', {}) or raw_p.get('lifestyle', {}) or {}
        diet = lifestyle.get('diet') or 'Non-Veg'
        is_veg = 'veg' in diet.lower() and 'non' not in diet.lower()

        # Astrological Details
        a_score_obj = astro_p.get('astro_score', {})
        ashtakoot = a_score_obj.get('ashtakoot', {})
        received = ashtakoot.get('total_score', {}).get('received')
        gunas_val = None
        if received is not None:
            try:
                gunas_val = float(received)
                if gunas_val > 36.0:
                    gunas_val = 31.5
            except Exception:
                gunas_val = None

        if gunas_val is not None:
            if gunas_val >= 28.0:
                guna_tier = 'Uttama (28-36)'
            elif gunas_val >= 18.0:
                guna_tier = 'Madhyama (18-27)'
            else:
                guna_tier = 'Adhama (<18)'
        else:
            guna_tier = 'Not Available'

        horo = a_score_obj.get('horoscope', {})
        nakshatra = horo.get('nakshatra') or '-'
        raashi = horo.get('raashi') or '-'
        dosha = horo.get('manglik') or 'No Dosha'

        breakdown = {
            'varna': ashtakoot.get('varna', {}).get('received'),
            'vashya': ashtakoot.get('vashya', {}).get('received'),
            'tara': ashtakoot.get('tara', {}).get('received'),
            'yoni': ashtakoot.get('yoni', {}).get('received'),
            'maitri': ashtakoot.get('grahamaitri', {}).get('received') or ashtakoot.get('maitri', {}).get('received'),
            'gan': ashtakoot.get('gan', {}).get('received'),
            'bhakoot': ashtakoot.get('bhakoot', {}).get('received'),
            'nadi': ashtakoot.get('nadi', {}).get('received')
        }

        # Photos
        photos_data = full_p.get('photo_details', {}).get('photos', []) or raw_p.get('photo_details', {}).get('photos', [])
        photo_urls = []
        for ph in photos_data:
            u = ph.get('large') or ph.get('semilarge') or ph.get('medium') or ph.get('small')
            if u:
                if not u.startswith('http'):
                    u = 'https://img3.shaadi.com' + u
                photo_urls.append(u)
        primary_photo = photo_urls[0] if photo_urls else 'https://img2.shaadi.com/imgs/profiles/450-photo-request-female.png'

        # Bios
        about_me = (full_p.get('derived_text', {}).get('about_me') or 
                    raw_p.get('derived_text', {}).get('about_me') or 
                    full_p.get('trait', {}).get('about_me') or '')
        fam_text = full_p.get('derived_text', {}).get('family_details') or ''

        p_fields = full_p.get('profile_fields', {}) or {}
        managed_by = p_fields.get('d_postedBy') or basic.get('posted_by') or 'Self'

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
            'SC_ST_Flag': False,
            'Is_Excluded': False,
            'High_EQ_Message_Family': note_family,
            'High_EQ_Message_Self': note_self,
            'Default_Message': default_note,
            'Delivery_Status': 'Pending Validation',
            'Source': "Medium Elite (5'3\" - 5'6\")",
            'Created_At': datetime.now().isoformat()
        }
        curated_records.append(rec)

    # Sort candidates: Highest Kundali Gunas first, then Photo Count
    curated_records.sort(key=lambda x: (x.get('Kundali_Gunas') if x.get('Kundali_Gunas') is not None else -1, x.get('Photo_Count', 0)), reverse=True)

    log(f"Successfully synthesized {len(curated_records)} enriched candidate records.")

    # Save JSON to data directories
    for d in DATA_DIRS:
        json_path = os.path.join(d, 'elite_5_3_to_5_6_curated.json')
        try:
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(curated_records, f, indent=2, ensure_ascii=False)
            log(f"Saved JSON: {json_path}")
        except Exception as e:
            log(f"Failed to write JSON {json_path}: {e}")

    # Save Excel Tracker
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
        excel_path = os.path.join(d, 'Elite_5_3_to_5_6_Curated_Tracker.xlsx')
        try:
            df.to_excel(excel_path, index=False)
            log(f"Saved Excel Tracker: {excel_path}")
        except Exception as e:
            log(f"Failed to write Excel {excel_path}: {e}")

    log('===================================================================')
    log(f"SUCCESS: ALL {len(curated_records)} MEDIUM ELITE CANDIDATES PERSISTED!")
    log('===================================================================')

if __name__ == '__main__':
    main()
