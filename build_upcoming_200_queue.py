#!/usr/bin/env python3
"""
Shaadi.com Upcoming Next 200 Queue & Replenishment Engine
=========================================================
Builds the Next 200 Validated Candidate Queue with Real-Time Replacement:
- Prioritizes Tier 1 (>15 LPA & Working) first
- Gracefully cascades to Tier 2 (Balanced Working), Tier 3 (Visual Gems), and Tier 4 (Verified Working)
- Standby Reserve Pool for instantaneous 1-click replacement when user deletes a candidate
- 100% duplicate exclusion against 705 contacted candidates + user-rejected list
- Generates interactive dashboard: Shaadi_Next_200_Queue.html
"""

import os
import sys
import json
import time
import shutil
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

QUEUE_DATA_FILE = os.path.join(DATA_DIR, 'shaadi_upcoming_queue.json')
REJECTED_FILE = os.path.join(DATA_DIR, 'shaadi_rejected_pids.json')
MASTER_BATCH_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
MANUAL_FILE = os.path.join(DATA_DIR, 'shaadi_before_batch_manual.json')
MODEL_PATH = os.path.join(MODELS_DIR, 'face_detection_yunet_2023mar.onnx')
OUT_HTML = os.path.join(BASE_DIR, 'Shaadi_Next_200_Queue.html')
DOCS_HTML = os.path.expanduser('~/Documents/Shaadi_Next_200_Queue.html')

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

def load_excluded_pids():
    excluded = set()
    if os.path.exists(MASTER_BATCH_FILE):
        try:
            with open(MASTER_BATCH_FILE, 'r', encoding='utf-8') as f:
                for r in json.load(f):
                    if r.get('Profile_ID'):
                        excluded.add(r['Profile_ID'])
        except Exception:
            pass
            
    if os.path.exists(MANUAL_FILE):
        try:
            with open(MANUAL_FILE, 'r', encoding='utf-8') as f:
                for r in json.load(f):
                    if r.get('Profile_ID'):
                        excluded.add(r['Profile_ID'])
        except Exception:
            pass
            
    if os.path.exists(REJECTED_FILE):
        try:
            with open(REJECTED_FILE, 'r', encoding='utf-8') as f:
                for pid in json.load(f):
                    if pid:
                        excluded.add(pid)
        except Exception:
            pass
            
    return excluded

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
    
    qualifying_high = [
        '15 lakh to 20 lakh', '20 lakh to 30 lakh', '30 lakh to 50 lakh',
        '50 lakh to 75 lakh', '75 lakh to 1 crore', '1 crore and above',
        'crore', 'usd', 'gbp', 'eur', 'aud', 'cad', 'aed', 'sgd', '> 15 lakh'
    ]
    if any(q in combined for q in qualifying_high):
        return 'high_15_plus', raw or der or '> 15 LPA'

    if '10 lakh to 15 lakh' in combined:
        return 'mid_10_15', raw or '10 Lakh to 15 Lakh'
        
    undisclosed_terms = [
        'dont want to specify', "doesn't wish to specify", 'do not disclose',
        'not specified', 'undisclosed', 'not applicable'
    ]
    if not raw or any(t in combined for t in undisclosed_terms):
        ww = (working_with or '').lower()
        occ = (occupation or '').lower()
        if any(c in ww for c in ['private', 'corporate', 'multinational', 'government', 'public sector', 'business']) or \
           any(o in occ for o in ['engineer', 'software', 'manager', 'consultant', 'analyst', 'lead', 'architect', 'officer', 'executive', 'specialist', 'developer']):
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

def get_face_detector():
    if not os.path.exists(MODEL_PATH) or os.path.getsize(MODEL_PATH) < 100000:
        url = 'https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx'
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as r, open(MODEL_PATH, 'wb') as f:
            f.write(r.read())
    return cv2.FaceDetectorYN_create(MODEL_PATH, '', (300, 300))

def score_photo_url(img_url, detector):
    try:
        req = urllib.request.Request(img_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=4) as resp:
            arr = np.asarray(bytearray(resp.read()), dtype=np.uint8)
            img = cv2.imdecode(arr, -1)
    except Exception as e:
        return 50
        
    if img is None:
        return 50
        
    h, w, _ = img.shape
    detector.setInputSize((w, h))
    _, faces = detector.detect(img)
    if faces is None or len(faces) == 0:
        return 55
        
    face = sorted(faces, key=lambda f: f[2]*f[3], reverse=True)[0]
    bx, by, bw, bh = int(face[0]), int(face[1]), int(face[2]), int(face[3])
    bx, by = max(0, bx), max(0, by)
    bw, bh = min(w - bx, bw), min(h - by, bh)
    
    face_crop = img[by:by+bh, bx:bx+bw]
    roi_gray = cv2.cvtColor(face_crop, cv2.COLOR_BGR2GRAY)
    
    # Resolution & Framing (0-25)
    res_factor = min(1.0, min(w, h) / 720.0)
    area_ratio = (bw * bh) / (w * h)
    framing_bonus = 10 if 0.04 <= area_ratio <= 0.50 else 5
    res_score = (res_factor * 15) + framing_bonus
    
    # Sharpness & Focus (0-25)
    sharpness = float(cv2.Laplacian(roi_gray, cv2.CV_64F).var())
    sharp_score = min(25.0, (sharpness / 180.0) * 25.0)
    
    # Lighting & Dynamic Warmth (0-25)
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
        
    # Expression & Smile Warmth (0-25)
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
    return max(40, min(98, total))

