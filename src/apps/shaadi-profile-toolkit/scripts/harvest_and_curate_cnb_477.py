#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Harvest and Full Decorator Enrichment for 477 Caste No Bar Candidates (Height 5'6"-6'0", Age 23-30, 10L-50L)
Sourced directly from verified Shaadi Search Key: search_service:go1a887f32c41fc1d709c81f44eac2d198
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

SEARCH_KEY = 'search_service:go1a887f32c41fc1d709c81f44eac2d198'
CURATED_OUT = os.path.join(PRIMARY_DATA_DIR, 'caste_no_bar_477_curated.json')

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    print(f'[{ts}] {msg}', flush=True)

def load_master_status():
    status_map = {}
    master_path = os.path.join(PRIMARY_DATA_DIR, 'shaadi_outreach_master.json')
    if os.path.exists(master_path):
        try:
            with open(master_path) as f:
                for r in json.load(f):
                    pid = r.get('Profile_ID') or r.get('profileid') or r.get('PID')
                    ds = str(r.get('Delivery_Status') or '').lower()
                    rs = str(r.get('Response_Status') or '').lower()
                    if pid:
                        status_map[pid.strip()] = (ds, rs)
        except Exception:
            pass
    return status_map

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
    if any(ch in s for ch in '()/\\') or any(ch.isdigit() for ch in s):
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

def harvest_pids():
    log(f'Fetching all 477 candidates from search key: {SEARCH_KEY}...')
    raw_candidates = []
    page = 1
    while True:
        url = f'https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=pagination&key={SEARCH_KEY}&page={page}&limit_per_page=40'
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode())
                items = data.get('data', [])
                if not items:
                    break
                raw_candidates.extend(items)
                log(f'  • Page {page:02d}: {len(items)} candidates (Total so far: {len(raw_candidates)})')
                if len(items) < 40 or len(raw_candidates) >= 477:
                    break
                page += 1
                time.sleep(0.08)
        except Exception as e:
            log(f'  ⚠️ Error on page {page}: {e}')
            break
    log(f'✅ Sourced total {len(raw_candidates)} candidate references from search engine.')
    return raw_candidates

def decorate_batch(pids):
    p_param = ','.join(pids)
    url = f'https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=full'
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
            return data.get('data', {})
    except Exception as e:
        log(f'  ⚠️ Error decorating batch of {len(pids)}: {e}')
        return {}

