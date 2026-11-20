#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Autonomous Dispatch Engine for Finalized 477 Caste No Bar Candidates
- Reads approved candidates from user_approved_pids.json (438 profiles)
- Phase 1: Dispatches today's quota (Target: approved candidates up to daily quota limit)
- Phase 2: If daily quota is hit, sleeps until 12:01:05 AM IST midnight renewal, then automatically resumes and dispatches remaining profiles
- Priority 1: Super High (30L-50L) & High Earner (20L-30L)
- Priority 2: Moderate Earner (15L-20L) & Tall 5'8"+
- Priority 3: Entry High (10L-15L)
- High-EQ recipient-aware messaging with STRICT NO NAMASTE rule
- Human anti-bot pacing (14-22s random jitter after each successful dispatch)
- Real-time disk persistence, state management, and Master Lakehouse sync
- Fully daemonized double-fork architecture for unbreakable background execution
"""

import os, sys, json, time, random, re, argparse, urllib.request
from datetime import datetime, timedelta, time as dt_time

DATA_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'
]
PRIMARY_DATA_DIR = DATA_DIRS[0]

APPROVED_FILE = os.path.join(PRIMARY_DATA_DIR, 'user_approved_pids.json')
CURATED_FILE = os.path.join(PRIMARY_DATA_DIR, 'caste_no_bar_477_curated.json')
STATE_FILE = os.path.join(PRIMARY_DATA_DIR, 'dispatch_cnb_477_session_state.json')
LIVE_STATUS_FILE = os.path.join(PRIMARY_DATA_DIR, 'dispatch_cnb_477_live_status.json')

MASTER_FILES = [
    os.path.join(PRIMARY_DATA_DIR, 'shaadi_outreach_master.json'),
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json'
]

LOG_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs'
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_cnb_477.log')
PID_FILE = os.path.join(LOG_DIR, 'dispatch_cnb_477.pid')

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
    try:
        print(line, flush=True)
    except Exception:
        pass
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + "\n")
    except Exception:
        pass

def write_live_status(status_dict):
    status_dict['last_updated'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    for d in DATA_DIRS:
        p = os.path.join(d, 'dispatch_cnb_477_live_status.json')
        try:
            os.makedirs(d, exist_ok=True)
            with open(p, 'w', encoding='utf-8') as f:
                json.dump(status_dict, f, indent=2)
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
    r"lambada|banjara|sugali|yerukula|yanadi|chenchu|koya"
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
        'scientist', 'professional', 'candidate', 'accountant', 'professor', 'lead', 
        'working', 'not'
    }
    if any(w.lower() in role_keywords for w in words):
        return False
    return True

def build_high_eq_note(c):
    mb = str(c.get('Managed_By') or c.get('managed_by') or 'Self').lower()
    raw_name = c.get('Name') or c.get('name') or ''
    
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
        time.sleep(0.4)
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

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode('utf-8'),
        headers=get_headers(),
        method='POST'
    )

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            conn = data.get('connect', {})
            code = conn.get('code', 0)
            d = conn.get('data', {})
            err = conn.get('error', {})
            err_msg = str(err.get('message', '')) or str(err)

            # 1. Direct success
            if code in (200, 201) and (d.get('affected_rows', 0) >= 1 or d.get('status') == 'success'):
                return True, "connected", pid
            
            # 2. Already contacted / filtered contacted
            if 'member_contacted_today' in err_msg or 'already' in err_msg.lower() or 'filtered_contacted' in err_msg:
                return True, "already_sent", pid
                
            # 3. Quota detection
            if any(term in err_msg.lower() for term in ['quota', 'limit_exceeded', 'limit reached', 'limit', 'maximum requests', 'exhausted', 'upgrade to continue', 'daily limit']):
                return False, "quota_exceeded", pid

            # 4. Other error
            return False, f"api_error_{code}: {err_msg[:120]}", pid

    except urllib.error.HTTPError as e:
        err_body = e.read().decode('utf-8', errors='ignore')
        if any(term in err_body.lower() for term in ['quota', 'limit_exceeded', 'limit reached', 'limit', 'maximum requests', 'daily limit']):
            return False, "quota_exceeded", pid
        if 'member_contacted_today' in err_body or 'already' in err_body.lower() or 'filtered_contacted' in err_body:
            return True, "already_sent", pid
        return False, f"http_error_{e.code}: {err_body[:120]}", pid
    except Exception as ex:
        return False, f"exception: {str(ex)[:120]}", pid

def update_master_file(path, record):
    try:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                master = json.load(f)
        else:
            master = []
        
        idx = next((i for i, r in enumerate(master) if r.get('PID') == record['PID']), None)
        if idx is not None:
            master[idx].update(record)
        else:
            master.append(record)
            
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(master, f, indent=2, ensure_ascii=False)
    except Exception as e:
        log(f"⚠️ Error updating master {path}: {e}")

def seconds_until_midnight_renewal():
    now = datetime.now()
    tomorrow = now.date() + timedelta(days=1)
    target = datetime.combine(tomorrow, dt_time(0, 1, 5))
    delta = (target - now).total_seconds()
    return max(60, int(delta))

def load_session_state():
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {'dispatched_pids': [], 'failed_pids': [], 'last_run': None, 'phase': 1}

def save_session_state(state):
    state['last_run'] = datetime.now().isoformat()
    for d in DATA_DIRS:
        sf = os.path.join(d, 'dispatch_cnb_477_session_state.json')
        try:
            os.makedirs(d, exist_ok=True)
            with open(sf, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2)
        except Exception:
            pass

def daemonize():
    try:
        pid = os.fork()
        if pid > 0:
            sys.exit(0)
    except OSError as e:
        sys.exit(1)

    os.setsid()
    os.umask(0)

    try:
        pid = os.fork()
        if pid > 0:
            sys.exit(0)
    except OSError as e:
        sys.exit(1)

    with open(PID_FILE, 'w') as f:
        f.write(str(os.getpid()))

def run_dispatch_loop(args):
    log("=" * 70)
    log("🚀 STARTING AUTONOMOUS CASTE NO BAR 477 DISPATCH ENGINE")
    log(f"PID: {os.getpid()} | Dry Run: {args.dry_run} | Member ID: {MEMBER_ID}")
    log("=" * 70)

    # 1. Load candidates
    with open(CURATED_FILE, 'r', encoding='utf-8') as f:
        curated_list = json.load(f)
    curated_map = {c['PID']: c for c in curated_list}

    # 2. Determine target PIDs from user_approved_pids.json
    if not os.path.exists(APPROVED_FILE):
        log(f"❌ Approved file {APPROVED_FILE} not found!")
        return

    with open(APPROVED_FILE, 'r', encoding='utf-8') as f:
        approved = json.load(f)
    if isinstance(approved, dict):
        target_pids = approved.get('approved_pids', [])
    elif isinstance(approved, list):
        target_pids = approved
    else:
        target_pids = []

    log(f"📋 Loaded {len(target_pids)} user-approved profiles from {APPROVED_FILE}.")

    # 3. Load previous session state
    state = load_session_state()
    already_sent = set(state.get('dispatched_pids', []))

    # Also load from master files
    for mf in MASTER_FILES:
        if os.path.exists(mf):
            try:
                with open(mf, 'r', encoding='utf-8') as f:
                    m = json.load(f)
                    for r in m:
                        if r.get('Delivery_Status') in ['sent', 'connected', 'accepted', 'already_sent']:
                            already_sent.add(r.get('PID'))
            except Exception:
                pass

    pending_pids = [p for p in target_pids if p not in already_sent and p in curated_map]
    log(f"🔍 Candidates: {len(target_pids)} Approved Target | {len(already_sent)} Already Contacted | {len(pending_pids)} Pending")

    if not pending_pids:
        log("✅ All target candidates have already been dispatched! Nothing left to send.")
        write_live_status({
            'status': 'completed',
            'total_approved': len(target_pids),
            'dispatched_count': len(already_sent),
            'pending_count': 0,
            'message': 'All approved candidates have been dispatched!'
        })
        return

    # 4. Sort pending by Priority:
    def sort_key(pid):
        c = curated_map[pid]
        cohort = c.get('Cohort', '')
        ht = int(c.get('Height_Inches', 0))
        if '30' in cohort: return (0, -ht)
        if '20' in cohort: return (1, -ht)
        if '15' in cohort: return (2, -ht)
        if ht >= 68: return (3, -ht)
        return (4, -ht)

    sorted_pids = sorted(pending_pids, key=sort_key)

    sent_today = 0
    quota_hit = False

    for idx, pid in enumerate(sorted_pids, 1):
        if args.limit > 0 and sent_today >= args.limit:
            log(f"🛑 Reached custom today limit of {args.limit} invitations.")
            break

        cand = curated_map[pid]
        name = cand.get('Name', pid)
        caste = cand.get('Caste', '')
        subcaste = cand.get('Sub_Caste', '')
        inc = cand.get('Income', '')

        # Safety: SC/ST gate check
        if is_sc_st(caste, subcaste, pid):
            log(f"⚠️ Skipping {pid} ({name}) - SC/ST exclusion gate matched.")
            continue

        note = build_high_eq_note(cand)
        log(f"\n[{idx}/{len(sorted_pids)}] Sending to {pid} ({name}) | {cand.get('Age')}y | {cand.get('Height')} | {inc} | {cand.get('City')}")

        write_live_status({
            'status': 'sending',
            'total_approved': len(target_pids),
            'dispatched_today': sent_today,
            'current_candidate': {'pid': pid, 'name': name, 'income': inc, 'city': cand.get('City')},
            'progress': f"{idx}/{len(sorted_pids)}",
            'phase': state.get('phase', 1)
        })

        success, status, _ = send_invitation(pid, note, dry_run=args.dry_run)

        if success:
            sent_today += 1
            state['dispatched_pids'].append(pid)
            save_session_state(state)

            record = {
                'PID': pid,
                'Name': name,
                'Age': cand.get('Age'),
                'Height': cand.get('Height'),
                'Income': inc,
                'Cohort': cand.get('Cohort'),
                'Caste': caste,
                'Sub_Caste': subcaste,
                'City': cand.get('City'),
                'Managed_By': cand.get('Managed_By'),
                'Delivery_Status': 'sent' if status == 'connected' else status,
                'Dispatched_At': datetime.now().isoformat(),
                'Invitation_Note': note
            }
            for mf in MASTER_FILES:
                update_master_file(mf, record)

            log(f"  ✅ SUCCESS: Request sent to {name} ({pid}) [{status}]. Total today: {sent_today}")

            # Human anti-bot pacing
            if not args.dry_run:
                jitter = random.uniform(14.0, 22.0)
                log(f"  ⏱️ Human pacing pause: sleeping {jitter:.1f}s...")
                time.sleep(jitter)

        elif status == "quota_exceeded":
            log(f"\n⚠️ SHAADI DAILY QUOTA EXCEEDED for today! Sent: {sent_today} profiles.")
            quota_hit = True
            break
        else:
            log(f"  ❌ FAILED for {pid}: {status}")
            state['failed_pids'].append({'pid': pid, 'reason': status, 'at': datetime.now().isoformat()})
            save_session_state(state)
            time.sleep(3.0)

    # 5. Phase 2: Midnight Auto-Renewal
    if quota_hit and not args.no_wait and not args.dry_run:
        wait_sec = seconds_until_midnight_renewal()
        hours = wait_sec / 3600.0
        resume_time = (datetime.now() + timedelta(seconds=wait_sec)).strftime("%I:%M:%S %p IST")
        log(f"\n🌙 PHASE 2 TRIGGERED: Entering sleep mode until midnight quota renewal at 12:01:05 AM IST ({resume_time}).")
        log(f"⏳ Sleeping for {hours:.2f} hours ({wait_sec} seconds)...")
        write_live_status({
            'status': 'sleeping_until_midnight',
            'total_approved': len(target_pids),
            'dispatched_today': sent_today,
            'quota_exhausted': True,
            'resume_at': resume_time,
            'phase': 2
        })
        time.sleep(wait_sec)

        log("\n☀️ MIDNIGHT RENEWAL REACHED! Resuming Phase 2 autonomous dispatch...")
        state['phase'] = 2
        save_session_state(state)
        run_dispatch_loop(args)
    else:
        log("\n" + "=" * 70)
        log(f"🎉 DISPATCH RUN COMPLETE: {sent_today} invitations successfully delivered today.")
        log("=" * 70)
        write_live_status({
            'status': 'completed',
            'total_approved': len(target_pids),
            'dispatched_today': sent_today,
            'phase': state.get('phase', 1)
        })

def main():
    parser = argparse.ArgumentParser(description="Autonomous Dispatch Engine for 477 Caste No Bar Candidates")
    parser.add_argument("--dry-run", action="store_true", help="Simulate dispatches without calling Shaadi API")
    parser.add_argument("--limit", type=int, default=0, help="Max requests to send today (0 = until daily quota hits)")
    parser.add_argument("--no-wait", action="store_true", help="Do not wait for midnight renewal if quota hits")
    parser.add_argument("--daemon", action="store_true", help="Run as detached background daemon")
    args = parser.parse_args()

    if args.daemon:
        daemonize()

    run_dispatch_loop(args)

if __name__ == '__main__':
    main()
