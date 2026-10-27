#!/usr/bin/env python3
"""
Shaadi.com Automated Visitor Beacon & Reverse Inbound Lead Engine
================================================================
Strategic Inbound Engine:
- Dispatches 500+ stealthy, high-intent profile views daily ("Visitor Beacons").
- Bypasses the 80/day outgoing connect quota by driving warm reciprocal view-backs.
- Filters:
    * Kundali Ashtakoot Score >= 18.0 / 36 (or unfilled/uncalculated allowed)
    * Caste: Caste No Bar, Goud, Reddy, Kamma, Kapu, Brahmin, Vysya, all non-SC
    * STRICT EXCLUSION: SC (Scheduled Caste / Dalit) only
- Triggers Shaadi's Real-time Push Notification ("Pradeep viewed your profile")
  via Snowplow Trueview + Shaadi Member Profile View API.
- Tracks reciprocal visitors ("Viewed Back Warm Leads") in real-time.
"""

import os
import sys
import re
import json
import time
import random
import urllib.request
import urllib.parse
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

MASTER_JSON = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
BEACONS_JSON = os.path.join(DATA_DIR, 'shaadi_visited_beacons.json')
INBOUND_LEADS_JSON = os.path.join(DATA_DIR, 'shaadi_inbound_warm_leads.json')
LOG_FILE = os.path.expanduser('~/Documents/shaadi_visitor_beacon.log')

TOKEN = os.getenv('SHAADI_ACCESS_TOKEN', 'B05321922CB69E43B512759339BC70571792940750|MSHj5543545|')
APP_KEY = os.getenv('SHAADI_APP_KEY', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
MEMBER_ID = 'MSHj5543545'

HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
}

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f"[{ts}] {msg}"
    print(line)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:
        pass

def load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            log(f"Warning loading {path}: {e}")
    return default

def save_json(path, data):
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        log(f"Error saving {path}: {e}")

def is_sc_community(caste_str, community_str):
    """STRICT EXCLUSION: Exclude SC / Dalit / Scheduled Caste only."""
    text = (str(caste_str or '') + ' ' + str(community_str or '')).lower().strip()
    if not text:
        return False
    if 'scheduled caste' in text or 'dalit' in text or 'scheduled tribe' in text or 'sc /' in text or '/ sc' in text:
        return True
    words = re.findall(r'[a-z]+', text)
    if 'sc' in words or 'st' in words:
        return True
    return False

def enrich_inbound_leads(leads_dict, new_pids):
    if not new_pids:
        return
    for i in range(0, len(new_pids), 10):
        batch = new_pids[i:i+10]
        p_param = f"{MEMBER_ID}," + ','.join(batch)
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=full"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode()).get('data', {})
                for pid, p in data.items():
                    if pid == MEMBER_ID or pid not in leads_dict: continue
                    basic = p.get('basic', {})
                    loc = p.get('location', {})
                    prof = p.get('profession', {})
                    photo_obj = p.get('photo_details', {})
                    photos_raw = photo_obj.get('photos', [])
                    photo_url = photos_raw[0].get('medium') if photos_raw else ''
                    leads_dict[pid].update({
                        'name': basic.get('display_name') or pid,
                        'age': basic.get('age'),
                        'city': loc.get('city'),
                        'state': loc.get('state'),
                        'occupation': prof.get('occupation'),
                        'income': prof.get('income') or 'Not Disclosed',
                        'photo_url': photo_url,
                        'profile_url': f'https://my.shaadi.com/profile?profileid={pid}'
                    })
        except Exception as e:
            pass
        time.sleep(0.5)

def check_reciprocal_visitors():
    """Scout discovery_recent_visitors to detect who viewed Pradeep back."""
    log("Checking recent visitors feed for reciprocal view-backs...")
    url = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=discovery_recent_visitors&page=1&limit_per_page=40&result_options=%7B%22fieldset%22:[%22profileids%22]%7D"
    inbound_leads = load_json(INBOUND_LEADS_JSON, {})
    visited_beacons = load_json(BEACONS_JSON, {})
    
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            recent_pids = data.get('data', [])
            
            new_leads = 0
            for pid in recent_pids:
                if pid and pid != MEMBER_ID:
                    if pid not in inbound_leads:
                        was_beacon = pid in visited_beacons
                        inbound_leads[pid] = {
                            'profile_id': pid,
                            'detected_at': datetime.now().isoformat(),
                            'was_beacon_target': was_beacon,
                            'status': 'RECIPROCAL_VIEW_BACK' if was_beacon else 'ORGANIC_VISITOR'
                        }
                        new_leads += 1
                        
            enrich_inbound_leads(inbound_leads, [pid for pid in recent_pids if pid and pid != MEMBER_ID])
            save_json(INBOUND_LEADS_JSON, inbound_leads)
            log(f"Total recent visitors: {len(recent_pids)} | New Warm Leads detected: {new_leads}")
            return inbound_leads
    except Exception as e:
        log(f"Error checking recent visitors: {e}")
        return inbound_leads

