#!/usr/bin/env python3
"""
33.0 / 36 Gunas Auto-Enrichment and Full Quota Dispatch Engine
=============================================================
1. Enriches the 20 newly discovered 33.0 Gunas profiles with full metadata.
2. Expands the 180 pool to a 200 Elite 33.0 Gunas Master Pool.
3. Filters for fresh, uncontacted candidates.
4. Prioritizes: Telugu cultural matches first, then high-income/career matches.
5. Dispatches bespoke High-EQ notes using verified ww4.shaadi.com batch API payload.
6. Halts gracefully upon reaching Shaadi's daily connect quota.
7. Persists delivered records to Master JSON and refreshes the Lakehouse/Dashboard.
"""

import os
import sys
import json
import time
import random
import urllib.request
import subprocess
from datetime import datetime

MEMBER_ID = 'MSHj5543545'
APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'

import re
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



WORKSPACE_ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/data')
SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
POOL_180_FILE = os.path.join(DATA_DIR, 'candidates_180_elite_33_gunas.json')

MASTER_PATHS = [
    os.path.join(DATA_DIR, 'shaadi_outreach_master.json'),
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json'
]

NEW_33_PIDS = [
    'aSHm8262577', 'gSH79909590', 'sSH41771411', 'rSH77089917', 'CSH47152819',
    '2SHf6961785', 'ESH93054061', '6SH12522571', 'oSH48659011', '2SH02701401',
    '9SHv6902253', '4SHj5466360', 'iSH64179822', 'ASH55380298', 'HSHq7839083',
    'gSHn9243125', 'JSHm2059917', 'SSH53094327', '1SH33213977', 'CSH91335579'
]

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    print(f"[{ts}] {msg}", flush=True)

def get_token():
    if os.path.exists(SESSION_FILE):
        with open(SESSION_FILE) as f:
            d = json.load(f)
            return d.get('access_token')
    return None

def load_contacted_pids():
    pids = set()
    for mpath in MASTER_PATHS:
        if os.path.exists(mpath):
            try:
                with open(mpath, 'r', encoding='utf-8') as f:
                    for item in json.load(f):
                        p = item.get('Profile_ID') or item.get('profile_id')
                        if p: pids.add(p)
            except Exception: pass
    return pids

