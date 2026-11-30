#!/usr/bin/env python3
"""
NRI Batch 4 (Top 200) Live Harvest & High-EQ Curation Engine
- Harvests LIVE NRI profiles directly via Shaadi's refined countryofresidence search API
  across reverse, broader_preferred, preferred, most_preferred, and discovery feeds.
- Strictly excludes all 600 prior NRI Batch 1-3 PIDs + all master/CRM/WhatsApp contacted PIDs.
- Strictly verifies live account status (Active, not hidden) and live connectability
  (not_contacted or member_filtered, never declined/blocked/contacted).
- Prioritizes Primary-Inbox (not_contacted) matches + Goud/Telugu cultural affinity + Online recency.
- Enforces STRICT NO SC/ST Exclusion Gate (honoring whitelist DSHr9888940) & Thallapelly clan gate.
- Generates hyper-personalized High-EQ notes with STRICT NO "NAMASTE"/"NAMASTHE" assertion
  and graceful handling of masked SH* profile names.
"""

import os
import sys
import json
import time
import re
import urllib.request
import urllib.error
from permanent_outreach_shield import get_all_excluded_pids, is_blacklisted
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOG_DIR = os.path.join(TOOLKIT_DIR, 'logs')
MAIN_DATA_DIR = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

OUTPUT_FILE = os.path.join(DATA_DIR, 'nri_batch4_200_curated.json')
LOG_FILE = os.path.join(LOG_DIR, 'harvest_nri_batch4_200.log')
MEMBER_ID = 'MSHj5543545'
WHITELIST_PIDS = {'DSHr9888940'}

NRI_COUNTRIES = [
    'USA', 'Canada', 'United Kingdom', 'Australia', 'United Arab Emirates',
    'Germany', 'Ireland', 'Singapore', 'New Zealand', 'Netherlands',
    'France', 'Switzerland', 'Sweden', 'Malaysia', 'Qatar', 'Kuwait',
    'Oman', 'Saudi Arabia', 'Bahrain', 'Japan', 'Norway', 'Denmark',
    'Belgium', 'Austria', 'Luxembourg', 'Finland', 'Italy', 'Spain',
    'Poland', 'Hong Kong SAR', 'South Africa'
]

SC_PATTERNS = re.compile(
    r'\b(?:'
    r'sc|st|scheduled\s*caste|scheduled\s*tribe|'
    r'madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|'
    r'meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|'
    r'bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|'
    r'namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|'
    r'kori|pulayan|kurumans|naikda|'
    r'meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|'
    r'lambada|banjara|sugali|yerukula|yanadi|chenchu|koya'
    r')\b',
    re.IGNORECASE
)

THALLA_PATTERN = re.compile(
    r'\b(?:thallapell[yi]|thallapall[yi]|tallapell[yi]|tallapall[yi]|talapall[yi]|thallapal[yi]|thallapalle|tallapalle)\b',
    re.IGNORECASE
)

ROLE_KEYWORDS = {
    'developer', 'programmer', 'engineer', 'doctor', 'officer', 'executive',
    'manager', 'specialist', 'analyst', 'architect', 'consultant', 'designer',
    'scientist', 'professional', 'candidate', 'member', 'profile', 'user',
    'accountant', 'professor', 'lead', 'working', 'not', 'lawyer', 'advocate',
    'dentist', 'admin', 'supervisor', 'graduate', 'student'
}


def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:
        pass


def load_session():
    candidates = [
        os.path.join(DATA_DIR, 'shaadi_session.json'),
        os.path.join(MAIN_DATA_DIR, 'shaadi_session.json')
    ]
    best = None
    best_ts = ""
    for path in candidates:
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    s = json.load(f)
                if s.get('access_token') and s.get('updated_at', '') >= best_ts:
                    best = s
                    best_ts = s.get('updated_at', '')
            except Exception:
                pass
    if not best:
        raise RuntimeError("No valid shaadi_session.json found")
    return best['access_token'], best.get('app_key', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')


TOKEN, APP_KEY = load_session()


def get_headers():
    return {
        'Accept': 'application/json, text/plain, */*',
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': TOKEN,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
    }


def api_json(url, payload=None, method='GET', timeout=15):
    data = json.dumps(payload).encode('utf-8') if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=get_headers(), method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode('utf-8'))