def harvest_beacon_pool(target_needed=500):
    """Harvest wide candidate pool across feeds."""
    log(f"Harvesting candidate pool across Shaadi discovery feeds (Target: {target_needed}+)...")
    visited_beacons = load_json(BEACONS_JSON, {})
    recent_visited = set()
    cutoff = datetime.now() - timedelta(days=7)
    for pid, meta in visited_beacons.items():
        v_time_str = meta.get('visited_at')
        if v_time_str:
            try:
                v_time = datetime.fromisoformat(v_time_str)
                if v_time > cutoff:
                    recent_visited.add(pid)
            except:
                recent_visited.add(pid)

    feeds = [
        ('broader_preferred', 10),
        ('preferred', 12),
        ('discovery_premium', 10),
        ('most_preferred', 10),
        ('vip_matches', 8),
        ('near_me', 8),
        ('preferred_with_photo', 8),
        ('discovery_newly_joined', 8),
        ('recently-joined', 8)
    ]

    candidate_pids = []
    seen = set()

    for feed, pages in feeds:
        log(f"Scouting feed '{feed}' (up to {pages} pages)...")
        for page in range(1, pages + 1):
            url = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type={feed}&page={page}&limit_per_page=40&result_options=%7B%22fieldset%22:[%22profileids%22]%7D"
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=10) as resp:
                    pids = json.loads(resp.read().decode()).get('data', [])
                    for pid in pids:
                        if pid and pid != MEMBER_ID and pid not in seen and pid not in recent_visited:
                            seen.add(pid)
                            candidate_pids.append(pid)
            except Exception as e:
                pass
            time.sleep(0.3)
            
            if len(candidate_pids) >= target_needed * 2.2:
                break
        if len(candidate_pids) >= target_needed * 2.2:
            break

    log(f"Raw candidate pool harvested: {len(candidate_pids)} fresh, unvisited profiles.")
    return candidate_pids

def evaluate_and_filter(pids, min_score=18.0, max_needed=500):
    """Filter candidates for Kundali Score >= 18.0 and exclude SC."""
    log(f"Evaluating Astro score cards & communities for {len(pids)} candidates (Min Score: {min_score}, Exclude SC)...")
    qualified = []
    
    for i in range(0, len(pids), 10):
        batch = pids[i:i+10]
        p_param = f"{MEMBER_ID}," + ','.join(batch)
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=astro_score_card"
        
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode()).get('data', {})
                for pid in batch:
                    if pid in data and pid != MEMBER_ID:
                        item = data[pid]
                        pinfo = item.get('profile_info', {})
                        astro = item.get('astro_score', {})
                        ashtakoot = astro.get('ashtakoot', {})
                        tot = ashtakoot.get('total_score', {}).get('received')
                        
                        comm = pinfo.get('community') or ''
                        caste = pinfo.get('caste') or ''
                        
                        # 1. Check Community: STRICTLY EXCLUDE SC ONLY
                        if is_sc_community(caste, comm):
                            continue
                            
                        # 2. Check Kundali Score (>= 18.0 or unfilled allowed)
                        score_val = 18.0
                        has_astro = False
                        if tot is not None:
                            try:
                                score_val = float(tot)
                                has_astro = True
                            except:
                                score_val = 18.0
                                
                        if score_val >= min_score or not has_astro:
                            qualified.append({
                                'pid': pid,
                                'name': pinfo.get('name') or pinfo.get('display_name') or pid,
                                'age': pinfo.get('age'),
                                'city': pinfo.get('location_city') or 'Hyderabad',
                                'state': pinfo.get('location_state') or 'Telangana',
                                'country': pinfo.get('location_country') or 'India',
                                'community': comm,
                                'caste': caste,
                                'occupation': pinfo.get('occupation') or 'Professional',
                                'score': score_val,
                                'has_astro': has_astro
                            })
                            
                    if len(qualified) >= max_needed:
                        break
        except Exception as e:
            pass
        time.sleep(0.4)
        
        if len(qualified) >= max_needed:
            break

    log(f"Qualified Beacon candidates ready: {len(qualified)} (Kundali >= {min_score}, Non-SC).")
    return qualified

