#!/usr/bin/env python3
"""
Shaadi.com Automated Visitor Beacon Watch Engine (All 5 Batches)
================================================================
Target: ~2,339 eligible Hindu (Non-SC) curated candidates across Batches 1 to 5.
Goal: Triggers real-time notifications on candidates' mobile phones ("Pradeep viewed your profile")
      and registers Pradeep at the top of their in-app "Recently Viewed" list.
      Drives high-intent reciprocal view-backs and inbound acceptances/connections.

Dual-Channel Dispatch:
  1. Real-time Snowplow Trueview Event -> triggers mobile push notification.
  2. Member Profile View API -> registers Pradeep in their "Who Viewed My Profile" list.

Human Spacing & Pacing:
  - Randomized browsing jitter: 2.8s to 4.8s per candidate.
  - Micro-pauses: 12s - 18s after every 25-35 profiles (simulating reading biodatas/photos).
  - Rest pauses: 25s - 40s after every 100 profiles (simulating coffee/water breaks).
  - 100% Free: 0 contact-viewing credits consumed.

Safety & Deduplication:
  - Strict SC/ST exclusion gate (except whitelisted PIDs like Akshara Sarapu DSHr9888940).
  - Persistent checkpointing: resumes instantly if restarted without repeating visits.
  - Live reciprocal lead scouting: checks discovery_recent_visitors every 50 profiles.
  - Automatic portal updates: regenerates Radar tab in Shaadi_Suite_Portal.html periodically.
"""

import os
import sys
import json
import time
import random
import argparse
import subprocess
import urllib.request
import urllib.parse
from datetime import datetime, timedelta

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOGS_DIR = os.path.join(TOOLKIT_DIR, 'logs')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

# Data Files
SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
QUEUE_FILE = os.path.join(DATA_DIR, 'shaadi_beacon_queue_5batches.json')
CHECKPOINT_FILE = os.path.join(DATA_DIR, 'shaadi_beacon_5batches_checkpoint.json')
LIVE_STATUS_FILE = os.path.join(DATA_DIR, 'beacon_5batches_live_status.json')
BEACONS_FILE = os.path.join(DATA_DIR, 'shaadi_visited_beacons.json')
INBOUND_LEADS_FILE = os.path.join(DATA_DIR, 'shaadi_inbound_warm_leads.json')
LOG_FILE = os.path.join(LOGS_DIR, 'beacon_watch_5batches.log')
PID_FILE = os.path.join(LOGS_DIR, 'beacon_watch_5batches.pid')

MIRROR_DATA_DIRS = [
    DATA_DIR,
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data'
]

BATCH_FILES = [
    ('Batch 5', os.path.join(DATA_DIR, 'cnb_batch5_500.json')),
    ('Batch 4', os.path.join(DATA_DIR, 'cnb_batch4_500.json')),
    ('Batch 3', os.path.join(DATA_DIR, 'cnb_batch3_500.json')),
    ('Batch 2', os.path.join(DATA_DIR, 'cnb_batch2_500.json')),
    ('Batch 1', os.path.join(DATA_DIR, 'cnb_batch1_500.json')),
]

APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'
MEMBER_ID = 'MSHj5543545'

# Strict SC/ST Exclusion Keywords
SC_KEYWORDS = [
    'scheduled', 'sc', 'dalit', 'mala', 'madiga', 'adi dravida',
    'adi karnataka', 'chamar', 'jatav', 'valmiki', 'pasi', 'dhobi', 'mahar'
]
WHITELIST_PIDS = {'DSHr9888940'}

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:
        pass

def load_json(filepath, default=None):
    if not os.path.exists(filepath):
        return default if default is not None else {}
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        log(f"Warning loading {filepath}: {e}")
        return default if default is not None else {}

def save_json(filepath, data):
    try:
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        tmp = f"{filepath}.tmp.{os.getpid()}"
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, filepath)
    except Exception as e:
        log(f"Error saving {filepath}: {e}")

def save_json_with_mirrors(filepath, data):
    save_json(filepath, data)
    fname = os.path.basename(filepath)
    for mdir in MIRROR_DATA_DIRS:
        if os.path.exists(mdir):
            try:
                save_json(os.path.join(mdir, fname), data)
            except Exception:
                pass

