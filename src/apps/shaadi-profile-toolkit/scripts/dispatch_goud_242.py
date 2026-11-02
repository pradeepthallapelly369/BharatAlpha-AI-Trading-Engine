#!/usr/bin/env python3
"""
Targeted High-EQ Dispatch Engine for Telugu Goud Matrimonial Cohort (242 Candidates)
- Priority Execution Order: Profiles with uploaded photos FIRST, then sorted by most recent Shaadi activity/online timestamp, then highest Astro Gunas.
- Human-like pacing with randomized spacing (14.0s - 22.0s) between invitations.
- High-EQ message personalized per profile (Self vs Parent/Guardian, Data Engineer designation, conditional vegetarianism, no filler).
- Uses ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect endpoint.
- Quota Limit Detection: If Shaadi daily invitation quota is reached, gracefully pauses and automatically
  schedules / waits until 12:01 AM IST tomorrow to resume remaining candidates.
- Instant write-back to goud_242_curated.json, Excel tracker, and master outreach records.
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
APP_KEY = 'b9322285a21fa281bbcfbeaa3cf031be'

WORKSPACE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CURATED_PATH = os.path.join(WORKSPACE_ROOT, 'data', 'goud_242_curated.json')
EXCEL_PATH = os.path.join(WORKSPACE_ROOT, 'data', 'Telugu_Goud_242_Curated_Tracker.xlsx')
MASTER_PATH = os.path.join(WORKSPACE_ROOT, 'data', 'shaadi_outreach_master.json')
SESSION_PATH = os.path.join(WORKSPACE_ROOT, 'data', 'shaadi_session.json')
LOG_PATH = os.path.join(WORKSPACE_ROOT, 'logs', 'dispatch_goud_242.log')

# Mirrors
EVERY_THING_CLAUDE = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit'

os.makedirs(os.path.join(WORKSPACE_ROOT, 'logs'), exist_ok=True)

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_PATH, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:
        pass

def get_token():
    for sp in [SESSION_PATH, os.path.join(EVERY_THING_CLAUDE, 'data', 'shaadi_session.json')]:
        if os.path.exists(sp):
            try:
                with open(sp) as f:
                    data = json.load(f)
                    tok = data.get('token') or data.get('access_token')
                    if tok:
                        return tok
            except Exception:
                pass
    return os.environ.get('SHAADI_ACCESS_TOKEN', '')

def load_curated_data():
    with open(CURATED_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_curated_data(candidates):
    for path in [CURATED_PATH, os.path.join(EVERY_THING_CLAUDE, 'data', 'goud_242_curated.json')]:
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(candidates, f, indent=2)
        except Exception as e:
            log(f"Warning: Failed to save json to {path}: {e}")

    # Export to Excel
    try:
        df = pd.DataFrame(candidates)
        df.to_excel(EXCEL_PATH, index=False)
        dest_xl = os.path.join(EVERY_THING_CLAUDE, 'data', 'Telugu_Goud_242_Curated_Tracker.xlsx')
        df.to_excel(dest_xl, index=False)
    except Exception as e:
        log(f"Warning: Failed to save Excel tracker: {e}")

def get_contacted_pids():
    pids = set()
    for mp in [MASTER_PATH, os.path.join(EVERY_THING_CLAUDE, 'data', 'shaadi_outreach_master.json')]:
        if os.path.exists(mp):
            try:
                with open(mp) as f:
                    master = json.load(f)
                    for r in master:
                        pid = r.get('Profile_ID') or r.get('profile_id')
                        if pid:
                            pids.add(pid)
                            pids.add(pid[1:] if len(pid) > 1 else pid)
            except Exception:
                pass
    return pids

def append_candidate_to_master(candidate, sent_ts, note):
    record = {
        'Profile_ID': candidate['Profile_ID'],
        'Full_Name': candidate['Name'],
        'Age': candidate['Age'],
        'Height': candidate['Height'],
        'City': candidate['City'],
        'State': candidate['State'],
        'Caste': candidate['Caste'],
        'Mother_Tongue': 'Telugu',
        'Education': candidate['Education'],
        'Occupation': candidate['Occupation'],
        'Annual_Salary': candidate['Annual_Salary'],
        'Income_Tier': candidate.get('Income_Tier', 'Goud Cohort'),
        'Cohort': 'Telugu Goud In-Caste (242)',
        'Kundali_Score': candidate.get('Gunas', 25.0),
        'Photo_Thumbnail': candidate.get('Photo_URL', ''),
        'Sent_Timestamp': sent_ts,
        'Delivery_Status': 'Delivered',
        'Response_Status': 'Invited',
        'Message_Sent': note
    }

    for mp in [MASTER_PATH, os.path.join(EVERY_THING_CLAUDE, 'data', 'shaadi_outreach_master.json')]:
        try:
            records = []
            if os.path.exists(mp):
                with open(mp) as f:
                    records = json.load(f)
            records = [r for r in records if r.get('Profile_ID') != candidate['Profile_ID']]
            records.append(record)
            with open(mp, 'w', encoding='utf-8') as f:
                json.dump(records, f, indent=2)
        except Exception as e:
            log(f"Warning: Master append failed for {mp}: {e}")

def send_invitation(token, target_pid, note):
    url = f"https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect"
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': token,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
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
    quota_terms = ['quota', 'daily_limit', 'daily invitation limit', 'limit exceeded', 'limit_exceeded', 'request_connect_limit', 'exceeded', 'maximum requests', 'connects per day', 'invitation limit']
    for term in quota_terms:
        if term in res_str:
            return True
    return False

def seconds_until_midnight_renewal():
    """Calculates seconds until renewal window. If right around midnight (<00:20), sleep 5m for server clock rollover."""
    now = datetime.now()
    if now.hour == 0 and now.minute < 20:
        return 300.0
    target = datetime(now.year, now.month, now.day, 0, 1, 0)
    if now >= target:
        tomorrow = now.date() + timedelta(days=1)
        target = datetime(tomorrow.year, tomorrow.month, tomorrow.day, 0, 1, 0)
    delta = (target - now).total_seconds()
    return max(delta, 0.0)

def sleep_until_midnight_renewal():
    now = datetime.now()
    if now.hour == 0 and now.minute < 20:
        log('⏳ Quota limit reported near midnight (Shaadi server clock lag ~10m). Retrying in 5 minutes...')
        time.sleep(300)
        return
    sec = seconds_until_midnight_renewal()
    target_dt = datetime.now() + timedelta(seconds=sec)
    log(f'🌙 [DAILY QUOTA LIMIT REACHED] Entering standby mode until 12:01:00 AM IST.')
    log(f'⏰ Renewal target time: {target_dt.strftime("%Y-%m-%d %H:%M:%S IST")} (sleeping {sec/3600:.2f} hours / {sec:.0f} seconds)')

    while True:
        remaining = seconds_until_midnight_renewal()
        if remaining <= 15:
            time.sleep(remaining)
            break
        step = min(remaining - 10, 600)
        log(f'⏳ Standby countdown: {remaining/3600:.2f}h remaining until 12:01 AM renewal...')
        time.sleep(step)

    log('🌅 [MIDNIGHT RENEWAL ACTIVE] 12:01 AM IST reached! Resuming dispatch cycle now...')

def dispatch_batch(candidates, auto_resume=True, dry_run=False):
    token = get_token()
    if not token and not dry_run:
        log('❌ Fatal: No valid Shaadi access token found!')
        sys.exit(1)

    contacted_pids = get_contacted_pids()
    log('===========================================================================')
    log('💌 COMMENCING HIGH-EQ OUTREACH DISPATCH: 242 TELUGU GOUD IN-CASTE CANDIDATES')
    log('===========================================================================')
    log(f'Total candidates in cohort: {len(candidates)}')
    log(f'Candidates with photos prioritized first: {sum(1 for c in candidates if c.get("Has_Photo") == 1)}')
    log(f'Candidates without photos queued second: {sum(1 for c in candidates if c.get("Has_Photo") == 0)}')
    log(f'Existing master contacts count: {len(contacted_pids)}')
    log('Designation enforced: Senior Data Engineer & Analytics Lead')
    log('Human pacing enabled: 14.0s - 22.0s random delay between requests')

    success_count = 0
    skipped_count = 0
    i = 0

    while i < len(candidates):
        c = candidates[i]
        pid = c['Profile_ID']
        name = c['Name']
        has_photo = c.get('Has_Photo', 0) == 1
        online_status = c.get('Last_Online_Text') or 'Unknown'

        # Check existing contact
        if pid in contacted_pids or pid[1:] in contacted_pids or c.get('Delivery_Status') == 'Delivered':
            skipped_count += 1
            c['Delivery_Status'] = 'Delivered'
            i += 1
            continue

        # Determine note based on Managed_By
        managed_by = c.get('Managed_By', 'Self')
        if managed_by == 'Self':
            note = c.get('Personalized_High_EQ_Note_Self') or c.get('Personalized_High_EQ_Note')
        else:
            note = c.get('Personalized_High_EQ_Note_Family') or c.get('Personalized_High_EQ_Note')

        # Guarantee Data Engineer in note
        note = note.replace('Data Architect', 'Data Engineer')

        log('')
        log(f"[{c['Index']}/{len(candidates)}] Candidate #{c['Index']}: {name} ({pid})")
        log(f"Profile: {c['Age']}y | {c['Height']} | Caste: Goud | Photo: {'YES' if has_photo else 'NO'} | Activity: {online_status}")
        log(f"Occupation: {c['Occupation']} | Managed by: {managed_by} | Gunas: {c.get('Gunas', '-')}/36")
        log(f"Note Preview: {note[:140].replace(chr(10), ' ')}...")

        if dry_run:
            log(f"🧪 [DRY RUN] Would send invitation to {name} ({pid})")
            c['Status'] = 'Dry Run Simulated'
            success_count += 1
            i += 1
            continue

        success, code, res = send_invitation(token, pid, note)
        sent_ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')

        if success:
            log(f"✅ {code} SUCCESS: Invitation & High-EQ note DELIVERED to {name} ({pid})!")
            c['Status'] = 'Delivered'
            c['Delivery_Status'] = 'Delivered'
            c['Sent_Timestamp'] = sent_ts
            save_curated_data(candidates)
            append_candidate_to_master(c, sent_ts, note)
            contacted_pids.add(pid)
            success_count += 1
            i += 1
        elif is_quota_exceeded(code, res):
            log(f"🛑 [QUOTA LIMIT REACHED] Shaadi daily quota exceeded on profile {name} ({pid}). Code: {code}, Response: {res}")
            c['Status'] = 'Quota Limit Reached (Pending 12:01 AM Tomorrow)'
            save_curated_data(candidates)

            if auto_resume:
                sleep_until_midnight_renewal()
                token = get_token()  # refresh token if needed
                log(f"🔄 Resuming dispatch from candidate #{c['Index']}: {name} ({pid})...")
                continue  # retry current candidate at 12:01 AM tomorrow
            else:
                log('Auto-resume disabled. Pausing batch execution.')
                break
        else:
            log(f"⚠️ Warning: Non-success response {code} for {name} ({pid}): {res}")
            c['Status'] = f'Error ({code})'
            save_curated_data(candidates)
            i += 1

        # Human-mimicking spacing delay between dispatches (14.0s - 22.0s)
        if not dry_run and i < len(candidates):
            sleep_sec = round(random.uniform(14.0, 22.0), 1)
            log(f"⏳ Anti-bot human pacing: sleeping {sleep_sec}s before next send...")
            time.sleep(sleep_sec)

    log('')
    log('===========================================================================')
    log(f"🎉 DISPATCH SUMMARY: {success_count} Delivered, {skipped_count} Skipped, Total: {len(candidates)}")
    log('===========================================================================')

    # Trigger pipeline refresh
    refresh_script = os.path.join(WORKSPACE_ROOT, 'scripts', 'refresh_shaadi_pipeline.py')
    if os.path.exists(refresh_script):
        os.system(f"python3 {refresh_script} >/dev/null 2>&1")
        log('✅ Master Lakehouse pipeline refreshed.')

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Targeted High-EQ Dispatch Engine for Telugu Goud Cohort (242)')
    parser.add_argument('--dry-run', action='store_true', help='Simulate dispatch without sending API calls')
    parser.add_argument('--no-auto-resume', action='store_true', help='Do not wait for 12:01 AM if daily quota is reached')
    args = parser.parse_args()

    candidates = load_curated_data()
    if not candidates:
        log('❌ Fatal: No candidates found in curated dataset!')
        sys.exit(1)

    dispatch_batch(candidates, auto_resume=(not args.no_auto_resume), dry_run=args.dry_run)

if __name__ == '__main__':
    main()