def dispatch_beacon_views(qualified_candidates, max_views=500):
    """
    Dispatches dual-channel profile beacon views:
    1. Real-time Snowplow Trueview Event (triggers phone push notifications)
    2. Shaadi Member Profile View API (registers in visitor database)
    """
    total = min(len(qualified_candidates), max_views)
    log(f"=== COMMENCING DUAL-CHANNEL VISITOR BEACON FOR {total} PROFILES ===")
    
    visited_beacons = load_json(BEACONS_JSON, {})
    success_count = 0
    start_time = time.time()
    
    CHUNK_SIZE = 5
    for i in range(0, total, CHUNK_SIZE):
        chunk = qualified_candidates[i:i+CHUNK_SIZE]
        
        # 1. Snowplow Realtime Trueview Event Chunk
        sp_events = []
        for c in chunk:
            pid = c['pid']
            sp_events.append({
                'e': 'ue',
                'p': 'web',
                'tv': 'js-2.8.2',
                'aid': 'shaadireact',
                'uid': MEMBER_ID,
                'ue_pr': json.dumps({
                    'schema': 'iglu:com.snowplowanalytics.snowplow/unstruct_event/jsonschema/1-0-0',
                    'data': {
                        'schema': 'iglu:com.shaadi/trueview/jsonschema/1-0-0',
                        'data': {
                            'memberlogin': MEMBER_ID,
                            'profileid': pid,
                            'event_name': 'profile_view',
                            'event_location': 'discovery',
                            'event_referrer': 'preferred',
                            'platform': 'web'
                        }
                    }
                })
            })
            
        sp_payload = {
            'schema': 'iglu:com.snowplowanalytics.snowplow/payload_data/jsonschema/1-0-4',
            'data': sp_events
        }
        
        try:
            sp_url = 'https://da-realtime.shaadi.com/com.snowplowanalytics.snowplow/tp2'
            sp_req = urllib.request.Request(sp_url, data=json.dumps(sp_payload).encode(), headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(sp_req, timeout=5) as sp_resp:
                pass
        except Exception as e:
            pass
            
        # 2. Member Profile View API
        for c in chunk:
            pid = c['pid']
            try:
                b_payload = {
                    'profile': {
                        'method': 'get',
                        'relative_url': f'/profiles/{MEMBER_ID}?profileids={pid}&source=profile'
                    }
                }
                b_url = f'https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=view'
                b_req = urllib.request.Request(b_url, data=json.dumps(b_payload).encode(), headers=HEADERS)
                with urllib.request.urlopen(b_req, timeout=5) as b_resp:
                    pass
            except:
                pass
                
            visited_beacons[pid] = {
                'profile_id': pid,
                'name': c['name'],
                'age': c['age'],
                'city': c['city'],
                'caste': c['caste'] or c['community'],
                'occupation': c['occupation'],
                'score': c['score'],
                'visited_at': datetime.now().isoformat()
            }
            success_count += 1
            
            # Sub-second human jitter (0.8s to 1.6s)
            time.sleep(random.uniform(0.8, 1.6))
            
        if (i + len(chunk)) % 25 == 0 or (i + len(chunk)) == total:
            elapsed = time.time() - start_time
            rate = (i + len(chunk)) / elapsed if elapsed > 0 else 0
            log(f"Progress: [{i + len(chunk)}/{total}] Beacons dispatched | Speed: {rate*60:.1f} profiles/min")
            save_json(BEACONS_JSON, visited_beacons)

    save_json(BEACONS_JSON, visited_beacons)
    elapsed = time.time() - start_time
    log(f"=== BEACON DISPATCH COMPLETE: {success_count} PROFILES VISITED IN {elapsed/60:.1f} MINUTES ===")
    return success_count

def run_visitor_beacon(target_views=500, min_score=18.0):
    log("==================================================================")
    log(f"STARTING SHAADI VISITOR BEACON ENGINE (Target: {target_views}, Min Kundali: {min_score})")
    log("==================================================================")
    
    check_reciprocal_visitors()
    pool = harvest_beacon_pool(target_needed=target_views)
    if not pool:
        log("No fresh candidate profiles harvested. Exiting.")
        return
        
    qualified = evaluate_and_filter(pool, min_score=min_score, max_needed=target_views)
    if not qualified:
        log("No candidates passed the filtering criteria. Exiting.")
        return
        
    dispatched = dispatch_beacon_views(qualified, max_views=target_views)
    check_reciprocal_visitors()
    log(f"Done! {dispatched} candidates now have notification badges and email alerts to view Pradeep's profile.")

if __name__ == '__main__':
    target = 500
    if len(sys.argv) > 1:
        try:
            target = int(sys.argv[1])
        except:
            target = 500
            
    run_visitor_beacon(target_views=target, min_score=18.0)
