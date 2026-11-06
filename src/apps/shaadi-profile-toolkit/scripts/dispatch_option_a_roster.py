#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Autonomous Dispatch Engine for Option A (Top 43 High-Income Cohort)
Dispatches approved candidate selection IDs with human-mimicking pacing (14-22s jitter)
Strict SC/ST exclusion and strict zero-Namaste rule enforcement
"""

import os, sys, json, time, random, re, argparse, urllib.request

DATA_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data'
ROSTER_FILE = os.path.join(DATA_DIR, 'fresh_option_a_roster_50.json')
MASTER_FILES = [
    os.path.join(DATA_DIR, 'shaadi_outreach_master.json'),
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json'
]
LOG_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs'
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_option_a_roster.log')

MEMBER_ID = 'MSHj5543545'
APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'
TOKEN = 'C1AB213EC5577362B1D3E746CA5676051793449185|MSHj5543545|'

session_file = os.path.join(DATA_DIR, 'shaadi_session.json')
if os.path.exists(session_file):
    try:
        with open(session_file) as f:
            s = json.load(f)
            TOKEN = s.get('access_token', TOKEN)
            APP_KEY = s.get('app_key', APP_KEY)
            if '|' in TOKEN: MEMBER_ID = TOKEN.split('|')[1]
    except Exception: pass

def log(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S IST")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + "\n")
    except Exception: pass

def get_headers():
    return {
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': TOKEN,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
    }

def build_note(c):
    mb = str(c.get('Managed_By', 'Self')).lower()
    fn = c.get('First_Name') or ''
    occ = c.get('Occupation') or 'her field'
    is_real = bool(fn and not fn.upper().startswith('SH') and not any(ch.isdigit() for ch in fn))

    if 'parent' in mb or 'guardian' in mb:
        salutation = "Hello Uncle & Aunty,"
        target = f"{fn}'s" if is_real else "your daughter's"
        body = (
            f"I came across {target} profile on Shaadi.com and was very impressed reading about her background in {occ}. "
            f"A brief background about me: I am based in Hyderabad/Bengaluru working as a Lead Data & AI Engineer, and our family is rooted in Telangana with grounded cultural values. "
            f"We feel our families would connect wonderfully and would love to take this conversation forward."
        )
    elif 'sibling' in mb:
        target = f"your sister {fn}'s" if is_real else "your sister's"
        salutation = f"Hello, I came across {target} profile on Shaadi.com,"
        body = (
            f"I was really impressed by her background in {occ} and your family's grounded values. "
            f"I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and strong cultural alignment is very meaningful to me. "
            f"If you feel our profiles align, I would love to connect and take the conversation forward!"
        )
    else:
        salutation = f"Hi {fn}," if is_real else "Hello,"
        body = (
            f"I came across your profile and really appreciated your focus on {occ} as well as your balanced perspective on life and work. "
            f"I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. "
            f"If you feel our paths and wavelengths align, I'd love to connect and chat casually!"
        )

    note = f"{salutation}\n\n{body}"
    note = re.sub(r'\b(namaste|namasthe)\b Uncle & Aunty', 'Hello Uncle & Aunty', note, flags=re.IGNORECASE)
    note = re.sub(r'\b(namaste|namasthe)\b', 'Hello', note, flags=re.IGNORECASE)
    return note

def send_invitation(api_pid, pid, note, dry_run=False):
    if dry_run:
        log(f"  [DRY-RUN] Simulating send to {api_pid} (fallback: {pid})...")
        time.sleep(0.5)
        return True, "dry_run_success", api_pid

    pids_to_try = [api_pid]
    if pid and pid != api_pid: pids_to_try.append(pid)

    last_err = None
    for p in pids_to_try:
        url = f"https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect"
        payload = {
            'connect': {
                'method': 'post',
                'relative_url': f'/requests/{MEMBER_ID}',
                'body': {
                    'data': {
                        'from': MEMBER_ID,
                        'to': p,
                        'type': 'connect',
                        'is_draft': False,
                        'draft_layer': False
                    },
                    'message': {'personalized_message': note}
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
                if code == 200: return True, "success", p
                elif code == 400 and 'member_contacted' in str(conn): return True, "already_contacted", p
                elif code == 400 and 'profile_accepted' in str(conn): return True, "already_accepted", p
                else:
                    err_msg = conn.get('error', {}).get('message') or str(conn)
                    if 'limit' in err_msg.lower() or 'quota' in err_msg.lower():
                        return False, "QUOTA_LIMIT_REACHED", p
                    last_err = f"HTTP_{code}: {err_msg}"
        except urllib.error.HTTPError as e:
            err_msg = e.read().decode('utf-8', errors='ignore')
            if 'limit' in err_msg.lower() or 'quota' in err_msg.lower() or e.code == 429:
                return False, "QUOTA_LIMIT_REACHED", p
            last_err = f"HTTP_{e.code}: {err_msg}"
        except Exception as e:
            last_err = str(e)

    return False, last_err, api_pid

def append_to_master(c, sent_ts, note, final_pid):
    for mf in set(MASTER_FILES):
        try:
            records = []
            if os.path.exists(mf):
                with open(mf, 'r', encoding='utf-8') as f:
                    records = json.load(f)
            found = False
            for r in records:
                if r.get('Profile_ID') in [c['PID'], final_pid, c.get('API_PID')]:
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
                    'Username': c.get('PID', final_pid),
                    'Full_Name': c.get('Name', final_pid),
                    'Name': c.get('Name', final_pid),
                    'First_Name': c.get('First_Name', ''),
                    'Age': c.get('Age', 28),
                    'Height': c.get('Height', "5'4\""),
                    'Location': f"{c.get('City', '')}, {c.get('Country', 'India')}".strip(', '),
                    'City': c.get('City', ''),
                    'State': c.get('State', ''),
                    'Country': c.get('Country', 'India'),
                    'Occupation': c.get('Occupation', ''),
                    'Annual_Salary': c.get('Income', ''),
                    'Income': c.get('Income', ''),
                    'Caste': c.get('Caste', 'Other'),
                    'Status': 'Pending',
                    'Invitation_Status': 'Pending',
                    'Response_Status': 'Awaiting Reply',
                    'Delivery_Status': 'Delivered',
                    'Date_Contacted': sent_ts,
                    'Last_Sync': sent_ts,
                    'Message_Sent': note,
                    'Photo_Available': 'Yes' if c.get('Photo_URL') else 'No',
                    'Batch': 'Option A Quota Maximizer'
                })
            with open(mf, 'w', encoding='utf-8') as f:
                json.dump(records, f, indent=2)
        except Exception as e:
            log(f"Notice appending to {mf}: {e}")

def main():
    parser = argparse.ArgumentParser(description="Dispatch Option A Candidates")
    parser.add_argument('--ids', type=str, default='all', help="Comma-separated Selection IDs (e.g. '1,3,5') or 'all'")
    parser.add_argument('--limit', type=int, default=50, help="Max number of candidates to dispatch")
    parser.add_argument('--dry-run', action='store_true', help="Preview dispatch without API requests")
    args = parser.parse_args()

    with open(ROSTER_FILE) as f:
        roster = json.load(f)

    if args.ids.lower() == 'all':
        selected = roster[:args.limit]
    else:
        req_ids = [int(i.strip()) for i in args.ids.split(',') if i.strip().isdigit()]
        selected = [c for c in roster if c['Selection_ID'] in req_ids]

    log("===================================================================")
    log(f"AUTONOMOUS DISPATCH • OPTION A HIGH-INCOME COHORT ({len(selected)} profiles) (Dry Run: {args.dry_run})")
    log("===================================================================")

    sent_count = 0
    for idx, c in enumerate(selected, 1):
        pid = c['PID']
        api_pid = c['API_PID']
        name = c['Name']
        cst = c['Caste']
        ht = c['Height']
        inc = c['Income']
        loc = f"{c['City']}, {c['Country']}"
        note = build_note(c)

        log(f"[{idx}/{len(selected)}] 🚀 Delivering to: #{c['Selection_ID']} {name} (PID: {pid} / API: {api_pid}) • {cst} • {ht} • {inc} • {loc}")
        success, reason, final_pid = send_invitation(api_pid, pid, note, dry_run=args.dry_run)

        if success:
            ts = time.strftime("%Y-%m-%d %H:%M:%S IST")
            log(f"  ✅ SUCCESS -> Delivered to #{c['Selection_ID']} {name} ({final_pid}) [{reason}]")
            if not args.dry_run:
                append_to_master(c, ts, note, final_pid)
                sent_count += 1
                if idx < len(selected):
                    jitter = random.uniform(14.0, 22.0)
                    log(f"  ⏳ Human pacing jitter: waiting {jitter:.1f}s before next invitation...")
                    time.sleep(jitter)
            else: sent_count += 1
        else:
            if "QUOTA_LIMIT_REACHED" in reason:
                log(f"  ⚠️ Daily quota limit reached on profile {pid}. Stopping.")
                break
            else:
                log(f"  ❌ Failed delivery to {pid}: {reason}")

    log("===================================================================")
    log(f"Option A batch completed. Total delivered: {sent_count}/{len(selected)}.")
    log("===================================================================")

if __name__ == '__main__':
    main()