def load_excluded_pids():
    """Load every previously contacted, curated, or accepted PID across all batches and trackers."""
    excluded = set()
    files_to_scan = [
        'nri_top200_curated.json', 'dispatch_nri_top200_state.json',
        'nri_batch2_200_curated.json', 'dispatch_nri_batch2_200_state.json',
        'nri_batch3_200_curated.json', 'dispatch_nri_batch3_200_state.json',
        'shaadi_outreach_master.json', 'goud_matrimony_master.json',
        'inbox_accepted_live_dump.json', 'shaadi_before_batch_manual.json',
        'matrimony_crm_leads.json', 'viewers_connect_dispatched.json',
        'midnight_connects_dispatched.json', 'goud_205_dispatched.json',
        'personalized_chat_dispatched.json', 'shaadi_phone_directory.json',
        'whatsapp_dispatched.json', 'telangana_cnb_648_curated.json',
        'goud_search_205_curated.json'
    ]
    for base_dir in {DATA_DIR, MAIN_DATA_DIR}:
        for fname in files_to_scan:
            fpath = os.path.join(base_dir, fname)
            if not os.path.exists(fpath):
                continue
            try:
                with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    if isinstance(data.get('dispatched'), dict):
                        excluded.update(data['dispatched'].keys())
                    elif isinstance(data.get('dispatched'), list):
                        for item in data['dispatched']:
                            if isinstance(item, str):
                                excluded.add(item)
                            elif isinstance(item, dict):
                                pid = item.get('Profile_ID') or item.get('profile_id') or item.get('pid')
                                if pid:
                                    excluded.add(pid)
                    if isinstance(data.get('candidates'), list):
                        for item in data['candidates']:
                            if isinstance(item, dict):
                                pid = item.get('Profile_ID') or item.get('profile_id') or item.get('pid')
                                if pid:
                                    excluded.add(pid)
                    for k, v in data.items():
                        if isinstance(k, str) and 'SH' in k.upper():
                            excluded.add(k)
                        if isinstance(v, dict):
                            pid = v.get('Profile_ID') or v.get('profile_id') or v.get('pid') or v.get('PID')
                            if pid:
                                excluded.add(pid)
                elif isinstance(data, list):
                    for item in data:
                        if isinstance(item, str) and 'SH' in item.upper():
                            excluded.add(item)
                        elif isinstance(item, dict):
                            pid = (
                                item.get('Profile_ID') or item.get('profile_id') or
                                item.get('pid') or item.get('PID') or
                                item.get('account', {}).get('memberlogin') or
                                item.get('connect', {}).get('to')
                            )
                            if pid:
                                excluded.add(pid)
            except Exception:
                pass
    # Merge full Permanent Exclusion Registry & Blacklist
    excluded.update(get_all_excluded_pids())
    excluded.discard(MEMBER_ID)
    return excluded


def is_sc_st(pid, caste, sub_caste, name="", about_me=""):
    if pid in WHITELIST_PIDS:
        return False
    combined = f"{caste or ''} {sub_caste or ''} {name or ''} {about_me or ''}"
    return bool(SC_PATTERNS.search(combined))


def is_thallapelly_clan(name, about_me):
    combined = f"{name or ''} {about_me or ''}"
    return bool(THALLA_PATTERN.search(combined))


def clean_first_name(raw_name):
    if not raw_name:
        return ''
    s = re.sub(r'\(.*?\)', '', str(raw_name)).strip()
    if not s or any(ch.isdigit() for ch in s):
        return ''
    if re.match(r'^[a-z0-9]*SH[a-z0-9]+$', s, re.IGNORECASE):
        return ''
    words = s.split()
    if words and words[0].lower().rstrip('.') in ['dr', 'er', 'prof', 'ms', 'mrs', 'miss']:
        words = words[1:]
    if not words or any(w.lower() in ROLE_KEYWORDS for w in words):
        return ''
    first = words[0].strip('.,- ')
    if len(first) < 2 or first.lower() in ROLE_KEYWORDS:
        return ''
    return first.capitalize()


def clean_occupation(occ):
    if not occ:
        return ''
    occ = re.sub(r'\(.*?\)', '', occ).strip()
    if any(k in occ.lower() for k in ['not working', 'non working', 'unemployed', 'homemaker', 'seeking job', 'looking for job', 'none', 'null', 'others', 'other']):
        return ''
    if 'Software Developer / Programmer' in occ:
        return 'Software Developer'
    if 'Sr. Manager / Manager' in occ:
        return 'Senior Manager'
    if 'Consultant / Supervisor / Team Leads' in occ:
        return 'Management Consultant'
    if 'Mechanical / Production Engineer' in occ:
        return 'Mechanical Engineer'
    if 'Software Professional' in occ:
        return 'Software Engineer'
    if ' / ' in occ:
        occ = occ.split(' / ')[0].strip()
    return occ


