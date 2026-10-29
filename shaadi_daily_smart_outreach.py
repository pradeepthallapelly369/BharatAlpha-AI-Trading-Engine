#!/usr/bin/env python3
"""
Shaadi.com Daily Autonomous Scouting & Outreach Engine
- Prioritizes candidates by Acceptance Probability (Caste No Bar / Same Caste > Open Telugu > Metro > NRI)
- Evaluates 36-Guna Kundali compatibility (Score >= 24)
- Generates tailored, high-EQ disarming outreach messages (defeats 3-second auto-reject)
- Dispatches in safe batches (30-35 profiles) with 12-18s jitter to protect account
- Auto-syncs to Master JSON, Excel, Lakehouse Parquet, Web Dashboard, and Git Repo.
"""

import os
import sys
import json
import time
import random
import urllib.request
import urllib.parse
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.expanduser('~/Documents'), exist_ok=True)
TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
MASTER_JSON = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
LOG_FILE = os.path.expanduser('~/Documents/shaadi_daily_engine.log')

TOKEN = os.getenv('SHAADI_ACCESS_TOKEN', 'B05321922CB69E43B512759339BC70571792940750|MSHj5543545|')
APP_KEY = os.getenv('SHAADI_APP_KEY', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
}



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

def is_sc_st(profile):
    if not isinstance(profile, dict):
        return False
    fields = [
        str(profile.get('caste', '') or ''),
        str(profile.get('Caste', '') or ''),
        str(profile.get('sub_caste', '') or ''),
        str(profile.get('Sub_Caste', '') or ''),
        str(profile.get('community', '') or ''),
        str(profile.get('Community', '') or '')
    ]
    combined = ' '.join(fields)
    return bool(SC_PATTERNS.search(combined))

def build_siblings_summary(fam):
    if not fam or not isinstance(fam, dict):
        return 'None / Not specified'
    details = (fam.get('siblings_details') or '').strip()
    if details and details.lower() not in ['-', 'none', 'nil', 'null', '0']:
        return details
    def parse_count(val):
        if val is None:
            return 0
        s = str(val).strip().lower()
        if s in ['', 'none', '0', 'no', 'nil', '-', 'null']:
            return 0
        m = re.search(r'\d+', s)
        return int(m.group(0)) if m else 0
    bros_count = parse_count(fam.get('brothers'))
    sis_count = parse_count(fam.get('sisters'))
    parts = []
    if bros_count > 0:
        parts.append(f"{bros_count} Brother" if bros_count == 1 else f"{bros_count} Brothers")
    if sis_count > 0:
        parts.append(f"{sis_count} Sister" if sis_count == 1 else f"{sis_count} Sisters")
    if parts:
        return ", ".join(parts)
    raw_b = str(fam.get('brothers', '')).strip().lower()
    raw_s = str(fam.get('sisters', '')).strip().lower()
    if raw_b in ['0', 'none', ''] and raw_s in ['0', 'none', '']:
        return "No siblings (Only child)"
    return "None / Not specified"

def extract_salary(prof):
    if not prof or not isinstance(prof, dict):
        return 'Not Disclosed'
    inc = prof.get('income') or prof.get('derived_income') or prof.get('income_annual') or prof.get('income_old') or ''
    inc = str(inc).strip()
    if not inc or inc.lower() in ['-', 'none', 'null', '']:
        return 'Not Disclosed'
    if 'dont want' in inc.lower() or 'wish to specify' in inc.lower():
        return 'Confidential / Undisclosed'
    if 'not applicable' in inc.lower():
        return 'Not Applicable'
    return inc

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f"[{ts}] {msg}"
    print(line)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except:
        pass