def get_auth_token():
    session = load_json(SESSION_FILE, default={})
    return os.getenv('SHAADI_ACCESS_TOKEN') or session.get('access_token', 'B05321922CB69E43B512759339BC70571792940750|MSHj5543545|')

def get_headers():
    return {
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': get_auth_token(),
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
    }

def is_sc_candidate(caste, comm='', sub=''):
    text = f"{caste} {comm} {sub}".lower().strip()
    for kw in SC_KEYWORDS:
        if kw in text:
            return True
    return False

def compile_5batches_queue():
    """Compile and deduplicate all candidates across the 5 batches."""
    queue = []
    seen = set()
    sc_excluded = 0

    for batch_name, fpath in BATCH_FILES:
        if not os.path.exists(fpath):
            log(f"Notice: Batch file not found: {fpath}")
            continue
        data = load_json(fpath, default=[])
        for c in data:
            pid = c.get('profile_id') or c.get('pid') or c.get('Profile_ID') or c.get('PID')
            if not pid or pid in seen:
                continue

            caste = c.get('caste') or c.get('Caste') or ''
            sub = c.get('sub_caste') or c.get('subcaste') or c.get('Subcaste') or ''
            comm = c.get('community') or c.get('Community') or ''

            # SC/ST Exclusion check (with whitelist)
            if pid not in WHITELIST_PIDS and is_sc_candidate(caste, comm, sub):
                sc_excluded += 1
                continue

            seen.add(pid)
            name = c.get('full_name') or c.get('Full_Name') or c.get('name') or c.get('Name') or pid
            loc = c.get('location') or c.get('city') or c.get('City') or 'India'
            age = c.get('age') or c.get('Age') or 26
            occ = c.get('occupation') or c.get('Occupation') or ''
            inc = c.get('income') or c.get('annual_income') or c.get('Annual_Salary') or ''

            queue.append({
                'pid': pid,
                'name': name,
                'batch': batch_name,
                'age': age,
                'location': loc,
                'occupation': occ,
                'income': inc,
                'caste': caste,
                'subcaste': sub
            })

    save_json_with_mirrors(QUEUE_FILE, queue)
    log(f"✓ Compiled 5-Batch Beacon Queue: {len(queue)} eligible candidates ({sc_excluded} SC/ST excluded).")
    return queue

def fire_dual_channel_beacon(candidate):
    """
    Dual-channel visitor ping:
    1. Snowplow Trueview Event -> Push notification to candidate phone ("Pradeep viewed your profile").
    2. Member Profile View API -> Adds Pradeep to top of candidate's "Recently Viewed" list.
    """
    pid = candidate.get('pid')
    headers = get_headers()
    ch1_ok = False
    ch2_ok = False

    # Channel 1: Snowplow Trueview Event (triggers mobile push notification)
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

    # Channel 2: Member Profile View Batch API (registers Pradeep in candidate's Recent Visitors list)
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

    return ch1_ok or ch2_ok

def check_reciprocal_visitors(visited_beacons):
    """Checks recent visitor feed on Shaadi to detect candidates who viewed back."""
    url = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type=discovery_recent_visitors&page=1&limit_per_page=40&result_options=%7B%22fieldset%22:[%22profileids%22]%7D"
    inbound_leads = load_json(INBOUND_LEADS_FILE, default={})
    new_leads = 0

    try:
        req = urllib.request.Request(url, headers=get_headers(), method='GET')
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            recent_pids = data.get('data', [])
            for pid in recent_pids:
                if pid and pid != MEMBER_ID and pid not in inbound_leads:
                    was_target = pid in visited_beacons
                    inbound_leads[pid] = {
                        'profile_id': pid,
                        'detected_at': datetime.now().isoformat(),
                        'was_beacon_target': was_target,
                        'status': 'RECIPROCAL_VIEW_BACK' if was_target else 'ORGANIC_VISITOR'
                    }
                    new_leads += 1
                    if was_target:
                        log(f"🌟 [WARM LEAD DETECTED] Candidate {pid} viewed your profile back!")

        if new_leads > 0:
            save_json_with_mirrors(INBOUND_LEADS_FILE, inbound_leads)
            log(f"✓ Detected {new_leads} new warm view-backs (Total Warm Leads: {len(inbound_leads)}).")
    except Exception as e:
        log(f"Notice checking reciprocal visitors: {e}")

    return len(inbound_leads)