def clean_college(col):
    if not col:
        return ''
    col = col.replace('null', '').replace('None', '').strip()
    if '|' in col:
        parts = [p.strip() for p in col.split('|') if p.strip()]
        col = parts[0] if parts else ''
    return re.sub(r'\s+', ' ', col).strip()


def a_or_an(word):
    if not word:
        return 'a'
    return 'an' if word[0].lower() in 'aeiou' else 'a'


def extract_bio_theme(about_text, is_self=True):
    if not about_text:
        return None
    t = about_text.lower()
    pronoun = "your" if is_self else "her"
    if any(k in t for k in ['optimistic', 'cheerful', 'positive', 'joyful', 'bubbly']):
        return f"{pronoun} optimistic and cheerful spirit that reflects so warmly"
    if any(k in t for k in ['ambitious', 'driven', 'career-oriented', 'passionate about work', 'goals']):
        return f"{pronoun} drive, career dedication, and clear sense of purpose"
    if any(k in t for k in ['simple', 'grounded', 'down to earth', 'humble', 'values']):
        return f"{pronoun} grounded, down-to-earth nature and respect for core values"
    if any(k in t for k in ['traditional', 'family values', 'culture', 'close-knit', 'respectful']):
        return f"{pronoun} deep appreciation for family traditions, culture, and mutual harmony"
    if any(k in t for k in ['music', 'classical', 'singing', 'dance', 'kathak', 'bharatanatyam', 'devotional']):
        return f"{pronoun} creative sensibilities and artistic warmth"
    if any(k in t for k in ['travel', 'explore', 'wanderlust', 'adventure', 'mountains', 'beaches', 'nature']):
        return f"{pronoun} genuine curiosity for travel, new cultures, and exploring the outdoors"
    if any(k in t for k in ['reading', 'books', 'literature', 'learning', 'curious']):
        return f"{pronoun} intellectual curiosity, thoughtful depth, and love for learning"
    if any(k in t for k in ['fitness', 'yoga', 'running', 'gym', 'health', 'badminton', 'sports', 'hiking']):
        return f"{pronoun} active, disciplined, and wellness-focused lifestyle"
    if any(k in t for k in ['empathy', 'kind', 'caring', 'compassionate', 'warm', 'family-oriented']):
        return f"{pronoun} warmth, empathy, and genuine kindness"
    return None


def extract_career_hook(occ, comp, edu, is_self=True):
    combo = f"{occ} {comp} {edu}".lower()
    subj = "Your" if is_self else "Her"
    has = lambda pat: bool(re.search(pat, combo))
    if has(r'\b(doctor|physician|surgeon|mbbs|md|dentist|bds|pediatrician|radiologist|pharma|pharmacist|nurse|medical|clinical|healthcare)\b'):
        return "The compassion and dedication demanded by healthcare is something I hold in the highest personal regard."
    if has(r'\b(human resources|hr|people operations|talent acquisition|recruiter)\b'):
        return "Working closely with people, organizational culture, and empathy in HR is something I genuinely admire."
    if has(r'\b(lawyer|advocate|legal|law|llb|llm|judiciary|attorney)\b'):
        return "Building a legal career demands sharp clarity and integrity—qualities I deeply admire."
    if has(r'\b(ca|chartered accountant|finance|banking|investment|audit|tax|financial analyst|cpa|actuary)\b'):
        return "Mastering financial strategy takes immense discipline and precision, which genuinely stood out."
    if has(r'\b(ux|ui|designer|product designer|creative|architect)\b'):
        return "Working at the intersection of empathy, design craft, and problem-solving is something I truly appreciate."
    if has(r'\b(founder|entrepreneur|director|business owner|cxo)\b'):
        return "Leading initiatives with bold vision and independence is something I deeply respect."
    if has(r'\b(professor|scientist|researcher|academic|faculty|phd|research scholar)\b'):
        return "A commitment to academic inquiry and research rigor is something I deeply value."
    if has(r'\b(teacher|educator|lecturer)\b'):
        return "Shaping minds through teaching takes patience and warmth that I deeply respect."
    if has(r'\b(not working|non working|homemaker|seeking job)\b'):
        return "A strong foundation in education and cultured family values is something I hold in high regard."
    if has(r'\b(software|developer|engineer|engineering|data scientist|data analyst|data engineer|cloud|ai|devops|product manager|programmer|it)\b'):
        return "Coming from a tech architecture background myself, I truly respect the dedication engineering demands."
    return f"{subj} focused career path abroad stood out—and my 100% remote role gives complete international mobility."


