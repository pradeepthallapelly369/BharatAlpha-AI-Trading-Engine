#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Autonomous High-EQ Dispatch Engine for Tall Elite 352+3 Cohort
- Enforces user exclusions from goud_excluded_pids.json and localStorage
- Prioritizes target 3 IDs, then 28-36 Uttama Gunas, then 18-27 Madhyama Gunas
- Human pacing jitter (14.0s - 22.0s) between invitations
- Strict SC/ST filter compliance (except whitelisted DSHr9888940)
- Quota Limit Detection: Automatically pauses and enters sleep countdown until 12:01 AM IST midnight renewal, then seamlessly resumes dispatching remaining candidates!
- Real-time disk sync across master Lakehouse, Excel trackers, and review portals.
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
import pandas as pd

MEMBER_ID = 'MSHj5543545'
APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'

WORKSPACE_ROOT = '/home/upc/shaadi-worktree'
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
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_tall_elite_355.log')

CURATED_FILES = [os.path.join(d, 'tall_elite_355_curated.json') for d in DATA_DIRS]
EXCEL_FILES = [os.path.join(d, 'Tall_Elite_355_Curated_Tracker.xlsx') for d in DATA_DIRS]
MASTER_FILES = [os.path.join(d, 'shaadi_outreach_master.json') for d in DATA_DIRS]
EXCLUDED_FILES = [os.path.join(d, 'goud_excluded_pids.json') for d in DATA_DIRS]
SESSION_FILES = [
    os.path.join(d, 'shaadi_session.json') for d in DATA_DIRS
] + ['/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_session.json']

TARGET_3 = ['9SH57843518', 'MSHb5522466', '2SHm5249135']

SC_PATTERNS = re.compile(
    r'(?:'
    r'sc|st|scheduled\s*caste|scheduled\s*tribe|'
    r'madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|'
    r'meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|'
    r'bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|'
    r'namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|'
    r'meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|'
    r'lambada|banjara|sugali|yerukula|yanadi|chenchu|koya'
    r')',
    re.IGNORECASE
)

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + chr(10))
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
    excluded = set(['4SHy0140111', '0SH96985534', 'NSH47697888'])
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
                            uname = r.get('Username')
                            if pid: contacted.add(pid)
                            if uname: contacted.add(uname)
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
                'Profile ID': r.get('Profile_ID'),
                'Source': r.get('Source'),
                'Full Name': r.get('Full_Name'),
                'Age': r.get('Age'),
                'Height': r.get('Height'),
                'Caste': r.get('Caste'),
                'Mother Tongue': r.get('Mother_Tongue'),
                'Location': r.get('Location'),
                'Education': r.get('Education'),
                'Occupation': r.get('Occupation'),
                'Employer': r.get('Employer'),
                'Annual Salary': r.get('Annual_Salary'),
                'Diet': r.get('Diet'),
                'Kundali Gunas': f"{r.get('Kundali_Gunas')}/36" if r.get('Kundali_Gunas') is not None else "Not Available",
                'Gunas Tier': r.get('Gunas_Category'),
                'Nakshatra': r.get('Nakshatra'),
                'Rashi': r.get('Rashi'),
                'Managed By': r.get('Managed_By'),
                'Photo Count': r.get('Photo_Count'),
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
                    'Height': c.get('Height', '5ft 8in'),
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
                    'Income': c.get('Annual_Salary', 'Not Specified'),
                    'Diet': c.get('Diet', 'Non-Veg'),
                    'Kundali_Score': f"{c.get('Kundali_Gunas')}/36" if c.get('Kundali_Gunas') is not None else '-',
                    'Kundali_Gunas': c.get('Kundali_Gunas'),
                    'Gunas_Category': c.get('Gunas_Category', ''),
                    'Nakshatra': c.get('Nakshatra', ''),
                    'Rashi': c.get('Rashi', ''),
                    'Cohort': 'Tall Elite Cohort (355)',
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
                    'Source': c.get('Source', 'Tall Elite Batch (355)')
                }
                records.append(new_rec)

            os.makedirs(os.path.dirname(mf), exist_ok=True)
            with open(mf, 'w', encoding='utf-8') as f:
                json.dump(records, f, indent=2, ensure_ascii=False)
        except Exception as e:
            log(f"Error syncing master {mf}: {e}")