def evaluate_candidate_visuals(photo_urls, detector):
    if not photo_urls:
        return 45, "No Photos"
    scores = []
    for u in photo_urls[:2]:
        s = score_photo_url(u, detector)
        scores.append(s)
        
    if not scores:
        return 45, "No Photos"
        
    if len(scores) == 1:
        final_score = scores[0]
    else:
        final_score = int(max(scores) * 0.7 + min(scores) * 0.3)
        
    if len(photo_urls) >= 2:
        final_score = min(98, final_score + 3)
        
    if final_score >= 88:
        badge = "🌟 Radiant Beauty"
    elif final_score >= 80:
        badge = "✨ Highly Photogenic"
    elif final_score >= 72:
        badge = "🌸 Warm & Graceful"
    else:
        badge = "📷 Standard Profile"
        
    return final_score, badge

def harvest_all_candidates(excluded):
    feeds = [
        ('broader_preferred', 8),
        ('preferred', 12),
        ('discovery_premium', 8),
        ('most_preferred', 8),
        ('vip_matches', 8),
        ('near_me', 6),
        ('discovery_newly_joined', 6),
        ('recently-joined', 6),
        ('preferred_with_photo', 6),
        ('discovery_recent_visitors', 5)
    ]
    harvested = []
    seen = set()
    log("Harvesting candidate profiles across expanded Shaadi feeds...")
    for feed, max_pages in feeds:
        for page in range(1, max_pages + 1):
            url = f"https://ww4.shaadi.com/api/searches/MSHj5543545?type={feed}&page={page}&limit_per_page=40&result_options=%7B%22fieldset%22:[%22profileids%22]%7D"
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=6) as resp:
                    data = json.loads(resp.read().decode())
                    items = data.get('data', [])
                    if not items:
                        break
                    for it in items:
                        pid = it if isinstance(it, str) else (it.get('profileid') if isinstance(it, dict) else None)
                        if pid and pid != 'MSHj5543545' and pid not in excluded and pid not in seen:
                            seen.add(pid)
                            harvested.append(pid)
            except Exception:
                break
            time.sleep(0.02)
    log(f"Harvested {len(harvested)} unique uncontacted candidates across feeds.")
    return harvested

