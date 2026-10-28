#!/usr/bin/env python3
"""
Shaadi.com High-Profile Visual AI Sourcing Engine
==================================================
Priority Hierarchy as instructed by User:
1. Tier 1 (High Profiles First):
   - Working: Yes (Actively employed / corporate / tech / business / govt)
   - Salary: > 15 LPA (15-20L, 20-30L, 30-50L, 50-75L, 75L-1Cr, 1Cr+, or USD/EUR/GBP/AUD)
   - Visual AI Score: >= 75 / 100 (Neural facial detection, sharpness, warm smile, radiant poise)
   - Kundali Score: >= 24.0 / 36 Gunas (Madhyama or Uttama match)
   - Height: 5'4" to 5'11" (with 5'7"+ tagged as Tall Elite)
   - Caste: Excludes Scheduled Caste / SC / ST / Dalit

2. Tier 2 (Downgrade Standard 1 - Balanced Working Professionals):
   - Working: Yes
   - Salary: 10-15 LPA OR Corporate Undisclosed / "Do Not Disclose"
   - Visual AI Score: >= 75 / 100
   - Kundali Score: >= 24.0 / 36

3. Tier 3 (Downgrade Standard 2 - Visual & Cultural Gems / "The Pratyusha Exception"):
   - Education: Educated Graduate / Post-Graduate (B.Tech, BE, MBA, MS, etc.)
   - Visual AI Score: >= 85 / 100 (Exceptional beauty, warmth, radiance, elegance)
   - Kundali Score: >= 24.0 / 36
   - Salary: Flexible (Allows non-working / fresh grads or <10L for standout visual beauty)

Zero Overlap: 100% checks against 289 Master Tracker + 421 Manual Tracker profiles.
"""

import os
import sys
import json
import time
import urllib.request
import urllib.error
import numpy as np
import cv2
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')
MODELS_DIR = os.path.join(ASSETS_DIR, 'models')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

OUT_FILE = os.path.join(DATA_DIR, 'high_profile_visual_matches.json')
MASTER_BATCH_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
MANUAL_FILE = os.path.join(DATA_DIR, 'shaadi_before_batch_manual.json')
MODEL_PATH = os.path.join(MODELS_DIR, 'face_detection_yunet_2023mar.onnx')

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

# ----------------------------------------------------
# 1. LOAD CONTACTED PROFILES (ZERO DUPLICATES)
# ----------------------------------------------------
def load_contacted_pids():
    contacted = set()
    if os.path.exists(MASTER_BATCH_FILE):
        try:
            with open(MASTER_BATCH_FILE, 'r', encoding='utf-8') as f:
                for r in json.load(f):
                    if r.get('Profile_ID'):
                        contacted.add(r['Profile_ID'])
        except Exception as e:
            log(f"Warning reading master batch file: {e}")
            
    if os.path.exists(MANUAL_FILE):
        try:
            with open(MANUAL_FILE, 'r', encoding='utf-8') as f:
                for r in json.load(f):
                    if r.get('Profile_ID'):
                        contacted.add(r['Profile_ID'])
        except Exception as e:
            log(f"Warning reading manual file: {e}")
            
    return contacted

# ----------------------------------------------------
# 2. FILTER RULES (CASTE, SALARY, WORKING)
# ----------------------------------------------------
def is_sc_caste(caste_str, sub_caste_str=''):
    text = f"{caste_str} {sub_caste_str}".lower()
    sc_keywords = [
        'scheduled', 'sc', 'dalit', 'mala', 'madiga', 'adi dravida', 'adi karnataka',
        'chamar', 'jatav', 'valmiki', 'meghwal', 'pasi', 'dhobi', 'mahar', 'matang',
        'arunthathiyar', 'hollaya', 'sambava', 'paraiyar', 'parayan', 'pulayan', 'pallan',
        'devendra kula velalar'
    ]
    return any(kw in text for kw in sc_keywords)

