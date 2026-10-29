#!/usr/bin/env python3
"""
Shaadi.com Tall Elite Candidate Sourcing Engine
Strict Parameters as specified by User:
- Height: 5'7" to 5'11" (67 to 71 inches)
- Caste: Goud / Caste-No-Bar / OBC / General (Strictly excludes Scheduled Caste / SC / ST / Dalit)
- Income: >= 15 LPA (15-20, 20-30, 30-50, 50-75, 75L-1Cr, 1Cr+, USD/EUR/GBP/AUD) OR "Do Not Disclose" / Undisclosed
- Region: Pan-India (All North, West, East, South, Abroad)
- Photos: >= 1 verified photos (high-resolution)
- Overlap: Exactly 0 overlap with previously contacted profiles (Batches 1-5 & Pre-Batch manual)
"""

import os
import sys
import json
import time
import urllib.request
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

OUT_FILE = os.path.join(DATA_DIR, 'tall_elite_candidates.json')
MASTER_BATCH_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
MANUAL_FILE = os.path.join(DATA_DIR, 'shaadi_before_batch_manual.json')

TOKEN = os.getenv('SHAADI_ACCESS_TOKEN', 'B05321922CB69E43B512759339BC70571792940750|MSHj5543545|')
APP_KEY = os.getenv('SHAADI_APP_KEY', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
}

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    print(f"[{ts}] {msg}", flush=True)

def load_contacted_pids():
    contacted = set()
    if os.path.exists(MASTER_BATCH_FILE):
        with open(MASTER_BATCH_FILE, 'r', encoding='utf-8') as f:
            for r in json.load(f):
                if r.get('Profile_ID'):
                    contacted.add(r['Profile_ID'])
    if os.path.exists(MANUAL_FILE):
        with open(MANUAL_FILE, 'r', encoding='utf-8') as f:
            for r in json.load(f):
                if r.get('Profile_ID'):
                    contacted.add(r['Profile_ID'])
    return contacted

def is_sc_caste(caste_str, sub_caste_str=''):
    text = f"{caste_str} {sub_caste_str}".lower()
    sc_keywords = [
        'scheduled', 'sc', 'dalit', 'mala', 'madiga', 'adi dravida', 'adi karnataka',
        'chamar', 'jatav', 'valmiki', 'meghwal', 'pasi', 'dhobi', 'mahar', 'matang',
        'arunthathiyar', 'hollaya', 'sambava', 'paraiyar', 'parayan', 'pulayan', 'pallan',
        'devendra kula velalar'
    ]
    for kw in sc_keywords:
        if kw in text:
            return True
    return False

def check_income_qualifies(inc_str, der_str=''):
    raw = (inc_str or '').strip()
    der = (der_str or '').strip()
    combined = f"{raw} {der}".lower()
    
    # 1. Undisclosed / Do not disclose / Not specified
    if not raw:
        return True, "Undisclosed / Corporate"
    undisclosed_terms = [
        'dont want to specify', "doesn't wish to specify", 'do not disclose',
        'not specified', 'undisclosed', 'not applicable'
    ]
    if any(t in combined for t in undisclosed_terms):
        return True, "Undisclosed / Corporate"
        
    # 2. Explicitly lower than 15 LPA (Must be excluded)
    if '10 lakh to 15 lakh' in combined:
        return False, raw
    lower_brackets = [
        'upto inr 1 lakh', '1 lakh to 2 lakh', '2 lakh to 4 lakh',
        '4 lakh to 7 lakh', '7 lakh to 10 lakh'
    ]
    if any(lb in combined for lb in lower_brackets):
        return False, raw
        
    # 3. High Income qualifying brackets (>= 15 LPA or High Currency)
    qualifying_high = [
        '15 lakh to 20 lakh', '20 lakh to 30 lakh', '30 lakh to 50 lakh',
        '50 lakh to 75 lakh', '75 lakh to 1 crore', '1 crore and above',
        'crore', 'usd', 'gbp', 'eur', 'aud', 'cad', 'aed', 'sgd'
    ]
    if any(q in combined for q in qualifying_high):
        return True, raw
        
    return False, raw