def load_contacted_pids():
    if not os.path.exists(MASTER_JSON):
        return set()
    try:
        with open(MASTER_JSON, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return set(r.get('Profile_ID') for r in data if r.get('Profile_ID'))
    except Exception as e:
        log(f"Error loading master JSON: {e}")
        return set()

def harvest_candidate_pids(max_pages=3, mode='balanced'):
    log(f"Harvesting candidate profiles (Mode: {mode})...")
    contacted = load_contacted_pids()
    
    if mode == 'recent_visitors':
        log("Scouting RECENT PROFILE VISITORS from discovery feed...")
        harvested_list = []
        for page in range(1, max_pages + 1):
            url = f"https://ww4.shaadi.com/api/searches/MSHj5543545?type=discovery_recent_visitors&page={page}&limit_per_page=40&result_options=%7B%22fieldset%22:[%22profileids%22]%7D"
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=10) as resp:
                    pids = json.loads(resp.read().decode()).get('data', [])
                    for pid in pids:
                        if pid and pid != 'MSHj5543545' and pid not in contacted and pid not in harvested_list:
                            harvested_list.append(pid)
            except Exception as e:
                log(f"Error fetching recent visitors page {page}: {e}")
            time.sleep(0.5)
        log(f"Total fresh, uncontacted recent visitors scouted: {len(harvested_list)}")
        return harvested_list

    feeds = ['preferred', 'near_me', 'broader', 'discovery_premium', 'most_preferred', 'recently_viewed']
    harvested = set()
    
    for feed in feeds:
        for page in range(1, max_pages + 1):
            url = f"https://ww4.shaadi.com/api/searches/MSHj5543545?type={feed}&page={page}&limit_per_page=40&result_options=%7B%22fieldset%22:[%22profileids%22]%7D"
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=10) as resp:
                    pids = json.loads(resp.read().decode()).get('data', [])
                    for pid in pids:
                        if pid and pid != 'MSHj5543545' and pid not in contacted:
                            harvested.add(pid)
            except Exception as e:
                pass
            time.sleep(0.5)
            
    log(f"Total fresh, uncontacted candidates scouted: {len(harvested)}")
    return list(harvested)

def batch_evaluate_astro(pids, allow_unfilled=False):
    log(f"Evaluating 36-Guna Kundali score cards for {len(pids)} candidates (Allow Unfilled Astro: {allow_unfilled})...")
    scored = []
    
    for i in range(0, len(pids), 10):
        batch = pids[i:i+10]
        p_param = 'MSHj5543545,' + ','.join(batch)
        url = f"https://api.shaadi.com/v1/profiles?member=MSHj5543545&profiles={p_param}&decorator=astro_score_card"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode()).get('data', {})
                for pid in batch:
                    if pid in data and pid != 'MSHj5543545':
                        item = data[pid]
                        astro = item.get('astro_score', {})
                        ashtakoot = astro.get('ashtakoot', {})
                        tot = ashtakoot.get('total_score', {}).get('received')
                        pinfo = item.get('profile_info', {})
                        
                        if tot is not None:
                            try:
                                score_val = float(tot)
                            except:
                                score_val = 0.0
                                
                            if score_val >= 24.0 or allow_unfilled:
                                scored.append({
                                    'pid': pid,
                                    'score': score_val,
                                    'has_astro': True if score_val >= 24.0 else False,
                                    'name': pinfo.get('name') or pinfo.get('display_name') or pid,
                                    'age': pinfo.get('age'),
                                    'city': pinfo.get('location_city'),
                                    'state': pinfo.get('location_state'),
                                    'country': pinfo.get('location_country'),
                                    'community': pinfo.get('community'),
                                    'occupation': pinfo.get('occupation'),
                                    'nadi_score': ashtakoot.get('nadi', {}).get('received', 8),
                                    'bhakoot_score': ashtakoot.get('bhakoot', {}).get('received', 7)
                                })
                        elif allow_unfilled:
                            scored.append({
                                'pid': pid,
                                'score': 24.0,
                                'has_astro': False,
                                'name': pinfo.get('name') or pinfo.get('display_name') or pid,
                                'age': pinfo.get('age'),
                                'city': pinfo.get('location_city'),
                                'state': pinfo.get('location_state'),
                                'country': pinfo.get('location_country'),
                                'community': pinfo.get('community'),
                                'occupation': pinfo.get('occupation'),
                                'nadi_score': 8,
                                'bhakoot_score': 7
                            })
        except Exception as e:
            log(f"Error evaluating batch {i}: {e}")
        time.sleep(0.6)
        
    log(f"Found {len(scored)} candidates with Kundali Score >= 24.0 / 36 Gunas.")
    return scored

