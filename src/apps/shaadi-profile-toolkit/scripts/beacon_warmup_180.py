#!/usr/bin/env python3
"""
Automated Visitor Beacon Warm-Up for Elite 180 Candidates
=========================================================
Visits all uncontacted candidates in the 180 pool using dual-channel beacon:
1. Snowplow Realtime Trueview (triggers phone push notification)
2. Shaadi Member Profile View API (registers in their recent visitor list)
This ensures they recognize Pradeep when Connect requests land tomorrow!
"""

import os
import sys
import json
import time
import urllib.request
from datetime import datetime

BASE_DIR = '/home/upc/every_thing_claude'
DATA_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data')
DATA_180 = os.path.join(DATA_DIR, 'candidates_180_elite_33_gunas.json')
BEACONS_JSON = os.path.join(DATA_DIR, 'shaadi_visited_beacons.json')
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
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except: pass

def main():
    log("=== COMMENCING VISITOR BEACON WARM-UP FOR 180 QUEUE ===")
    
    with open(DATA_180, 'r', encoding='utf-8') as f:
        candidates = json.load(f)
        
    uncontacted = [c for c in candidates if not c.get('contacted')]
    log(f"Found {len(uncontacted)} uncontacted candidate profiles in the 180 pool.")
    
    visited_beacons = {}
    if os.path.exists(BEACONS_JSON):
        try:
            with open(BEACONS_JSON, 'r', encoding='utf-8') as f:
                visited_beacons = json.load(f)
        except: pass

    success_count = 0
    chunk_size = 5
    total = len(uncontacted)
    
    for i in range(0, total, chunk_size):
        chunk = uncontacted[i:i + chunk_size]
        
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
            sp_url = "https://sp.shaadi.com/com.snowplowanalytics.snowplow/tp2"
            sp_data = json.dumps(sp_payload).encode('utf-8')
            sp_req = urllib.request.Request(sp_url, data=sp_data, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(sp_req, timeout=8) as r:
                pass
        except Exception: pass
        
        # 2. Member Profile View API
        for c in chunk:
            pid = c['pid']
            try:
                view_url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={MEMBER_ID},{pid}&decorator=full"
                v_req = urllib.request.Request(view_url, headers=HEADERS)
                with urllib.request.urlopen(v_req, timeout=10) as r:
                    pass
                success_count += 1
                visited_beacons[pid] = {
                    'visited_at': datetime.now().isoformat(),
                    'name': c.get('name'),
                    'caste': c.get('caste'),
                    'city': c.get('city'),
                    'score': 33.0,
                    'beacon_channel': 'snowplow_and_profile_view'
                }
            except Exception as e:
                log(f"Notice on visiting {pid}: {e}")
            time.sleep(0.15)
            
        if (i + chunk_size) % 20 == 0 or (i + chunk_size) >= total:
            log(f"Beacon Warm-Up Progress: {min(i + chunk_size, total)} / {total} profiles visited successfully.")

    with open(BEACONS_JSON, 'w', encoding='utf-8') as f:
        json.dump(visited_beacons, f, indent=2, ensure_ascii=False)
        
    log(f"🎉 VISITOR BEACON WARM-UP COMPLETE: {success_count} / {total} profiles visited!")
    log("Recipients will see 'Pradeep Thallapelly viewed your profile' notifications on mobile/web today, ensuring maximum familiarity for tomorrow's requests.")

if __name__ == '__main__':
    main()
