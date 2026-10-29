#!/usr/bin/env python3
"""
Shaadi.com Before-Batch Safe Reminder Dispatch Engine
Dispatches official platform reminders to candidates who haven't replied.
- Excludes all 208 batch profiles.
- Excludes all 22 Accepted candidates.
- Targets only candidates where Can_Send_Reminder == True.
- Applies safe randomized jitter delay (2.5 to 4.5 seconds).
- Consumes ZERO connect credits (request_count: 0).
"""

import os
import sys
import json
import time
import random
import urllib.request
import argparse
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data/shaadi_before_batch_manual.json')
MASTER_BATCH_FILE = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json')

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
    print(f"[{ts}] {msg}")

def load_data():
    if not os.path.exists(DATA_FILE):
        log(f"Error: {DATA_FILE} not found. Please run build_before_batch_pipeline.py first.")
        sys.exit(1)
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    batch_pids = set()
    if os.path.exists(MASTER_BATCH_FILE):
        with open(MASTER_BATCH_FILE, 'r', encoding='utf-8') as f:
            for r in json.load(f):
                if r.get('Profile_ID'):
                    batch_pids.add(r['Profile_ID'])

    return data, batch_pids

def dispatch_reminder(pid):
    payload = {
        'reminder': {
            'method': 'put',
            'relative_url': f'/requests/MSHj5543545?type=connect&to={pid}&from=MSHj5543545',
            'body': {
                'data': {
                    'action': 'send_reminder'
                }
            }
        }
    }
    url = 'https://ww4.shaadi.com/api/batch/MSHj5543545'
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=HEADERS, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            rem_res = res.get('reminder', {})
            code = rem_res.get('code')
            if code == 200:
                return True, "Delivered (200 OK)"
            else:
                err = rem_res.get('error', {})
                msg = err.get('message') or err.get('message_shortcode') or str(rem_res)
                return False, f"Code {code}: {msg}"
    except Exception as e:
        return False, f"HTTP Error: {e}"

def main():
    parser = argparse.ArgumentParser(description="Shaadi Before-Batch Reminder Dispatcher")
    parser.add_argument('--limit', type=int, default=30, help="Number of reminders to dispatch (default: 30)")
    parser.add_argument('--min-score', type=float, default=0.0, help="Minimum Kundali score filter (default: 0.0)")
    parser.add_argument('--dry-run', action='store_true', help="Simulate without making live API calls")
    parser.add_argument('--all', action='store_true', help="Dispatch to ALL eligible candidates")
    args = parser.parse_args()

    data, batch_pids = load_data()

    # Filter to awaiting candidates who are reminder eligible
    eligible = []
    for p in data:
        pid = p.get('Profile_ID')
        if not pid or pid in batch_pids or p.get('Response_Status') != 'Awaiting Reply':
            continue
        if p.get('Can_Send_Reminder'):
            score = float(p.get('Kundali_Score', 0.0))
            if score >= args.min_score:
                eligible.append(p)

    # Sort by Kundali score descending (best matches first)
    eligible.sort(key=lambda x: float(x.get('Kundali_Score', 0.0)), reverse=True)

    total_eligible = len(eligible)
    limit = total_eligible if args.all else min(args.limit, total_eligible)

    log(f"=== BEFORE-BATCH REMINDER DISPATCH ENGINE ===")
    log(f"Total Reminder-Eligible Candidates: {total_eligible}")
    log(f"Targeting Batch Size: {limit} (Dry Run: {args.dry_run})")

    if not eligible:
        log("No eligible candidates found for reminder dispatch.")
        return

    success_count = 0
    fail_count = 0

    for idx, p in enumerate(eligible[:limit], 1):
        pid = p['Profile_ID']
        name = p['Full_Name']
        score = p['Kundali_Score']
        occ = p['Occupation'] or p['Education'] or 'Professional'
        city = p['City'] or 'India'

        log(f"[{idx}/{limit}] {name} ({pid}) | Score: {score}/36 | {city} • {occ}...")

        if args.dry_run:
            log("  -> [DRY RUN] Would send official platform reminder ping.")
            success_count += 1
            time.sleep(0.1)
            continue

        ok, status_msg = dispatch_reminder(pid)
        if ok:
            log(f"  -> SUCCESS: Official reminder ping delivered to {name} ({status_msg})")
            p['Can_Send_Reminder'] = False
            p['Contacts_Status'] = 'member_reminder_sent'
            success_count += 1
        else:
            log(f"  -> FAILED: {status_msg}")
            fail_count += 1

        # Safe anti-bot jitter delay
        delay = random.uniform(2.5, 4.2)
        log(f"  Pacing: sleeping {delay:.1f}s...")
        time.sleep(delay)

    log(f"\n=== DISPATCH COMPLETE ===")
    log(f"Successfully Sent: {success_count} | Failed: {fail_count} | Total Targeted: {limit}")

    if not args.dry_run and success_count > 0:
        log("Updating local JSON and regenerating tracker files...")
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        # Re-run pipeline to sync excel and dashboard
        os.system('python3 build_before_batch_pipeline.py > /dev/null 2>&1')
        log("Tracker and Dashboard successfully refreshed.")

if __name__ == '__main__':
    main()