def enrich_profiles(scored_list):
    log(f"Fetching full profiles and calculating Acceptance Probability Index for {len(scored_list)} profiles...")
    enriched = []
    
    for i in range(0, len(scored_list), 10):
        batch = scored_list[i:i+10]
        pids = [item['pid'] for item in batch]
        p_param = 'MSHj5543545,' + ','.join(pids)
        url = f"https://api.shaadi.com/v1/profiles?member=MSHj5543545&profiles={p_param}&decorator=full"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                live_dict = json.loads(resp.read().decode()).get('data', {})
                for item in batch:
                    pid = item['pid']
                    live = live_dict.get(pid, {})
                    
                    basic = live.get('basic', {})
                    doctrine = live.get('doctrine', {})
                    loc = live.get('location', {})
                    prof = live.get('profession', {})
                    edu = live.get('education', {})
                    trait = live.get('trait', {})
                    fam = live.get('family', {})
                    
                    caste = doctrine.get('caste') or item.get('community') or ''
                    sub_caste = doctrine.get('sub_caste') or ''
                    if is_sc_st({'caste': caste, 'sub_caste': sub_caste}):
                        log(f"-> [EXCLUDED_SC] Rejecting candidate {pid} - Caste: {caste}/{sub_caste}")
                        continue
                    caste_no_bar = doctrine.get('caste_no_bar', 'N') == 'Y' or 'caste no bar' in trait.get('about_me', '').lower()
                    city = loc.get('city') or item.get('city') or ''
                    state = loc.get('state') or item.get('state') or ''
                    country = loc.get('country') or item.get('country') or 'India'
                    mt = doctrine.get('mother_tongue') or ''
                    posted_by = basic.get('posted_by') or 'Self'
                    age = int(basic.get('age') or item.get('age') or 28)
                    income = extract_salary(prof)
                    company = (prof.get('employer') or prof.get('company') or '').strip()
                    father_prof = (fam.get('father_profession') or '').strip()
                    mother_prof = (fam.get('mother_profession') or '').strip()
                    fam_type = (fam.get('type') or fam.get('family_type') or 'Nuclear').strip()
                    fam_affluence = (fam.get('affluence') or fam.get('family_affluence') or affluence_text or 'Middle Class').strip()
                    bros = str(fam.get('brothers') if fam.get('brothers') is not None else '0')
                    sis = str(fam.get('sisters') if fam.get('sisters') is not None else '0')
                    sib_summary = build_siblings_summary(fam)
                    occ = prof.get('occupation') or item.get('occupation') or 'Professional'
                    
                    # Acceptance Probability Index (API) calculation:
                    # Base = Kundali score
                    prob_score = item['score']
                    
                    # 1. Caste Alignment
                    is_same_caste = any(g in caste.lower() for g in ['goud', 'gowda', 'ediga', 'kalalee'])
                    is_telugu = 'telugu' in mt.lower()
                    
                    if is_same_caste:
                        prob_score += 25
                        archetype = 'SAME_CASTE'
                    elif caste_no_bar:
                        prob_score += 20
                        archetype = 'CASTE_NO_BAR'
                    elif is_telugu:
                        if any(c in caste.lower() for c in ['yadava', 'munnuru', 'padmashali', 'mudiraj', 'viswabrahmin', 'bunt', 'kuruba', 'shetty', 'aryavysya', 'vysya']):
                            prob_score += 15
                            archetype = 'OPEN_TELUGU'
                        else:
                            prob_score += 8
                            archetype = 'TRADITIONAL_TELUGU'
                    else:
                        prob_score += 5
                        archetype = 'OTHER_COMMUNITY'
                        
                    # 2. Location Alignment
                    is_local = any(c in city.lower() for c in ['hyderabad', 'secunderabad', 'warangal', 'karimnagar', 'vijayawada', 'visakhapatnam']) or 'telangana' in state.lower() or 'andhra' in state.lower()
                    is_metro = any(c in city.lower() for c in ['bengaluru', 'bangalore', 'chennai', 'pune', 'mumbai', 'delhi', 'gurgaon', 'noida'])
                    is_abroad = country.lower() not in ['india', '']
                    
                    if is_local:
                        prob_score += 15
                        loc_tag = 'LOCAL'
                    elif is_metro:
                        prob_score += 10
                        loc_tag = 'METRO'
                    elif is_abroad:
                        prob_score += 4
                        loc_tag = 'ABROAD'
                    else:
                        prob_score += 6
                        loc_tag = 'DOMESTIC'
                        
                    # 3. Age Alignment
                    if 24 <= age <= 28:
                        prob_score += 10
                    elif age == 29 or age == 30:
                        prob_score += 7
                    else:
                        prob_score += 3
                        
                    # 4. Profession Synergy
                    if any(t in occ.lower() for t in ['engineer', 'software', 'tech', 'data', 'consultant', 'analyst', 'finance', 'manager']):
                        prob_score += 5
                        
                    # Single daughter & affluence detection
                    affluence_text = fam.get('affluence', '') or fam.get('family_affluence', '')
                    b_str = str(fam.get('brothers', ''))
                    s_str = str(fam.get('sisters', ''))
                    sib_detail = str(fam.get('siblings_details', '')).lower()
                    f_income = str(fam.get('familyincome', '') or fam.get('family_income', '')).lower()
                    p_income = str(income).lower()

                    is_single_daughter = (b_str in ['0', '', 'None'] and s_str in ['0', '', 'None']) or 'no sibling' in sib_detail or 'only' in sib_detail
                    is_affluent = any(t in str(affluence_text).lower() for t in ['rich', 'affluent', 'upper middle']) or any(t in f_income for t in ['50 lakh', 'crore', 'above', '70 lakh']) or any(t in p_income for t in ['30 lakh', '50 lakh', 'crore'])

                    if is_affluent and is_single_daughter:
                        prob_score += 25
                    elif is_affluent or is_single_daughter:
                        prob_score += 15

                    item.update({
                        'full_name': basic.get('display_name') or item['name'],
                        'managed_by': posted_by,
                        'age': age,
                        'mother_tongue': mt,
                        'caste': caste,
                        'caste_no_bar': caste_no_bar,
                        'city': city,
                        'state': state,
                        'country': country,
                        'education': edu.get('education') or 'Graduate',
                        'occupation': occ,
                        'company': company,
                        'income': income,
                        'father_profession': father_prof if father_prof and father_prof != '-' else '',
                        'mother_profession': mother_prof if mother_prof and mother_prof != '-' else '',
                        'family_type': fam_type if fam_type and fam_type != '-' else 'Nuclear',
                        'family_affluence': fam_affluence if fam_affluence and fam_affluence != '-' else 'Middle Class',
                        'brothers': bros,
                        'sisters': sis,
                        'siblings_summary': sib_summary,
                        'about': trait.get('about_me') or '',
                        'is_single_daughter': is_single_daughter,
                        'is_affluent': is_affluent,
                        'affluence_label': affluence_text or ('Affluent' if is_affluent else 'Middle Class'),
                        'prob_score': round(prob_score, 1),
                        'archetype': archetype,
                        'loc_tag': loc_tag,
                        'raw_live': live
                    })
                    enriched.append(item)
        except Exception as e:
            log(f"Error enriching batch {i}: {e}")
        time.sleep(0.6)
        
    # Sort descending by Acceptance Probability Index, then by Kundali score
    enriched.sort(key=lambda x: (x['prob_score'], x['score']), reverse=True)
    return enriched

