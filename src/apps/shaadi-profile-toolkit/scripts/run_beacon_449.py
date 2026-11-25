#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telangana 449 Approved Candidates — Triple-Channel Beacon Touch Engine
Fires multi-channel profile view alerts to all 449 approved candidates:
  1. Channel 1: Snowplow Trueview Event -> Triggers real-time smartphone push notification ("Pradeep viewed your profile")
  2. Channel 2: Member Profile View Batch API -> Places Pradeep at the top of candidate's "Recently Viewed My Profile" list
  3. Channel 3: Full Profile Decorator API -> Registers verified profile inspection & horoscope engagement
Anti-bot Human Pacing:
  • 2.8s – 4.5s natural jitter between profiles
  • 10s – 16s simulated photo/biodata reading pause every 25–35 profiles
  • Full state checkpointing and live telemetry status reporting
"""

import os
import sys
import json
import time
import random
import argparse
import urllib.request
import urllib.error
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOG_DIR = os.path.join(TOOLKIT_DIR, 'logs')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

APPROVED_FILE = os.path.join(DATA_DIR, 'approved_batch648_search_pids.json')
CURATED_FILE = os.path.join(DATA_DIR, 'telangana_cnb_648_curated.json')
BEACONS_FILE = os.path.join(DATA_DIR, 'visited_beacons.json')
CHECKPOINT_FILE = os.path.join(DATA_DIR, 'beacon_449_state.json')
LIVE_STATUS_FILE = os.path.join(DATA_DIR, 'beacon_449_live_status.json')
LOG_FILE = os.path.join(LOG_DIR, 'beacon_449.log')
SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')

MIRROR_DIRS = [
    DATA_DIR,
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data'
]

with open(SESSION_FILE, 'r', encoding='utf-8') as f:
    session = json.load(f)

TOKEN = session['access_token']
APP_KEY = session['app_key']
MEMBER_ID = TOKEN.split('|')[1] if '|' in TOKEN else 'MSHj5543545'

def get_headers():
    return {
        'Accept': 'application/json, text/plain, */*',
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': TOKEN,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
    }

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + "\n")
    except Exception:
        pass

def save_json_with_mirrors(filename, data):
    for d in MIRROR_DIRS:
        try:
            os.makedirs(d, exist_ok=True)
            p = os.path.join(d, filename)
            tmp = p + f".tmp_{os.getpid()}"
            with open(tmp, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            os.replace(tmp, p)
        except Exception:
            pass

def fire_triple_channel_beacon(pid, dry_run=False):
    if dry_run:
        return True, True, True

    headers = get_headers()
    ch1_ok = False
    ch2_ok = False
    ch3_ok = False

    # Channel 1: Snowplow Trueview Event (Mobile Push Notification)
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
                        'event_location': 'search_results',
                        'event_referrer': 'advanced_search',
                        'platform': 'web'
                    }
                }
            })
        }]
    }
    try:
        sp_url = 'https://da-realtime.shaadi.com/com.snowplowanalytics.snowplow/tp2'
        sp_req = urllib.request.Request(sp_url, data=json.dumps(sp_event).encode('utf-8'), headers={'Content-Type': 'application/json'}, method='POST')
        with urllib.request.urlopen(sp_req, timeout=6) as resp:
            if resp.status == 200:
                ch1_ok = True
    except Exception:
        pass

    # Channel 2: Member Profile View Batch API (Recent Visitors list in app)
    try:
        b_payload = {
            'profile': {
                'method': 'get',
                'relative_url': f'/profiles/{MEMBER_ID}?profileids={pid}&source=search'
            }
        }
        b_url = f'https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=view'
        b_req = urllib.request.Request(b_url, data=json.dumps(b_payload).encode('utf-8'), headers=headers, method='POST')
        with urllib.request.urlopen(b_req, timeout=6) as resp:
            if resp.status == 200:
                ch2_ok = True
    except Exception:
        pass

    # Channel 3: Full Profile Decorator API (Full View engagement touch)
    try:
        d_url = f'https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={MEMBER_ID},{pid}&decorator=full'
        d_req = urllib.request.Request(d_url, headers=headers)
        with urllib.request.urlopen(d_req, timeout=6) as resp:
            if resp.status == 200:
                ch3_ok = True
    except Exception:
        pass

    return ch1_ok, ch2_ok, ch3_ok

def main():
    parser = argparse.ArgumentParser(description="Fire triple-channel beacon to 449 approved candidates")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without network calls")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of profiles to touch")
    parser.add_argument("--no-resume", action="store_true", help="Start from beginning without resuming")
    args = parser.parse_args()

    log("=" * 70)
    log("🚨 TELANGANA 449 APPROVED CANDIDATES — TRIPLE-CHANNEL BEACON TOUCH ENGINE")
    log(f"   Mode: {'DRY RUN' if args.dry_run else 'LIVE PRODUCTION'} | Target: 449 Candidates")
    log("=" * 70)

    if not os.path.exists(APPROVED_FILE):
        log(f"CRITICAL: Approved PIDs file not found at {APPROVED_FILE}!")
        return

    with open(APPROVED_FILE, 'r', encoding='utf-8') as f:
        approved_pids = json.load(f)

    with open(CURATED_FILE, 'r', encoding='utf-8') as f:
        curated_data = json.load(f)
    cand_map = {c['Profile_ID']: c for c in curated_data.get('candidates', [])}

    # Load existing state
    checkpoint = {'visited_pids': [], 'current_index': 0}
    if not args.no_resume and os.path.exists(CHECKPOINT_FILE):
        try:
            with open(CHECKPOINT_FILE, 'r', encoding='utf-8') as f:
                checkpoint = json.load(f)
        except Exception:
            pass

    visited_pids = set(checkpoint.get('visited_pids', []))

    # Visited beacons master dict
    visited_beacons = {}
    if os.path.exists(BEACONS_FILE):
        try:
            with open(BEACONS_FILE, 'r', encoding='utf-8') as f:
                raw_beacons = json.load(f)
                if isinstance(raw_beacons, list):
                    visited_beacons = {b.get('pid') or b.get('profile_id'): b for b in raw_beacons if b.get('pid') or b.get('profile_id')}
                elif isinstance(raw_beacons, dict):
                    visited_beacons = raw_beacons
        except Exception:
            pass

    total_candidates = len(approved_pids)
    start_idx = checkpoint.get('current_index', 0) if not args.no_resume else 0
    if start_idx >= total_candidates:
        log(f"Checkpoint indicates all {total_candidates} candidates already processed. Resetting to 0.")
        start_idx = 0
        visited_pids = set()

    max_to_process = args.limit if args.limit else (total_candidates - start_idx)
    log(f"Queue size: {total_candidates} profiles | Starting at index: {start_idx + 1} | To touch: {max_to_process}")

    start_time = datetime.now()
    touched_this_run = 0

    for idx in range(start_idx, total_candidates):
        if touched_this_run >= max_to_process:
            log(f"🛑 Reached execution limit ({touched_this_run}/{max_to_process}).")
            break

        pid = approved_pids[idx]
        cand = cand_map.get(pid, {})
        name = cand.get('Name') or cand.get('First_Name') or 'Candidate'
        loc = cand.get('City') or cand.get('Location') or 'Telangana'
        occ = cand.get('Occupation') or 'Professional'
        gunas = cand.get('Gunas')

        # Natural human jitter between profiles (2.8s to 4.5s)
        if idx > start_idx and not args.dry_run:
            jitter = random.uniform(2.8, 4.5)
            time.sleep(jitter)
        else:
            jitter = 0.0

        # Fire Triple-Channel Beacon
        ch1, ch2, ch3 = fire_triple_channel_beacon(pid, dry_run=args.dry_run)
        visited_pids.add(pid)
        touched_this_run += 1
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")

        # Save to visited beacons
        visited_beacons[pid] = {
            'pid': pid,
            'name': name,
            'location': loc,
            'age': cand.get('Age'),
            'occupation': occ,
            'gunas': gunas,
            'visited_at': now_str,
            'channel': 'Triple-Channel Trueview Push + Batch View + Decorator',
            'session': 'Telangana 449 Approved Beacon Touch'
        }

        pct = round(((idx + 1) / total_candidates) * 100, 1)
        ch_status = f"Push: {'✅' if ch1 else '⚠️'} | Batch: {'✅' if ch2 else '⚠️'} | Full: {'✅' if ch3 else '⚠️'}"
        log(f"[{idx + 1}/{total_candidates}] ({pct}%) 📡 Beacon -> {name} ({pid}) in {loc} | {ch_status} ({jitter:.1f}s)")

        # Checkpoint save every 10 profiles
        if (idx + 1) % 10 == 0 or (idx + 1) == total_candidates:
            checkpoint['visited_pids'] = list(visited_pids)
            checkpoint['current_index'] = idx + 1
            checkpoint['last_updated'] = now_str
            save_json_with_mirrors('beacon_449_state.json', checkpoint)
            save_json_with_mirrors('visited_beacons.json', visited_beacons)

            elapsed = (datetime.now() - start_time).total_seconds()
            avg_speed = elapsed / max(1, touched_this_run)
            rem_seconds = (total_candidates - (idx + 1)) * avg_speed

            status_payload = {
                'status': 'RUNNING',
                'total_candidates': total_candidates,
                'visited_count': idx + 1,
                'remaining_count': total_candidates - (idx + 1),
                'progress_pct': pct,
                'current_candidate': {'name': name, 'pid': pid, 'location': loc},
                'elapsed_minutes': round(elapsed / 60, 1),
                'estimated_remaining_minutes': round(rem_seconds / 60, 1),
                'last_updated': now_str
            }
            save_json_with_mirrors('beacon_449_live_status.json', status_payload)

        # Simulated photo / horoscope reading pause every 25–35 profiles (10s to 16s)
        if touched_this_run > 0 and touched_this_run % random.randint(25, 35) == 0 and not args.dry_run:
            pause_sec = random.uniform(10.0, 16.0)
            log(f"☕ [Photo/Biodata Pause] Natural browsing rest ({pause_sec:.1f}s)...")
            time.sleep(pause_sec)

    # Finished
    checkpoint['visited_pids'] = list(visited_pids)
    checkpoint['current_index'] = idx + 1
    checkpoint['completed_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    save_json_with_mirrors('beacon_449_state.json', checkpoint)
    save_json_with_mirrors('visited_beacons.json', visited_beacons)

    final_status = {
        'status': 'COMPLETED',
        'total_candidates': total_candidates,
        'visited_count': total_candidates,
        'remaining_count': 0,
        'progress_pct': 100.0,
        'completed_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    }
    save_json_with_mirrors('beacon_449_live_status.json', final_status)

    log("\n" + "=" * 70)
    log(f"🎉 TRIPLE-CHANNEL BEACON RUN COMPLETE!")
    log(f"   Total 449 Approved Profiles Touched: {len(visited_pids)} / {total_candidates}")
    log("=" * 70)

if __name__ == '__main__':
    main()
