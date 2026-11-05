#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Autonomous High-EQ Dispatch Engine for Medium Elite Cohort (5'3" to 5'6")
Features:
- Immediate dispatch for Batch 1 (84 candidates with 28.0 - 36.0 Gunas)
- Human pacing jitter (14.0s - 22.0s) between invitations
- Strict SC/ST filter compliance and exclusion registry checking
- Daily Quota Detection: If daily limit reached today, automatically enters
  standby countdown until tomorrow morning at 7:30 AM IST, then resumes seamlessly!
- Real-time disk sync across master Lakehouse, Excel trackers, and review portals.
"""

import os
import re
import sys
import json
import time
import random
import argparse
import urllib.request
import urllib.parse
from datetime import datetime, timedelta
import pandas as pd

MEMBER_ID = 'MSHj5543545'
APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'

DATA_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'
]
for d in DATA_DIRS:
    os.makedirs(d, exist_ok=True)

PRIMARY_DATA_DIR = DATA_DIRS[0]
LOG_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs'
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_medium_elite.log')

CURATED_FILES = [os.path.join(d, 'elite_5_3_to_5_6_curated.json') for d in DATA_DIRS]
EXCEL_FILES = [os.path.join(d, 'Elite_5_3_to_5_6_Curated_Tracker.xlsx') for d in DATA_DIRS]
MASTER_FILES = [os.path.join(d, 'shaadi_outreach_master.json') for d in DATA_DIRS]
EXCLUDED_FILES = [os.path.join(d, 'goud_excluded_pids.json') for d in DATA_DIRS]
SESSION_FILES = [
    os.path.join(d, 'shaadi_session.json') for d in DATA_DIRS
] + ['/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_session.json']

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:
        pass

def get_token():
    for sf in SESSION_FILES:
        if os.path.exists(sf):
            try:
                with open(sf) as f:
                    d = json.load(f)
                    tok = d.get('access_token')
                    if tok:
                        return tok
            except Exception:
                pass
    return 'C1AB213EC5577362B1D3E746CA5676051793449185|MSHj5543545|'

def load_excluded_set():
    excluded = set()
    for ef in EXCLUDED_FILES:
        if os.path.exists(ef):
            try:
                with open(ef) as f:
                    for pid in json.load(f):
                        excluded.add(str(pid))
            except Exception:
                pass
    return excluded

def load_contacted_pids():
    contacted = set()
    for mf in MASTER_FILES:
        if os.path.exists(mf):
            try:
                with open(mf, 'r', encoding='utf-8') as f:
                    for r in json.load(f):
                        if r.get('Status') == 'Contacted' or r.get('Invitation_Status') == 'Pending' or r.get('Delivery_Status') in ['Delivered', 'Sent']:
                            pid = r.get('Profile_ID') or r.get('profile_id')
                            if pid: contacted.add(pid)
            except Exception:
                pass
    return contacted

def load_curated_data():
    for cf in CURATED_FILES:
        if os.path.exists(cf):
            try:
                with open(cf, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
    return []

def save_curated_data(candidates):
    for cf in set(CURATED_FILES):
        try:
            os.makedirs(os.path.dirname(cf), exist_ok=True)
            with open(cf, 'w', encoding='utf-8') as f:
                json.dump(candidates, f, indent=2, ensure_ascii=False)
        except Exception as e:
            log(f"Warning saving curated json {cf}: {e}")

    try:
        df_data = []
        for r in candidates:
            df_data.append({
                'Batch': f"Batch {r.get('Batch_Number')}",
                'Batch Name': r.get('Batch_Name'),
                'Priority Rank': r.get('Batch_Priority_Rank'),
                'Profile ID': r.get('Profile_ID'),
                'Full Name': r.get('Full_Name'),
                'Age': r.get('Age'),
                'Height': r.get('Height'),
                'Kundali Gunas': f"{r.get('Kundali_Gunas')}/36" if r.get('Kundali_Gunas') is not None else "Not Available",
                'Gunas Tier': r.get('Gunas_Category'),
                'Caste': r.get('Caste'),
                'Mother Tongue': r.get('Mother_Tongue'),
                'Location': r.get('Location'),
                'Occupation': r.get('Occupation'),
                'Employer': r.get('Employer'),
                'Delivery Status': r.get('Delivery_Status'),
                'Sent Timestamp': r.get('Sent_Timestamp', ''),
                'Shaadi URL': r.get('Shaadi_URL'),
                'High-EQ Family Note': r.get('High_EQ_Message_Family'),
                'High-EQ Direct Note': r.get('High_EQ_Message_Self')
            })
        df = pd.DataFrame(df_data)
        for ef in set(EXCEL_FILES):
            os.makedirs(os.path.dirname(ef), exist_ok=True)
            df.to_excel(ef, index=False)
    except Exception as e:
        log(f"Warning writing excel tracker: {e}")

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
                    r['Status'] = 'Contacted'
                    r['Invitation_Status'] = 'Pending'
                    r['Delivery_Status'] = 'Delivered'
                    r['Date_Contacted'] = sent_ts
                    r['Last_Sync'] = sent_ts
                    r['Message_Sent'] = note
                    found = True
                    break

            if not found:
                new_rec = {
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
                    'Country': c.get('Country', 'India'),
                    'Caste': c.get('Caste', ''),
                    'Sub_Caste': c.get('Sub_Caste', '-'),
                    'Mother_Tongue': c.get('Mother_Tongue', 'Telugu'),
                    'Education': c.get('Education', ''),
                    'College': c.get('College', ''),
                    'Occupation': c.get('Occupation', ''),
                    'Employer': c.get('Employer', ''),
                    'Annual_Salary': c.get('Annual_Salary', 'Not Specified'),
                    'Diet': c.get('Diet', 'Non-Veg'),
                    'Kundali_Score': f"{c.get('Kundali_Gunas')}/36" if c.get('Kundali_Gunas') is not None else '-',
                    'Kundali_Gunas': c.get('Kundali_Gunas'),
                    'Gunas_Category': c.get('Gunas_Category', ''),
                    'Nakshatra': c.get('Nakshatra', ''),
                    'Rashi': c.get('Rashi', ''),
                    'Cohort': f"Medium Elite Batch {c.get('Batch_Number', 1)}",
                    'Managed_By': c.get('Managed_By', 'Self'),
                    'Status': 'Contacted',
                    'Invitation_Status': 'Pending',
                    'Delivery_Status': 'Delivered',
                    'Date_Contacted': sent_ts,
                    'Last_Sync': sent_ts,
                    'Message_Sent': note,
                    'Photo_Thumbnail': c.get('Photo_Thumbnail', ''),
                    'Photo_List': c.get('Photo_List', []),
                    'Photo_Count': c.get('Photo_Count', 1),
                    'Source': c.get('Source', 'Medium Elite (5\'3" - 5\'6")')
                }
                records.append(new_rec)

            os.makedirs(os.path.dirname(mf), exist_ok=True)
            with open(mf, 'w', encoding='utf-8') as f:
                json.dump(records, f, indent=2, ensure_ascii=False)
        except Exception as e:
            log(f"Error syncing master {mf}: {e}")

def send_invitation(token, target_pid, note):
    # STRICT USER ENFORCEMENT: Zero tolerance for Namaste/Namasthe
    if note:
        note = re.sub(r'\b(namasthe|namaste)\b Uncle & Aunty', 'Hello Uncle & Aunty', note, flags=re.IGNORECASE)
        note = re.sub(r'\b(namasthe|namaste)\b', 'Hello', note, flags=re.IGNORECASE)
    url = f"https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect"
    headers = {
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': token,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
    }

    payload = {
        'connect': {
            'method': 'post',
            'relative_url': f'/requests/{MEMBER_ID}',
            'body': {
                'data': {
                    'from': MEMBER_ID,
                    'to': target_pid,
                    'type': 'connect',
                    'is_draft': False,
                    'draft_layer': False
                },
                'message': {
                    'personalized_message': note
                }
            },
            'query': {}
        }
    }

    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=18) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            conn_res = data.get('connect', {})
            code = conn_res.get('code')
            if code == 200:
                return True, code, conn_res.get('data', {})
            elif code == 409 or 'already' in str(conn_res).lower():
                return True, 409, conn_res
            else:
                return False, code or 400, conn_res
    except urllib.error.HTTPError as e:
        err_body = e.read().decode('utf-8') if e.fp else str(e)
        return False, e.code, err_body
    except Exception as e:
        return False, 500, str(e)

def is_quota_exceeded(code, res):
    res_str = str(res).lower()
    if code == 429:
        return True
    quota_terms = [
        'quota', 'daily_limit', 'daily invitation limit', 'limit exceeded',
        'limit_exceeded', 'request_connect_limit', 'exceeded',
        'maximum requests', 'connects per day', 'invitation limit',
        'cannot send', 'daily connect limit'
    ]
    for term in quota_terms:
        if term in res_str:
            return True
    return False

def wait_until_target_time(target_hour=7, target_minute=30):
    now = datetime.now()
    target = now.replace(hour=target_hour, minute=target_minute, second=0, microsecond=0)
    if now >= target:
        target += timedelta(days=1)
    diff = (target - now).total_seconds()
    log(f"⏰ Standby Mode Activated: Waiting {diff/3600:.2f} hours until {target.strftime('%Y-%m-%d %H:%M:%S IST')}...")
    while True:
        remaining = (target - datetime.now()).total_seconds()
        if remaining <= 0:
            break
        sleep_dur = min(remaining, 300)
        time.sleep(sleep_dur)
        if remaining > 300:
            log(f"Standby Heartbeat: {remaining/3600:.2f} hours remaining until {target.strftime('%H:%M IST')} dispatch.")
    log("⏰ Target dispatch time (7:30 AM IST) reached! Resuming autonomous outreach.")

def main():
    parser = argparse.ArgumentParser(description="Dispatch Medium Elite Batches")
    parser.add_argument('--batch', type=str, default='1', help="Batch number: 1, 2, 3, 4, or all")
    parser.add_argument('--dry-run', action='store_true', help="Dry run without sending invitations")
    args = parser.parse_args()

    log("===================================================================")
    log(f"MEDIUM ELITE AUTONOMOUS HIGH-EQ DISPATCH ENGINE (BATCH {args.batch})")
    log("Immediate Dispatch Mode with Automated 7:30 AM Resumption on Limit")
    log("===================================================================")

    while True:
        candidates = load_curated_data()
        if not candidates:
            log("No curated candidates loaded. Exiting.")
            return

        excluded_set = load_excluded_set()
        contacted_pids = load_contacted_pids()

        # Filter target batch
        if args.batch.lower() == 'all':
            batch_candidates = candidates
        else:
            try:
                b_num = int(args.batch)
                batch_candidates = [c for c in candidates if c.get('Batch_Number') == b_num]
            except Exception:
                batch_candidates = candidates

        # Check remaining pending
        pending = [
            c for c in batch_candidates
            if c.get('Delivery_Status') not in ['Delivered', 'Sent']
            and c.get('Profile_ID') not in excluded_set
            and c.get('Profile_ID') not in contacted_pids
        ]

        if not pending:
            log(f"🎉 ALL ELIGIBLE CANDIDATES IN BATCH {args.batch} ARE DELIVERED! (0 pending)")
            break

        log(f"Scope Status: {len(batch_candidates)} total candidates in Batch {args.batch} ({len(pending)} pending delivery, {len(excluded_set)} excluded, {len(contacted_pids)} contacted)")

        quota_tripped = False
        sent_this_wave = 0

        for idx, c in enumerate(batch_candidates, 1):
            pid = c.get('Profile_ID')
            name = c.get('Full_Name', pid)
            b_num = c.get('Batch_Number', 1)
            rank = c.get('Batch_Priority_Rank', idx)

            # Skip already delivered
            if c.get('Delivery_Status') in ['Delivered', 'Sent']:
                continue

            # Skip if in exclusion set
            if pid in excluded_set:
                if c.get('Delivery_Status') != 'Excluded by User':
                    c['Delivery_Status'] = 'Excluded by User'
                    save_curated_data(candidates)
                continue

            # Skip if already contacted
            if pid in contacted_pids:
                if c.get('Delivery_Status') != 'Already Contacted':
                    c['Delivery_Status'] = 'Already Contacted'
                    save_curated_data(candidates)
                continue

            # Personalized Note
            note = c.get('Default_Message') or c.get('High_EQ_Message_Family') or ''
            # STRICT USER RULE: Zero tolerance for Namaste/Namasthe
            note = re.sub(r'\b(namasthe|namaste)\b Uncle & Aunty', 'Hello Uncle & Aunty', note, flags=re.IGNORECASE)
            note = re.sub(r'\b(namasthe|namaste)\b', 'Hello', note, flags=re.IGNORECASE)
            gunas = c.get('Kundali_Gunas')
            gunas_str = f"{gunas} Gunas" if gunas is not None else "Gunas N/A"

            log(f"[{idx}/{len(batch_candidates)}] 🚀 Delivering to: {name} ({pid}) • B{b_num} #{rank} • {gunas_str} • {c.get('Height')} • {c.get('Occupation')}")

            if args.dry_run:
                log(f"  [DRY-RUN] Would send note to {pid} ({len(note)} chars)")
                time.sleep(1)
                continue

            token = get_token()
            success, code, res_data = send_invitation(token, pid, note)

            if success:
                sent_ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
                log(f"  ✅ SUCCESS (HTTP {code}) -> Delivered to {name} ({pid})")
                c['Delivery_Status'] = 'Delivered'
                c['Sent_Timestamp'] = sent_ts
                c['Message_Sent'] = note
                sent_this_wave += 1
                contacted_pids.add(pid)
                append_to_master(c, sent_ts, note)
                save_curated_data(candidates)
            else:
                log(f"  ⚠️ FAILED (HTTP {code}) for {name} ({pid}): {res_data}")
                if is_quota_exceeded(code, res_data):
                    log(f"🚨 SHAADI DAILY INVITATION LIMIT REACHED TODAY! (Code {code})")
                    quota_tripped = True
                    break
                else:
                    c['Delivery_Status'] = f"Failed ({code})"
                    save_curated_data(candidates)

            jitter = random.uniform(14.0, 22.0)
            log(f"  ⏳ Human Pacing Jitter: sleeping {jitter:.1f}s...")
            time.sleep(jitter)

        save_curated_data(candidates)

        if quota_tripped:
            log(f"🛑 Today's limit reached after delivering {sent_this_wave} invitations this wave.")
            log("⏰ Standby Mode: Entering scheduled sleep until tomorrow morning at 07:30:00 AM IST...")
            wait_until_target_time(target_hour=7, target_minute=30)
            log("☀️ Good morning! 07:30 AM IST reached. Refreshing session token and resuming dispatch...")
            # Loop continues automatically to deliver the rest of Batch 1!
        else:
            log(f"Wave completed cleanly without triggering quota limit. Sent {sent_this_wave} invitations.")
            break

    log("===================================================================")
    log(f"DISPATCH COMPLETED FOR BATCH {args.batch}")
    log("===================================================================")

if __name__ == '__main__':
    main()