def build_high_eq_bubbles(cand, is_followup=False):
    raw_name = cand.get('Name') or cand.get('First_Name') or ''
    first_name = clean_first_name(raw_name) or clean_first_name(cand.get('First_Name')) or ''
    mb = str(cand.get('Managed_By') or 'Self').lower()
    about = cand.get('About_Me') or ''
    occ = cand.get('Occupation') or ''
    comp = cand.get('Employer') or ''
    edu = cand.get('Education') or ''
    college = cand.get('College') or ''
    city = cand.get('City') or ''
    country = cand.get('Country') or 'abroad'
    mt = cand.get('Mother_Tongue') or ''
    is_goud = cand.get('Is_Goud', False)
    gunas = cand.get('Kundali_Score')

    loc_parts = [
        p for p in [city, country]
        if p and p.lower() not in ['other', 'others', 'null', 'none']
    ]
    loc_str = ", ".join(dict.fromkeys(loc_parts)) or country

    edu_clean = edu.replace('Graduate', '').replace('null', '').strip()
    occ_clean = clean_occupation(occ)
    college_clean = clean_college(college)
    article = a_or_an(occ_clean)

    cultural_short = ""
    if is_goud:
        cultural_short = " Same Goud & Telugu heritage!"
    elif 'telugu' in mt.lower():
        cultural_short = " Happy to see shared Telugu roots."

    astro_short = f" ({gunas}/36 Gunas alignment)" if isinstance(gunas, (int, float)) and gunas >= 26.0 else ""

    is_parent = any(k in mb for k in ['parent', 'guardian', 'father', 'mother'])
    is_sibling = any(k in mb for k in ['sibling', 'brother', 'sister'])

    if is_parent:
        target_daughter = f"{first_name}'s" if first_name else "your daughter's"
        bio_theme = extract_bio_theme(about, is_self=False)
        bio_praise = f" — especially {bio_theme}" if bio_theme else ""
        if occ_clean and college_clean:
            role_desc = f"her journey as {article} {occ_clean} in {loc_str} ({college_clean})"
        elif occ_clean:
            role_desc = f"her work as {article} {occ_clean} in {loc_str}"
        elif edu_clean:
            role_desc = f"her background in {edu_clean} in {loc_str}"
        else:
            role_desc = f"her journey in {loc_str}"

        hook_line = f"I came across {target_daughter} profile and was genuinely impressed by {role_desc}{bio_praise}."
        intro_line = (
            f"A quick intro about me: I'm Pradeep (30, 6'0\"), Senior Data Architect & AI Lead based in Hyderabad—"
            f"working 100% remotely with global mobility. Cultured Telugu family with Warangal roots, pure vegetarian, and an active lifestyle.{cultural_short}{astro_short}"
        )
        close_line = "We value traditional warmth, zero ego, and equal respect for both families. Would be delighted to connect our families and speak further!"

        if is_followup:
            bubbles = [
                "Hello Uncle & Aunty — apologies, my earlier note lost its paragraph gaps on mobile! Sharing a shorter, clearer version:",
                hook_line,
                intro_line,
                close_line
            ]
        else:
            bubbles = [
                f"Hello Uncle & Aunty, {hook_line}",
                intro_line,
                close_line
            ]

    elif is_sibling:
        target_sister = f"your sister {first_name}'s" if first_name else "your sister's"
        bio_theme = extract_bio_theme(about, is_self=False)
        bio_praise = f" — especially {bio_theme}" if bio_theme else ""
        if occ_clean and college_clean:
            role_desc = f"her journey as {article} {occ_clean} in {loc_str} ({college_clean})"
        elif occ_clean:
            role_desc = f"her career as {article} {occ_clean} in {loc_str}"
        elif edu_clean:
            role_desc = f"her background in {edu_clean} in {loc_str}"
        else:
            role_desc = f"her journey in {loc_str}"

        hook_line = f"I truly appreciated learning about {role_desc}{bio_praise}."
        intro_line = (
            f"A quick intro about me: I'm Pradeep (30, 6'0\"), Senior Data Architect & AI Lead based in Hyderabad—"
            f"working 100% remotely with global mobility. Cultured Telugu family with Warangal roots, pure vegetarian.{cultural_short}{astro_short}"
        )
        close_line = "We value grounded traditions, zero ego, and warmth. Would be glad to connect our families!"

        if is_followup:
            bubbles = [
                f"Hello — apologies, my earlier note about {target_sister} profile lost its paragraph gaps on mobile! Sharing a shorter, clearer version:",
                hook_line,
                intro_line,
                close_line
            ]
        else:
            bubbles = [
                f"Hello, I came across {target_sister} profile — {role_desc}{bio_praise}.",
                intro_line,
                close_line
            ]

    else:
        salutation = f"Hi {first_name}" if first_name else "Hello"
        bio_theme = extract_bio_theme(about, is_self=True)
        bio_praise = f" — especially {bio_theme}" if bio_theme else ""
        if occ_clean and college_clean:
            role_desc = f"your journey as {article} {occ_clean} in {loc_str} ({college_clean})"
        elif occ_clean:
            role_desc = f"your work as {article} {occ_clean} in {loc_str}"
        elif edu_clean:
            role_desc = f"your background in {edu_clean} in {loc_str}"
        else:
            role_desc = f"your global journey in {loc_str}"

        hook_line = f"Loved reading your profile — {role_desc}{bio_praise}."
        intro_line = (
            f"Briefly about me: I'm Pradeep (30, 6'0\"), Senior Data Architect & AI Lead based in Hyderabad—"
            f"working 100% remotely with full global mobility. Active vegetarian lifestyle, cultured Telugu family with Warangal roots.{cultural_short}{astro_short}"
        )
        close_line = "I value open communication, zero ego, and equal partnership. Would love to connect and get to know you better!"

        if is_followup:
            bubbles = [
                f"{salutation} — apologies, my earlier note lost its paragraph gaps on mobile! Sharing a shorter, clearer version:",
                hook_line,
                intro_line,
                close_line
            ]
        else:
            bubbles = [
                f"{salutation}, {hook_line}",
                intro_line,
                close_line
            ]

    for b in bubbles:
        assert 'namaste' not in b.lower() and 'namasthe' not in b.lower(), "FATAL: Namaste detected!"
    return bubbles