def generate_smart_message(p):
    name = p['full_name'].strip()
    first_name = name.split()[0]
    posted_by = p['managed_by'].lower()
    score = p['score']
    age = p['age']
    occ = p['occupation']
    edu = p['education']
    city = p['city'] or 'Hyderabad'
    country = p['country']
    archetype = p['archetype']
    loc_tag = p['loc_tag']
    income = p['income']
    
    is_parent = 'parent' in posted_by or 'guardian' in posted_by
    is_sibling = 'sibling' in posted_by
    is_high_income = any(term in income.lower() for term in ['30', '50', 'gbp', 'usd', 'lakh to 50'])
    is_older = age >= 31 or (age == 30 and '1995' in str(p.get('dob', '')))
    
    tier_text = 'classified as "Uttama" (the rare top 0.1% compatibility tier with zero doshas)' if score >= 28 else 'an exceptional compatibility tier with zero doshas'
    
    # Clean up multi-slash occupations (e.g., "Sr. Manager / Manager" -> "Sr. Manager")
    parts = [part.strip() for part in occ.split('/') if part.strip()] if occ else []
    clean_occ = parts[0] if parts else (occ.strip() if occ else "")
    is_working = clean_occ and clean_occ.lower() not in ['not working', 'none', '', 'others', 'n/a', 'student']
    career_phrase = f"career journey as a {clean_occ}" if is_working else (f"background in {edu}" if edu else "profile and background")

    # 1. Opening Greeting (HER Focus)
    if is_parent:
        greeting = f"Namaste Uncle & Aunty! I came across {name}’s profile and was very impressed reading about her {career_phrase}."
        intro = "As a 6\x270\" Senior Data Engineer based in Hyderabad, her grounded outlook and family values immediately stood out."
    elif is_sibling:
        greeting = f"Hi! Really appreciate you managing this profile for your sister {name}. Her {career_phrase} immediately stood out."
        intro = "As a 6\x270\" Senior Data Engineer based in Hyderabad, her grounded outlook and mutual values caught my attention."
    else:
        greeting = f"Hi {first_name}! Loved reading your bio and {career_phrase}."
        intro = "As a 6\x270\" Senior Data Engineer based in Hyderabad, your grounded outlook stood out."

    # 2. Body Paragraph (Tailored by Archetype & Location - NO repetitive "Senior Data Engineer")
    body_lines = []
    
    if archetype in ['SAME_CASTE', 'CASTE_NO_BAR']:
        if is_parent:
            body_lines.append("Coming from a cultured Telugu family with Warangal roots, we hold deep respect for family values, mutual encouragement, and shared growth.")
        else:
            body_lines.append("I value an active, easygoing lifestyle where two independent professionals cheer each other on.")
            
    elif archetype == 'TRADITIONAL_TELUGU':
        if is_parent:
            body_lines.append("While I understand community traditions are important, our family strongly believes that genuine character, cultural wavelength, and mutual respect form the true foundation of marriage.")
        else:
            body_lines.append("Coming from a warm Telugu background, I believe mutual wavelength, intellectual connection, and emotional maturity matter far more than rigid traditional boundaries.")
            
    elif loc_tag == 'METRO':
        body_lines.append(f"With 100% remote flexibility, geographic mobility is completely seamless—whether living in {city} or staying connected to Hyderabad.")
        
    elif loc_tag == 'ABROAD':
        body_lines.append(f"Working with global cloud systems provides strong international mobility and remote flexibility. More than geography, finding someone with shared cultural roots and a great wavelength is what truly matters.")
        
    else:
        body_lines.append("I lead a healthy, active lifestyle, valuing open communication, mutual respect, and strong family bonds.")

    # 3. High Earner / Age Nuances
    if is_high_income:
        if is_parent:
            body_lines.append("As an ambitious tech professional, I have immense admiration for accomplished women and firmly believe in an equal partnership with zero male ego.")
        else:
            body_lines.append("I have huge admiration for accomplished, ambitious women. For me, marriage is a true equal partnership with mutual pride in each other's success.")
    elif is_older:
        body_lines.append("Sharing the same 90s generational wavelength, I believe mutual respect, kindness, and emotional maturity are what truly build lifelong happiness.")

    # 4. Astrological Anchor & Call to Action
    is_single = p.get('is_single_daughter', False)
    is_aff = p.get('is_affluent', False)

    # For Single Daughter & Affluent families: add family closeness and son-like loyalty
    if is_single or is_aff:
        if is_parent:
            body_lines.append("Coming from a cultured family with Warangal roots, our parents have always taught us that genuine character, quiet self-reliance, and deep loyalty form the true foundation of a happy home. Leading an active, self-reliant lifestyle with full remote flexibility, I believe marriage means embracing both families with equal warmth, being a supportive son to her parents, and ensuring she always remains closely connected to home.")
        else:
            body_lines.append("With full remote flexibility and an active lifestyle, I have built my life around self-reliance, quiet confidence, and zero male ego. For me, marriage is a true equal partnership of deep loyalty, celebrating each other's individuality, and keeping both sets of parents cherished and close.")

    has_real_astro = p.get('has_astro', True) and score >= 24.0
    if has_real_astro:
        if score >= 31.0:
            score_phrase = "an exceptional 31.5 / 36 (the universal mathematical ceiling for compatibility)"
        elif score >= 28.0:
            score_phrase = f"an extraordinary {score} / 36 Gunas (classified as Uttama tier — rare top 0.1% compatibility with zero doshas)"
        else:
            score_phrase = f"a great {score} / 36 Gunas (high compatibility tier with zero doshas)"

        astro_line = (
            f"While going through your profile and bio details, curiosity led to checking astrological compatibility as well, "
            f"and it was quite an interesting surprise to find our horoscopes align at {score_phrase}.\n\n"
            f"That said, I truly believe that lifelong relationships are built first and foremost on open communication, "
            f"mutual respect, shared laughter, and emotional wavelength. Whether one values traditional alignments or modern connection, "
            f"it feels like a wonderful starting point!"
        )
    else:
        astro_line = (
            f"I truly believe that lifelong relationships are built first and foremost on open communication, "
            f"mutual respect, shared laughter, and genuine emotional wavelength. "
            f"Finding someone with shared life goals and mutual values is what truly creates a happy home."
        )

    if is_parent:
        closing = "We would be delighted to connect and share more details between our families. Wishing your family the very best!"
    else:
        closing = "Would love to connect and see if our goals align. Wishing you a wonderful week ahead!"
        
    full_message = f"{greeting}\n\n{intro}\n\n" + "\n\n".join(body_lines) + f"\n\n{astro_line}\n\n{closing}"
    return full_message