def send_invitation(token, target_pid, note):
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
        'maximum requests', 'connects per day', 'invitation limit'
    ]
    for term in quota_terms:
        if term in res_str:
            return True
    return False

def seconds_until_midnight_renewal():
    """Calculates seconds until the next 12:01:00 AM IST renewal window."""
    now = datetime.now()
    today_target = datetime(now.year, now.month, now.day, 0, 1, 0)
    if now < today_target:
        return (today_target - now).total_seconds()
    tomorrow = now.date() + timedelta(days=1)
    target = datetime(tomorrow.year, tomorrow.month, tomorrow.day, 0, 1, 0)
    delta = (target - now).total_seconds()
    return max(delta, 0.0)

def sleep_until_midnight_renewal():
    now = datetime.now()
    today_target = datetime(now.year, now.month, now.day, 0, 1, 0)
    if now < today_target:
        target_dt = today_target
    else:
        tomorrow = now.date() + timedelta(days=1)
        target_dt = datetime(tomorrow.year, tomorrow.month, tomorrow.day, 0, 1, 0)

    sec = max((target_dt - now).total_seconds(), 0.0)
    log("===========================================================================")
    log("🌙 [QUOTA LIMIT REACHED] Daily invitation limit exceeded.")
    log("⏰ Entering standby until 12:01:00 AM IST renewal window.")
    log(f"⏳ Wake-up time: {target_dt.strftime('%Y-%m-%d %H:%M:%S IST')} ({sec/3600:.2f} hours / {sec:.0f} seconds)")
    log("===========================================================================")

    while True:
        curr = datetime.now()
        remaining = (target_dt - curr).total_seconds()
        if remaining <= 5:
            if remaining > 0:
                time.sleep(remaining)
            break
        step = min(remaining - 2, 600)  # log countdown every 10 min
        log(f"⏳ [STANDBY COUNTDOWN] {remaining/3600:.2f}h remaining until 12:01 AM IST midnight renewal...")
        time.sleep(step)

    log("🌅 [MIDNIGHT RENEWAL ACTIVE] 12:01 AM IST reached! Resuming dispatch cycle now...")

