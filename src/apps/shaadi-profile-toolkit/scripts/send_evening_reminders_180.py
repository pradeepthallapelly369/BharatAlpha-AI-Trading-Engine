#!/usr/bin/env python3
"""
Evening Reminder Engine for Elite 180 (33.0 / 36 Gunas) Candidates
==================================================================
Scheduled for 7:00 PM IST (19:00 IST).
Checks all morning dispatched candidates:
- Skips already accepted or declined profiles.
- Targets candidates still awaiting reply or unopened.
- Sends official Shaadi reminder and/or gentle evening visitor beacon re-touch.
- Paces with safe 30 to 60 seconds delay.
"""

import os
import sys
import json
import time
import random
import argparse
import urllib.request
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(BASE_DIR, 'src/apps')):
    TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
else:
    TOOLKIT_DIR = os.path.dirname(BASE_DIR)
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
MASTER_JSON = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
CANDIDATES_JSON = os.path.join(DATA_DIR, 'candidates_180_elite_33_gunas.json')
DISPATCH_RECORD = os.path.join(DATA_DIR, 'shaadi_113_dispatch_log.json')
SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
LOG_FILE = os.path.expanduser('~/Documents/shaadi_daily_engine.log')

APP_KEY = os.getenv('SHAADI_APP_KEY', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
MEMBER_ID = 'MSHj5543545'

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except: pass

def get_access_token():
    token = os.getenv('SHAADI_ACCESS_TOKEN')
    if not token and os.path.exists(SESSION_FILE):
        try:
            with open(SESSION_FILE) as f:
                token = json.load(f).get('access_token')
        except: pass
    if not token:
        alt_sess = '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_session.json'
        if os.path.exists(alt_sess):
            try:
                with open(alt_sess) as f:
                    token = json.load(f).get('access_token')
            except: pass
    return token

def check_live_status(pids, headers):
    status_map = {}
    for i in range(0, len(pids), 10):
        chunk = pids[i:i+10]
        p_param = f"{MEMBER_ID}," + ','.join(chunk)
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=full"
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode()).get('data', {})
                for pid in chunk:
                    if pid in data and pid != MEMBER_ID:
                        item = data[pid]
                        conn = item.get('connect', {})
                        if conn.get('accepted_date'):
                            status_map[pid] = 'accepted'
                        elif conn.get('status') == 'Declined' or conn.get('deleted_by_to') == 1:
                            status_map[pid] = 'declined'
                        else:
                            status_map[pid] = 'pending'
        except Exception as e:
            log(f"Notice polling status chunk: {e}")
        time.sleep(0.3)
    return status_map

def send_reminder(pid, headers):
    payload = {
        'reminder': {
            'method': 'put',
            'relative_url': f'/requests/{MEMBER_ID}?type=connect&to={pid}&from={MEMBER_ID}',
            'body': {
                'data': {
                    'action': 'send_reminder'
                }
            }
        }
    }
    url = f'https://ww4.shaadi.com/api/batch/{MEMBER_ID}'
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            rem_res = res.get('reminder', {})
            code = rem_res.get('code')
            if code == 200:
                return True, "Platform Reminder Sent (200 OK)"
            else:
                return False, f"Code {code}: {rem_res}"
    except Exception as e:
        return False, f"HTTP Error: {e}"

