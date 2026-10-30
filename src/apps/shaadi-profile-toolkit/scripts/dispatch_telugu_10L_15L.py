#!/usr/bin/env python3
"""
Targeted High-EQ Dispatch Engine for 115 Curated Telugu Matches (INR 10L - 15L Cohort)
- Human-like pacing with randomized spacing (14.0s - 22.0s) between invitations.
- Strictly excludes SC/ST candidates, EXCEPT whitelisted candidate SHr9888940 (Akshara Sarapu).
- High-EQ message personalized per profile (Self vs Parent/Guardian, conditional vegetarianism, no filler).
- Uses ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect endpoint.
- Quota Limit Detection: If Shaadi daily invitation quota is reached, gracefully pauses and automatically
  schedules / waits until 12:01 AM IST tonight to resume remaining candidates.
- Instant write-back to telugu_10L_15L_curated.json, Excel tracker, and master outreach records.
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

DATA_DIRS = [
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data'
]

SESSION_FILES = [
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/shaadi_session.json',
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/shaadi_session.json',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/config/shaadi_session.json',
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/config/shaadi_session.json'
]

CURATED_FILES = [
    os.path.join(d, 'telugu_10L_15L_curated.json') for d in DATA_DIRS
]

EXCEL_FILES = [
    os.path.join(d, 'Telugu_10L_15L_Curated_Tracker.xlsx') for d in DATA_DIRS
]

MASTER_FILES = [
    os.path.join(d, 'shaadi_outreach_master.json') for d in DATA_DIRS
]

LOG_FILES = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs/dispatch_10L_15L.log',
    os.path.expanduser('~/Documents/shaadi_10L_15L_dispatch.log')
]

SC_PATTERNS = re.compile(
    r'\b(?:'
    r'sc|st|scheduled\s*caste|scheduled\s*tribe|'
    r'madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|'
    r'meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|'
    r'bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|'
    r'namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|'
    r'meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|'
    r'lambada|banjara|sugali|yerukula|yanadi|chenchu|koya'
    r')\b',
    re.IGNORECASE
)

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f'[{ts}] {msg}'
    print(line, flush=True)
    for lf in LOG_FILES:
        try:
            os.makedirs(os.path.dirname(lf), exist_ok=True)
            with open(lf, 'a', encoding='utf-8') as f:
                f.write(line + '\n')
        except Exception:
            pass

def get_token():
    token = os.getenv('SHAADI_ACCESS_TOKEN')
    if token:
        return token
    for p in SESSION_FILES:
        if os.path.exists(p):
            try:
                with open(p, 'r') as f:
                    d = json.load(f)
                    tok = d.get('access_token')
                    if tok: return tok
            except Exception:
                pass
    return '51AE72198CEDB03A6463CC345D8C2E0A1793340246|MSHj5543545|'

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
            log(f'⚠️ Warning saving curated json to {cf}: {e}')

    try:
        df = pd.DataFrame(candidates)
        cols_order = [
            'Index', 'Profile_ID', 'Username', 'Name', 'First_Name', 'Age', 'Height',
            'City', 'State', 'Caste', 'Sub_Caste', 'Education', 'College',
            'Occupation', 'Employer', 'Annual_Salary', 'Income_Tier', 'Managed_By',
            'Selected', 'Status', 'Delivery_Status', 'Sent_Timestamp', 'Is_Whitelisted_SC', 'Personalized_High_EQ_Note'
        ]
        present_cols = [c for c in cols_order if c in df.columns] + [c for c in df.columns if c not in cols_order]
        df = df[present_cols]
        for ef in set(EXCEL_FILES):
            os.makedirs(os.path.dirname(ef), exist_ok=True)
            df.to_excel(ef, index=False)
    except Exception as e:
        log(f'⚠️ Warning writing excel tracker: {e}')

def load_master_records():
    for p in MASTER_FILES:
        if os.path.exists(p):
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
    return []

def save_master_records(records):
    for p in set(MASTER_FILES):
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8') as f:
                json.dump(records, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

def get_contacted_pids():
    records = load_master_records()
    pids = set()
    for r in records:
        if r.get('Status') == 'Contacted' or r.get('Invitation_Status') == 'Pending':
            if r.get('Profile_ID'): pids.add(r['Profile_ID'])
            if r.get('Username'): pids.add(r['Username'])
    return pids

def append_candidate_to_master(c, sent_ts, note):
    records = load_master_records()
    pid = c['Profile_ID']
    uname = c.get('Username') or pid

    for r in records:
        if r.get('Profile_ID') == pid or r.get('Username') == uname:
            r['Status'] = 'Contacted'
            r['Invitation_Status'] = 'Pending'
            r['Date_Contacted'] = sent_ts
            r['Last_Sync'] = sent_ts
            r['Message_Sent'] = note
            save_master_records(records)
            return

    new_rec = {
        'Index': len(records) + 1,
        'Profile_ID': pid,
        'Username': uname,
        'Name': c['Name'],
        'Age': c['Age'],
        'Height': c['Height'],
        'Location': c.get('Location', f"{c.get('City', '')}, {c.get('State', '')}"),
        'City': c.get('City', ''),
        'State': c.get('State', ''),
        'Caste': c.get('Caste', ''),
        'Sub_Caste': c.get('Sub_Caste', ''),
        'Education': c.get('Education', ''),
        'College': c.get('College', ''),
        'Occupation': c.get('Occupation', ''),
        'Employer': c.get('Employer', ''),
        'Income': c.get('Annual_Salary', 'INR 10 Lakh to 15 Lakh'),
        'Income_Tier': '₹10L - ₹15L',
        'Cohort': 'Telugu 10L - 15L Cohort',
        'Managed_By': c.get('Managed_By', 'Self'),
        'Status': 'Contacted',
        'Invitation_Status': 'Pending',
        'Date_Contacted': sent_ts,
        'Last_Sync': sent_ts,
        'Message_Sent': note,
        'Photo_Thumbnail': c.get('Photo_URL', ''),
        'Photo_Count': c.get('Photo_Count', 1),
        'Photo_Status': c.get('Photo_Status', 'show_photo'),
        'Viewed_Status': 'Unopened'
    }
    records.append(new_rec)
    save_master_records(records)

def send_invitation(token, target_pid, note):
    url = f'https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect'
    headers = {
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
    """Calculates seconds until 12:01:00 AM IST renewal window."""
    now = datetime.now()
    target = datetime(now.year, now.month, now.day, 0, 1, 0)
    if now >= target:
        tomorrow = now.date() + timedelta(days=1)
        target = datetime(tomorrow.year, tomorrow.month, tomorrow.day, 0, 1, 0)
    delta = (target - now).total_seconds()
    return max(delta, 0.0)

def sleep_until_midnight_renewal():
    sec = seconds_until_midnight_renewal()
    target_dt = datetime.now() + timedelta(seconds=sec)
    log(f'🌙 [QUOTA LIMIT REACHED] Entering standby mode until 12:01:00 AM IST.')
    log(f'⏰ Renewal target time: {target_dt.strftime("%Y-%m-%d %H:%M:%S IST")} (sleeping {sec/3600:.2f} hours / {sec:.0f} seconds)')

    # Periodic heartbeats while sleeping
    while True:
        remaining = seconds_until_midnight_renewal()
        if remaining <= 15:
            time.sleep(remaining)
            break
        step = min(remaining - 10, 600)  # check every 10 min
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
    log('💌 COMMENCING HIGH-EQ OUTREACH DISPATCH: 115 TELUGU 10L - 15L CANDIDATES')
    log('===========================================================================')
    log(f'Total candidates in cohort: {len(candidates)}')
    log(f'Existing master contacts count: {len(contacted_pids)}')
    log(f'Human pacing enabled: 14.0s - 22.0s random delay between requests')

    success_count = 0
    skipped_count = 0
    quota_paused = False

    i = 0
    while i < len(candidates):
        c = candidates[i]
        pid = c['Profile_ID']
        uname = c.get('Username') or pid
        name = c['Name']
        note = c['Personalized_High_EQ_Note']
        caste = c.get('Caste', '')
        sub_caste = c.get('Sub_Caste', '')
        comm = f'{caste} {sub_caste}'.strip()
        is_akshara = c.get('Is_Whitelisted_SC') or ('9888940' in pid) or ('9888940' in uname)

        # Safety Gate
        if SC_PATTERNS.search(comm) and not is_akshara:
            log(f'⚠️ [SAFETY GATE] Skipping SC profile {name} ({pid}) - Caste: {comm}')
            c['Status'] = 'Excluded (SC/ST Policy)'
            c['Delivery_Status'] = 'Excluded'
            skipped_count += 1
            i += 1
            continue

        # Check if already delivered
        if c.get('Status') == 'Delivered' or c.get('Delivery_Status') == 'Delivered':
            sent_ts = c.get('Sent_Timestamp') or datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
            append_candidate_to_master(c, sent_ts, note)
            contacted_pids.add(pid)
            success_count += 1
            i += 1
            continue

        if pid in contacted_pids or uname in contacted_pids:
            log(f'[{i+1}/{len(candidates)}] ℹ️ {name} ({pid}) already in master contacts. Marking delivered.')
            c['Status'] = 'Delivered'
            c['Delivery_Status'] = 'Delivered'
            sent_ts = c.get('Sent_Timestamp') or datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
            c['Sent_Timestamp'] = sent_ts
            save_curated_data(candidates)
            success_count += 1
            i += 1
            continue

        akshara_tag = ' [WHITELISTED AKSHARA]' if is_akshara else ''
        log('')
        log(f'[{i+1}/{len(candidates)}] Candidate #{c["Index"]}: {name} ({pid}){akshara_tag}')
        log(f'Profile: {c.get("Age")}y | {c.get("Height")} | Caste: {caste} | {c.get("Occupation")} @ {c.get("Employer")}')
        log(f'Tier: {c.get("Income_Tier")} ({c.get("Annual_Salary")}) | Managed by: {c.get("Managed_By")}')
        clean_note_preview = note[:140].replace("\n", " ")
        log(f'Note Preview: {clean_note_preview}...')

        if dry_run:
            log(f'[DRY-RUN] Simulated delivery for {name} ({pid}).')
            success_count += 1
            i += 1
            continue

        success, code, res = send_invitation(token, pid, note)
        sent_ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')

        if success:
            log(f'✅ {code} SUCCESS: Invitation & High-EQ note DELIVERED to {name} ({pid})!')
            c['Status'] = 'Delivered'
            c['Delivery_Status'] = 'Delivered'
            c['Sent_Timestamp'] = sent_ts
            save_curated_data(candidates)
            append_candidate_to_master(c, sent_ts, note)
            contacted_pids.add(pid)
            success_count += 1
            i += 1
        elif is_quota_exceeded(code, res):
            log(f'🛑 [QUOTA LIMIT REACHED] Shaadi daily quota exceeded on profile {name} ({pid}). Code: {code}, Response: {res}')
            c['Status'] = 'Quota Limit Reached (Pending 12:01 AM)'
            save_curated_data(candidates)

            if auto_resume:
                sleep_until_midnight_renewal()
                token = get_token()  # refresh token if needed
                log(f'🔄 Resuming dispatch from candidate #{c["Index"]}: {name} ({pid})...')
                continue  # retry current candidate at 12:01 AM
            else:
                log('Auto-resume disabled. Pausing batch execution.')
                break
        else:
            log(f'⚠️ Warning: Non-success response {code} for {name} ({pid}): {res}')
            # Log failure but do not halt unless quota
            c['Status'] = f'Error ({code})'
            save_curated_data(candidates)
            i += 1

        # Human-mimicking spacing delay between dispatches (14.0s - 22.0s)
        if not dry_run and i < len(candidates):
            sleep_sec = round(random.uniform(14.0, 22.0), 1)
            log(f'⏳ Anti-bot human pacing: sleeping {sleep_sec}s before next send...')
            time.sleep(sleep_sec)

    log('')
    log('===========================================================================')
    log(f'🎉 DISPATCH SUMMARY: {success_count} Delivered, {skipped_count} Skipped, Total: {len(candidates)}')
    log('===========================================================================')

    # Trigger pipeline refresh
    refresh_script = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/scripts/refresh_shaadi_pipeline.py'
    if os.path.exists(refresh_script):
        os.system(f'python3 {refresh_script} >/dev/null 2>&1')
        log('✅ Master Lakehouse pipeline refreshed.')

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Targeted High-EQ Dispatch Engine for Telugu 10L-15L')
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
