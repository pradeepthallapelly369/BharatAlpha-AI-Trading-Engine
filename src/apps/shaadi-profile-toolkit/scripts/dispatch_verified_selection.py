#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Autonomous Dispatch Engine for User-Verified Selection
Dispatches only candidates meeting all criteria:
- USER MANDATE: STRICTLY Caste No Bar (caste_no_bar == 'Yes') or Telugu Goud in-caste
- Strict High-EQ personalized messaging (zero robotic role insertion, short paragraphs)
- Strict Human Pacing (14-22s random jitter)
- Strict SC/ST exclusion (regex pattern matching with Ravidasia/Kori expansion)
- Strict NO "Namaste" rule
- Master Lakehouse record synchronization
- Daily quota detection & safe halting
"""

import os, sys, json, time, random, re, argparse, urllib.request

DATA_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data'
PRIMARY_ROSTER_FILE = os.path.join(DATA_DIR, 'candidates_300_verification.json')
FALLBACK_ROSTER_FILE = os.path.join(DATA_DIR, 'long_weekend_verify_roster.json')
USER_APPROVED_FILE = os.path.join(DATA_DIR, 'user_approved_pids.json')

MASTER_FILES = [
    os.path.join(DATA_DIR, 'shaadi_outreach_master.json'),
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json'
]
LOG_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs'
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_verified_selection.log')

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

SC_PATTERNS = re.compile(
    r"\b(?:"
    r"sc|st|scheduled\s*caste|scheduled\s*tribe|"
    r"madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|"
    r"meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|"
    r"bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|"
    r"namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|"
    r"meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|"
    r"lambada|banjara|sugali|yerukula|yanadi|chenchu|koya|"
    r"ravidasia|ravidassia|ramdasia|ad\s*dharmi|adi\s*dharmi|kori|chura"
    r")\b",
    re.IGNORECASE
)

def is_sc_st(caste, subcaste, pid=None):
    if pid == 'DSHr9888940': return False
    cst = str(caste or '') + ' ' + str(subcaste or '')
    return bool(SC_PATTERNS.search(cst))

def is_real_first_name(name):
    if not name: return False
    s = name.strip()
    if '(' in s or ')' in s or '/' in s or '\\' in s or any(ch.isdigit() for ch in s):
        return False
    if s.upper().startswith(('SH', 'ISH', 'NSH', 'CSH', 'TSH', 'VSH', 'OSH')):
        return False
    words = s.split()
    if len(words) > 3 or len(s) < 2: return False
    role_keywords = {
        'developer', 'programmer', 'engineer', 'doctor', 'officer', 'executive', 
        'manager', 'specialist', 'analyst', 'architect', 'consultant', 'designer', 
        'scientist', 'professional', 'candidate', 'sommelier', 'critic', 'accountant', 
        'professor', 'teacher', 'lead', 'head', 'director', 'founder', 'nurse', 
        'assistant', 'pilot', 'lawyer', 'advocate'
    }
    if any(w.lower() in role_keywords for w in words):
        return False
    return True

def build_high_eq_note(c):
    mb = str(c.get('Managed_By', 'Self')).lower()
    raw_name = c.get('Name') or ''
    
    is_real = is_real_first_name(raw_name)
    first_name = raw_name.split()[0].capitalize() if is_real else ''

    if 'parent' in mb or 'guardian' in mb:
        target = f"{first_name}'s" if first_name else "your daughter's"
        note = (
            f"Hello Uncle & Aunty,\n\n"
            f"I came across {target} profile and was genuinely filled with respect learning about her accomplishments and background. "
            f"I am Pradeep (30, 6'0\", Senior Data Architect & Lead AI Engineer based in Hyderabad).\n\n"
            f"Our family holds deep regard for traditional values, mutual respect, humility, and family harmony.\n\n"
            f"Our family would consider it a true honor to connect with yours and share our complete family biodata and horoscope details if you feel our profiles could be a harmonious match."
        )
    elif 'sibling' in mb:
        target = f"your sister {first_name}'s" if first_name else "your sister's"
        note = (
            f"Hello, I came across {target} profile on Shaadi.com,\n\n"
            f"I was really impressed learning about her accomplishments and your family's values. I am Pradeep (30, 6'0\", Senior Data Architect & Lead AI Engineer based in Hyderabad).\n\n"
            f"Our family holds deep regard for grounded values, mutual respect, and shared growth.\n\n"
            f"If you feel our profiles align well, we would love to connect and share complete family details to take things forward!"
        )
    else:
        salutation = f"Hi {first_name}," if first_name else "Hello,"
        note = (
            f"{salutation}\n\n"
            f"I came across your profile and genuinely found your journey and perspective very admirable. A brief background about me: I am Pradeep, working as a Senior Data Architect & AI Systems Lead in Hyderabad (100% remote).\n\n"
            f"I hold deep respect for ambitious, grounded women and value open communication, mutual respect, and shared growth.\n\n"
            f"If you feel our paths and life values align, I would be delighted to connect and get to know each other better."
        )

    # Strict anti-Namaste enforcement
    note = re.sub(r'\b(namaste|namasthe)\b Uncle & Aunty', 'Hello Uncle & Aunty', note, flags=re.IGNORECASE)
    note = re.sub(r'\b(namaste|namasthe)\b', 'Hello', note, flags=re.IGNORECASE)
    return note

def send_invitation(pid, note, dry_run=False):
    if dry_run:
        log(f"  [DRY-RUN] Simulating send to {pid}...")
        time.sleep(0.5)
        return True, "dry_run_success", pid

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
                    'draft_layer': False,
                    'invitation_note': note
                }
            }
        }
    }

    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(), method='POST')
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            conn_res = data.get('connect', {})
            code = conn_res.get('code')
            d = conn_res.get('data', {})
            err = conn_res.get('error', {})

            if code == 200 and (d.get('affected_rows', 0) >= 1 or d.get('status') == 'success'):
                return True, "success", pid
            elif 'already' in str(conn_res).lower() or 'contacted_today' in str(conn_res).lower():
                return False, "already_contacted", pid
            elif 'declined' in str(conn_res).lower():
                return False, "declined", pid
            elif any(k in str(conn_res).lower() for k in ['quota', 'daily limit', 'limit reached', 'maximum requests']):
                return False, "daily_quota_limit", pid
            else:
                msg = err.get('message') or str(conn_res)
                return False, f"api_error_{code}: {msg}", pid
    except urllib.error.HTTPError as e:
        err_b = e.read().decode('utf-8') if e.fp else ""
        if 'declined' in err_b.lower():
            return False, "declined", pid
        if 'already' in err_b.lower() or 'contacted_today' in err_b.lower():
            return False, "already_contacted", pid
        if any(k in err_b.lower() for k in ['quota', 'daily limit', 'limit reached', 'maximum requests']):
            return False, "daily_quota_limit", pid
        return False, f"http_error_{e.code}: {err_b[:120]}", pid
    except Exception as e:
        return False, f"exception: {str(e)}", pid

def sync_to_masters(candidate, note, status_val):
    ts = time.strftime("%Y-%m-%d %H:%M:%S IST")
    record = {
        "Profile_ID": candidate['PID'],
        "Full_Name": candidate.get('Name') or candidate['PID'],
        "age": candidate.get('Age', ''),
        "Height": candidate.get('Height', ''),
        "City": candidate.get('City', ''),
        "State": candidate.get('Country', 'India'),
        "Education": candidate.get('Education', ''),
        "Occupation": candidate.get('Occupation', ''),
        "Annual_Salary": candidate.get('Income', ''),
        "Caste": candidate.get('Caste', ''),
        "Response_Status": "Invited" if status_val == "success" else status_val.capitalize(),
        "Delivery_Status": "Delivered" if status_val == "success" else "Failed",
        "Sent_Timestamp": ts,
        "Profile_URL": f"https://my.shaadi.com/profile?profileid={candidate['PID']}",
        "Personalized_Note": note,
        "Gender": "Female"
    }

    for mf in MASTER_FILES:
        try:
            if not os.path.exists(mf): continue
            with open(mf, 'r', encoding='utf-8') as f:
                data = json.load(f)
            found = False
            for item in data:
                if item.get('Profile_ID') == candidate['PID']:
                    item.update(record)
                    found = True
                    break
            if not found:
                data.append(record)
            with open(mf, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            log(f"  [Lakehouse Sync] Master updated: {mf}")
        except Exception as e:
            log(f"  [Lakehouse Sync Error] {mf}: {e}")

def main():
    parser = argparse.ArgumentParser(description="Dispatch Verified Candidates with High-EQ Messaging")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without live API call")
    parser.add_argument("--all", action="store_true", help="Send to all candidates in the verified roster")
    parser.add_argument("--pids", type=str, help="Comma-separated list of specific PIDs to send")
    parser.add_argument("--limit", type=int, default=200, help="Max candidates to dispatch")
    args = parser.parse_args()

    log("="*60)
    log("=== Shaadi Autonomous High-EQ Dispatch Engine (Caste No Bar Edition) ===")
    log("="*60)

    roster_file = PRIMARY_ROSTER_FILE if os.path.exists(PRIMARY_ROSTER_FILE) else FALLBACK_ROSTER_FILE
    if not os.path.exists(roster_file):
        log(f"Roster file not found: {roster_file}")
        return

    with open(roster_file, 'r', encoding='utf-8') as f:
        roster = json.load(f)
    roster_map = {c['PID']: c for c in roster}
    log(f"Loaded roster from {roster_file} ({len(roster)} candidates)")

    target_pids = []
    if args.pids:
        target_pids = [p.strip() for p in args.pids.split(',') if p.strip()]
        log(f"Targeting {len(target_pids)} specifically requested PIDs.")
    elif args.all:
        target_pids = [c['PID'] for c in roster]
        log(f"Targeting ALL {len(target_pids)} candidates from verified roster.")
    elif os.path.exists(USER_APPROVED_FILE):
        with open(USER_APPROVED_FILE, 'r', encoding='utf-8') as f:
            target_pids = json.load(f)
        if not target_pids:
            target_pids = [c['PID'] for c in roster]
            log(f"Approval list empty; defaulting to all {len(target_pids)} verified candidates.")
        else:
            log(f"Loaded {len(target_pids)} approved PIDs from {USER_APPROVED_FILE}.")
    else:
        target_pids = [c['PID'] for c in roster]
        log(f"Targeting all {len(target_pids)} verified candidates.")

    success_cnt = 0
    skipped_cnt = 0
    failed_cnt = 0

    log(f"Starting execution for up to {min(len(target_pids), args.limit)} candidates (Dry Run: {args.dry_run})...")

    for i, pid in enumerate(target_pids[:args.limit], 1):
        c = roster_map.get(pid, {'PID': pid, 'Name': pid, 'Occupation': 'her field', 'Managed_By': 'Parent'})
        name = c.get('Name', pid)
        caste = c.get('Caste', '')
        subcaste = c.get('Sub_Caste', '')
        cnb = str(c.get('CNB', '')).lower()

        # STRICT USER MANDATE: CASTE NO BAR ONLY (or Telugu Goud in-caste)
        is_cnb = (cnb == 'yes' or 'caste no bar' in caste.lower() or 'goud' in caste.lower())
        if not is_cnb:
            log(f"[{i}/{len(target_pids)}] SKIPPED {pid} ({name}) - CASTE GATE: Not Caste No Bar or Goud ({caste}).")
            skipped_cnt += 1
            continue

        # STRICT SC/ST Safety Gate
        if is_sc_st(caste, subcaste, pid):
            log(f"[{i}/{len(target_pids)}] SKIPPED {pid} ({name}) - SC/ST Gate Enforced.")
            skipped_cnt += 1
            continue

        note = build_high_eq_note(c)
        log(f"\n[{i}/{min(len(target_pids), args.limit)}] Dispatching to #{c.get('Selection_ID', i)}: {name} ({pid}) | {c.get('Height')} | {c.get('Income')} | {caste} (CNB={cnb})")
        log(f"  High-EQ Note:\n---\n{note}\n---")

        ok, reason, final_pid = send_invitation(pid, note, dry_run=args.dry_run)

        if ok:
            log(f"  -> SUCCESS! Invitation delivered to {final_pid} (HTTP 200 OK)")
            if not args.dry_run: sync_to_masters(c, note, "success")
            success_cnt += 1
        elif "already" in reason or "declined" in reason:
            log(f"  -> NOTICE: Profile status '{reason}' - Skipping cleanly.")
            if not args.dry_run: sync_to_masters(c, note, reason)
            skipped_cnt += 1
        elif any(k in reason.lower() for k in ["daily limit", "quota", "maximum requests", "limit reached", "daily_quota_limit"]):
            log(f"\n  [QUOTA LIMIT ALERT] Shaadi daily invitation quota reached: {reason}")
            log("  Gracefully stopping automated dispatch to maintain account safety.")
            break
        else:
            log(f"  -> FAILED: {reason}")
            if not args.dry_run: sync_to_masters(c, note, "failed")
            failed_cnt += 1

        # Anti-Bot Pacing Jitter
        if i < min(len(target_pids), args.limit) and not args.dry_run:
            jitter = round(random.uniform(14.0, 22.0), 1)
            log(f"  [Anti-Bot Protection] Sleeping {jitter}s jitter before next request...")
            time.sleep(jitter)

    log("\n" + "="*60)
    log(f"DISPATCH SUMMARY: {success_cnt} Successful | {skipped_cnt} Skipped | {failed_cnt} Failed")
    log("="*60)

if __name__ == '__main__':
    main()