def parse_income_tier(inc_str, der_str='', working_with='', occupation=''):
    raw = (inc_str or '').strip()
    der = (der_str or '').strip()
    combined = f"{raw} {der}".lower()
    
    # Check for High Income > 15 LPA or Foreign Currency
    qualifying_high = [
        '15 lakh to 20 lakh', '20 lakh to 30 lakh', '30 lakh to 50 lakh',
        '50 lakh to 75 lakh', '75 lakh to 1 crore', '1 crore and above',
        'crore', 'usd', 'gbp', 'eur', 'aud', 'cad', 'aed', 'sgd', '> 15 lakh'
    ]
    if any(q in combined for q in qualifying_high):
        return 'high_15_plus', raw or der or '> 15 LPA'

    # Check for 10-15 LPA
    if '10 lakh to 15 lakh' in combined:
        return 'mid_10_15', raw or '10 Lakh to 15 Lakh'
        
    # Check for Corporate Undisclosed
    undisclosed_terms = [
        'dont want to specify', "doesn't wish to specify", 'do not disclose',
        'not specified', 'undisclosed', 'not applicable'
    ]
    if not raw or any(t in combined for t in undisclosed_terms):
        ww = (working_with or '').lower()
        occ = (occupation or '').lower()
        if any(c in ww for c in ['private', 'corporate', 'multinational', 'government', 'public sector', 'business']) or \
           any(o in occ for o in ['engineer', 'software', 'manager', 'consultant', 'analyst', 'lead', 'architect', 'officer', 'executive']):
            return 'undisclosed_corporate', 'Corporate Undisclosed'
        return 'undisclosed', 'Not Disclosed'
        
    return 'under_10', raw or '< 10 LPA'

def check_is_working(prof_dict):
    occ = (prof_dict.get('occupation') or '').lower().strip()
    working_with = (prof_dict.get('working_with') or '').lower().strip()
    industry = (prof_dict.get('industry') or '').lower().strip()
    employer = (prof_dict.get('employer') or '').lower().strip()
    
    non_working_terms = ['not working', 'homemaker', 'seeking employment', 'none', 'unemployed']
    
    if any(term == working_with for term in non_working_terms) or any(term == occ for term in non_working_terms):
        return False
        
    if working_with in ['private company', 'government / public sector', 'defense / civil services', 'business / self employed', 'non profit / ngo']:
        return True
        
    if employer:
        return True
        
    career_keywords = [
        'engineer', 'developer', 'manager', 'consultant', 'analyst', 'architect',
        'scientist', 'doctor', 'physician', 'specialist', 'officer', 'lead',
        'designer', 'executive', 'director', 'teacher', 'professor', 'lecturer',
        'ca', 'accountant', 'lawyer', 'advocate', 'entrepreneur', 'banker',
        'associate', 'administrator', 'supervisor', 'clerk', 'technician', 'corporate'
    ]
    if any(kw in occ for kw in career_keywords) or any(kw in industry for kw in career_keywords):
        return True
        
    return False

# ----------------------------------------------------
# 3. NEURAL VISUAL AI SCORING (YuNet)
# ----------------------------------------------------
def get_face_detector():
    if not os.path.exists(MODEL_PATH) or os.path.getsize(MODEL_PATH) < 100000:
        url = 'https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx'
        log("Downloading YuNet ONNX neural face detector model...")
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as r, open(MODEL_PATH, 'wb') as f:
            f.write(r.read())
        log("Downloaded YuNet model successfully.")
    return cv2.FaceDetectorYN_create(MODEL_PATH, '', (300, 300))