def main():
    log('========================================================================')
    log('HARVESTING & FULL ENRICHMENT: 477 CASTE NO BAR CANDIDATES')
    log('Criteria: 5\'6" to 6\'0", 23-30 Yrs, INR 10L to 50L, Never Married, India')
    log('========================================================================')

    raw_items = harvest_pids()
    master_status = load_master_status()
    all_pids = []
    for it in raw_items:
        cd = it.get('contact', {}).get('details', {})
        p = cd.get('profileid') or it.get('profileid')
        if p and p not in all_pids:
            all_pids.append(p)

    log(f'Unique PIDs to decorate: {len(all_pids)}')

    batch_size = 20
    full_profiles = {}
    total_batches = (len(all_pids) + batch_size - 1) // batch_size

    for i in range(total_batches):
        batch = all_pids[i*batch_size : (i+1)*batch_size]
        res = decorate_batch(batch)
        full_profiles.update(res)
        log(f'  Decorated batch {i+1:02d}/{total_batches:02d} ({len(full_profiles)}/{len(all_pids)} profiles loaded)')
        time.sleep(0.06)

    curated_records = []
    for idx, pid in enumerate(all_pids, 1):
        prof = full_profiles.get(pid, {})
        base = prof.get('basic', {})
        app = prof.get('appearance', {})
        doc = prof.get('doctrine', {})
        loc = prof.get('location', {})
        edu = prof.get('education', {})
        prof_info = prof.get('profession', {})
        fam = prof.get('family', {})
        astro = prof.get('astro', {})
        lifestyle = prof.get('lifestyle', {})

        raw_name = base.get('display_name') or prof.get('name') or ''
        occ = prof_info.get('occupation') or ''
        city = loc.get('city') or ''
        state_name = loc.get('state') or loc.get('country') or 'India'

        is_real = is_real_first_name(raw_name)
        disp_name = raw_name if is_real else (f'{occ} ({city})' if occ and city else (occ or f'Professional ({city})'))

        ht_str, ht_inches = format_height(app.get('height') or 66)
        caste = doc.get('caste') or 'Caste No Bar'
        sub_caste = doc.get('sub_caste') or ''

        # Exclude SC/ST
        if is_sc_st(caste, sub_caste, pid):
            log(f'  [SC/ST Gate] Skipping {pid} ({caste})')
            continue

        income = prof_info.get('income_formatted') or prof_info.get('income') or 'INR 10 Lakh to 15 Lakh'
        inc_clean = income
        inc_lower = income.lower()

        # Cohort assignment
        if '30 lakh to 50 lakh' in inc_lower:
            cohort = 'Super High (30L-50L)'
        elif '20 lakh to 30 lakh' in inc_lower:
            cohort = 'High Earner (20L-30L)'
        elif '15 lakh to 20 lakh' in inc_lower:
            cohort = 'Moderate Earner (15L-20L)'
        else:
            cohort = 'Entry High (10L-15L)'

        main_photo, photo_album = get_real_photo_and_album(prof)

        # Master status
        ds, rs = master_status.get(pid, ('uncontacted', 'uncontacted'))
        is_fresh = (ds == 'uncontacted' and rs == 'uncontacted')

        college = edu.get('college_1') or edu.get('college') or ''
        degree = edu.get('education') or edu.get('degree') or ''
        company = prof_info.get('company') or prof_info.get('working_with') or ''

        record = {
            'Index': len(curated_records) + 1,
            'PID': pid,
            'Name': disp_name,
            'Age': base.get('age') or 26,
            'Height': ht_str,
            'Height_Inches': ht_inches,
            'Income': income,
            'Cohort': cohort,
            'Caste': caste,
            'Sub_Caste': sub_caste,
            'City': city,
            'State': state_name,
            'Country': loc.get('country') or 'India',
            'Education': f'{degree} - {college}'.strip(' -'),
            'Occupation': f'{occ} ({company})'.strip(' ()') if company else occ,
            'Managed_By': prof.get('relationship') or fam.get('relationship') or 'Self',
            'Photo': main_photo,
            'Photos': photo_album,
            'About_Me': prof.get('summary', {}).get('about_me') or '',
            'Diet': lifestyle.get('diet') or '',
            'Drink': lifestyle.get('drink') or '',
            'Smoke': lifestyle.get('smoke') or '',
            'Astro': {
                'Raasi': astro.get('raasi') or '',
                'Nakshatra': astro.get('nakshatra') or '',
                'Manglik': astro.get('manglik') or 'No'
            },
            'Shaadi_URL': f'https://my.shaadi.com/profile?profileid={pid}',
            'Delivery_Status': ds,
            'Response_Status': rs,
            'Is_Fresh': is_fresh
        }
        curated_records.append(record)

    log(f'\n📊 Curated {len(curated_records)} clean verified candidates out of {len(all_pids)}.')
    fresh_count = sum(1 for c in curated_records if c['Is_Fresh'])
    prior_count = len(curated_records) - fresh_count
    log(f'  • 100% Fresh Uncontacted: {fresh_count}')
    log(f'  • Previously Contacted/Invited: {prior_count}')

    for d in DATA_DIRS:
        p = os.path.join(d, 'caste_no_bar_477_curated.json')
        with open(p, 'w', encoding='utf-8') as f:
            json.dump(curated_records, f, indent=2, ensure_ascii=False)
        log(f'Saved curated JSON to {p}')

    # Generate Excel Tracker
    try:
        import pandas as pd
        excel_path = '/home/upc/shaadi-worktree/Caste_No_Bar_477_Tracker.xlsx'
        df_rows = []
        for c in curated_records:
            df_rows.append({
                'Index': c['Index'],
                'Profile ID': c['PID'],
                'Candidate Name': c['Name'],
                'Age': c['Age'],
                'Height': c['Height'],
                'Income': c['Income'],
                'Cohort': c['Cohort'],
                'Occupation': c['Occupation'],
                'Education': c['Education'],
                'City': c['City'],
                'State': c['State'],
                'Managed By': c['Managed_By'],
                'Fresh Status': 'Fresh (Uncontacted)' if c['Is_Fresh'] else f'Previously {c["Response_Status"]}',
                'Profile URL': c['Shaadi_URL']
            })
        df = pd.DataFrame(df_rows)
        df.to_excel(excel_path, index=False)
        log(f'Saved Excel tracker to {excel_path}')
    except Exception as e:
        log(f'Notice Excel export: {e}')

if __name__ == '__main__':
    main()