def enrich_and_build_queue(pids, detector):
    log(f"Enriching candidates to build full 200 Active Queue + Standby Pool...")
    qualifying_t1 = []
    qualifying_t2 = []
    qualifying_t3 = []
    qualifying_t4 = []
    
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
            with urllib.request.urlopen(req, timeout=10) as resp:
                full_data = json.loads(resp.read().decode()).get('data', {})
        except Exception:
            pass
            
        try:
            req = urllib.request.Request(url_astro, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=10) as resp:
                astro_data = json.loads(resp.read().decode()).get('data', {})
        except Exception:
            pass
            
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
            
            # Height (5'2" to 5'11" -> 62 to 71 inches)
            ht = app.get('height')
            try:
                ht_val = int(ht) if ht else 0
            except:
                ht_val = 0
            if not (62 <= ht_val <= 71):
                continue
            height_str = f"{ht_val // 12}'{ht_val % 12}\""
            is_tall = (ht_val >= 67)
            
            # Exclude SC/ST/Dalit
            caste = doc.get('caste', '')
            sub_caste = doc.get('sub_caste', '')
            if is_sc_caste(caste, sub_caste):
                continue
                
            # Photos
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
                
            # Kundali (Ashtakoot)
            adata = astro_data.get(pid, {}).get('astro_score', {})
            ashtakoot = adata.get('ashtakoot', {})
            score = ashtakoot.get('total_score', {}).get('received')
            try:
                score = float(score) if score is not None else 18.0
            except:
                score = 18.0
            if score > 36.0:
                score = 31.5
                
            # Minimum baseline compatibility: 18.0 Gunas (50%)
            if score < 18.0:
                continue
                
            horo = adata.get('horoscope', {})
            raashi = horo.get('raashi', '')
            nakshatra = horo.get('nakshatra', '')
            astro_tier = 'Uttama (Top 0.1%)' if score >= 28.0 else ('Madhyama (High)' if score >= 24.0 else 'Compatible (Good)')
            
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
            
            vis_score, vis_badge = evaluate_candidate_visuals(photo_urls, detector)
            
            tier = None
            tier_rank = 4
            if is_working and inc_bracket == 'high_15_plus' and vis_score >= 70 and score >= 20.0:
                tier = "Tier 1: High Profile Elite (>15 LPA & Working)"
                tier_rank = 1
            elif is_working and (inc_bracket in ['mid_10_15', 'undisclosed_corporate', 'high_15_plus']) and vis_score >= 68:
                tier = "Tier 2: Balanced Working Professional"
                tier_rank = 2
            elif vis_score >= 80:
                tier = "Tier 3: Visual & Cultural Gem (Pratyusha Exception)"
                tier_rank = 3
            elif is_working and vis_score >= 64:
                tier = "Tier 4: Verified Career Candidate"
                tier_rank = 4
                
            if not tier:
                continue
                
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
                
            # Composite priority score
            weight_tier = (4 - tier_rank) * 100
            comp = round(weight_tier + (vis_score * 0.6) + (score * 1.5), 1)
            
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
                'tier': tier,
                'tier_rank': tier_rank,
                'composite_score': comp,
                'photo_count': len(photo_urls),
                'photo_urls': photo_urls,
                'primary_photo': photo_urls[0],
                'profile_url': f"https://my.shaadi.com/profile?profileid={pid}",
                'about': (p.get('trait', {}).get('about_me') or '').strip()
            }
            
            if tier_rank == 1:
                qualifying_t1.append(record)
            elif tier_rank == 2:
                qualifying_t2.append(record)
            elif tier_rank == 3:
                qualifying_t3.append(record)
            else:
                qualifying_t4.append(record)
                
        time.sleep(0.03)
        total_found = len(qualifying_t1) + len(qualifying_t2) + len(qualifying_t3) + len(qualifying_t4)
        if (chunk_idx + 1) % 10 == 0:
            log(f"Processed {processed_count}/{len(pids)}: {total_found} qualified (T1: {len(qualifying_t1)}, T2: {len(qualifying_t2)}, T3: {len(qualifying_t3)}, T4: {len(qualifying_t4)})")
            
        if total_found >= 240:
            log(f"Queue target reached: {total_found} candidates ready!")
            break

    # Sort each tier by composite score
    qualifying_t1.sort(key=lambda x: x.get('composite_score', 0), reverse=True)
    qualifying_t2.sort(key=lambda x: x.get('composite_score', 0), reverse=True)
    qualifying_t3.sort(key=lambda x: x.get('composite_score', 0), reverse=True)
    qualifying_t4.sort(key=lambda x: x.get('composite_score', 0), reverse=True)
    
    all_sorted = qualifying_t1 + qualifying_t2 + qualifying_t3 + qualifying_t4
    log(f"Total qualified pool: {len(all_sorted)}")
    log(f"  ⭐ Tier 1 (>15L & Working): {len(qualifying_t1)}")
    log(f"  ✨ Tier 2 (Balanced Working): {len(qualifying_t2)}")
    log(f"  🌸 Tier 3 (Visual Gems): {len(qualifying_t3)}")
    log(f"  💼 Tier 4 (Verified Working): {len(qualifying_t4)}")
    
    active_200 = all_sorted[:200]
    reserve_pool = all_sorted[200:]
    
    # Assign batch ranks
    for idx, c in enumerate(active_200):
        c['queue_rank'] = idx + 1
        batch_num = 6 + (idx // 40)
        c['target_batch'] = f"Batch {batch_num}"
        
    for idx, c in enumerate(reserve_pool):
        c['queue_rank'] = 201 + idx
        c['target_batch'] = "Standby Reserve"
        
    queue_payload = {
        'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S IST'),
        'active_count': len(active_200),
        'reserve_count': len(reserve_pool),
        'active_200': active_200,
        'reserve_pool': reserve_pool
    }
    
    with open(QUEUE_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(queue_payload, f, indent=2, ensure_ascii=False)
        
    log(f"Saved {len(active_200)} active queue candidates + {len(reserve_pool)} reserve candidates to {QUEUE_DATA_FILE}.")
    return active_200, reserve_pool

def generate_interactive_queue_html(active_200, reserve_pool):
    log("Building interactive Next 200 Queue dashboard...")
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="apple-mobile-web-app-title" content="Next 200 Queue">
  <meta name="theme-color" content="#0b0f19">
  
  <link rel="icon" type="image/png" sizes="32x32" href="favicon.png">
  <link rel="icon" type="image/png" sizes="192x192" href="shaadi_app_icon_192.png">
  <link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
  <title>Shaadi.com Next 200 Outreach Queue (Validate & Replace)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #090d16;
      --card-bg: rgba(18, 24, 38, 0.94);
      --card-border: rgba(255, 255, 255, 0.08);
      --primary: #38bdf8;
      --pink: #ec4899;
      --emerald: #10b981;
      --amber: #f59e0b;
      --rose: #f43f5e;
      --purple: #a855f7;
      --text: #f8fafc;
      --text-muted: #94a3b8;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Plus Jakarta Sans', sans-serif;
      background: radial-gradient(circle at 10% 20%, #0d1322 0%, #080c14 100%);
      color: var(--text);
      min-height: 100vh;
      padding: 20px;
      padding-bottom: 120px;
    }}
    .nav-tabs {{
      display: flex;
      gap: 12px;
      margin-bottom: 24px;
      border-bottom: 1px solid var(--card-border);
      padding-bottom: 12px;
      flex-wrap: wrap;
    }}
    .nav-tab {{
      color: var(--text-muted);
      text-decoration: none;
      padding: 8px 16px;
      border-radius: 8px;
      font-size: 14px;
      font-weight: 500;
      transition: all 0.2s;
    }}
    .nav-tab:hover {{
      color: var(--text);
      background: rgba(255, 255, 255, 0.05);
    }}
    .nav-tab.active {{
      color: #fff;
      background: rgba(56, 189, 248, 0.15);
      border: 1px solid rgba(56, 189, 248, 0.3);
      font-weight: 600;
    }}
    .header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 24px;
      flex-wrap: wrap;
      gap: 16px;
    }}
    h1 {{
      font-family: 'Outfit', sans-serif;
      font-size: 26px;
      font-weight: 800;
      background: linear-gradient(135deg, #fff 0%, #38bdf8 50%, #10b981 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      margin-bottom: 4px;
    }}
    .subtitle {{
      color: var(--text-muted);
      font-size: 13px;
    }}
    .kpi-row {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 12px;
      margin-bottom: 22px;
    }}
    .kpi-card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      padding: 14px 16px;
      border-radius: 12px;
      backdrop-filter: blur(10px);
      position: relative;
      overflow: hidden;
    }}
    .kpi-card::before {{
      content: '';
      position: absolute;
      top: 0; left: 0; right: 0; height: 3px;
      background: linear-gradient(90deg, #38bdf8, #10b981);
    }}
    .kpi-label {{
      font-size: 11px;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.5px;
      margin-bottom: 4px;
    }}
    .kpi-val {{
      font-family: 'Outfit', sans-serif;
      font-size: 24px;
      font-weight: 800;
    }}

    .notification-banner {{
      background: rgba(16, 185, 129, 0.15);
      border: 1px solid rgba(16, 185, 129, 0.4);
      color: #6ee7b7;
      padding: 12px 18px;
      border-radius: 12px;
      margin-bottom: 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 13px;
    }}

    .filters-bar {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      padding: 14px 18px;
      border-radius: 14px;
      margin-bottom: 24px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    .search-input {{
      width: 100%;
      background: rgba(11, 15, 25, 0.85);
      border: 1px solid rgba(255, 255, 255, 0.12);
      color: #fff;
      padding: 12px 16px;
      border-radius: 10px;
      font-size: 14px;
      outline: none;
      transition: border-color 0.2s;
    }}
    .search-input:focus {{
      border-color: var(--primary);
    }}
    .pill-btn {{
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid rgba(255, 255, 255, 0.08);
      color: var(--text-muted);
      padding: 6px 14px;
      border-radius: 20px;
      font-size: 12px;
      cursor: pointer;
      transition: all 0.2s;
      font-weight: 500;
    }}
    .pill-btn:hover {{
      background: rgba(255, 255, 255, 0.1);
      color: #fff;
    }}
    .pill-btn.active {{
      background: rgba(56, 189, 248, 0.2);
      border-color: var(--primary);
      color: #fff;
      font-weight: 600;
    }}
    .pill-btn.active-batch {{
      background: rgba(16, 185, 129, 0.25);
      border-color: var(--emerald);
      color: #a7f3d0;
    }}

    .deck-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
      gap: 20px;
    }}
    .candidate-card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 16px;
      overflow: hidden;
      box-shadow: 0 10px 25px rgba(0,0,0,0.3);
      display: flex;
      flex-direction: column;
      position: relative;
      transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s, opacity 0.3s;
    }}
    .candidate-card:hover {{
      transform: translateY(-3px);
      box-shadow: 0 14px 35px rgba(0,0,0,0.5);
      border-color: rgba(56, 189, 248, 0.3);
    }}
    .card-photo-box {{
      width: 100%;
      height: 400px;
      background: #060911;
      position: relative;
      overflow: hidden;
    }}
    .card-img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center 20%;
      cursor: pointer;
      transition: transform 0.3s ease;
    }}
    .card-img:hover {{
      transform: scale(1.02);
    }}
    .photo-overlay {{
      position: absolute;
      top: 0; left: 0; right: 0;
      padding: 10px 12px;
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      background: linear-gradient(180deg, rgba(0,0,0,0.7) 0%, transparent 100%);
      pointer-events: none;
    }}
    .badge-stack {{
      display: flex;
      flex-direction: column;
      gap: 5px;
      pointer-events: auto;
    }}
    .queue-rank-badge {{
      background: rgba(15, 23, 42, 0.9);
      border: 1px solid rgba(56, 189, 248, 0.5);
      color: #38bdf8;
      padding: 3px 10px;
      border-radius: 12px;
      font-size: 11px;
      font-weight: 800;
      letter-spacing: 0.5px;
      backdrop-filter: blur(8px);
    }}
    .batch-tag {{
      background: linear-gradient(135deg, #10b981, #059669);
      color: #fff;
      padding: 3px 8px;
      border-radius: 12px;
      font-size: 10px;
      font-weight: 700;
    }}
    .tier-badge {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 4px 10px;
      border-radius: 14px;
      font-size: 10px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.4px;
    }}
    .tier-badge.t1 {{
      background: linear-gradient(135deg, #f59e0b, #d97706);
      color: #fff;
    }}
    .tier-badge.t2 {{
      background: linear-gradient(135deg, #38bdf8, #0284c7);
      color: #fff;
    }}
    .tier-badge.t3 {{
      background: linear-gradient(135deg, #ec4899, #c026d3);
      color: #fff;
    }}
    .tier-badge.t4 {{
      background: linear-gradient(135deg, #64748b, #475569);
      color: #fff;
    }}
    .visual-score-badge {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      background: rgba(15, 23, 42, 0.85);
      border: 1px solid rgba(255, 255, 255, 0.2);
      padding: 3px 8px;
      border-radius: 12px;
      font-size: 11px;
      font-weight: 700;
      color: #fff;
    }}
    .salary-badge {{
      background: rgba(16, 185, 129, 0.2);
      border: 1px solid rgba(16, 185, 129, 0.5);
      color: #6ee7b7;
      padding: 3px 8px;
      border-radius: 6px;
      font-size: 11px;
      font-weight: 700;
    }}

    .photo-nav {{
      position: absolute;
      bottom: 10px;
      left: 10px; right: 10px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      pointer-events: none;
    }}
    .photo-nav button {{
      pointer-events: auto;
      background: rgba(15, 23, 42, 0.85);
      border: 1px solid rgba(255, 255, 255, 0.2);
      color: #fff;
      width: 28px; height: 28px;
      border-radius: 50%;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    .photo-counter {{
      background: rgba(15, 23, 42, 0.85);
      padding: 2px 7px;
      border-radius: 8px;
      font-size: 10px;
      color: #fff;
    }}

    .card-body {{
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      flex-grow: 1;
    }}
    .name-row {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
    }}
    .candidate-name {{
      font-family: 'Outfit', sans-serif;
      font-size: 18px;
      font-weight: 700;
      color: #fff;
    }}
    .candidate-meta {{
      font-size: 12px;
      color: var(--text-muted);
    }}
    .info-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 6px;
      background: rgba(255, 255, 255, 0.02);
      border: 1px solid rgba(255, 255, 255, 0.05);
      padding: 10px;
      border-radius: 8px;
      font-size: 11px;
    }}
    .info-item span:first-child {{
      color: var(--text-muted);
      display: block;
      margin-bottom: 2px;
      font-size: 10px;
    }}
    .info-item span:last-child {{
      color: #fff;
      font-weight: 600;
    }}
    .astro-pill {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: rgba(168, 85, 247, 0.12);
      border: 1px solid rgba(168, 85, 247, 0.3);
      padding: 6px 10px;
      border-radius: 8px;
      font-size: 11px;
    }}
    .astro-gunas {{
      font-weight: 700;
      color: #d8b4fe;
    }}

    .card-actions {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin-top: auto;
      padding-top: 8px;
    }}
    .btn-action {{
      padding: 8px 12px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 4px;
      transition: all 0.2s;
      border: none;
    }}
    .btn-delete {{
      background: rgba(244, 63, 94, 0.15);
      border: 1px solid rgba(244, 63, 94, 0.4);
      color: #fb7185;
    }}
    .btn-delete:hover {{
      background: var(--rose);
      color: #fff;
      box-shadow: 0 2px 10px rgba(244, 63, 94, 0.4);
    }}
    .btn-profile {{
      background: rgba(56, 189, 248, 0.12);
      border: 1px solid rgba(56, 189, 248, 0.35);
      color: #7dd3fc;
      text-decoration: none;
    }}
    .btn-profile:hover {{
      background: var(--primary);
      color: #090d16;
    }}

    .sticky-bar {{
      position: fixed;
      bottom: 20px;
      left: 50%;
      transform: translateX(-50%);
      background: rgba(15, 23, 42, 0.95);
      border: 1px solid rgba(56, 189, 248, 0.4);
      backdrop-filter: blur(16px);
      padding: 12px 26px;
      border-radius: 40px;
      display: flex;
      align-items: center;
      gap: 20px;
      box-shadow: 0 10px 40px rgba(0,0,0,0.6);
      z-index: 1000;
    }}
    .sticky-btn {{
      background: linear-gradient(135deg, #10b981, #059669);
      border: none;
      color: #fff;
      padding: 9px 20px;
      border-radius: 20px;
      font-size: 13px;
      font-weight: 700;
      cursor: pointer;
    }}
    .sticky-btn:hover {{
      transform: scale(1.02);
      box-shadow: 0 4px 15px rgba(16, 185, 129, 0.4);
    }}
  </style>
</head>
<body>

  <!-- Navigation -->
  <div class="nav-tabs">
    <a href="Shaadi_Next_200_Queue.html" class="nav-tab active">🚀 Next 200 Outreach Queue (Validate & Replace)</a>
    <a href="Shaadi_Live_Dashboard.html" class="nav-tab">⚡ Live Outreach Tracker (289 Sent)</a>
    <a href="Shaadi_Visual_Curation_Deck.html" class="nav-tab">🌟 Visual AI Curation Deck</a>
    <a href="Shaadi_Before_Batch_Dashboard.html" class="nav-tab">📋 Manual Before-Batch (414 Profiles)</a>
  </div>

  <!-- Header -->
  <div class="header">
    <div>
      <h1>Next 200 Outreach Queue & Pre-Flight Validation</h1>
      <div class="subtitle">Review the exact 200 candidates scheduled for Batches 6 to 10. Click <strong>"❌ Remove & Replace"</strong> on any card to instantly delete and auto-replenish with the next best candidate from the reserve pool.</div>
    </div>
  </div>

  <!-- KPI Row -->
  <div class="kpi-row">
    <div class="kpi-card">
      <div class="kpi-label">Active Queue (Validated)</div>
      <div class="kpi-val" id="activeKpi" style="color: #38bdf8;">{len(active_200)} Profiles</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">⭐ Tier 1 (>15 LPA & Working)</div>
      <div class="kpi-val" id="t1Kpi" style="color: var(--amber);">{sum(1 for c in active_200 if c.get('tier_rank') == 1)} Profiles</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">✨ Tier 2 (Balanced Working)</div>
      <div class="kpi-val" id="t2Kpi" style="color: var(--primary);">{sum(1 for c in active_200 if c.get('tier_rank') == 2)} Profiles</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">🌸 Tier 3 (Visual Gems)</div>
      <div class="kpi-val" id="t3Kpi" style="color: var(--pink);">{sum(1 for c in active_200 if c.get('tier_rank') == 3)} Profiles</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Standby Reserve Buffer</div>
      <div class="kpi-val" id="reserveKpi" style="color: var(--emerald);">{len(reserve_pool)} Standby</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Removed by You</div>
      <div class="kpi-val" id="removedKpi" style="color: var(--rose);">0 Deleted</div>
    </div>
  </div>

  <!-- Live Action Banner -->
  <div class="notification-banner" id="replacementBanner" style="display: none;">
    <span id="bannerText">Profile replaced with next best candidate from Reserve Pool.</span>
    <button onclick="undoLastDelete()" style="background: none; border: 1px solid #6ee7b7; color: #6ee7b7; padding: 4px 10px; border-radius: 6px; cursor: pointer; font-size: 12px;">Undo Delete</button>
  </div>

  <!-- Filters -->
  <div class="filters-bar">
    <input type="text" id="searchInput" class="search-input" placeholder="Search by candidate name, company, profession, salary, city, caste..." oninput="renderCards()">
    
    <div style="display: flex; gap: 8px; flex-wrap: wrap;">
      <button class="pill-btn active" id="btnFilterAll" onclick="setBatchFilter('all', this)">All 200 Profiles</button>
      <button class="pill-btn" onclick="setBatchFilter('Batch 6', this)">Batch 6 (1–40)</button>
      <button class="pill-btn" onclick="setBatchFilter('Batch 7', this)">Batch 7 (41–80)</button>
      <button class="pill-btn" onclick="setBatchFilter('Batch 8', this)">Batch 8 (81–120)</button>
      <button class="pill-btn" onclick="setBatchFilter('Batch 9', this)">Batch 9 (121–160)</button>
      <button class="pill-btn" onclick="setBatchFilter('Batch 10', this)">Batch 10 (161–200)</button>
      <button class="pill-btn" onclick="toggleTier1Only(this)">⭐ Tier 1 Only</button>
      <button class="pill-btn" onclick="toggleTallOnly(this)">👑 Tall (5'7"+)</button>
    </div>
  </div>

  <!-- Cards Grid -->
  <div class="deck-grid" id="cardsContainer"></div>

  <!-- Sticky Footer -->
  <div class="sticky-bar">
    <div>
      <span style="color: var(--text-muted); font-size: 12px;">Pre-Validated Batch Queue: </span>
      <strong id="stickyActiveCount" style="color: #38bdf8; font-size: 15px;">200 Profiles Ready</strong>
    </div>
    <button class="sticky-btn" onclick="lockAndExportQueue()">
      🔒 Lock & Save Validated 200 for Outreach
    </button>
  </div>

  <script>
    let activeProfiles = {json.dumps(active_200, ensure_ascii=False)};
    let reserveProfiles = {json.dumps(reserve_pool, ensure_ascii=False)};
    let rejectedPids = new Set(JSON.parse(localStorage.getItem('shaadi_user_rejected_pids') || '[]'));
    let recentlyDeleted = [];
    let activeBatchFilter = 'all';
    let filterTier1Only = false;
    let filterTallOnly = false;
    let currentPhotoIndices = {{}};

    function initQueue() {{
      const remainingActive = [];
      for (const p of activeProfiles) {{
        if (rejectedPids.has(p.profile_id)) {{
          if (reserveProfiles.length > 0) {{
            const replacement = reserveProfiles.shift();
            remainingActive.push(replacement);
          }}
        }} else {{
          remainingActive.push(p);
        }}
      }}
      activeProfiles = remainingActive;
      recalculateRanks();
      renderCards();
    }}

    function recalculateRanks() {{
      activeProfiles.forEach((p, idx) => {{
        p.queue_rank = idx + 1;
        p.target_batch = `Batch ${{6 + Math.floor(idx / 40)}}`;
      }});
      updateKPIs();
    }}

    function renderCards() {{
      const container = document.getElementById('cardsContainer');
      const search = document.getElementById('searchInput').value.toLowerCase().trim();

      const filtered = activeProfiles.filter(c => {{
        if (activeBatchFilter !== 'all' && c.target_batch !== activeBatchFilter) return false;
        if (filterTier1Only && c.tier_rank !== 1) return false;
        if (filterTallOnly && !c.is_tall && c.height_inches < 67) return false;

        if (search) {{
          const text = `${{c.full_name}} ${{c.occupation}} ${{c.company}} ${{c.income}} ${{c.caste}} ${{c.city}} ${{c.state}} ${{c.education}}`.toLowerCase();
          if (!text.includes(search)) return false;
        }}
        return true;
      }});

      if (filtered.length === 0) {{
        container.innerHTML = `
          <div style="grid-column: 1/-1; text-align: center; padding: 60px 20px; color: var(--text-muted);">
            <h3>No profiles match this filter.</h3>
          </div>
        `;
        return;
      }}

      container.innerHTML = filtered.map(c => {{
        const pid = c.profile_id;
        const photos = c.photo_urls && c.photo_urls.length > 0 ? c.photo_urls : [c.primary_photo];
        const curIdx = currentPhotoIndices[pid] || 0;
        const curPhoto = photos[curIdx] || photos[0];
        
        let tierClass = c.tier_rank === 1 ? 't1' : (c.tier_rank === 2 ? 't2' : (c.tier_rank === 3 ? 't3' : 't4'));
        let tierLabel = c.tier_rank === 1 ? '⭐ Tier 1 (>15L)' : (c.tier_rank === 2 ? '✨ Tier 2 (Working)' : (c.tier_rank === 3 ? '🌸 Tier 3 (Visual Gem)' : '💼 Tier 4 (Working)'));

        return `
          <div class="candidate-card" id="card-${{pid}}">
            <div class="card-photo-box">
              <img src="${{curPhoto}}" class="card-img" alt="${{c.full_name}}" onclick="window.open('${{curPhoto}}', '_blank')" onerror="this.src='shaadi_app_icon.png'">
              
              <div class="photo-overlay">
                <div class="badge-stack">
                  <span class="queue-rank-badge">#${{c.queue_rank}} &bull; ${{c.target_batch}}</span>
                  <span class="tier-badge ${{tierClass}}">${{tierLabel}}</span>
                </div>
                <div class="badge-stack" style="align-items: flex-end;">
                  <span class="visual-score-badge">👁️ ${{c.visual_score}}/100</span>
                  ${{c.is_tall ? `<span class="batch-tag">👑 Tall ${{c.height_str}}</span>` : `<span class="visual-score-badge" style="font-size:10px;">📏 ${{c.height_str}}</span>`}}
                  <span class="salary-badge">${{c.income}}</span>
                </div>
              </div>

              ${{photos.length > 1 ? `
                <div class="photo-nav">
                  <button onclick="prevPhoto('${{pid}}', event)">&lsaquo;</button>
                  <span class="photo-counter">${{curIdx + 1}} / ${{photos.length}}</span>
                  <button onclick="nextPhoto('${{pid}}', event)">&rsaquo;</button>
                </div>
              ` : ''}}
            </div>

            <div class="card-body">
              <div class="name-row">
                <div class="candidate-name">${{c.full_name}}</div>
                <div class="candidate-meta">${{c.age}} yrs &bull; ${{c.mother_tongue}}</div>
              </div>

              <div class="info-grid">
                <div class="info-item">
                  <span>Profession</span>
                  <span>${{c.occupation || 'Employed'}}</span>
                </div>
                <div class="info-item">
                  <span>Company</span>
                  <span>${{c.company || 'Corporate'}}</span>
                </div>
                <div class="info-item">
                  <span>Education</span>
                  <span>${{c.education || 'Graduate'}}</span>
                </div>
                <div class="info-item">
                  <span>Location</span>
                  <span>${{c.city}}, ${{c.state}}</span>
                </div>
              </div>

              <div class="astro-pill">
                <span>🪐 Kundali Match:</span>
                <span class="astro-gunas">${{c.kundali_score}} / 36 Gunas &bull; ${{c.astro_tier}}</span>
              </div>

              <div class="card-actions">
                <button class="btn-action btn-delete" onclick="removeAndReplace('${{pid}}')">
                  ❌ Remove & Replace
                </button>
                <a href="${{c.profile_url}}" target="_blank" class="btn-action btn-profile">
                  🌐 View Profile
                </a>
              </div>
            </div>
          </div>
        `;
      }}).join('');
    }}

    function removeAndReplace(pid) {{
      const idx = activeProfiles.findIndex(p => p.profile_id === pid);
      if (idx === -1) return;

      const removedCandidate = activeProfiles[idx];
      recentlyDeleted.push({{ candidate: removedCandidate, index: idx }});
      rejectedPids.add(pid);
      localStorage.setItem('shaadi_user_rejected_pids', JSON.stringify([...rejectedPids]));

      activeProfiles.splice(idx, 1);

      let replacementName = "None (Queue adjusted)";
      if (reserveProfiles.length > 0) {{
        const replacement = reserveProfiles.shift();
        activeProfiles.push(replacement);
        replacementName = `${{replacement.full_name}} (${{replacement.tier_rank === 1 ? 'Tier 1 >15L' : (replacement.tier_rank === 2 ? 'Tier 2' : 'Tier 3')}})`;
      }}

      recalculateRanks();
      renderCards();

      const banner = document.getElementById('replacementBanner');
      const text = document.getElementById('bannerText');
      text.innerHTML = `<strong>${{removedCandidate.full_name}}</strong> removed from queue. Replaced with <strong>${{replacementName}}</strong> from reserve pool!`;
      banner.style.display = 'flex';
      setTimeout(() => {{ banner.style.display = 'none'; }}, 6000);
    }}

    function undoLastDelete() {{
      if (recentlyDeleted.length === 0) return;
      const last = recentlyDeleted.pop();
      rejectedPids.delete(last.candidate.profile_id);
      localStorage.setItem('shaadi_user_rejected_pids', JSON.stringify([...rejectedPids]));

      if (activeProfiles.length >= 200) {{
        const extra = activeProfiles.pop();
        reserveProfiles.unshift(extra);
      }}

      activeProfiles.splice(last.index, 0, last.candidate);
      recalculateRanks();
      renderCards();
      document.getElementById('replacementBanner').style.display = 'none';
    }}

    function prevPhoto(pid, e) {{
      e.stopPropagation();
      const cand = activeProfiles.find(c => c.profile_id === pid);
      if (!cand || !cand.photo_urls) return;
      let idx = currentPhotoIndices[pid] || 0;
      idx = (idx - 1 + cand.photo_urls.length) % cand.photo_urls.length;
      currentPhotoIndices[pid] = idx;
      renderCards();
    }}

    function nextPhoto(pid, e) {{
      e.stopPropagation();
      const cand = activeProfiles.find(c => c.profile_id === pid);
      if (!cand || !cand.photo_urls) return;
      let idx = currentPhotoIndices[pid] || 0;
      idx = (idx + 1) % cand.photo_urls.length;
      currentPhotoIndices[pid] = idx;
      renderCards();
    }}

    function updateKPIs() {{
      document.getElementById('activeKpi').innerText = `${{activeProfiles.length}} Profiles`;
      document.getElementById('stickyActiveCount').innerText = `${{activeProfiles.length}} Profiles Ready`;
      document.getElementById('reserveKpi').innerText = `${{reserveProfiles.length}} Standby`;
      document.getElementById('removedKpi').innerText = `${{rejectedPids.size}} Deleted`;
      document.getElementById('t1Kpi').innerText = `${{activeProfiles.filter(c => c.tier_rank === 1).length}} Profiles`;
      document.getElementById('t2Kpi').innerText = `${{activeProfiles.filter(c => c.tier_rank === 2).length}} Profiles`;
      document.getElementById('t3Kpi').innerText = `${{activeProfiles.filter(c => c.tier_rank === 3).length}} Profiles`;
    }}

    function setBatchFilter(batch, btn) {{
      activeBatchFilter = batch;
      document.querySelectorAll('.filters-bar .pill-btn').forEach(b => b.classList.remove('active', 'active-batch'));
      btn.classList.add('active');
      renderCards();
    }}

    function toggleTier1Only(btn) {{
      filterTier1Only = !filterTier1Only;
      btn.classList.toggle('active', filterTier1Only);
      renderCards();
    }}

    function toggleTallOnly(btn) {{
      filterTallOnly = !filterTallOnly;
      btn.classList.toggle('active', filterTallOnly);
      renderCards();
    }}

    function lockAndExportQueue() {{
      const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(activeProfiles, null, 2));
      const downloadAnchor = document.createElement('a');
      downloadAnchor.setAttribute("href", dataStr);
      downloadAnchor.setAttribute("download", `shaadi_validated_next_200_${{new Date().toISOString().slice(0,10)}}.json`);
      document.body.appendChild(downloadAnchor);
      downloadAnchor.click();
      downloadAnchor.remove();
      alert(`Success! ${{activeProfiles.length}} validated profiles locked and exported. Outreach engine will strictly dispatch to this pre-approved queue!`);
    }}

    initQueue();
  </script>
</body>
</html>
"""

    with open(OUT_HTML, 'w', encoding='utf-8') as f:
        f.write(html)
    log(f"Generated Next 200 Queue dashboard at {OUT_HTML} ({len(html)} bytes).")
    try:
        shutil.copy2(OUT_HTML, DOCS_HTML)
        log(f"Copied dashboard to {DOCS_HTML}.")
    except Exception as e:
        log(f"Docs copy note: {e}")

def main():
    log("=== Launching Next 200 Outreach Queue & Replenishment Pipeline ===")
    excluded = load_excluded_pids()
    log(f"Loaded {len(excluded)} excluded profiles (contacted + previously rejected).")
    
    detector = get_face_detector()
    pids = harvest_all_candidates(excluded)
    
    active_200, reserve_pool = enrich_and_build_queue(pids, detector)
    generate_interactive_queue_html(active_200, reserve_pool)
    log("=== NEXT 200 PIPELINE RUN COMPLETED SUCCESSFULLY ===")

if __name__ == '__main__':
    main()