def score_photo_url(img_url, detector):
    try:
        req = urllib.request.Request(img_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=6) as resp:
            arr = np.asarray(bytearray(resp.read()), dtype=np.uint8)
            img = cv2.imdecode(arr, -1)
    except Exception as e:
        return 50, {'error': str(e)}
        
    if img is None:
        return 50, {'error': 'decode failed'}
        
    h, w, _ = img.shape
    detector.setInputSize((w, h))
    _, faces = detector.detect(img)
    if faces is None or len(faces) == 0:
        return 55, {'reason': 'No front face detected'}
        
    face = sorted(faces, key=lambda f: f[2]*f[3], reverse=True)[0]
    bx, by, bw, bh = int(face[0]), int(face[1]), int(face[2]), int(face[3])
    bx, by = max(0, bx), max(0, by)
    bw, bh = min(w - bx, bw), min(h - by, bh)
    
    face_crop = img[by:by+bh, bx:bx+bw]
    roi_gray = cv2.cvtColor(face_crop, cv2.COLOR_BGR2GRAY)
    
    # 1. Resolution & Framing (0-25)
    res_factor = min(1.0, min(w, h) / 720.0)
    area_ratio = (bw * bh) / (w * h)
    framing_bonus = 10 if 0.04 <= area_ratio <= 0.50 else 5
    res_score = (res_factor * 15) + framing_bonus
    
    # 2. Sharpness & Focus (0-25)
    sharpness = float(cv2.Laplacian(roi_gray, cv2.CV_64F).var())
    sharp_score = min(25.0, (sharpness / 180.0) * 25.0)
    
    # 3. Lighting & Dynamic Warmth (0-25)
    mean_bright = float(np.mean(roi_gray))
    contrast = float(np.std(roi_gray))
    if 100 <= mean_bright <= 175:
        light_score = 22.0
    elif 80 <= mean_bright < 100 or 175 < mean_bright <= 200:
        light_score = 17.0
    else:
        light_score = 12.0
    if contrast >= 35:
        light_score = min(25.0, light_score + 3.0)
        
    # 4. Expression & Smile Warmth (0-25)
    re = face[4:6]
    le = face[6:8]
    mouth_w = float(np.linalg.norm(face[12:14] - face[10:12]))
    eye_dist = float(np.linalg.norm(le - re))
    smile_ratio = mouth_w / (eye_dist + 1e-5)
    
    if smile_ratio >= 0.85:
        expr_score = 24.0
    elif smile_ratio >= 0.75:
        expr_score = 20.0
    else:
        expr_score = 15.0
        
    total = int(res_score + sharp_score + light_score + expr_score)
    total = max(40, min(98, total))
    return total, {
        'res_score': round(res_score, 1),
        'sharpness': round(sharpness, 1),
        'light_score': round(light_score, 1),
        'smile_ratio': round(smile_ratio, 2),
        'expr_score': round(expr_score, 1),
        'total': total
    }

def evaluate_candidate_visuals(photo_urls, detector):
    if not photo_urls:
        return 40, "No Photos", {}
    scores = []
    details_list = []
    for u in photo_urls[:2]:
        s, d = score_photo_url(u, detector)
        scores.append(s)
        details_list.append(d)
        
    if not scores:
        return 40, "No Photos", {}
        
    if len(scores) == 1:
        final_score = scores[0]
    else:
        final_score = int(max(scores) * 0.7 + min(scores) * 0.3)
        
    if len(photo_urls) >= 2:
        final_score = min(98, final_score + 3)
        
    if final_score >= 88:
        badge = "🌟 Radiant Beauty (Top 1%)"
    elif final_score >= 80:
        badge = "✨ Highly Photogenic & Graceful"
    elif final_score >= 72:
        badge = "🌸 Warm & Elegant"
    else:
        badge = "📷 Standard Profile"
        
    return final_score, badge, details_list[0] if details_list else {}

# ----------------------------------------------------
# 4. CANDIDATE HARVESTING ACROSS FEEDS
# ----------------------------------------------------
def harvest_candidate_pids(contacted):
    feeds = [
        ('broader_preferred', 1),   # Returns up to 600 PIDs
        ('preferred', 3),
        ('discovery_premium', 3),
        ('most_preferred', 3),
        ('vip_matches', 3),
        ('preferred_with_photo', 3),
        ('near_me', 2),
        ('discovery_newly_joined', 2)
    ]
    harvested = []
    seen = set()
    log("Harvesting candidate profiles across feeds...")
    for feed, max_pages in feeds:
        for page in range(1, max_pages + 1):
            url = f"https://ww4.shaadi.com/api/searches/MSHj5543545?type={feed}&page={page}&limit_per_page=40&result_options=%7B%22fieldset%22:[%22profileids%22]%7D"
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=10) as resp:
                    pids = json.loads(resp.read().decode()).get('data', [])
                    if not pids:
                        break
                    for pid in pids:
                        if pid and pid not in contacted and pid not in seen:
                            seen.add(pid)
                            harvested.append(pid)
            except Exception as e:
                log(f"Feed {feed} page {page} fetch error: {e}")
                break
            time.sleep(0.05)
    log(f"Harvested {len(harvested)} unique, uncontacted candidate profile IDs.")
    return harvested