def build_high_eq_note(cand):
    bubbles = build_high_eq_bubbles(cand, is_followup=False)
    note = "\n\n".join(bubbles)
    assert 'namaste' not in note.lower() and 'namasthe' not in note.lower(), "FATAL: Namaste detected!"
    return note


def calculate_acceptance_score(cand):
    score = 100.0
    # 1. Primary Inbox vs Filtered (biggest lever for real acceptance!)
    if cand.get('Connect_Bucket') == 'not_contacted':
        score += 55.0

    # 2. Online / Recency
    last_online = (cand.get('Last_Online') or '').lower()
    if 'online' in last_online or 'min' in last_online:
        score += 45.0
    elif 'hour' in last_online or 'today' in last_online:
        score += 35.0
    elif 'active' in last_online or 'yesterday' in last_online:
        score += 20.0
    elif 'days' in last_online:
        score += 10.0

    # 3. Community & Cultural Affinity
    if cand.get('Is_Goud'):
        score += 40.0
    elif 'telugu' in (cand.get('Mother_Tongue') or '').lower():
        score += 25.0
    elif cand.get('Caste') in ['Mudiraj', 'Kapu', 'Munnuru Kapu', 'Reddy', 'Padmashali', 'Kamma', 'Yadava', 'Velama']:
        score += 18.0
    else:
        score += 10.0

    # 4. Education & Career Match
    edu = (cand.get('Education') or '').lower()
    occ = (cand.get('Occupation') or '').lower()
    if any(k in edu for k in ['m.s', 'ms', 'mba', 'm.tech', 'ph.d', 'master', 'b.tech', 'b.e', 'md', 'mbbs']):
        score += 15.0
    if any(k in occ for k in ['software', 'developer', 'engineer', 'architect', 'data', 'analyst', 'manager', 'consultant', 'doctor', 'product']):
        score += 15.0

    # 5. Age Sweet Spot (24-28 peak, 22-30 valid)
    age = cand.get('Age', 27)
    if 24 <= age <= 28:
        score += 20.0
    elif 22 <= age <= 29:
        score += 15.0
    elif age <= 30:
        score += 10.0

    # 6. Photos & Kundali boost
    pcount = cand.get('Photo_Count', 0)
    if pcount >= 3:
        score += 15.0
    elif pcount > 0:
        score += 10.0

    if cand.get('Source_Feed') == 'reverse':
        score += 25.0  # Mutual partner-preference match!

    return round(score, 1)