def send_beacon_touch(pid, headers):
    try:
        # Member Profile View
        v_url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={MEMBER_ID},{pid}&decorator=full"
        v_req = urllib.request.Request(v_url, headers=headers)
        with urllib.request.urlopen(v_req, timeout=10) as r:
            pass
        # Snowplow Trueview event (triggers push notification)
        sp_payload = {
            'schema': 'iglu:com.snowplowanalytics.snowplow/payload_data/jsonschema/1-0-4',
            'data': [{
                'e': 'ue', 'p': 'web', 'tv': 'js-2.8.2', 'aid': 'shaadireact', 'uid': MEMBER_ID,
                'ue_pr': json.dumps({
                    'schema': 'iglu:com.snowplowanalytics.snowplow/unstruct_event/jsonschema/1-0-0',
                    'data': {
                        'schema': 'iglu:com.shaadi/trueview/jsonschema/1-0-0',
                        'data': {
                            'memberlogin': MEMBER_ID,
                            'profileid': pid,
                            'event_name': 'profile_view',
                            'event_location': 'discovery',
                            'event_referrer': 'reminder_touch',
                            'platform': 'web'
                        }
                    }
                })
            }]
        }
        sp_url = "https://sp.shaadi.com/com.snowplowanalytics.snowplow/tp2"
        sp_req = urllib.request.Request(sp_url, data=json.dumps(sp_payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(sp_req, timeout=8) as r:
            pass
        return True
    except Exception:
        return False

def main():
    parser = argparse.ArgumentParser(description="Send evening reminder to 180 candidates.")
    parser.add_argument('--min-delay', type=float, default=30.0, help="Min delay in seconds")
    parser.add_argument('--max-delay', type=float, default=60.0, help="Max delay in seconds")
    parser.add_argument('--dry-run', action='store_true', help="Preview without making API calls")
    args = parser.parse_args()

    log("==========================================================================")
    log("🌙 COMMENCING ELITE 180 (33.0 GUNAS) EVENING REMINDER RUN (7:00 PM IST)")
    log("==========================================================================")

    token = get_access_token()
    if not token and not args.dry_run:
        log("CRITICAL ERROR: No valid Shaadi access token found!")
        sys.exit(1)

    headers = {
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': token or '',
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
    }

    # Find candidates dispatched today
    target_pids = []
    if os.path.exists(DISPATCH_RECORD):
        try:
            with open(DISPATCH_RECORD) as f:
                ddata = json.load(f)
                target_pids = [r['pid'] for r in ddata.get('dispatched', []) if r.get('pid')]
        except Exception as e:
            log(f"Notice reading dispatch record: {e}")

    # Fallback to candidates in master json from batch 33_Gunas_Elite_180
    if not target_pids and os.path.exists(MASTER_JSON):
        try:
            with open(MASTER_JSON) as f:
                for r in json.load(f):
                    if '33_Gunas_Elite_180' in r.get('Batch', '') and r.get('Response_Status') != 'Accepted':
                        target_pids.append(r.get('Profile_ID'))
        except: pass

    log(f"Found {len(target_pids)} dispatched candidates to check for evening reminders.")

    if not target_pids:
        log("No eligible candidates found for evening reminder. Exiting safely.")
        return

    # Check live status
    log("Checking live response & acceptance status across targets...")
    status_map = check_live_status(target_pids, headers) if not args.dry_run else {pid: 'pending' for pid in target_pids}

    candidates_to_remind = [pid for pid in target_pids if status_map.get(pid) == 'pending']
    accepted_count = sum(1 for pid in target_pids if status_map.get(pid) == 'accepted')
    declined_count = sum(1 for pid in target_pids if status_map.get(pid) == 'declined')

    log(f"Status Summary: {accepted_count} Accepted | {declined_count} Declined | {len(candidates_to_remind)} Pending Reply")

    if args.dry_run:
        log(f"[DRY RUN] Would send evening reminder & beacon re-touch to {len(candidates_to_remind)} pending candidates.")
        return

    reminded_count = 0
    for i, pid in enumerate(candidates_to_remind, 1):
        success, msg = send_reminder(pid, headers)
        if success:
            log(f"[{i}/{len(candidates_to_remind)}] ✅ Platform Reminder Sent: {pid}")
        else:
            # Fall back to gentle beacon touch (fires push notification)
            beacon_ok = send_beacon_touch(pid, headers)
            if beacon_ok:
                log(f"[{i}/{len(candidates_to_remind)}] 📡 Evening Visitor Beacon Re-Touch Delivered: {pid} ({msg})")
            else:
                log(f"[{i}/{len(candidates_to_remind)}] ⚠️ {pid}: {msg}")

        reminded_count += 1
        if i < len(candidates_to_remind):
            delay = random.uniform(args.min_delay, args.max_delay)
            log(f"⏳ Pacing delay: waiting {delay:.1f}s before next candidate ({i}/{len(candidates_to_remind)} done)...")
            time.sleep(delay)

    log(f"🎉 EVENING REMINDER RUN COMPLETE: Processed {reminded_count} pending candidates.")

    # Refresh pipeline
    refresh_script = os.path.join(BASE_DIR, 'refresh_shaadi_pipeline.py')
    if os.path.exists(refresh_script):
        os.system(f"python3 {refresh_script} >> {LOG_FILE} 2>&1")

if __name__ == '__main__':
    main()
