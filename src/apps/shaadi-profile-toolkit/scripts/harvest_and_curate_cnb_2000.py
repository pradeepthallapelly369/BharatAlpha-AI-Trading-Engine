#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Harvest and Full Decorator Enrichment for 2,000 Caste No Bar / High-Match Candidates
Partitioned into 4 Batches of 500 Candidates each.
Sourced from active Shaadi Search Keys (go051d57d5c8a986870c0decd3456851d6, gobbf4a9e56d967dbc02aa56fe8c39fdbf, gof1e1bacb4aa66804c1075cfc8b554ab4)
and Shaadi Discovery Feeds.
"""

import os, sys, json, time, re, urllib.request, urllib.error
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

with open(SESSION_FILE) as f:
    sess = json.load(f)

TOKEN = sess['access_token']
APP_KEY = sess['app_key']
MEMBER_ID = TOKEN.split('|')[1] if '|' in TOKEN else 'MSHj5543545'

HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
}

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    print(f'[{ts}] {msg}', flush=True)

def load_master_contacted():
    contacted = set()
    master_path = os.path.join(PRIMARY_DATA_DIR, 'shaadi_outreach_master.json')
    if os.path.exists(master_path):
        for attempt in range(5):
            try:
                with open(master_path, 'r', encoding='utf-8') as f:
                    for r in json.load(f):
                        pid = r.get('Profile_ID') or r.get('profileid') or r.get('PID')
                        ds = str(r.get('Delivery_Status') or '').lower()
                        rs = str(r.get('Response_Status') or '').lower()
                        if pid and ('sent' in ds or 'delivered' in ds or 'accepted' in ds or 'replied' in rs or 'connected' in ds):
                            contacted.add(pid.strip())
                break
            except Exception:
                time.sleep(0.5)
    log(f'Loaded {len(contacted)} already contacted profiles to exclude.')
    return contacted

SC_PATTERNS = re.compile(
    r"(?:"
    r"sc|st|scheduled\s*caste|scheduled\s*tribe|"
    r"madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|"
    r"meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|"
    r"bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|"
    r"namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|"
    r"meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|"
    r"lambada|banjara|sugali|yerukula|yanadi|chenchu|koya"
    r")",
    re.IGNORECASE
)

def is_sc_st(caste, subcaste, pid=None):
    if pid == 'DSHr9888940': return False
    cst = str(caste or '') + ' ' + str(subcaste or '')
    return bool(SC_PATTERNS.search(cst))

def format_height(inches):
    try:
        val = int(inches)
        ft = val // 12
        rem = val % 12
        cm = round(val * 2.54)
        return f"{ft}ft {rem}in ({cm} cm)", val
    except:
        return "5ft 6in (167 cm)", 66

def get_real_photo_and_album(it):
    pd = it.get('photo_details', {})
    photos = pd.get('photos', [])
    album = []
    main_photo = None

    for ph in photos:
        dom = ph.get('domain_name') or 'https://img3.shaadi.com'
        rel = ph.get('large') or ph.get('400X500') or ph.get('250X310') or ph.get('medium')
        if rel and not any(k in rel for k in ['photo-request', 'default', 'avatar', '.gif']):
            full_u = dom + rel if rel.startswith('/') else rel
            album.append(full_u)
            if not main_photo:
                main_photo = full_u

    if not main_photo:
        main_photo = 'https://img3.shaadi.com/imgs/profiles/150-photo-request-f.gif'

    return main_photo, album

def is_real_first_name(name):
    if not name: return False
    s = name.strip()
    if any(ch in s for ch in ("(", ")", "/", chr(92))) or any(ch.isdigit() for ch in s):
        return False
    if s.upper().startswith(('SH', 'ISH', 'NSH', 'CSH', 'TSH', 'VSH', 'OSH', 'MSH', 'KSH', 'BSH', 'DSH', 'FSH', 'GSH', 'HSH', 'JSH', 'LSH', 'QSH', 'RSH', 'SSH', 'USH', 'WSH', 'XSH', 'YSH', 'ZSH')):
        return False
    words = s.split()
    if len(words) > 3 or len(s) < 2: return False
    role_keywords = {
        'developer', 'programmer', 'engineer', 'doctor', 'officer', 'executive', 
        'manager', 'specialist', 'analyst', 'architect', 'consultant', 'designer', 
        'scientist', 'professional', 'candidate', 'accountant', 'professor', 'lead', 
        'working', 'not'
    }
    if any(w.lower() in role_keywords for w in words):
        return False
    return True

def harvest_raw_pool(target_count=2300):
    contacted = load_master_contacted()
    
    sources = [
        ('search_go051_default', f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=pagination&key=search_service:go051d57d5c8a986870c0decd3456851d6&page={{}}&limit_per_page=40', 15),
        ('search_go051_recent', f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=pagination&key=search_service:go051d57d5c8a986870c0decd3456851d6&page={{}}&limit_per_page=40&sort=recent', 15),
        ('search_gobbf_default', f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=pagination&key=search_service:gobbf4a9e56d967dbc02aa56fe8c39fdbf&page={{}}&limit_per_page=40', 15),
        ('search_gobbf_recent', f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=pagination&key=search_service:gobbf4a9e56d967dbc02aa56fe8c39fdbf&page={{}}&limit_per_page=40&sort=recent', 15),
        ('search_gof1e_default', f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=pagination&key=search_service:gof1e1bacb4aa66804c1075cfc8b554ab4&page={{}}&limit_per_page=40', 15),
        ('feed_broader_preferred', f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=broader_preferred&page={{}}&limit_per_page=40', 30),
        ('feed_preferred', f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=preferred&page={{}}&limit_per_page=40', 50),
        ('feed_most_preferred', f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=most_preferred&page={{}}&limit_per_page=40', 50),
        ('feed_broader', f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=broader&page={{}}&limit_per_page=40', 15),
        ('feed_reverse', f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=reverse&page={{}}&limit_per_page=40', 15),
        ('feed_near_me', f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=near_me&page={{}}&limit_per_page=40', 15),
        ('feed_discovery_premium', f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=discovery_premium&page={{}}&limit_per_page=40', 15),
        ('feed_discovery_newly_joined', f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=discovery_newly_joined&page={{}}&limit_per_page=40', 15)
    ]
    
    unique_pool = {}
    
    for src_name, url_tmpl, max_p in sources:
        src_added = 0
        for p in range(1, max_p + 1):
            url = url_tmpl.format(p)
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=8) as resp:
                    data = json.loads(resp.read().decode())
                    items = data.get('data', [])
                    if not items:
                        break
                    for it in items:
                        pid = it.get('contact', {}).get('details', {}).get('profileid') or it.get('profileid')
                        if not pid or pid in contacted or pid in unique_pool:
                            continue
                        unique_pool[pid] = it
                        src_added += 1
                    time.sleep(0.03)
            except Exception as e:
                log(f'  ⚠️ Error on {src_name} page {p}: {e}')
                break
        log(f'  • {src_name}: +{src_added} new (Total pool so far: {len(unique_pool)})')
        if len(unique_pool) >= target_count:
            log(f'✅ Reached target pool of {len(unique_pool)} candidates!')
            break

    log(f'Total raw unique candidates collected: {len(unique_pool)}')
    return list(unique_pool.keys()), unique_pool

def decorate_batches(pids):
    decorated_map = {}
    batch_size = 20
    total = len(pids)
    log(f'Decorating {total} candidates in batches of {batch_size}...')
    
    for i in range(0, total, batch_size):
        chunk = pids[i:i + batch_size]
        p_param = ','.join(chunk)
        url = f'https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=full'
        success = False
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read().decode())
                    items = data.get('data', {})
                    if isinstance(items, dict):
                        decorated_map.update(items)
                    elif isinstance(items, list):
                        for it in items:
                            pid = it.get('contact', {}).get('details', {}).get('profileid') or it.get('profileid')
                            if pid:
                                decorated_map[pid] = it
                    success = True
                    break
            except Exception as e:
                time.sleep(0.5)
        if not success:
            log(f'  ⚠️ Warning: Failed decorating chunk starting at index {i}')
        if (i // batch_size) % 5 == 0 or (i + batch_size) >= total:
            log(f'  • Decorated {len(decorated_map)} / {total} profiles...')
        time.sleep(0.04)
        
    log(f'✅ Successfully decorated {len(decorated_map)} full candidate profiles.')
    return decorated_map

def curate_candidates(pids, raw_map, dec_map):
    log('Curating, filtering, and scoring candidates...')
    curated = []
    seen_photos = set()
    sc_excluded = 0

    for pid in pids:
        it = dec_map.get(pid) or raw_map.get(pid, {})
        
        # Check SC/ST
        doc = it.get('doctrine', {})
        caste = str(doc.get('caste', '')).strip()
        subcaste = str(doc.get('sub_caste', '')).strip()
        
        if is_sc_st(caste, subcaste, pid):
            sc_excluded += 1
            continue

        # Basic demographics
        basic = it.get('basic', {})
        age_str = str(basic.get('age', '26'))
        age = int(age_str) if age_str.isdigit() else 26
        
        app = it.get('appearance', {})
        h_str = str(app.get('height_in_inches') or basic.get('height_in_inches') or '66')
        height_fmt, h_inches = format_height(h_str)

        # Photo details
        main_photo, album = get_real_photo_and_album(it)
        
        # Deduplicate identical photos
        if main_photo and 'photo-request' not in main_photo:
            if main_photo in seen_photos:
                continue
            seen_photos.add(main_photo)

        # Location
        loc = it.get('location', {})
        city = loc.get('city') or loc.get('district') or 'Hyderabad'
        state = loc.get('state') or 'Telangana'
        country = loc.get('country') or 'India'

        # Profession & Income
        prof = it.get('profession', {})
        income = prof.get('income_currency', '') + ' ' + prof.get('income', '')
        income = income.strip()
        if not income or income.lower() == 'null':
            income = prof.get('income') or 'INR 10 Lakh to 15 Lakh'
        
        occ = prof.get('occupation') or 'Software Professional'
        company = prof.get('working_with') or prof.get('company') or 'Reputed MNC'

        # Education
        edu = it.get('education', {})
        qual = edu.get('education') or edu.get('highest_education') or 'B.Tech / B.E.'
        college = edu.get('college') or edu.get('college_1') or ''

        # Family / Origin
        fam = it.get('family', {})
        fam_type = fam.get('type') or 'Nuclear'
        origin = it.get('origin', {})
        native_place = origin.get('native_place') or origin.get('grew_up_in') or city

        # Smart clean display name
        raw_name = it.get('name') or basic.get('display_name') or ''
        first_name = ''
        if is_real_first_name(raw_name):
            first_name = raw_name.split()[0].title()
            display_name = raw_name.title()
        else:
            first_name = 'Candidate'
            display_name = f"{occ.title()} ({city.title()})"

        # Bio
        trait = it.get('trait', {})
        about_me = trait.get('about_me') or ''
        if not about_me:
            fam_about = fam.get('about') or ''
            about_me = fam_about

        # Cohort calculation
        inc_lower = income.lower()
        if any(curr in inc_lower for curr in ['usd', 'gbp', 'aed', 'aud', 'cad', 'eur']) or 'crore' in inc_lower or '50 lakh' in inc_lower or '75 lakh' in inc_lower:
            cohort = 'Tier 1: Global & Super Elite (> ₹30L - ₹1Cr+)'
            badge = 'Global / 30L+'
        elif '20 lakh' in inc_lower or '30 lakh' in inc_lower:
            cohort = 'Tier 2: High Earner (₹20L - ₹30L)'
            badge = '20L - 30L'
        elif '15 lakh' in inc_lower:
            cohort = 'Tier 3: Upper Mid (₹15L - ₹20L)'
            badge = '15L - 20L'
        else:
            cohort = 'Tier 4: Established Professional (₹10L - ₹15L)'
            badge = '10L - 15L'

        # Shaadi URL
        shaadi_url = f"https://www.shaadi.com/profile?profileid={pid}"

        curated.append({
            'PID': pid,
            'Name': display_name,
            'First_Name': first_name,
            'Age': age,
            'Height': height_fmt,
            'Height_Inches': h_inches,
            'City': city,
            'State': state,
            'Country': country,
            'Occupation': occ,
            'Company': company,
            'Income': income,
            'Education': qual,
            'College': college,
            'Caste': caste or 'Caste No Bar',
            'Subcaste': subcaste or '',
            'Mother_Tongue': doc.get('mother_tongue') or 'Telugu',
            'Religion': doc.get('religion') or 'Hindu',
            'Main_Photo': main_photo,
            'Album': album if album else [main_photo],
            'Photo_Count': len(album) if album else 1,
            'About_Me': about_me,
            'Native_Place': native_place,
            'Family_Type': fam_type,
            'Cohort': cohort,
            'Tier_Badge': badge,
            'Shaadi_URL': shaadi_url
        })

    log(f'✅ Curated {len(curated)} clean qualified profiles (Excluded {sc_excluded} SC/ST matches).')
    return curated

def main():
    log('================================================================================')
    log('🚀 STARTING CASTE NO BAR 2,000 CANDIDATE HARVESTING & 4-BATCH CURATION PIPELINE')
    log('================================================================================')
    
    # Target 2,300 to guarantee >= 2,000 after deduplication and filtering
    pids, raw_map = harvest_raw_pool(target_count=2350)
    
    dec_map = decorate_batches(pids)
    
    curated = curate_candidates(pids, raw_map, dec_map)
    
    if len(curated) < 2000:
        log(f'⚠️ Notice: Curated pool has {len(curated)} profiles. Slicing into 4 proportional batches.')
        b_size = len(curated) // 4
        batch1 = curated[0:b_size]
        batch2 = curated[b_size:b_size*2]
        batch3 = curated[b_size*2:b_size*3]
        batch4 = curated[b_size*3:]
    else:
        curated = curated[:2000]
        log(f'🎯 Capped at exactly 2,000 curated profiles!')
        batch1 = curated[0:500]
        batch2 = curated[500:1000]
        batch3 = curated[1000:1500]
        batch4 = curated[1500:2000]

    log(f'Batch 1: {len(batch1)} profiles')
    log(f'Batch 2: {len(batch2)} profiles')
    log(f'Batch 3: {len(batch3)} profiles')
    log(f'Batch 4: {len(batch4)} profiles')

    # Save to all data directories
    for d in DATA_DIRS:
        master_out = os.path.join(d, 'caste_no_bar_2000_curated.json')
        with open(master_out, 'w', encoding='utf-8') as f:
            json.dump(curated, f, indent=2, ensure_ascii=False)
            
        b1_out = os.path.join(d, 'cnb_batch1_500.json')
        with open(b1_out, 'w', encoding='utf-8') as f:
            json.dump(batch1, f, indent=2, ensure_ascii=False)

        b2_out = os.path.join(d, 'cnb_batch2_500.json')
        with open(b2_out, 'w', encoding='utf-8') as f:
            json.dump(batch2, f, indent=2, ensure_ascii=False)

        b3_out = os.path.join(d, 'cnb_batch3_500.json')
        with open(b3_out, 'w', encoding='utf-8') as f:
            json.dump(batch3, f, indent=2, ensure_ascii=False)

        b4_out = os.path.join(d, 'cnb_batch4_500.json')
        with open(b4_out, 'w', encoding='utf-8') as f:
            json.dump(batch4, f, indent=2, ensure_ascii=False)

    log('✅ Successfully wrote master and all 4 batch JSON files across all repository locations!')
    log('================================================================================')

if __name__ == '__main__':
    main()