def harvest_live_nri_pids(excluded_pids, target_raw_pool=1200):
    pool = {}  # pid -> {'last_online': ..., 'source_feed': ...}

    def collect_items(items, feed_label):
        added = 0
        for it in items:
            if not isinstance(it, dict):
                continue
            pid = (
                it.get('contact', {}).get('details', {}).get('profileid') or
                it.get('other', {}).get('profileid') or
                it.get('account', {}).get('memberlogin')
            )
            if not pid or pid == MEMBER_ID or pid in excluded_pids or pid in pool:
                continue
            loc = it.get('location', {})
            country = (loc.get('country') or '').strip()
            if country.lower() in ('india', 'in'):
                continue
            caste = it.get('doctrine', {}).get('caste') or ''
            sub_caste = it.get('doctrine', {}).get('sub_caste') or ''
            if is_sc_st(pid, caste, sub_caste):
                continue
            chat = it.get('chat_details', {})
            last_on = chat.get('chat_status') or chat.get('lastonlinetext') or chat.get('activity_text') or ''
            pool[pid] = {'last_online': last_on, 'source_feed': feed_label}
            added += 1
        return added

    # 1. Refined NRI Searches (Server-side filtered by countryofresidence != India!)
    refine_specs = [
        ('reverse', 10, None),
        ('broader_preferred', 25, None),
        ('preferred', 20, ['Telugu']),   # Telugu NRI priority!
        ('preferred', 25, None),
        ('most_preferred', 18, ['Telugu']),
        ('most_preferred', 18, None),
    ]

    for feed, max_pages, mt_filter in refine_specs:
        if len(pool) >= target_raw_pool:
            break
        label = f"{feed}{'_telugu' if mt_filter else ''}_nri"
        try:
            init_url = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type={feed}&page=1&limit_per_page=1"
            init_res = api_json(init_url)
            base_key = init_res.get('paginator', {}).get('key')
            if not base_key:
                continue

            # Refine countryofresidence -> NRI countries
            ref1 = api_json(
                f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=refine",
                payload={
                    'key': base_key,
                    'refined_action': 'insert',
                    'refined_cluster': 'countryofresidence',
                    'refined_options': NRI_COUNTRIES
                },
                method='POST'
            )
            nri_key = ref1.get('paginator', {}).get('key')
            if not nri_key:
                continue

            active_key = nri_key
            if mt_filter:
                try:
                    ref2 = api_json(
                        f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=refine",
                        payload={
                            'key': nri_key,
                            'refined_action': 'insert',
                            'refined_cluster': 'mothertongue',
                            'refined_options': mt_filter
                        },
                        method='POST'
                    )
                    if ref2.get('paginator', {}).get('key'):
                        active_key = ref2['paginator']['key']
                except Exception:
                    pass

            feed_added = 0
            for page in range(1, max_pages + 1):
                if len(pool) >= target_raw_pool:
                    break
                purl = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=pagination&key={active_key}&page={page}&limit_per_page=40"
                pdata = api_json(purl)
                items = pdata.get('data', [])
                if not items:
                    break
                feed_added += collect_items(items, label)
                if len(items) < 40:
                    break
                time.sleep(0.04)
            log(f"  • {label}: +{feed_added} fresh NRI PIDs (Pool={len(pool)})")
        except Exception as e:
            log(f"  ⚠️ {label} error: {e}")

    # 2. Discovery Feeds (newly joined / recently active / premium)
    for dfeed, max_p in [('discovery_newly_joined', 6), ('discovery_recently_active', 6), ('discovery_premium', 5)]:
        if len(pool) >= target_raw_pool:
            break
        feed_added = 0
        for page in range(1, max_p + 1):
            try:
                durl = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type={dfeed}&page={page}&limit_per_page=40"
                ddata = api_json(durl)
                items = ddata.get('data', [])
                if not items:
                    break
                feed_added += collect_items(items, dfeed)
                if len(items) < 40:
                    break
                time.sleep(0.04)
            except Exception:
                break
        log(f"  • {dfeed}: +{feed_added} fresh NRI PIDs (Pool={len(pool)})")

    return pool


