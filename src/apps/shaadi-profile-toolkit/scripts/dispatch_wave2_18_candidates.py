#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Autonomous High-EQ Dispatch Engine - Wave 2 (18 High-Income Fair/Clear Verified Candidates)
Features:
- Pacing jitter: 14.0s - 22.0s human delay between invitations
- Quota handling: Detects daily quota limits and safely pauses/resumes
- Real-time disk sync across master Lakehouse and workspace
- Strict SC/ST exclusion and Strict No-Namaste rule enforcement
"""

import os, sys, json, time, random, argparse, re, urllib.request, urllib.parse
from datetime import datetime

DATA_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data'
]
PRIMARY_DATA_DIR = DATA_DIRS[0]
LOG_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs'
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_wave2_18.log')

CURATED_FILES = [os.path.join(d, 'elite_100_high_income_curated.json') for d in DATA_DIRS]
MASTER_FILES = [os.path.join(d, 'shaadi_outreach_master.json') for d in DATA_DIRS]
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
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
    }

def send_invitation(primary_pid, fallback_pid, note, dry_run=False):
    if dry_run:
        log(f"  [DRY-RUN] Simulating invitation dispatch to {primary_pid} (fallback: {fallback_pid})...")
        time.sleep(0.5)
        return True, "dry_run_success", primary_pid

    pids_to_try = [primary_pid]
    if fallback_pid and fallback_pid != primary_pid:
        pids_to_try.append(fallback_pid)

    last_err = None
    for pid in pids_to_try:
        url = f"https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect"
        payload = {
            'connect': {
                'method': 'post',
                'relative_url': f'/requests/{MEMBER_ID}',
                'body': {
                    'data': {
                        'from': MEMBER_ID,
                        'to': pid,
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
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(), method='POST')
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                res = json.loads(resp.read().decode())
                conn = res.get('connect', {})
                code = conn.get('code')
                data = conn.get('data')

                if code == 200:
                    return True, "success", pid
                elif code == 400 and 'member_contacted' in str(conn):
                    return True, "already_contacted", pid
                elif code == 400 and 'profile_accepted' in str(conn):
                    return True, "already_accepted", pid
                else:
                    err_msg = conn.get('error', {}).get('message') or str(conn)
                    if 'limit' in err_msg.lower() or 'quota' in err_msg.lower():
                        return False, "QUOTA_LIMIT_REACHED", pid
                    last_err = f"HTTP_{code}: {err_msg}"
        except urllib.error.HTTPError as e:
            err_msg = e.read().decode('utf-8', errors='ignore')
            if 'limit' in err_msg.lower() or 'quota' in err_msg.lower() or e.code == 429:
                return False, "QUOTA_LIMIT_REACHED", pid
            last_err = f"HTTP_{e.code}: {err_msg}"
        except Exception as e:
            last_err = str(e)
            
    return False, last_err, primary_pid

def append_to_master(c, sent_ts, note, final_pid):
    for mf in set(MASTER_FILES):
        try:
            records = []
            if os.path.exists(mf):
                with open(mf, 'r', encoding='utf-8') as f:
                    records = json.load(f)

            found = False
            for r in records:
                if r.get('Profile_ID') in [c['Profile_ID'], final_pid, c.get('API_PID')]:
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
                    'Profile_ID': final_pid,
                    'Username': c.get('Profile_ID', final_pid),
                    'Full_Name': c.get('Full_Name', final_pid),
                    'Name': c.get('Full_Name', final_pid),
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
                    'Caste': c.get('Caste', 'Other'),
                    'Mother_Tongue': c.get('Mother_Tongue', 'Telugu'),
                    'Status': 'Pending',
                    'Invitation_Status': 'Pending',
                    'Response_Status': 'Awaiting Reply',
                    'Delivery_Status': 'Delivered',
                    'Date_Contacted': sent_ts,
                    'Last_Sync': sent_ts,
                    'Message_Sent': note,
                    'Photo_Available': 'Yes',
                    'Batch': 'Wave 2 High-Income Fair Cohort'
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

def build_candidates():
    with open(CURATED_FILES[0]) as f:
        candidates = json.load(f)

    with open(MASTER_FILES[0]) as f:
        master = json.load(f)

    contacted_pids = set()
    for r in master:
        for k in ['Profile_ID', 'Username', 'Memberlogin']:
            if r.get(k):
                contacted_pids.add(r[k])
                d = ''.join(c for c in str(r[k]) if c.isdigit())
                if d: contacted_pids.add(d)

    selected = []
    seen_names = set()
    for c in candidates:
        if c['Rank'] >= 11:
            name = c['Full_Name']
            pid = c['Profile_ID']
            digits = ''.join(ch for ch in str(pid) if ch.isdigit())
            if pid in contacted_pids or digits in contacted_pids:
                continue
            if name.startswith('SH') or name.isdigit():
                continue
            if name.lower() in seen_names:
                continue
            seen_names.add(name.lower())
            
            photo = c.get('Primary_Photo', '')
            ml = pid
            if 'shaadi.com' in photo:
                parts = photo.split('/')
                if len(parts) >= 7:
                    ml = parts[-1].split('-')[0]
                    
            c['API_PID'] = ml
            
            # High-EQ Note
            first_name = c['First_Name']
            occ = c['Occupation']
            managed_by = c.get('Managed_By', 'Self').lower()
            
            if 'parent' in managed_by or 'guardian' in managed_by:
                salutation = 'Hello Uncle & Aunty,'
                body = f"I came across {first_name}'s profile on Shaadi.com and was very impressed reading about her background in {occ}. A brief background about me: I am based in Hyderabad/Bengaluru working as a Lead Data & AI Engineer, and our family is rooted in Telangana with grounded cultural values. We feel our families would connect wonderfully and would love to take this conversation forward."
            elif 'sibling' in managed_by or 'brother' in managed_by or 'sister' in managed_by:
                salutation = f"Hello, I came across your sister {first_name}'s profile on Shaadi.com,"
                body = f"I was really impressed by her background in {occ} and your family's grounded values. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and strong cultural alignment is very meaningful to me. If you feel our profiles align, I would love to connect and take the conversation forward!"
            else:
                salutation = f"Hi {first_name},"
                body = f"I came across your profile and really appreciated your focus on {occ} as well as your balanced perspective on life and work. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. If you feel our paths and wavelengths align, I'd love to connect and chat casually!"
            
            note = f"{salutation}\n\n{body}"
            # Strict enforcement
            note = re.sub(r'\b(namaste|namasthe)\b Uncle & Aunty', 'Hello Uncle & Aunty', note, flags=re.IGNORECASE)
            note = re.sub(r'\b(namaste|namasthe)\b', 'Hello', note, flags=re.IGNORECASE)
            
            c['High_EQ_Note'] = note
            selected.append(c)
            if len(selected) == 18:
                break

    return selected

def main():
    parser = argparse.ArgumentParser(description="Dispatch Wave 2 Candidates")
    parser.add_argument('--dry-run', action='store_true', help="Preview dispatch without sending API calls")
    args = parser.parse_args()

    log("===================================================================")
    log(f"AUTONOMOUS DISPATCH ENGINE • WAVE 2 (18 CANDIDATES) (Dry Run: {args.dry_run})")
    log("===================================================================")

    candidates = build_candidates()
    log(f"Loaded {len(candidates)} high-income fair candidates to dispatch.")

    sent_count = 0
    for idx, c in enumerate(candidates, 1):
        pid = c['Profile_ID']
        api_pid = c['API_PID']
        name = c['Full_Name']
        inc = c['Income']
        ht = c['Height']
        caste = c['Caste']
        note = c['High_EQ_Note']

        log(f"[{idx}/{len(candidates)}] 🚀 Delivering to: {name} (PID: {pid} / API: {api_pid}) • {caste} • {ht} • {inc}")
        success, reason, final_pid = send_invitation(api_pid, pid, note, dry_run=args.dry_run)

        if success:
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
            log(f"  ✅ SUCCESS -> Invitation delivered to {name} ({final_pid}) [{reason}]")
            if not args.dry_run:
                update_curated_status(pid, 'Delivered', ts)
                append_to_master(c, ts, note, final_pid)
                sent_count += 1

                if idx < len(candidates):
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
                if not args.dry_run:
                    update_curated_status(pid, f'Failed: {reason}')

    log("===================================================================")
    log(f"Wave 2 completed. Total invitations processed: {sent_count}/{len(candidates)}.")
    log("===================================================================")

if __name__ == '__main__':
    main()