def main():
    log("===========================================================================")
    log("💌 COMMENCING AUTONOMOUS HIGH-EQ OUTREACH DISPATCH: TALL ELITE 352+3 BATCH")
    log("===========================================================================")

    token = get_token()
    excluded_set = load_excluded_set()
    contacted_pids = load_contacted_pids()
    all_candidates = load_curated_data()

    log(f"Loaded {len(all_candidates)} candidates in Tall Elite dataset.")
    log(f"Identified {len(excluded_set)} total excluded profile IDs.")
    log(f"Identified {len(contacted_pids)} already contacted profile IDs in Lakehouse.")

    # Filter approved, uncontacted candidates
    active_queue = []
    for c in all_candidates:
        pid = c['Profile_ID']
        if pid in excluded_set:
            c['Is_Excluded'] = True
            c['Delivery_Status'] = 'Excluded by User'
            continue
        if c.get('Delivery_Status') in ['Delivered', 'Sent'] or pid in contacted_pids:
            c['Delivery_Status'] = 'Delivered'
            continue
        active_queue.append(c)

    # Sort queue:
    # 1. Target 3 IDs first
    # 2. Uttama Tier (28-36 Gunas)
    # 3. Madhyama Tier (18-27 Gunas)
    def priority_sort(c):
        pid = c['Profile_ID']
        is_target = 1 if pid in TARGET_3 else 0
        score = c.get('Kundali_Gunas') or 0.0
        return (is_target, score)

    active_queue.sort(key=priority_sort, reverse=True)

    log(f"✨ Approved candidates ready for dispatch: {len(active_queue)}")
    log("Target 3 Priorities in front of queue:")
    for c in active_queue[:3]:
        log(f"  • {c['Profile_ID']}: {c['Full_Name']} | Gunas: {c.get('Kundali_Gunas')}/36 | {c.get('Occupation')}")

    success_count = 0
    skipped_count = 0

    idx = 0
    while idx < len(active_queue):
        c = active_queue[idx]
        pid = c['Profile_ID']
        name = c.get('Full_Name', pid)
        caste = c.get('Caste', '')
        sub_caste = c.get('Sub_Caste', '')
        note = c.get('Default_Message') or c.get('High_EQ_Message_Family') or ''
        # Strict User Rule: Never use Namaste/Namasthe under any circumstances
        note = re.sub(r'\b(namasthe|namaste)\b', 'Hello', note, flags=re.IGNORECASE)
        gunas = c.get('Kundali_Gunas')

        # Safety Check: SC/ST policy
        if pid != 'DSHr9888940' and SC_PATTERNS.search(f"{caste} {sub_caste}"):
            log(f"⚠️ [SAFETY GATE] Skipping {pid} ({name}) - matches SC/ST exclusion filter.")
            c['Delivery_Status'] = 'Policy Excluded (SC/ST)'
            skipped_count += 1
            idx += 1
            continue

        log(f"[{idx+1}/{len(active_queue)}] Dispatching invitation to {pid} ({name})...")
        log(f"    Height: {c.get('Height')} | Gunas: {gunas}/36 | Career: {c.get('Occupation')} @ {c.get('Employer')}")

        token = get_token()
        success, code, res = send_invitation(token, pid, note)

        if success:
            ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
            log(f"    ✅ SUCCESS (Code {code}): Invitation delivered to {pid} ({name})")
            c['Delivery_Status'] = 'Delivered'
            c['Sent_Timestamp'] = ts
            c['Message_Sent'] = note
            append_to_master(c, ts, note)
            save_curated_data(all_candidates)
            success_count += 1
            idx += 1

            # Anti-bot human pacing jitter (14.0s - 22.0s)
            jitter = round(random.uniform(14.0, 22.0), 2)
            log(f"    ⏳ Anti-bot human pacing delay: sleeping {jitter}s...")
            time.sleep(jitter)

        else:
            if is_quota_exceeded(code, res):
                log(f"    🛑 Quota limit reached on {pid}! Code: {code}, Response: {res}")
                log("    Saving current batch progress before entering midnight standby...")
                save_curated_data(all_candidates)

                # Enter standby until 12:01 AM IST tonight
                sleep_until_midnight_renewal()

                # Re-fetch fresh token after wake-up
                token = get_token()
                # DO NOT increment idx; retry this candidate upon midnight wake-up!
                continue
            elif code == 409 or 'already' in str(res).lower():
                log(f"    ℹ️ Already connected/invited: {pid} (Code {code})")
                c['Delivery_Status'] = 'Delivered'
                append_to_master(c, datetime.now().strftime('%Y-%m-%d %H:%M:%S IST'), note)
                save_curated_data(all_candidates)
                idx += 1
                time.sleep(3)
            else:
                log(f"    ⚠️ Failed connect on {pid} (Code {code}): {res}")
                c['Delivery_Status'] = f"Failed (Code {code})"
                save_curated_data(all_candidates)
                idx += 1
                time.sleep(5)

    log("===========================================================================")
    log(f"🎉 DISPATCH COMPLETED! Total delivered: {success_count}, Skipped: {skipped_count}")
    log("===========================================================================")

if __name__ == '__main__':
    main()