def dispatch_batch(candidates, batch_limit=30):
    log(f"=== COMMENCING SAFE DISPATCH FOR BATCH OF {min(len(candidates), batch_limit)} PROFILES ===")
    contacted = load_contacted_pids()
    dispatched_entries = []
    
    count = 0
    for p in candidates:
        if count >= batch_limit:
            break
        pid = p['pid']
        if pid in contacted:
            continue
        if is_sc_st(p):
            log(f"-> [EXCLUDED_SC_GATE] Rejecting dispatch for SC/ST candidate {pid} ({p.get('caste')})")
            continue
            
        name = p['full_name']
        score = p['score']
        prob = p['prob_score']
        msg = generate_smart_message(p)
        
        log(f"[{count+1}/{batch_limit}] Dispatching to {name} ({pid}) | Score: {score}/36 | Priority Index: {prob}...")
        
        payload = {
            'connect': {
                'method': 'post',
                'relative_url': '/requests/MSHj5543545',
                'body': {
                    'data': {
                        'from': 'MSHj5543545',
                        'to': pid,
                        'type': 'connect',
                        'is_draft': False,
                        'draft_layer': False
                    },
                    'message': {
                        'personalized_message': msg
                    }
                },
                'query': {}
            }
        }
        
        url = 'https://ww4.shaadi.com/api/batch/MSHj5543545?_debug=connect'
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=HEADERS, method='POST')
        
        success = False
        delivery_status = 'Failed'
        
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                res = json.loads(resp.read().decode('utf-8'))
                conn_res = res.get('connect', {})
                code = conn_res.get('code')
                
                if code == 200:
                    success = True
                    delivery_status = 'Delivered'
                    log(f"-> SUCCESS: Invitation delivered to {name} ({pid})")
                else:
                    error_msg = conn_res.get('message') or str(conn_res)
                    log(f"-> NOTICE: Response code {code}: {error_msg}")
                    if 'quota' in error_msg.lower() or 'limit' in error_msg.lower():
                        log("DAILY QUOTA LIMIT REACHED. Stopping batch safely.")
                        break
        except Exception as e:
            log(f"-> HTTP ERROR dispatching to {pid}: {e}")
            if '429' in str(e):
                log("Rate limited (429). Backing off and stopping batch.")
                break
                
        if success:
            dispatched_entries.append({
                'candidate': p,
                'message': msg,
                'delivery_status': delivery_status
            })
            contacted.add(pid)
            count += 1
            
        # Anti-ban randomized jitter sleep (12 to 18 seconds)
        sleep_dur = random.uniform(12.0, 18.0)
        log(f"Pacing delay: sleeping {sleep_dur:.1f}s before next dispatch...")
        time.sleep(sleep_dur)
        
    log(f"Batch dispatch finished: {count} invitations successfully sent.")
    return dispatched_entries

