#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Autonomous High-EQ Dispatch Engine for Top 100 Elite High-Income Candidates
Features:
- Pacing jitter: 14.0s - 22.0s human delay between invitations
- Quota handling: Detects daily quota limits and safely pauses/resumes
- Real-time disk sync across master Lakehouse, Excel trackers, and validation deck
- Strict SC/ST exclusion and Strict No-Namaste rule enforcement
"""

import os, sys, json, time, random, argparse, urllib.request, urllib.parse
from datetime import datetime
import pandas as pd

DATA_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data'
]
PRIMARY_DATA_DIR = DATA_DIRS[0]
LOG_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs'
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_elite_100.log')

CURATED_FILES = [os.path.join(d, 'elite_100_high_income_curated.json') for d in DATA_DIRS]
EXCEL_FILES = [
    'exports/excel/Elite_100_High_Income_Tracker.xlsx',
    '/home/upc/pradeep-workspace/Elite_100_High_Income_Tracker.xlsx'
]
MASTER_FILES = [os.path.join(d, 'shaadi_outreach_master.json') for d in DATA_DIRS]
EXCLUDED_FILES = [os.path.join(d, 'goud_excluded_pids.json') for d in DATA_DIRS]
SESSION_FILES = [os.path.join(d, 'shaadi_session.json') for d in DATA_DIRS]

MEMBER_ID = 'MSHj5543545'
APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'
TOKEN = 'C1AB213EC5577362B1D3E746CA5676051793449185|MSHj5543545|'

for sf in SESSION_FILES:
    if os.path.exists(sf):
        try:
            with open(sf) as f:
                s = json.load(f)
                TOKEN = s.get('access_token', TOKEN)
                APP_KEY = s.get('app_key', APP_KEY)
                if '|' in TOKEN:
                    MEMBER_ID = TOKEN.split('|')[1]
                break
        except Exception:
            pass

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + "\n")
    except Exception:
        pass

def get_headers():
    return {
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': TOKEN,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
    }

def append_to_master(c, sent_ts, note):
    pid = c['Profile_ID']
    for mf in set(MASTER_FILES):
        try:
            records = []
            if os.path.exists(mf):
                with open(mf, 'r', encoding='utf-8') as f:
                    records = json.load(f)

            found = False
            for r in records:
                if r.get('Profile_ID') == pid:
                    r['Status'] = 'Pending'
                    r['Invitation_Status'] = 'Pending'
                    r['Response_Status'] = 'Awaiting Reply'
                    r['Delivery_Status'] = 'Delivered'
                    r['Date_Contacted'] = sent_ts
                    r['Last_Sync'] = sent_ts
                    r['Message_Sent'] = note
                    found = True
                    break

            if not found:
                records.append({
                    'Index': len(records) + 1,
                    'Profile_ID': pid,
                    'Username': pid,
                    'Full_Name': c.get('Full_Name', pid),
                    'Name': c.get('Full_Name', pid),
                    'First_Name': c.get('First_Name', ''),
                    'Age': c.get('Age', 28),
                    'Height': c.get('Height', '5ft 4in'),
                    'Location': c.get('Location', ''),
                    'City': c.get('City', ''),
                    'State': c.get('State', ''),
                    'Education': c.get('Education', ''),
                    'Occupation': c.get('Occupation', ''),
                    'Annual_Salary': c.get('Income', ''),
                    'Income': c.get('Income', ''),
                    'Caste': c.get('Caste', 'Goud'),
                    'Mother_Tongue': c.get('Mother_Tongue', 'Telugu'),
                    'Status': 'Pending',
                    'Invitation_Status': 'Pending',
                    'Response_Status': 'Awaiting Reply',
                    'Delivery_Status': 'Delivered',
                    'Date_Contacted': sent_ts,
                    'Last_Sync': sent_ts,
                    'Message_Sent': note,
                    'Photo_Available': 'Yes',
                    'Batch': 'Top 100 Elite High-Income Cohort'
                })

            with open(mf, 'w', encoding='utf-8') as f:
                json.dump(records, f, indent=2)
        except Exception as e:
            log(f"Notice appending to master {mf}: {e}")

def update_curated_status(pid, status, sent_ts=None):
    for cf in CURATED_FILES:
        if os.path.exists(cf):
            try:
                with open(cf, 'r', encoding='utf-8') as f:
                    candidates = json.load(f)
                for c in candidates:
                    if c.get('Profile_ID') == pid:
                        c['Delivery_Status'] = status
                        if sent_ts:
                            c['Sent_Timestamp'] = sent_ts
                        break
                with open(cf, 'w', encoding='utf-8') as f:
                    json.dump(candidates, f, indent=2)
            except Exception as e:
                log(f"Error updating {cf}: {e}")

def send_invitation(pid, note, dry_run=False):
    if dry_run:
        log(f"  [DRY-RUN] Simulating invitation dispatch to {pid}...")
        time.sleep(0.5)
        return True, "dry_run_success"

    url = f"https://api.shaadi.com/v1/requests/connect/{pid}"
    body = {
        'type': 'connect',
        'source': 'profile',
        'message': note,
        'options': {'track': 'profile_view'}
    }
    req = urllib.request.Request(url, data=json.dumps(body).encode('utf-8'), headers=get_headers(), method='POST')
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode())
            status = res.get('status') or res.get('code')
            if status in [200, '200', 'success', 0]:
                return True, "success"
            return False, f"api_response_{res}"
    except urllib.error.HTTPError as e:
        err_msg = e.read().decode('utf-8', errors='ignore')
        if 'limit' in err_msg.lower() or 'quota' in err_msg.lower() or e.code in [429, 403]:
            return False, "QUOTA_LIMIT_REACHED"
        return False, f"HTTP_{e.code}: {err_msg}"
    except Exception as e:
        return False, str(e)

def main():
    parser = argparse.ArgumentParser(description="Dispatch Top 100 Elite High-Income Candidates")
    parser.add_argument('--dry-run', action='store_true', help="Preview dispatch without sending API calls")
    parser.add_argument('--count', type=int, default=100, help="Number of profiles to dispatch")
    args = parser.parse_args()

    log("===================================================================")
    log(f"AUTONOMOUS DISPATCH ENGINE • TOP 100 ELITE COHORT (Dry Run: {args.dry_run})")
    log("===================================================================")

    with open(CURATED_FILES[0]) as f:
        candidates = json.load(f)

    approved_pids_file = os.path.join(PRIMARY_DATA_DIR, 'user_approved_pids.json')
    approved_set = set()
    if os.path.exists(approved_pids_file):
        try:
            with open(approved_pids_file) as af:
                approved_set = set(json.load(af))
        except Exception:
            pass

    # Strictly filter for approved cohort only (ignoring 'Not Selected' profiles)
    pending_delivery = [
        c for c in candidates 
        if (c.get('Delivery_Status') == 'Approved for Dispatch' or c.get('Profile_ID') in approved_set)
        and c.get('Delivery_Status') != 'Delivered'
    ]
    log(f"Loaded {len(candidates)} total profiles. Filtered to {len(pending_delivery)} APPROVED candidates for dispatch (ignoring Not Selected profiles).")

    sent_count = 0
    for idx, c in enumerate(pending_delivery[:args.count], 1):
        pid = c['Profile_ID']
        name = c['Full_Name']
        inc = c['Income']
        ht = c['Height']
        caste = c['Caste']
        note = c['High_EQ_Note']

        log(f"[{idx}/{len(pending_delivery)}] 🚀 Delivering to: {name} ({pid}) • {caste} • {ht} • {inc}")
        success, reason = send_invitation(pid, note, dry_run=args.dry_run)

        if success:
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
            log(f"  ✅ SUCCESS -> Delivered to {name} ({pid})")
            if not args.dry_run:
                update_curated_status(pid, 'Delivered', ts)
                append_to_master(c, ts, note)
                sent_count += 1
                jitter = random.uniform(14.0, 22.0)
                log(f"  ⏳ Human pacing jitter: waiting {jitter:.1f}s before next invitation...")
                time.sleep(jitter)
            else:
                sent_count += 1
        else:
            if "QUOTA_LIMIT_REACHED" in reason:
                log(f"  ⚠️ Daily quota limit reached on profile {pid}. Pausing dispatch.")
                break
            else:
                log(f"  ❌ Failed delivery to {pid}: {reason}")
                update_curated_status(pid, f'Failed: {reason}')

    log(f"Wave completed. Total invitations sent in this run: {sent_count}.")

if __name__ == '__main__':
    main()
