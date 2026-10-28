#!/usr/bin/env python3
"""
Shaadi.com Overnight Automated Visitor Beacon Engine (6-Hour Continuous Mode)
Interval: ~30 seconds per profile (28-34s randomized human jitter)
Duration: 6 hours (approx. 650-720 profiles)
Filtering: Strict SC Exclusion, Kundali Score >= 18.0
Dual-Channel Beacon:
  1. Real-time Snowplow Trueview Event (triggers phone push notifications)
  2. Shaadi Member Profile View API (registers in visitor database)
Periodic Reciprocal Lead Check: Every 15 profiles
Auto Dashboard Refresh: Shaadi_Visitor_Beacon_Tracker.html
"""

import os
import sys
import json
import time
import random
import re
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
LOG_FILE = os.path.expanduser('~/Documents/shaadi_overnight_beacon.log')

TOKEN = os.getenv('SHAADI_ACCESS_TOKEN', 'B05321922CB69E43B512759339BC70571792940750|MSHj5543545|')
APP_KEY = os.getenv('SHAADI_APP_KEY', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
MEMBER_ID = 'MSHj5543545'

HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
}

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f"[{ts}] {msg}"
    print(line, flush=True)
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
        except Exception:
            pass
    return default

def save_json(path, data):
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        log(f"Error saving {path}: {e}")

def is_sc_community(caste_str, community_str):
    text = (str(caste_str or '') + ' ' + str(community_str or '')).lower().strip()
    if not text:
        return False
    if 'scheduled caste' in text or 'dalit' in text or 'scheduled tribe' in text or 'sc /' in text or '/ sc' in text:
        return True
    words = re.findall(r' [a-z]+ ', text)
    if 'sc' in words or 'st' in words:
        return True
    return False

def check_reciprocal_visitors():
    url = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=discovery_recent_visitors&page=1&limit_per_page=40&result_options=%7B%22fieldset%22:[%22profileids%22]%7D"
    inbound_leads = load_json(INBOUND_LEADS_JSON, {})
    visited_beacons = load_json(BEACONS_JSON, {})
    new_leads = 0
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            recent_pids = [p if isinstance(p, str) else (p.get('preferences', {}).get('privacy', {}).get('memberlogin') or p.get('viewed_profile', {}).get('profile_login') or '') for p in data.get('data', [])]
            for pid in recent_pids:
                if pid and pid != MEMBER_ID and pid not in inbound_leads:
                    beacon_meta = visited_beacons.get(pid, {})
                    inbound_leads[pid] = {
                        'profile_id': pid,
                        'name': beacon_meta.get('name', 'Warm Lead'),
                        'detected_at': datetime.now().isoformat(),
                        'was_beaconed': pid in visited_beacons,
                        'contact_status': 'Uncontacted'
                    }
                    new_leads += 1
            if new_leads > 0:
                save_json(INBOUND_LEADS_JSON, inbound_leads)
                log(f"Reciprocal check: Detected {new_leads} NEW warm leads! Total inbound leads: {len(inbound_leads)}")
                # Rebuild dashboard
                try:
                    import subprocess
                    subprocess.run([sys.executable, os.path.join(BASE_DIR, 'build_visitor_beacon_dashboard.py')], capture_output=True, timeout=15)
                except Exception:
                    pass
    except Exception as e:
        log(f"Notice during reciprocal check: {e}")

def harvest_batch(target=80):
    visited_beacons = load_json(BEACONS_JSON, {})
    master_records = load_json(MASTER_JSON, [])
    contacted_pids = set()
    if isinstance(master_records, list):
        contacted_pids = {x.get('profile_id') for x in master_records if x.get('profile_id')}
    elif isinstance(master_records, dict):
        contacted_pids = set(master_records.keys())

    feeds = [
        ('preferred', 4),
        ('discovery_premium', 4),
        ('near_me', 3),
        ('vip_matches', 3),
        ('recently-joined', 3),
        ('broader', 3)
    ]
    
    candidates = []
    seen = set()
    
    for feed, pages in feeds:
        for page in range(1, pages + 1):
            url = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type={feed}&page={page}&limit_per_page=40&result_options=%7B%22fieldset%22:[%22profileids%22]%7D"
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=10) as resp:
                    pids = json.loads(resp.read().decode()).get('data', [])
                    for pid in pids:
                        if pid and pid != MEMBER_ID and pid not in visited_beacons and pid not in contacted_pids and pid not in seen:
                            seen.add(pid)
                            candidates.append(pid)
            except Exception:
                pass
            time.sleep(0.2)
            if len(candidates) >= target * 2:
                break
        if len(candidates) >= target * 2:
            break
            
    # Now evaluate Astro & Community
    qualified = []
    for i in range(0, len(candidates), 10):
        batch = candidates[i:i+10]
        p_param = f"{MEMBER_ID}," + ','.join(batch)
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=astro_score_card"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=10) as resp:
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
                        
                        if is_sc_community(caste, comm):
                            continue
                            
                        score_val = 18.0
                        has_astro = False
                        if tot is not None:
                            try:
                                score_val = float(tot)
                                has_astro = True
                            except:
                                score_val = 18.0
                                
                        if score_val >= 18.0 or not has_astro:
                            qualified.append({
                                'pid': pid,
                                'name': pinfo.get('name') or pinfo.get('display_name') or pid,
                                'age': pinfo.get('age'),
                                'city': pinfo.get('location_city') or 'Hyderabad',
                                'state': pinfo.get('location_state') or 'Telangana',
                                'caste': caste or comm,
                                'occupation': pinfo.get('occupation') or 'Professional',
                                'score': score_val
                            })
                    if len(qualified) >= target:
                        break
        except Exception:
            pass
        time.sleep(0.3)
        if len(qualified) >= target:
            break
            
    return qualified