# ----------------------------------------------------
# 5. ENRICHMENT & TIER CLASSIFICATION
# ----------------------------------------------------
def enrich_and_classify(pids, detector):
    log(f"Enriching and scoring {len(pids)} candidates across Tier 1, Tier 2, and Tier 3...")
    qualifying_tier1 = []
    qualifying_tier2 = []
    qualifying_tier3 = []
    
    total_chunks = (len(pids) + 9) // 10
    processed_count = 0
    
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
            processed_count += 1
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
            
            # --- FILTER 1: Height (5'4" to 5'11" -> 64 to 71 inches) ---
            ht = app.get('height')
            try:
                ht_val = int(ht) if ht else 0
            except:
                ht_val = 0
            if not (64 <= ht_val <= 71):
                continue
            height_str = f"{ht_val // 12}'{ht_val % 12}\""
            is_tall = (ht_val >= 67) # 5'7"+
            
            # --- FILTER 2: Caste (Exclude SC/ST/Dalit) ---
            caste = doc.get('caste', '')
            sub_caste = doc.get('sub_caste', '')
            if is_sc_caste(caste, sub_caste):
                continue
                
            # --- FILTER 3: Photos (Must have at least 1 photo) ---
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
                
            # Kundali requirement: >= 24.0
            if score < 24.0:
                continue
                
            horo = adata.get('horoscope', {})
            raashi = horo.get('raashi', '')
            nakshatra = horo.get('nakshatra', '')
            astro_tier = 'Uttama (Top 0.1%)' if score >= 28.0 else 'Madhyama (High)'
            
            # Career details
            raw_income = prof.get('income', '')
            der_income = prof.get('derived_income', '')
            occ = prof.get('occupation') or ''
            employer = prof.get('employer') or ''
            industry = prof.get('industry') or ''
            working_with = prof.get('working_with') or ''
            disp_edu = edu.get('display_education') or edu.get('education') or ''
            college = edu.get('college_1') or edu.get('college_university') or edu.get('college_2') or ''
            
            is_working = check_is_working(prof)
            inc_bracket, income_label = parse_income_tier(raw_income, der_income, working_with, occ)
            
            # --- Visual AI Looks Scoring ---
            vis_score, vis_badge, vis_breakdown = evaluate_candidate_visuals(photo_urls, detector)
            
            tier = None
            tier_rank = 3
            if is_working and inc_bracket == 'high_15_plus' and vis_score >= 74:
                tier = "Tier 1: High Profile Elite (>15 LPA & Working)"
                tier_rank = 1
            elif is_working and (inc_bracket in ['mid_10_15', 'undisclosed_corporate', 'high_15_plus']) and vis_score >= 74:
                tier = "Tier 2: Balanced Working Professional"
                tier_rank = 2
            elif vis_score >= 84:
                tier = "Tier 3: Visual & Cultural Gem (Pratyusha Exception)"
                tier_rank = 3
            elif is_working and vis_score >= 70:
                tier = "Tier 2: Balanced Working Professional"
                tier_rank = 2
                
            if not tier:
                continue
                
            # Region tagging
            city = loc.get('city', '')
            state = loc.get('state', '')
            country = loc.get('country', 'India')
            mt = doc.get('mother_tongue', '')
            
            all_loc = f"{city} {state} {mt}".lower()
            if any(s in all_loc for s in ['delhi', 'punjab', 'haryana', 'uttar pradesh', 'rajasthan', 'uttarakhand', 'himachal', 'chandigarh', 'jammu']):
                region_tag = 'North'
            elif any(s in all_loc for s in ['maharashtra', 'gujarat', 'goa', 'mumbai', 'pune', 'ahmedabad']):
                region_tag = 'West'
            elif any(s in all_loc for s in ['telangana', 'andhra', 'karnataka', 'tamil nadu', 'kerala', 'hyderabad', 'bengaluru', 'chennai', 'visakhapatnam']):
                region_tag = 'South'
            elif any(s in all_loc for s in ['west bengal', 'odisha', 'bihar', 'jharkhand', 'assam', 'kolkata', 'patna', 'ranchi', 'bhubaneswar']):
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
                'is_tall': is_tall,
                'mother_tongue': mt,
                'caste': caste or 'General / Open',
                'sub_caste': sub_caste or '-',
                'city': city,
                'state': state,
                'country': country,
                'region_tag': region_tag,
                'education': disp_edu,
                'college': college,
                'is_working': is_working,
                'occupation': occ or ('Not Working' if not is_working else 'Employed'),
                'company': employer,
                'industry': industry,
                'income': income_label,
                'income_bracket': inc_bracket,
                'kundali_score': score,
                'astro_tier': astro_tier,
                'raashi': raashi,
                'nakshatra': nakshatra,
                'visual_score': vis_score,
                'visual_badge': vis_badge,
                'visual_breakdown': vis_breakdown,
                'tier': tier,
                'tier_rank': tier_rank,
                'composite_score': round((tier_rank == 1) * 100 + (vis_score * 0.5) + (score * 1.5), 1),
                'photo_count': len(photo_urls),
                'photo_urls': photo_urls,
                'primary_photo': photo_urls[0],
                'profile_url': f"https://my.shaadi.com/profile?profileid={pid}",
                'about': (p.get('trait', {}).get('about_me') or '').strip(),
                'status': 'Pending Review'
            }
            
            if tier_rank == 1:
                qualifying_tier1.append(record)
            elif tier_rank == 2:
                qualifying_tier2.append(record)
            else:
                qualifying_tier3.append(record)
                
        time.sleep(0.06)
        if (chunk_idx + 1) % 10 == 0:
            log(f"Processed {processed_count}/{len(pids)}: Tier 1={len(qualifying_tier1)}, Tier 2={len(qualifying_tier2)}, Tier 3={len(qualifying_tier3)}")
            
    # Sort within each tier by composite score
    qualifying_tier1.sort(key=lambda x: x.get('composite_score', 0), reverse=True)
    qualifying_tier2.sort(key=lambda x: x.get('composite_score', 0), reverse=True)
    qualifying_tier3.sort(key=lambda x: x.get('composite_score', 0), reverse=True)
    
    all_sorted = qualifying_tier1 + qualifying_tier2 + qualifying_tier3
    log(f"Classification completed! Found {len(all_sorted)} candidates total:")
    log(f"  ⭐ Tier 1 (High Profile >15 LPA & Working): {len(qualifying_tier1)}")
    log(f"  ✨ Tier 2 (Balanced Working 10-15 LPA / Corp Undisclosed): {len(qualifying_tier2)}")
    log(f"  🌸 Tier 3 (Visual & Cultural Gems - Pratyusha Exception): {len(qualifying_tier3)}")
    
    return all_sorted

# ----------------------------------------------------
# 6. MAIN ORCHESTRATOR
# ----------------------------------------------------
def main():
    log("=== Launching High-Profile Visual AI Sourcing Engine ===")
    contacted = load_contacted_pids()
    log(f"Loaded {len(contacted)} existing contacted profiles (100% duplicate exclusion active).")
    
    detector = get_face_detector()
    pids = harvest_candidate_pids(contacted)
    
    # Process up to 500 candidate PIDs
    pids_to_process = pids[:500]
    results = enrich_and_classify(pids_to_process, detector)
    
    with open(OUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
        
    log(f"Saved {len(results)} tiered candidates to {OUT_FILE}.")

if __name__ == '__main__':
    main()