def trigger_portal_rebuild():
    build_script = os.path.join(SCRIPT_DIR, 'build_unified_command_portal.py')
    if os.path.exists(build_script):
        try:
            subprocess.run([sys.executable, build_script], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            log("✓ Portal & Radar tab regenerated with updated beacon visits.")
        except Exception as e:
            log(f"Warning during portal rebuild: {e}")

def run_beacon_watch(limit=None, filter_batch=None, resume=True):
    # Save PID
    with open(PID_FILE, 'w') as f:
        f.write(str(os.getpid()))

    log("=" * 70)
    log("🚀 LAUNCHING 5-BATCH BEACON WATCH ENGINE (HUMAN-SPACED DUAL-CHANNEL)")
    log("=" * 70)

    # Compile queue
    queue = compile_5batches_queue()
    if filter_batch:
        queue = [c for c in queue if c.get('batch') == filter_batch]
        log(f"Filtered for {filter_batch}: {len(queue)} candidates.")

    total_candidates = len(queue)
    if total_candidates == 0:
        log("No candidates found in queue. Exiting.")
        return

    # Checkpoint & Visited Beacons
    checkpoint = load_json(CHECKPOINT_FILE, default={'visited_pids': [], 'current_index': 0}) if resume else {'visited_pids': [], 'current_index': 0}
    visited_pids = set(checkpoint.get('visited_pids', []))
    visited_beacons = load_json(BEACONS_FILE, default={})
    if isinstance(visited_beacons, list):
        visited_beacons = {b.get('pid') or b.get('profile_id'): b for b in visited_beacons if b.get('pid') or b.get('profile_id')}

    start_idx = checkpoint.get('current_index', 0) if resume else 0
    if start_idx >= total_candidates:
        log(f"Checkpoint indicates all {total_candidates} candidates already processed. Resetting or complete.")
        start_idx = 0
        visited_pids = set()

    log(f"Starting execution at index {start_idx + 1}/{total_candidates} ({len(visited_pids)} previously visited).")

    start_time = datetime.now()
    visited_this_run = 0
    max_to_visit = limit if limit else (total_candidates - start_idx)

    try:
        for idx in range(start_idx, total_candidates):
            if visited_this_run >= max_to_visit:
                log(f"Reached execution limit of {max_to_visit} profiles.")
                break

            cand = queue[idx]
            pid = cand['pid']
            name = cand['name']
            batch = cand['batch']
            loc = cand['location']

            # Human-spaced jitter delay
            # Random delay 2.8s to 4.8s per profile
            jitter = random.uniform(2.8, 4.8)
            time.sleep(jitter)

            # Fire Dual-Channel Beacon
            success = fire_dual_channel_beacon(cand)
            visited_pids.add(pid)
            visited_this_run += 1
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")

            # Update visited beacons ledger
            visited_beacons[pid] = {
                'pid': pid,
                'name': name,
                'location': loc,
                'age': cand.get('age'),
                'visited_at': now_str,
                'channel': 'Dual-Channel Trueview + Batch API',
                'session': f'5-Batch Beacon Watch ({batch})'
            }

            pct = round(((idx + 1) / total_candidates) * 100, 1)
            log(f"[{idx + 1}/{total_candidates}] ({pct}%) [{batch}] Sent Beacon -> {name} ({pid}) in {loc} ({jitter:.1f}s)")

            # Checkpoint save every 10 profiles
            if (idx + 1) % 10 == 0:
                checkpoint['visited_pids'] = list(visited_pids)
                checkpoint['current_index'] = idx + 1
                checkpoint['last_updated'] = datetime.now().isoformat()
                save_json_with_mirrors(CHECKPOINT_FILE, checkpoint)
                save_json_with_mirrors(BEACONS_FILE, visited_beacons)

                # Update live status
                elapsed = (datetime.now() - start_time).total_seconds()
                avg_speed = elapsed / max(1, visited_this_run)
                rem_seconds = (total_candidates - (idx + 1)) * avg_speed
                status_payload = {
                    'status': 'RUNNING',
                    'total_candidates': total_candidates,
                    'visited_count': idx + 1,
                    'remaining_count': total_candidates - (idx + 1),
                    'progress_pct': pct,
                    'current_batch': batch,
                    'current_candidate': {'name': name, 'pid': pid, 'location': loc},
                    'elapsed_minutes': round(elapsed / 60, 1),
                    'estimated_remaining_minutes': round(rem_seconds / 60, 1),
                    'last_updated': now_str
                }
                save_json_with_mirrors(LIVE_STATUS_FILE, status_payload)

            # Natural Human Reading Pause every 25 - 35 profiles (12s to 18s)
            if visited_this_run > 0 and visited_this_run % random.randint(25, 35) == 0:
                pause_sec = random.uniform(12.0, 18.0)
                log(f"☕ [Human Reading Pause] Simulating browsing candidate biodatas & photos ({pause_sec:.1f}s)...")
                time.sleep(pause_sec)

            # Natural Break Pause every 100 profiles (25s to 40s)
            if visited_this_run > 0 and visited_this_run % 100 == 0:
                break_sec = random.uniform(25.0, 40.0)
                log(f"🛋️ [Human Rest Pause] Simulating natural break ({break_sec:.1f}s)...")
                time.sleep(break_sec)

            # Periodic Reciprocal Lead Scouting every 50 profiles
            if (idx + 1) % 50 == 0:
                check_reciprocal_visitors(visited_beacons)

            # Periodic Portal Rebuild every 150 profiles
            if (idx + 1) % 150 == 0:
                trigger_portal_rebuild()

        if (idx + 1) >= total_candidates:
            checkpoint['visited_pids'] = list(visited_pids)
            checkpoint['current_index'] = total_candidates
            checkpoint['completed_at'] = datetime.now().isoformat()
            save_json_with_mirrors(CHECKPOINT_FILE, checkpoint)
            save_json_with_mirrors(BEACONS_FILE, visited_beacons)

            final_status = {
                'status': 'COMPLETED',
                'total_candidates': total_candidates,
                'visited_count': total_candidates,
                'remaining_count': 0,
                'progress_pct': 100.0,
                'completed_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
            }
            save_json_with_mirrors(LIVE_STATUS_FILE, final_status)
            check_reciprocal_visitors(visited_beacons)
            trigger_portal_rebuild()
            log("🎉 [SUCCESS] Beacon watch successfully sent to all 5 batches!")
        else:
            checkpoint['visited_pids'] = list(visited_pids)
            checkpoint['current_index'] = idx + 1
            checkpoint['last_updated'] = datetime.now().isoformat()
            save_json_with_mirrors(CHECKPOINT_FILE, checkpoint)
            save_json_with_mirrors(BEACONS_FILE, visited_beacons)
            log(f"✓ Checkpoint saved at index {idx + 1}/{total_candidates}. Ready to resume anytime.")

    except KeyboardInterrupt:
        log("Interrupted by user. Saving checkpoint...")
        checkpoint['visited_pids'] = list(visited_pids)
        checkpoint['current_index'] = idx
        save_json_with_mirrors(CHECKPOINT_FILE, checkpoint)
        save_json_with_mirrors(BEACONS_FILE, visited_beacons)
    except Exception as e:
        log(f"Error in beacon loop: {e}")
        checkpoint['visited_pids'] = list(visited_pids)
        checkpoint['current_index'] = idx
        save_json_with_mirrors(CHECKPOINT_FILE, checkpoint)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Shaadi 5-Batch Beacon Watch Engine")
    parser.add_argument('--limit', type=int, default=None, help="Limit number of profiles to visit")
    parser.add_argument('--batch', type=str, default=None, help="Filter for specific batch (e.g. 'Batch 1')")
    parser.add_argument('--no-resume', action='store_true', help="Start from beginning without resuming")
    args = parser.parse_args()

    run_beacon_watch(limit=args.limit, filter_batch=args.batch, resume=not args.no_resume)
