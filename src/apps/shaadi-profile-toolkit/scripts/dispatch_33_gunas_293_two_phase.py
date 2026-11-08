#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Autonomous Two-Phase Dispatch Engine for 293 Finalized 33/36 Gunas Profiles
- Order: 
  1. All Gouds (8)
  2. All Caste No Bar (82)
  3. Cultured Open with Photo (175)
  4. Cultured Open without Photo (28)
- Phase 1: Dispatches today's quota (up to 200 candidates)
- Phase 2: Sleeps until 12:01 AM IST midnight renewal, then automatically resumes and dispatches remaining 93 candidates
- High-EQ personalized messaging with STRICT NO NAMASTE rule
- Human anti-bot pacing (14-22s random jitter)
- Real-time disk persistence and Master Lakehouse synchronization
"""

import os, sys, json, time, random, re, argparse, urllib.request
from datetime import datetime, timedelta, time as dt_time

DATA_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'
]
PRIMARY_DATA_DIR = DATA_DIRS[0]

APPROVED_FILE = os.path.join(PRIMARY_DATA_DIR, 'today_approved_33_gunas.json')
MASTER_CANDIDATES_FILE = os.path.join(PRIMARY_DATA_DIR, 'candidates_300_elite_33_gunas.json')
STATE_FILE = os.path.join(PRIMARY_DATA_DIR, 'dispatch_293_session_state.json')

MASTER_FILES = [
    os.path.join(PRIMARY_DATA_DIR, 'shaadi_outreach_master.json'),
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json'
]

LOG_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs'
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_33_gunas_293.log')

# Load session credentials
SESSION_FILE = os.path.join(PRIMARY_DATA_DIR, 'shaadi_session.json')
with open(SESSION_FILE, 'r', encoding='utf-8') as f:
    session = json.load(f)

TOKEN = session['access_token']
APP_KEY = session['app_key']
MEMBER_ID = TOKEN.split('|')[1] if '|' in TOKEN else 'MSHj5543545'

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
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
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
    if s.upper().startswith(('SH', 'ISH', 'NSH', 'CSH', 'TSH', 'VSH', 'OSH', 'MSH', 'KSH', 'BSH', 'DSH', 'FSH', 'GSH', 'HSH', 'JSH', 'LSH', 'QSH', 'RSH', 'SSH', 'USH', 'WSH', 'XSH', 'YSH', 'ZSH')):
        return False
    words = s.split()
    if len(words) > 3 or len(s) < 2: return False
    role_keywords = {
        'developer', 'programmer', 'engineer', 'doctor', 'officer', 'executive', 
        'manager', 'specialist', 'analyst', 'architect', 'consultant', 'designer', 
        'scientist', 'professional', 'candidate', 'sommelier', 'critic', 'accountant', 
        'professor', 'teacher', 'lead', 'head', 'director', 'founder', 'nurse', 
        'assistant', 'pilot', 'lawyer', 'advocate', 'working', 'not'
    }
    if any(w.lower() in role_keywords for w in words):
        return False
    return True

def build_high_eq_note(c):
    mb = str(c.get('managed_by') or c.get('Managed_By') or 'Self').lower()
    raw_name = c.get('name') or c.get('Name') or ''
    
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

    # STRICT ANTI-NAMASTE ENFORCEMENT
    note = re.sub(r'\b(namaste|namasthe)\b Uncle & Aunty', 'Hello Uncle & Aunty', note, flags=re.IGNORECASE)
    note = re.sub(r'\b(namaste|namasthe)\b', 'Hello', note, flags=re.IGNORECASE)
    assert 'namaste' not in note.lower() and 'namasthe' not in note.lower(), "FATAL: Namaste detected!"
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
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    record = {
        "Profile_ID": candidate['pid'],
        "Full_Name": candidate.get('name') or candidate['pid'],
        "age": candidate.get('age', ''),
        "Height": candidate.get('height', ''),
        "City": candidate.get('city', ''),
        "State": candidate.get('state', '') or candidate.get('country', 'India'),
        "Education": candidate.get('education', ''),
        "Occupation": candidate.get('occupation', ''),
        "Annual_Salary": candidate.get('income', ''),
        "Caste": candidate.get('caste', ''),
        "Response_Status": "Invited" if status_val == "success" else status_val.capitalize(),
        "Delivery_Status": "Delivered" if status_val == "success" else "Failed",
        "Sent_Timestamp": ts,
        "Profile_URL": f"https://my.shaadi.com/profile?profileid={candidate['pid']}",
        "Personalized_Note": note,
        "Gender": "Female"
    }

    for mf in MASTER_FILES:
        try:
            if not os.path.exists(mf): continue
            with open(mf, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if isinstance(data, list):
                # Update if already present, else append
                found = False
                for i, r in enumerate(data):
                    if r.get('Profile_ID') == candidate['pid']:
                        data[i] = record
                        found = True
                        break
                if not found:
                    data.append(record)
                with open(mf, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            log(f"Notice syncing master {mf}: {e}")

def load_or_init_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "initialized_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S IST"),
        "phase": "phase_1_today",
        "total_finalized": 293,
        "delivered_today": [],
        "delivered_midnight": [],
        "already_contacted": [],
        "failed": [],
        "stats": {
            "success": 0,
            "already_contacted": 0,
            "daily_quota_hit": False,
            "failed": 0
        }
    }

def save_state(state):
    state["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    for d in DATA_DIRS:
        try:
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, 'dispatch_293_session_state.json'), 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

def main():
    parser = argparse.ArgumentParser(description="Autonomous Two-Phase Dispatch Engine for 293 Finalized 33/36 Gunas Profiles")
    parser.add_argument("--dry-run", action="store_true", help="Simulate dispatches without calling Shaadi live API")
    parser.add_argument("--today-quota", type=int, default=200, help="Maximum quota to dispatch today before pausing until 12:01 AM IST")
    args = parser.parse_args()

    log("==========================================================================")
    log("🚀 AUTONOMOUS DISPATCH ENGINE INITIALIZING FOR 293 FINALIZED CANDIDATES")
    log(f"Mode: {'SIMULATION (DRY-RUN)' if args.dry_run else 'LIVE DISPATCH'}")
    log(f"Today Quota Target: {args.today_quota} | Midnight Resumption: 12:01 AM IST")
    log("==========================================================================")

    # 1. Load approved PIDs
    with open(APPROVED_FILE, 'r', encoding='utf-8') as f:
        app_data = json.load(f)
    approved_pids = set(app_data.get('approved_pids', []))
    log(f"Loaded {len(approved_pids)} approved candidate PIDs from {APPROVED_FILE}")

    # 2. Load candidate profiles from master
    with open(MASTER_CANDIDATES_FILE, 'r', encoding='utf-8') as f:
        all_candidates = json.load(f)

    # Filter to approved 293
    candidates_293 = [c for c in all_candidates if c['pid'] in approved_pids]
    log(f"Matched {len(candidates_293)} profiles from master dataset")

    # 3. Sort strictly by User Mandate:
    # 1. All Gouds
    # 2. All Caste No Bar
    # 3. Cultured Open with Photo
    # 4. Cultured Open without Photo
    def sort_key(c):
        if c['caste_rank'] == 1:
            tier_prio = 1
        elif c['caste_rank'] == 2:
            tier_prio = 2
        elif c.get('has_photo'):
            tier_prio = 3
        else:
            tier_prio = 4

        inc = str(c.get('income', '')).lower()
        inc_w = 0
        if 'crore' in inc: inc_w = 100
        elif '50 lakh' in inc: inc_w = 50
        elif '30 lakh' in inc: inc_w = 30
        elif '20 lakh' in inc: inc_w = 20
        elif '15 lakh' in inc: inc_w = 15
        elif '10 lakh' in inc: inc_w = 10
        elif any(s in c.get('income', '') for s in ['$', 'USD', 'EUR', 'GBP']): inc_w = 60
        
        telugu_w = 0 if c.get('mother_tongue') == 'Telugu' else 1
        return (tier_prio, -inc_w, telugu_w)

    sorted_candidates = sorted(candidates_293, key=sort_key)
    
    # Re-index
    for idx, c in enumerate(sorted_candidates, 1):
        c['queue_index'] = idx

    gouds = [c for c in sorted_candidates if c['caste_rank'] == 1]
    cnb = [c for c in sorted_candidates if c['caste_rank'] == 2]
    open_photo = [c for c in sorted_candidates if c['caste_rank'] == 3 and c.get('has_photo')]
    open_nophoto = [c for c in sorted_candidates if c['caste_rank'] == 3 and not c.get('has_photo')]

    log(f"Dispatch Roster Ordering:")
    log(f"  Priority 1 (All Gouds): {len(gouds)} candidates (#001–#{len(gouds):03d})")
    log(f"  Priority 2 (All Caste No Bar): {len(cnb)} candidates (#{len(gouds)+1:03d}–#{len(gouds)+len(cnb):03d})")
    log(f"  Priority 3 (Cultured Open with Photo): {len(open_photo)} candidates (#{len(gouds)+len(cnb)+1:03d}–#{len(gouds)+len(cnb)+len(open_photo):03d})")
    log(f"  Priority 4 (Cultured Open without Photo): {len(open_nophoto)} candidates (#{len(gouds)+len(cnb)+len(open_photo)+1:03d}–#{len(sorted_candidates):03d})")
    log(f"  Total Queue: {len(sorted_candidates)} candidates")

    state = load_or_init_state()
    delivered_all = set(state['delivered_today'] + state['delivered_midnight'])
    already_done = delivered_all | set(state['already_contacted'])

    # =========================================================================
    # PHASE 1: DISPATCH TODAY'S QUOTA (UP TO 200)
    # =========================================================================
    log("\n==========================================================================")
    log(f"📍 PHASE 1: DISPATCHING TODAY'S QUOTA (TARGET: UP TO {args.today_quota})")
    log("==========================================================================")

    today_delivered_count = len(state['delivered_today'])
    quota_exhausted = state['stats'].get('daily_quota_hit', False)

    for c in sorted_candidates:
        if today_delivered_count >= args.today_quota:
            log(f"🎯 Reached today's target quota of {args.today_quota} successful dispatches!")
            break

        if quota_exhausted:
            log("🛑 Daily quota is currently exhausted on Shaadi account.")
            break

        pid = c['pid']
        q_idx = c['queue_index']

        if pid in already_done:
            continue

        # Strict SC/ST gate check
        if is_sc_st(c.get('caste'), c.get('sub_caste'), pid):
            log(f"⚠️ [SC/ST GATE] Excluding {pid} ({c.get('caste')} {c.get('sub_caste')})")
            continue

        # Build High-EQ Note
        note = build_high_eq_note(c)
        log(f"[{q_idx:03d}/293] Dispatching to {pid} ({c.get('name')}) | {c.get('caste_tier')} | Photo: {c.get('has_photo')}")

        ok, reason, _ = send_invitation(pid, note, dry_run=args.dry_run)

        if ok:
            today_delivered_count += 1
            state['delivered_today'].append(pid)
            state['stats']['success'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, "success")
            log(f"  ✅ SUCCESS: Delivered invitation to {pid}! Today Delivered: {today_delivered_count}/{args.today_quota}")
        elif reason == 'daily_quota_limit':
            log(f"  ⚠️ DAILY QUOTA REACHED on Shaadi.com while sending to {pid}!")
            quota_exhausted = True
            state['stats']['daily_quota_hit'] = True
            save_state(state)
            break
        elif reason == 'already_contacted':
            log(f"  ℹ️ Already contacted previously: {pid}")
            state['already_contacted'].append(pid)
            state['stats']['already_contacted'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, "already_contacted")
        else:
            log(f"  ❌ FAILED to send to {pid}: {reason}")
            state['failed'].append({'pid': pid, 'reason': reason, 'timestamp': datetime.now().isoformat()})
            state['stats']['failed'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, f"failed: {reason}")

        save_state(state)

        # Anti-bot human pacing jitter
        if not args.dry_run and today_delivered_count < args.today_quota and not quota_exhausted:
            jitter = random.uniform(14.0, 22.0)
            log(f"  ⏳ Pacing jitter: sleeping {jitter:.1f}s...")
            time.sleep(jitter)

    log(f"\n📊 Phase 1 Summary: Successfully dispatched {today_delivered_count} invitations today.")
    
    # Check remaining candidates
    remaining_candidates = [c for c in sorted_candidates if c['pid'] not in already_done]
    log(f"Remaining candidates pending for Phase 2: {len(remaining_candidates)} / 293")

    if not remaining_candidates:
        log("🎉 All 293 candidates have been successfully processed! No Phase 2 needed.")
        state['phase'] = 'completed'
        save_state(state)
        return

    # =========================================================================
    # SLEEP & COUNTDOWN TO 12:01 AM IST
    # =========================================================================
    now = datetime.now()
    tomorrow = now.date() + timedelta(days=1)
    target_time = datetime.combine(tomorrow, dt_time(0, 1, 5)) # 12:01:05 AM IST
    sleep_seconds = (target_time - now).total_seconds()

    log("\n==========================================================================")
    log(f"🌙 PAUSING DISPATCH ENGINE UNTIL 12:01 AM IST MIDNIGHT QUOTA RENEWAL")
    log(f"Current Time: {now.strftime('%Y-%m-%d %H:%M:%S IST')}")
    log(f"Wakeup Time : {target_time.strftime('%Y-%m-%d %H:%M:%S IST')}")
    log(f"Sleep Duration: {sleep_seconds:.1f} seconds ({sleep_seconds/3600:.2f} hours)")
    log("==========================================================================")

    state['phase'] = 'sleeping_until_12_01_am'
    state['target_wakeup'] = target_time.strftime('%Y-%m-%d %H:%M:%S IST')
    state['remaining_candidates_count'] = len(remaining_candidates)
    save_state(state)

    if args.dry_run:
        log("[DRY-RUN] Simulating fast-forward to 12:01 AM IST...")
        time.sleep(2)
    else:
        # Sleep in 30-second increments so status can be updated and logged periodically
        while True:
            cur_now = datetime.now()
            rem = (target_time - cur_now).total_seconds()
            if rem <= 0:
                break
            
            # Log update every 30 minutes
            if int(rem) % 1800 < 30:
                log(f"⏳ Sleeping until 12:01 AM IST... {rem/3600:.2f} hours remaining ({len(remaining_candidates)} candidates pending).")
            
            state['remaining_seconds_until_midnight'] = int(rem)
            save_state(state)
            time.sleep(min(30, rem))

    # =========================================================================
    # PHASE 2: RESUME DISPATCH AT 12:01 AM IST
    # =========================================================================
    log("\n==========================================================================")
    log(f"☀️ 12:01 AM IST REACHED! AUTONOMOUSLY RESUMING PHASE 2 DISPATCH")
    log(f"Remaining Queue: {len(remaining_candidates)} candidates")
    log("==========================================================================")

    state['phase'] = 'phase_2_midnight'
    state['stats']['daily_quota_hit'] = False
    save_state(state)

    midnight_delivered_count = len(state['delivered_midnight'])

    for c in remaining_candidates:
        pid = c['pid']
        q_idx = c['queue_index']

        if pid in already_done:
            continue

        if is_sc_st(c.get('caste'), c.get('sub_caste'), pid):
            log(f"⚠️ [SC/ST GATE] Excluding {pid} ({c.get('caste')} {c.get('sub_caste')})")
            continue

        note = build_high_eq_note(c)
        log(f"[{q_idx:03d}/293] [MIDNIGHT] Dispatching to {pid} ({c.get('name')}) | {c.get('caste_tier')} | Photo: {c.get('has_photo')}")

        ok, reason, _ = send_invitation(pid, note, dry_run=args.dry_run)

        if ok:
            midnight_delivered_count += 1
            state['delivered_midnight'].append(pid)
            state['stats']['success'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, "success")
            log(f"  ✅ SUCCESS: Delivered midnight invitation to {pid}! Midnight Delivered: {midnight_delivered_count}")
        elif reason == 'daily_quota_limit':
            log(f"  ⚠️ DAILY QUOTA REACHED on Shaadi.com during Phase 2 for {pid}!")
            state['stats']['daily_quota_hit'] = True
            save_state(state)
            break
        elif reason == 'already_contacted':
            log(f"  ℹ️ Already contacted: {pid}")
            state['already_contacted'].append(pid)
            state['stats']['already_contacted'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, "already_contacted")
        else:
            log(f"  ❌ FAILED to send to {pid}: {reason}")
            state['failed'].append({'pid': pid, 'reason': reason, 'timestamp': datetime.now().isoformat()})
            state['stats']['failed'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, f"failed: {reason}")

        save_state(state)

        if not args.dry_run:
            jitter = random.uniform(14.0, 22.0)
            log(f"  ⏳ Pacing jitter: sleeping {jitter:.1f}s...")
            time.sleep(jitter)

    state['phase'] = 'completed'
    save_state(state)

    total_success = len(state['delivered_today']) + len(state['delivered_midnight'])
    log("\n==========================================================================")
    log(f"🎉 CELESTIAL OUTREACH RUN COMPLETE!")
    log(f"Total Successful Dispatches: {total_success} / 293")
    log(f"  Phase 1 (Today): {len(state['delivered_today'])}")
    log(f"  Phase 2 (Midnight): {len(state['delivered_midnight'])}")
    log(f"  Already Contacted: {len(state['already_contacted'])}")
    log(f"  Failed/Errors: {len(state['failed'])}")
    log("==========================================================================")

if __name__ == '__main__':
    main()