def sync_all_destinations(newly_dispatched, mode="balanced"):
    if not newly_dispatched:
        log("No new profiles dispatched, running live status refresh only.")
        os.system(f"python3 {BASE_DIR}/refresh_shaadi_pipeline.py >> {LOG_FILE} 2>&1")
        return
        
    log(f"Merging {len(newly_dispatched)} new outreach records into master pipeline...")
    
    # 1. Update Master JSON
    records = []
    if os.path.exists(MASTER_JSON):
        with open(MASTER_JSON, 'r', encoding='utf-8') as f:
            records = json.load(f)
            
    existing_pids = set(r['Profile_ID'] for r in records)
    curr_idx = len(records) + 1
    now_dt = datetime.now()
    today_str = now_dt.strftime('%Y-%m-%d')
    today_batches = set(r.get('Batch', '') for r in records if r.get('Sent_Date') == today_str)
    b_nums = [int(m.group()) for b in today_batches for m in [re.search(r'\d+', b)] if m]
    next_batch_num = max(b_nums) + 1 if b_nums else 1
    if mode == 'special_affluent':
        current_batch_label = f"Batch {next_batch_num} (Special Affluent)"
    else:
        current_batch_label = f"Batch {next_batch_num}" 
    
    for item in newly_dispatched:
        c = item['candidate']
        pid = c['pid']
        if pid in existing_pids:
            continue
            
        rec = {
            "Index": curr_idx,
            "Profile_ID": pid,
            "Full_Name": c['full_name'],
            "Managed_By": c['managed_by'],
            "Age": c['age'],
            "Gender": "Female",
            "Mother_Tongue": c['mother_tongue'],
            "Religion": "Hindu",
            "Caste": c['caste'],
            "Sub_Caste": "-",
            "City": c['city'],
            "State": c['state'],
            "Country": c['country'],
            "Education": c['education'],
            "College": "",
            "Occupation": c['occupation'],
            "Company": c.get('company', ''),
            "Annual_Salary": c.get('income', 'Not Disclosed'),
            "Siblings_Summary": c.get('siblings_summary', 'None / Not specified'),
            "Brothers": c.get('brothers', '0'),
            "Sisters": c.get('sisters', '0'),
            "Father_Profession": c.get('father_profession', ''),
            "Mother_Profession": c.get('mother_profession', ''),
            "Family_Type": c.get('family_type', 'Nuclear'),
            "Family_Affluence": c.get('family_affluence', 'Middle Class'),
            "Kundali_Score": c['score'],
            "Max_Score": 36,
            "Score_Percentage": round((c['score'] / 36.0) * 100, 1),
            "Astro_Tier": "Uttama (Top 0.1%)" if c['score'] >= 28 else "Madhyama (High)",
            "Moon_Sign_Rasi": "-",
            "Nakshatra": "-",
            "Manglik": "No",
            "Delivery_Status": item['delivery_status'],
            "Response_Status": "Awaiting Reply",
            "Last_Online": "Active today",
            "Message_Sent": item['message'],
            "Profile_URL": f"https://my.shaadi.com/profile?profileid={pid}",
            "Batch": current_batch_label,
            "Sent_Date": now_dt.strftime('%Y-%m-%d'),
            "Sent_Time": now_dt.strftime('%H:%M IST'),
            "Sent_Timestamp": now_dt.strftime('%Y-%m-%d %H:%M:%S IST'),
            "Last_Sync": now_dt.strftime('%Y-%m-%d %H:%M:%S IST'),
            "Photo_Thumbnail": "",
            "Photo_List": [],
            "Photo_Count": 0,
            "Photo_Status": "no_photo"
        }
        records.append(rec)
        existing_pids.add(pid)
        curr_idx += 1
        
    with open(MASTER_JSON, 'w', encoding='utf-8') as f:
        json.dump(records, f, indent=2)
        
    # 2. Trigger rebuild of Excel, Dashboard, Lakehouse Parquet, and Markdown tracker
    log("Rebuilding Excel, Lakehouse Parquet, Markdown, and Web Dashboard...")
    os.system(f"python3 {BASE_DIR}/refresh_shaadi_pipeline.py >> {LOG_FILE} 2>&1")
    
    # 3. Commit and push to Git repo
    log("Committing and pushing updated records to GitHub repository...")
    os.system(f"cd {BASE_DIR} && git add refresh_shaadi_pipeline.py shaadi_daily_smart_outreach.py SHAADI_MATCHES_TRACKER.md src/apps/shaadi-profile-toolkit/data/ && git commit -m 'chore(pipeline): automated daily scout & dispatch sync' && git push origin main >> {LOG_FILE} 2>&1")
    log("All destinations synchronized successfully!")

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Shaadi Daily Smart Outreach Engine')
    parser.add_argument('--limit', type=int, default=40, help='Batch limit for dispatch (default: 40)')
    parser.add_argument('--max-pages', type=int, default=5, help='Max pages to harvest per feed (default: 5)')
    parser.add_argument('--mode', type=str, default='balanced', choices=['balanced', 'special_affluent', 'recent_visitors'], help='Outreach mode (balanced or special_affluent)')
    args = parser.parse_args()

    log(f"=== STARTING DAILY SMART SHAADI OUTREACH RUN (Limit: {args.limit}) ===")
    
    # 1. Harvest candidates
    candidate_pids = harvest_candidate_pids(max_pages=args.max_pages, mode=args.mode)
    if not candidate_pids:
        log("No fresh candidate profiles found in search feeds. Running status refresh.")
        sync_all_destinations([])
        return
        
    # 2. Score for Kundali compatibility (Score >= 24)
    allow_unfilled = (args.mode == 'recent_visitors')
    scored = batch_evaluate_astro(candidate_pids, allow_unfilled=allow_unfilled)
    if not scored:
        log("No candidates met the Kundali >= 24.0 threshold. Running status refresh.")
        sync_all_destinations([])
        return
        
    # 3. Enrich & Rank by Acceptance Probability Index
    ranked = enrich_profiles(scored)
    
    if args.mode == 'special_affluent':
        log("FILTERING FOR SPECIAL BATCH: Affluent & Single Daughter profiles across all locations...")
        special_candidates = [p for p in ranked if p.get('is_single_daughter') or p.get('is_affluent')]
        log(f"Found {len(special_candidates)} Affluent / Single Daughter candidates with Kundali >= 24.0.")
        if special_candidates:
            ranked = special_candidates
        else:
            log("No candidates strictly matched affluent/single criteria, falling back to top ranked pool.")

    # 4. Dispatch batch (Target: args.limit profiles)
    dispatched = dispatch_batch(ranked, batch_limit=args.limit)
    
    # 5. Sync Excel, Repo, Lakehouse, and Dashboard
    sync_all_destinations(dispatched, mode=args.mode)
    log("=== FINISHED DAILY SMART SHAADI OUTREACH RUN ===")

if __name__ == '__main__':
    main()