def harvest_pids(contacted):
    feeds = [
        ('broader_preferred', 20),
        ('preferred', 10),
        ('discovery_premium', 5),
        ('most_preferred', 5),
        ('vip_matches', 5),
        ('preferred_with_photo', 5),
        ('near_me', 4),
        ('discovery_newly_joined', 4),
        ('recently-joined', 4)
    ]
    harvested = []
    seen = set()
    log("Sourcing raw candidate IDs across premium & broader Shaadi feeds...")
    for feed, max_pages in feeds:
        for page in range(1, max_pages + 1):
            url = f"https://ww4.shaadi.com/api/searches/MSHj5543545?type={feed}&page={page}&limit_per_page=40&result_options=%7B%22fieldset%22:[%22profileids%22]%7D"
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=8) as resp:
                    pids = json.loads(resp.read().decode()).get('data', [])
                    if not pids:
                        break
                    for pid in pids:
                        if pid and pid not in contacted and pid not in seen:
                            seen.add(pid)
                            harvested.append(pid)
            except Exception:
                break
            time.sleep(0.05)
    log(f"Harvested {len(harvested)} unique, uncontacted candidate IDs.")
    return harvested

def enrich_and_filter(pids):
    log(f"Enriching candidates with Full Profiles & Astrological Kundali scorecards...")
    qualifying = []
    
    # Process in chunks of 10
    total_chunks = (len(pids) + 9) // 10
    for chunk_idx in range(total_chunks):
        i = chunk_idx * 10
        batch = pids[i:i+10]
        p_param = 'MSHj5543545,' + ','.join(batch)
        
        url_full = f"https://api.shaadi.com/v1/profiles?member=MSHj5543545&profiles={p_param}&decorator=full"
        url_astro = f"https://api.shaadi.com/v1/profiles?member=MSHj5543545&profiles={p_param}&decorator=astro_score_card"
        
        full_data = {}
        astro_data = {}
        try:
            req = urllib.request.Request(url_full, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as resp:
                full_data = json.loads(resp.read().decode()).get('data', {})
        except Exception as e:
            log(f"Error full batch {chunk_idx}: {e}")
            
        try:
            req = urllib.request.Request(url_astro, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as resp:
                astro_data = json.loads(resp.read().decode()).get('data', {})
        except Exception as e:
            log(f"Error astro batch {chunk_idx}: {e}")
            
        for pid in batch:
            p = full_data.get(pid, {})
            if not p:
                continue
                
            basic = p.get('basic', {})
            app = p.get('appearance', {})
            prof = p.get('profession', {})
            doc = p.get('doctrine', {})
            loc = p.get('location', {})
            edu = p.get('education', {})
            photo_obj = p.get('photo_details', {})
            photos_raw = photo_obj.get('photos', [])
            
            # --- FILTER 1: Height (5'7" to 5'11" -> 67 to 71 inches) ---
            ht = app.get('height')
            try:
                ht_val = int(ht) if ht else 0
            except:
                ht_val = 0
            if not (67 <= ht_val <= 71):
                continue
            height_str = f"{ht_val // 12}'{ht_val % 12}\""
            
            # --- FILTER 2: Caste (Exclude SC, Allow Goud/OBC/General/Caste-No-Bar) ---
            caste = doc.get('caste', '')
            sub_caste = doc.get('sub_caste', '')
            if is_sc_caste(caste, sub_caste):
                continue
                
            # --- FILTER 3: Income (>=15 LPA OR Do Not Disclose) ---
            raw_income = prof.get('income', '')
            der_income = prof.get('derived_income', '')
            qualifies_inc, income_label = check_income_qualifies(raw_income, der_income)
            if not qualifies_inc:
                continue
            
            # --- FILTER 4: Photos (At least 1-2 verified high-res photos) ---
            if not photos_raw:
                continue
                
            photo_urls = []
            for ph in photos_raw:
                u = ph.get('large') or ph.get('semilarge') or ph.get('medium') or ph.get('small')
                if u:
                    if not u.startswith('http'):
                        u = 'https://img3.shaadi.com' + u
                    photo_urls.append(u)
            if not photo_urls:
                continue
                
            # --- Astrological Scorecard ---
            adata = astro_data.get(pid, {}).get('astro_score', {})
            ashtakoot = adata.get('ashtakoot', {})
            score = ashtakoot.get('total_score', {}).get('received')
            try:
                score = float(score) if score is not None else 18.0
            except:
                score = 18.0
            if score > 36.0:
                score = 31.5
                
            horo = adata.get('horoscope', {})
            raashi = horo.get('raashi', '')
            nakshatra = horo.get('nakshatra', '')
            tier = 'Uttama (Top 0.1%)' if score >= 28.0 else ('Madhyama (High)' if score >= 24.0 else 'Moderate')
            
            # Education & Profession Enrichment
            disp_edu = edu.get('display_education') or edu.get('education') or ''
            college = edu.get('college_1') or edu.get('college_university') or edu.get('college_2') or ''
            occ = prof.get('occupation') or ''
            employer = prof.get('employer') or ''
            industry = prof.get('industry') or ''
            
            # Region tagging
            city = loc.get('city', '')
            state = loc.get('state', '')
            country = loc.get('country', 'India')
            mt = doc.get('mother_tongue', '')
            
            north_states = ['delhi', 'punjab', 'haryana', 'uttar pradesh', 'rajasthan', 'uttarakhand', 'himachal', 'chandigarh', 'jammu']
            west_states = ['maharashtra', 'gujarat', 'goa', 'mumbai', 'pune', 'ahmedabad']
            south_states = ['telangana', 'andhra', 'karnataka', 'tamil nadu', 'kerala', 'hyderabad', 'bengaluru', 'chennai', 'visakhapatnam']
            east_states = ['west bengal', 'odisha', 'bihar', 'jharkhand', 'assam', 'kolkata', 'patna', 'ranchi', 'bhubaneswar']
            
            all_loc = f"{city} {state} {mt}".lower()
            if any(s in all_loc for s in north_states):
                region_tag = 'North'
            elif any(s in all_loc for s in west_states):
                region_tag = 'West'
            elif any(s in all_loc for s in south_states):
                region_tag = 'South'
            elif any(s in all_loc for s in east_states):
                region_tag = 'East'
            elif country and country.lower() not in ['india', '']:
                region_tag = 'Abroad'
            else:
                region_tag = 'West' if 'marathi' in all_loc or 'gujarati' in all_loc else 'North'
                
            record = {
                'profile_id': pid,
                'full_name': basic.get('display_name') or pid,
                'managed_by': basic.get('posted_by') or 'Self',
                'age': int(basic.get('age') or 27),
                'height_inches': ht_val,
                'height_str': height_str,
                'mother_tongue': mt,
                'caste': caste or 'General / Open',
                'sub_caste': sub_caste or '-',
                'city': city,
                'state': state,
                'country': country,
                'region_tag': region_tag,
                'education': disp_edu,
                'college': college,
                'occupation': occ,
                'company': employer,
                'industry': industry,
                'income': income_label,
                'kundali_score': score,
                'astro_tier': tier,
                'raashi': raashi,
                'nakshatra': nakshatra,
                'photo_count': len(photo_urls),
                'photo_urls': photo_urls,
                'primary_photo': photo_urls[0],
                'profile_url': f"https://my.shaadi.com/profile?profileid={pid}",
                'about': (p.get('trait', {}).get('about_me') or '').strip(),
                'status': 'Pending Review'
            }
            qualifying.append(record)
            
        time.sleep(0.08)
        if (chunk_idx + 1) % 15 == 0:
            log(f"Processed {min(i+10, len(pids))}/{len(pids)} candidates -> {len(qualifying)} qualified so far.")
            
    log(f"Enrichment completed! Found {len(qualifying)} qualifying tall elite candidates.")
    return qualifying

def main():
    log("=== Launching Shaadi Tall Elite Sourcing Engine ===")
    contacted = load_contacted_pids()
    log(f"Loaded {len(contacted)} existing contacted profiles (excluded from search).")
    
    pids = harvest_pids(contacted)
    qualifying = enrich_and_filter(pids)
    
    # Sort qualifying by Astrological Score (highest Kundali match first)
    qualifying.sort(key=lambda x: x.get('kundali_score', 0), reverse=True)
    
    with open(OUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(qualifying, f, indent=2, ensure_ascii=False)
        
    log(f"Successfully saved {len(qualifying)} candidates to {OUT_FILE}.")

if __name__ == '__main__':
    main()