def main():
    log("=" * 72)
    log("🚀 STARTING NRI BATCH 4 (TOP 200) LIVE HARVEST & HIGH-EQ CURATION")
    log("=" * 72)

    excluded = load_excluded_pids()
    log(f"Loaded {len(excluded)} excluded/previously contacted PIDs (Batches 1-3 + Master + CRM).")

    log("\nPhase 1: Harvesting LIVE uncontacted NRI candidates from Shaadi refined feeds...")
    pool = harvest_live_nri_pids(excluded, target_raw_pool=1200)
    log(f"✓ Gathered {len(pool)} unique uncontacted live NRI candidate PIDs.")

    # Phase 2: Decorate with full profile details & strict connectability check
    log("\nPhase 2: Decorating profiles via Shaadi Full API (checking active & connectable status)...")
    pid_list = list(pool.keys())
    decorated = {}
    for i in range(0, len(pid_list), 20):
        chunk = pid_list[i:i + 20]
        p_param = ','.join([MEMBER_ID] + chunk)
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=full"
        try:
            data = api_json(url, timeout=15).get('data', {})
            for p in chunk:
                if p in data and p != MEMBER_ID:
                    decorated[p] = data[p]
        except Exception as e:
            log(f"  Notice at decorator batch {i}: {e}")
        time.sleep(0.06)

    log(f"✓ Decorated {len(decorated)} profiles.")

    # Phase 3: Strict Filtering & Scoring
    curated = []
    skip_reasons = {}

    def skip(reason):
        skip_reasons[reason] = skip_reasons.get(reason, 0) + 1

    for pid, d in decorated.items():
        if pid in excluded:
            skip('already_excluded')
            continue

        account = d.get('account', {})
        if account.get('status') != 'Active' or account.get('hidden') == 'Y':
            skip('inactive_or_hidden')
            continue

        basic = d.get('basic', {})
        gender = str(basic.get('gender') or '').lower()
        if gender not in ('female', 'f'):
            skip('gender')
            continue

        try:
            age = int(basic.get('age', 0))
        except (ValueError, TypeError):
            skip('invalid_age')
            continue
        if age < 22 or age > 30:
            skip('age_range')
            continue

        loc = d.get('location', {})
        country = (loc.get('country') or '').strip()
        city = (loc.get('city') or loc.get('state') or country).strip()
        if not country or country.lower() in ('india', 'in'):
            skip('not_nri')
            continue

        # LIVE CONNECTABILITY GATE — eliminates 100% of Batch 3's declined/contacted errors!
        conn = d.get('connect', {})
        ra = d.get('relationship_actions', {})
        conn_status = (conn.get('connect_status') or '').strip()
        conn_state = (conn.get('status') or '').strip()
        ra_status = (ra.get('contacts_status') or '').strip()

        if conn.get('deleted_by_to') == 1 or conn.get('deleted_by_from') == 1:
            skip('deleted_connect')
            continue
        if ra.get('block_connect') is True:
            skip('block_connect')
            continue
        if conn_state in ('Contacted', 'Declined', 'Accepted', 'Cancelled'):
            skip(f'conn_state_{conn_state}')
            continue
        allowed_statuses = {'not_contacted', 'member_filtered', ''}
        if conn_status not in allowed_statuses or ra_status not in allowed_statuses:
            skip(f'status_{conn_status or ra_status}')
            continue

        doctrine = d.get('doctrine', {})
        trait = d.get('trait', {})
        caste = doctrine.get('caste') or ''
        sub_caste = doctrine.get('sub_caste') or ''
        about_me = trait.get('about_me') or ''
        full_name = f"{basic.get('first_name', '')} {basic.get('last_name', '')}".strip() or basic.get('display_name') or pid

        if is_sc_st(pid, caste, sub_caste, full_name, about_me):
            skip('sc_st_gate')
            continue
        if is_thallapelly_clan(full_name, about_me):
            skip('thallapelly_clan')
            continue

        is_goud = 'goud' in caste.lower() or 'gowda' in caste.lower()
        edu = d.get('education', {})
        prof = d.get('profession', {})

        # Extract high-res photos
        pdetails = d.get('photo_details', {})
        real_photos = []
        for ph in pdetails.get('photos', []):
            if not isinstance(ph, dict):
                continue
            dom = ph.get('domain_name') or ph.get('domain_name_nb') or 'https://img3.shaadi.com'
            rel = (
                ph.get('450X600') or ph.get('400X500') or ph.get('750X1004') or
                ph.get('250X310') or ph.get('semilarge') or ph.get('large') or ph.get('medium') or ''
            )
            if rel and 'photo-request' not in rel and 'no-border' not in rel and not rel.endswith('.gif'):
                real_photos.append(dom + rel if rel.startswith('/') else rel)

        main_photo = real_photos[0] if real_photos else 'https://img2.shaadi.com/imgs/profiles/450-photo-request-female.png'
        chat_d = d.get('chat_details', {})
        live_last_online = chat_d.get('chat_status') or chat_d.get('lastonlinetext') or pool[pid]['last_online'] or 'Recently active'
        connect_bucket = 'not_contacted' if (conn_status == 'not_contacted' or ra_status == 'not_contacted') else 'member_filtered'

        cand = {
            'Profile_ID': pid,
            'Name': full_name,
            'First_Name': clean_first_name(basic.get('first_name') or full_name) or 'there',
            'Has_Real_Name': bool(clean_first_name(basic.get('first_name') or full_name)),
            'Age': age,
            'Height': str(d.get('appearance', {}).get('height', 63)) + ' in',
            'Country': country,
            'City': city,
            'State': loc.get('state') or '',
            'Location': f"{city}, {country}".strip(', '),
            'Caste': caste or 'Caste No Bar',
            'Sub_Caste': sub_caste,
            'Is_Goud': is_goud,
            'Mother_Tongue': doctrine.get('mother_tongue') or 'Not specified',
            'Education': edu.get('education') or edu.get('education_stream') or 'Graduate',
            'College': edu.get('college') or edu.get('college_1') or '',
            'Occupation': prof.get('occupation') or 'Professional',
            'Employer': prof.get('employer') or prof.get('working_with') or '',
            'Income': prof.get('income') or prof.get('derived_income') or 'Not specified',
            'Managed_By': account.get('posted_by') or 'Self',
            'About_Me': about_me,
            'Last_Online': live_last_online,
            'Connect_Bucket': connect_bucket,
            'Source_Feed': pool[pid]['source_feed'],
            'Photo_Count': len(real_photos),
            'Main_Photo': main_photo,
            'Photos': real_photos,
            'Shaadi_URL': f"https://my.shaadi.com/profile?profileid={pid}",
            'Kundali_Score': None,
            'Raashi': '',
            'Nakshatra': ''
        }
        cand['Acceptance_Score'] = calculate_acceptance_score(cand)
        curated.append(cand)

    log(f"✓ Qualifying fresh connectable NRI candidates: {len(curated)}")
    log(f"  Skip summary: {skip_reasons}")

    curated.sort(key=lambda x: (1 if x['Connect_Bucket'] == 'not_contacted' else 0, x['Acceptance_Score']), reverse=True)
    top_200 = curated[:200]

    # Phase 4: Enrich Top 200 with Astro Kundali Score Card
    log(f"\nPhase 4: Enriching Top {len(top_200)} with Ashtakoot Kundali scores...")
    top_pids = [c['Profile_ID'] for c in top_200]
    astro_map = {}
    for i in range(0, len(top_pids), 20):
        chunk = top_pids[i:i + 20]
        p_param = ','.join([MEMBER_ID] + chunk)
        aurl = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=astro_score_card"
        try:
            adata = api_json(aurl, timeout=12).get('data', {})
            for p in chunk:
                if p in adata:
                    astro_map[p] = adata[p].get('astro_score', {})
        except Exception:
            pass
        time.sleep(0.05)

    for cand in top_200:
        ascore = astro_map.get(cand['Profile_ID'], {})
        tot = ascore.get('ashtakoot', {}).get('total_score', {})
        rec = tot.get('received')
        mx = tot.get('max')
        if mx and rec is not None and mx > 0:
            cand['Kundali_Score'] = float(rec)
        horo = ascore.get('horoscope', {})
        cand['Raashi'] = horo.get('raashi', '')
        cand['Nakshatra'] = horo.get('nakshatra', '')
        cand['Message_Bubbles'] = build_high_eq_bubbles(cand, is_followup=False)
        cand['Followup_Bubbles'] = build_high_eq_bubbles(cand, is_followup=True)
        cand['Personalized_Note'] = "\n\n".join(cand['Message_Bubbles'])

    primary_inbox_cnt = sum(1 for c in top_200 if c['Connect_Bucket'] == 'not_contacted')
    goud_cnt = sum(1 for c in top_200 if c['Is_Goud'])
    telugu_cnt = sum(1 for c in top_200 if 'telugu' in c['Mother_Tongue'].lower())
    with_photos = sum(1 for c in top_200 if c['Photo_Count'] > 0)

    log(f"✓ Top {len(top_200)} Batch 4 Summary:")
    log(f"  - Primary Inbox (not_contacted): {primary_inbox_cnt}/{len(top_200)}")
    log(f"  - Goud: {goud_cnt} | Telugu: {telugu_cnt} | With Photos: {with_photos}")

    out_data = {
        'batch': 'Batch 4 (NRI 200)',
        'curated_at': datetime.now().isoformat(),
        'total_candidates': len(top_200),
        'primary_inbox_count': primary_inbox_cnt,
        'criteria': {
            'target_region': 'NRI (Living Abroad)',
            'age_range': '22 - 30',
            'caste_preference': 'Gouds & Telugu & Caste No Bar',
            'sc_st_exclusion': True,
            'anti_namaste_strictly_enforced': True,
            'live_connectability_verified': True
        },
        'candidates': top_200
    }

    for target_dir in {DATA_DIR, MAIN_DATA_DIR}:
        os.makedirs(target_dir, exist_ok=True)
        out_path = os.path.join(target_dir, 'nri_batch4_200_curated.json')
        with open(out_path, 'w', encoding='utf-8') as f:
            json.dump(out_data, f, indent=2, ensure_ascii=False)
        log(f"✅ Written Batch 4 dataset: {out_path}")


if __name__ == '__main__':
    main()