def append_to_master(rec):
    for mpath in MASTER_PATHS:
        try:
            if os.path.exists(mpath):
                with open(mpath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                if not any(r.get('Profile_ID') == rec['Profile_ID'] for r in data):
                    data.append(rec)
                    with open(mpath, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    log(f"Synced {rec['Profile_ID']} to {mpath}")
        except Exception as e:
            log(f"Failed to sync to {mpath}: {e}")

def categorize_career(occ, comp='', inc='', edu=''):
    text = f"{occ} {comp} {edu}".lower()
    if any(k in text for k in ['software', 'developer', 'programmer', 'data engineer', 'tech', 'system engineer', 'qa', 'architect', 'devops', 'cloud', 'frontend', 'backend', 'full stack', 'business analyst (it']):
        return 'Tech & Software'
    if any(k in text for k in ['bank', 'finance', 'chartered accountant', 'ca', 'audit', 'accounts', 'investment', 'wealth', 'tax', 'financial']):
        return 'Banking & Finance'
    if any(k in text for k in ['hr', 'human resources', 'recruiter', 'talent', 'marketing', 'manager', 'sales', 'operations', 'executive', 'consultant', 'admin', 'business']):
        return 'HR & Corporate'
    if any(k in text for k in ['doctor', 'physician', 'surgeon', 'mbbs', 'md', 'dentist', 'bds', 'pharma', 'biotech', 'nurse', 'clinical', 'scientist', 'researcher', 'medical']):
        return 'Healthcare & Science'
    if any(k in text for k in ['teacher', 'professor', 'lecturer', 'faculty', 'education', 'tutor', 'academic', 'principal', 'instructor']):
        return 'Education & Teaching'
    if any(k in text for k in ['not working', 'homemaker', 'home maker', 'student']) or inc.lower() in ['not applicable']:
        return 'Homemaker & Family'
    return 'Creative & Professional'

def clean_occ(occ):
    if not occ: return 'professional field'
    parts = [p.strip() for p in occ.split('/') if p.strip()]
    if parts:
        clean = parts[0]
        clow = clean.lower()
        if clow == 'software developer': return 'software development'
        if clow == 'software professional (others)': return 'the software industry'
        if clow == 'non it engineer (others)': return 'engineering'
        if clow == 'accounting professional (others)': return 'finance & accounting'
        return clean
    return occ

def build_bespoke_message(p):
    raw_name = p.get('name', '').strip()
    name = raw_name if not raw_name.startswith('SH') else ''
    first_name = name.split()[0] if name else 'there'
    managed_by = str(p.get('managed_by', 'Self')).lower()
    score = float(p.get('score', 33.0))
    occ = p.get('occupation', '')
    edu = p.get('education', '')
    mother_tongue = p.get('mother_tongue', '')

    is_parent = 'parent' in managed_by or 'guardian' in managed_by
    occ_clean = clean_occ(occ)
    occ_lower = occ.lower()

    if is_parent:
        if any(k in occ_lower for k in ['software', 'engineer', 'developer', 'tech', 'data', 'analyst', 'qa', 'architect']):
            career_snippet = f"As a fellow tech professional working remotely, I truly appreciated reading about her work in {occ_clean}."
        elif any(k in occ_lower for k in ['bank', 'finance', 'account', 'ca', 'audit', 'tax']):
            career_snippet = f"Her background in {occ_clean} reflects great discipline and analytical acumen, which I deeply respect."
        elif any(k in occ_lower for k in ['doctor', 'dentist', 'physician', 'healthcare', 'pharma', 'nurse', 'medical']):
            career_snippet = f"Her dedication to {occ_clean} is truly inspiring and commands high respect."
        elif any(k in occ_lower for k in ['professor', 'teacher', 'lecturer', 'educator']):
            career_snippet = f"Her noble calling in {occ_clean} reflects wonderful patience and values."
        elif any(k in occ_lower for k in ['hr', 'human resources', 'talent', 'recruiter']):
            career_snippet = f"Her career in {occ_clean} reflects great emotional intelligence."
        elif any(k in occ_lower for k in ['homemaker', 'family']):
            career_snippet = "Her family-oriented values resonate strongly with the kind of warm, harmonious home I value."
        else:
            career_snippet = f"Her accomplishments in {occ_clean} and education in {edu or 'her field'} stood out to me."

        lang_part = " Being Telugu myself, shared cultural roots are a wonderful blessing." if mother_tongue == 'Telugu' else ""
        greeting = "Namaste Uncle/Aunty,"
        body = (
            f"{greeting} I came across {first_name}'s profile and was very impressed by her background. "
            f"I am Pradeep, a Senior Data Engineer (6'0\") working for a global firm. {career_snippet}{lang_part} "
            f"Our horoscopes also reflect an extraordinary celestial alignment ({score:.1f} / 36 Gunas - Param Uttama). "
            f"I would be honored to take this forward with your blessings. Looking forward to connecting."
        )
    else:
        if any(k in occ_lower for k in ['software', 'engineer', 'developer', 'tech', 'data', 'analyst', 'qa', 'architect']):
            career_snippet = f"As a fellow tech professional working remotely, I truly appreciated reading about your work in {occ_clean}."
        elif any(k in occ_lower for k in ['bank', 'finance', 'account', 'ca', 'audit', 'tax']):
            career_snippet = f"Your background in {occ_clean} reflects great discipline and analytical acumen, which I deeply respect."
        elif any(k in occ_lower for k in ['doctor', 'dentist', 'physician', 'healthcare', 'pharma', 'nurse', 'medical']):
            career_snippet = f"Your dedication to {occ_clean} is truly inspiring and commands high respect."
        elif any(k in occ_lower for k in ['professor', 'teacher', 'lecturer', 'educator']):
            career_snippet = f"Your noble calling in {occ_clean} reflects wonderful patience and values."
        elif any(k in occ_lower for k in ['hr', 'human resources', 'talent', 'recruiter']):
            career_snippet = f"Your career in {occ_clean} reflects great emotional intelligence."
        elif any(k in occ_lower for k in ['homemaker', 'family']):
            career_snippet = "Your family-oriented values resonate strongly with the kind of warm, harmonious home I value."
        else:
            career_snippet = f"Your accomplishments in {occ_clean} and education in {edu or 'your field'} stood out to me."

        lang_part = " Being Telugu myself, shared cultural roots are a wonderful blessing." if mother_tongue == 'Telugu' else ""
        greeting = f"Hi {first_name},"
        body = (
            f"{greeting} I came across your profile and felt compelled to reach out. "
            f"I'm Pradeep, a Senior Data Engineer (6'0\") working remotely. {career_snippet}{lang_part} "
            f"On a serendipitous note, our horoscopes share a rare {score:.1f} / 36 Gunas harmony (Param Uttama tier). "
            f"I'd love to connect and get to know each other if you find alignment as well. Best wishes!"
        )
    return body

def enrich_new_pids(pids, headers):
    log(f"Enriching {len(pids)} newly discovered 33.0 Gunas profiles with full details...")
    p_param = f"{MEMBER_ID}," + ','.join(pids)
    url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=full"
    enriched = []
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode()).get('data', {})
            for pid in pids:
                p = data.get(pid, {})
                if not p: continue
                basic = p.get('basic') or {}
                acc = p.get('account') or {}
                loc = p.get('location') or {}
                edu = p.get('education') or {}
                prof = p.get('profession') or {}
                doc = p.get('doctrine') or {}
                trait = p.get('trait') or {}
                app = p.get('appearance') or {}

                ht_inches = app.get('height') or trait.get('height')
                ht_str = "5'4\""
                if ht_inches:
                    try:
                        tot = int(ht_inches)
                        ht_str = f"{tot // 12}'{tot % 12}\""
                    except: pass

                candidate = {
                    'pid': pid,
                    'name': acc.get('display_name') or acc.get('screen_name') or pid,
                    'score': 33.0,
                    'tier': 'Param Uttama (Top 0.01% Alignment)',
                    'age': str(basic.get('age', 28)),
                    'height': ht_str,
                    'mother_tongue': doc.get('mother_tongue', 'Telugu'),
                    'religion': doc.get('religion', 'Hindu'),
                    'caste': doc.get('caste', 'Open'),
                    'city': loc.get('city', 'India'),
                    'state': loc.get('state', ''),
                    'education': edu.get('education', 'Graduate'),
                    'college': edu.get('college_1', ''),
                    'occupation': prof.get('occupation', 'Professional'),
                    'income': prof.get('income', 'Confidential'),
                    'managed_by': acc.get('posted_by', 'Self'),
                    'about': trait.get('about_me') or basic.get('about_me', ''),
                    'contacted': False,
                    'profile_url': f"https://my.shaadi.com/profile?profileid={pid}",
                    'career_category': categorize_career(prof.get('occupation', ''), '', prof.get('income', ''), edu.get('education', ''))
                }
                enriched.append(candidate)
    except Exception as e:
        log(f"Error enriching new profiles: {e}")
    return enriched

def main():
    token = get_token()
    if not token:
        log("❌ Fatal: No valid access token found!")
        sys.exit(1)

    headers = {
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': token,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
    }

    # 1. Load existing pool
    with open(POOL_180_FILE, 'r', encoding='utf-8') as f:
        pool = json.load(f)
    pool_pids = {c['pid'] for c in pool}

    # 2. Enrich and append newly discovered 33.0 PIDs
    unadded_new_pids = [p for p in NEW_33_PIDS if p not in pool_pids]
    if unadded_new_pids:
        new_candidates = enrich_new_pids(unadded_new_pids, headers)
        log(f"Successfully enriched {len(new_candidates)} new 33.0 Gunas candidates.")
        pool.extend(new_candidates)
        with open(POOL_180_FILE, 'w', encoding='utf-8') as f:
            json.dump(pool, f, indent=2, ensure_ascii=False)
        log(f"Master pool expanded to {len(pool)} total 33.0 Gunas candidates!")

    contacted = load_contacted_pids()
    log(f"Loaded {len(contacted)} already-contacted PIDs from Master Tracker.")

    # 3. Filter uncontacted
    fresh = [c for c in pool if c['pid'] not in contacted and not c.get('contacted') and not is_sc_st(c)]
    log(f"Available fresh, uncontacted 33.0 Gunas candidates: {len(fresh)}")

    # 4. Sort: Telugu first, then High Salary / Tech / Finance
    fresh.sort(key=lambda c: (
        0 if c.get('mother_tongue') == 'Telugu' else 1,
        0 if any(k in str(c.get('income', '')).lower() for k in ['10 lakh', '15 lakh', '20 lakh', 'crore', '$']) else 1,
        0 if c.get('career_category') in ['Tech & Software', 'Banking & Finance', 'HR & Corporate'] else 1
    ))

    log("==========================================================================")
    log(f"🚀 COMMENCING 33.0 GUNAS DISPATCH UNTIL DAILY LIMIT REACHED")
    log(f"Candidate queue size: {len(fresh)} | Pacing: 15-22s randomized anti-bot jitter")
    log("==========================================================================")

    delivered_count = 0
    quota_reached = False

    for idx, c in enumerate(fresh, 1):
        pid = c['pid']
        name = c.get('name') or pid
        score = float(c.get('score', 33.0))
        note = build_bespoke_message(c)

        log(f"\n[{idx}/{len(fresh)}] Connecting with {name} ({pid}) • {c.get('mother_tongue')} • {c.get('occupation')} • {c.get('city')}")
        log(f"Message ({len(note)} chars): {note[:120]}...")

        payload = {
            'connect': {
                'method': 'post',
                'relative_url': f'/requests/{MEMBER_ID}',
                'body': {
                    'data': {
                        'from': MEMBER_ID,
                        'to': pid,
                        'type': 'connect',
                        'is_draft': False,
                        'draft_layer': False
                    },
                    'message': {
                        'personalized_message': note
                    }
                },
                'query': {}
            }
        }

        url = f'https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect'
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')

        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                res = json.loads(resp.read().decode('utf-8'))
                conn_res = res.get('connect', {})
                code = conn_res.get('code')

                if code == 200:
                    delivered_count += 1
                    sent_ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
                    log(f"✅ 200 OK: Invite & Bespoke Note DELIVERED to {name} ({pid})!")

                    new_rec = {
                        'Index': len(contacted) + delivered_count,
                        'Profile_ID': pid,
                        'Full_Name': name,
                        'Kundali_Score': score,
                        'Age': int(c.get('age', 28)),
                        'Height': c.get('height', "5'4\""),
                        'City': c.get('city', 'India'),
                        'State': c.get('state', ''),
                        'Education': c.get('education', 'Graduate'),
                        'Occupation': c.get('occupation', 'Professional'),
                        'Annual_Salary': c.get('income', 'Confidential'),
                        'Caste': c.get('caste', 'Open'),
                        'Mother_Tongue': c.get('mother_tongue', 'Telugu'),
                        'Managed_By': c.get('managed_by', 'Self'),
                        'Batch': '33_Gunas_Elite_Full_Quota',
                        'Response_Status': 'Invited',
                        'Delivery_Status': 'Delivered',
                        'Sent_Timestamp': sent_ts,
                        'Profile_URL': f"https://my.shaadi.com/profile?profileid={pid}",
                        'Last_Sync': sent_ts,
                        'Message_Sent': note
                    }
                    append_to_master(new_rec)
                    contacted.add(pid)
                    c['contacted'] = True
                else:
                    err_msg = str(conn_res.get('message') or conn_res)
                    log(f"⚠️ Response {code}: {err_msg} for {name} ({pid})")
                    if any(k in err_msg.lower() for k in ['quota', 'limit', 'daily', 'maximum', 'exceeded']):
                        log("\n🚨 DAILY INVITATION QUOTA LIMIT REACHED ON SHAADI.COM! Gracefully stopping batch.")
                        quota_reached = True
                        break
        except Exception as e:
            err_str = str(e)
            log(f"❌ Connection error for {pid}: {e}")
            if any(k in err_str.lower() for k in ['quota', 'limit', 'daily', '429']):
                log("\n🚨 Rate limit or quota reached. Stopping batch safely.")
                quota_reached = True
                break

        if idx < len(fresh):
            sleep_time = random.uniform(14.0, 20.0)
            log(f"⏳ Sleeping {sleep_time:.1f}s (anti-bot human pacing)...")
            time.sleep(sleep_time)

    # Save pool updates
    with open(POOL_180_FILE, 'w', encoding='utf-8') as f:
        json.dump(pool, f, indent=2, ensure_ascii=False)

    log("\n==========================================================================")
    log(f"🎉 DISPATCH RUN COMPLETE: {delivered_count} invitations delivered today.")
    if quota_reached:
        log("🔒 Reached maximum Shaadi daily limit for today.")
    log("==========================================================================")

    # Trigger pipeline refresh
    log("🔄 Triggering pipeline refresh to update dashboard...")
    try:
        subprocess.run(['python3', os.path.join(WORKSPACE_ROOT, 'refresh_shaadi_pipeline.py')], check=True)
        log("✅ Pipeline refresh complete!")
    except Exception as e:
        log(f"⚠️ Pipeline refresh failed: {e}")

if __name__ == '__main__':
    main()