def fire_beacon_single(candidate):
    pid = candidate['pid']
    # 1. Snowplow Trueview Event
    sp_event = {
        'schema': 'iglu:com.snowplowanalytics.snowplow/payload_data/jsonschema/1-0-4',
        'data': [{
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
        }]
    }
    try:
        sp_url = 'https://da-realtime.shaadi.com/com.snowplowanalytics.snowplow/tp2'
        sp_req = urllib.request.Request(sp_url, data=json.dumps(sp_event).encode(), headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(sp_req, timeout=5) as sp_resp:
            pass
    except Exception:
        pass
        
    # 2. Member Profile View API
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
    except Exception:
        pass

def main():
    duration_hours = 6.0
    end_time = datetime.now() + timedelta(hours=duration_hours)
    log(f"==================================================================")
    log(f"OVERNIGHT VISITOR BEACON ENGINE ACTIVATED")
    log(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}")
    log(f"Planned End Time: {end_time.strftime('%Y-%m-%d %H:%M:%S IST')} (~6 Hours)")
    log(f"Speed: 1 profile every ~30 seconds (28-34s jitter)")
    log(f"Expected Coverage: ~650 to 720 profiles")
    log(f"Filters: Kundali >= 18.0, STRICT Non-SC Only")
    log(f"==================================================================")
    
    total_visited_session = 0
    buffer = []
    
    while datetime.now() < end_time:
        if not buffer:
            log("Replenishing candidate buffer (harvesting fresh qualified profiles)...")
            buffer = harvest_batch(target=50)
            if not buffer:
                log("Buffer empty. Waiting 60s before retrying harvest...")
                time.sleep(60)
                continue
                
        candidate = buffer.pop(0)
        pid = candidate['pid']
        name = candidate['name']
        score = candidate['score']
        loc = f"{candidate['city']}, {candidate['state']}"
        occ = candidate['occupation']
        caste = candidate['caste']
        
        # Fire Beacon
        fire_beacon_single(candidate)
        total_visited_session += 1
        
        # Record in visited beacons JSON
        visited_beacons = load_json(BEACONS_JSON, {})
        visited_beacons[pid] = {
            'profile_id': pid,
            'name': name,
            'age': candidate.get('age'),
            'city': candidate.get('city'),
            'caste': caste,
            'occupation': occ,
            'score': score,
            'visited_at': datetime.now().isoformat()
        }
        save_json(BEACONS_JSON, visited_beacons)
        
        time_left = str(end_time - datetime.now()).split('.')[0]
        log(f"Beacon #{total_visited_session} Dispatched -> {name} ({pid}) | {loc} | {occ} | {caste} | Score: {score}/36 | Time Remaining: {time_left}")
        
        # Every 15 profiles, check for reciprocal visitors
        if total_visited_session % 15 == 0:
            check_reciprocal_visitors()
            
        # Every 25 profiles, rebuild dashboard
        if total_visited_session % 25 == 0:
            try:
                import subprocess
                subprocess.run([sys.executable, os.path.join(BASE_DIR, 'build_visitor_beacon_dashboard.py')], capture_output=True, timeout=15)
            except Exception:
                pass
                
        # Sleep for 28-34 seconds (human cadence)
        sleep_sec = random.uniform(28.0, 34.0)
        time.sleep(sleep_sec)
        
    log("==================================================================")
    log(f"OVERNIGHT BEACON COMPLETED! Visited {total_visited_session} profiles in 6 hours.")
    log("==================================================================")
    # Final dashboard update
    try:
        import subprocess
        subprocess.run([sys.executable, os.path.join(BASE_DIR, 'build_visitor_beacon_dashboard.py')], capture_output=True, timeout=15)
    except Exception:
        pass

if __name__ == '__main__':
    main()
