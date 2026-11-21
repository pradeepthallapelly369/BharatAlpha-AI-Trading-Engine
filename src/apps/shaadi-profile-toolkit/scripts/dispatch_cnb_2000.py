#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Autonomous 200/Day Dispatch Daemon for Curated Caste No Bar Candidates
- Target: Finalized batches (Batch 1: 500 candidates)
- Sends up to exactly 200 invitations per calendar day
- If daily limit is reached (200 sent), sleeps until 12:01:05 AM IST midnight renewal, then auto-resumes
- Robust midnight quota reset handling: retries with 5-minute backoff if platform cache takes a few minutes to clear
- High-EQ recipient-aware messaging with STRICT NO NAMASTE rule
- Strict SC/ST exclusion filter gate (except whitelisted DSHr9888940)
- Anti-bot human pacing (14-22s random delay)
- Syncs state to disk and master outreach lakehouse
- Fully daemonized background capability
"""

import os, sys, json, time, random, re, argparse, urllib.request
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from high_eq_personalization_engine import generate_high_eq_personalized_note
from datetime import datetime, timedelta, time as dt_time

DATA_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'
]
PRIMARY_DATA_DIR = DATA_DIRS[0]

APPROVED_FILE = os.path.join(PRIMARY_DATA_DIR, 'user_approved_pids.json')
BATCH1_APPROVED_FILE = os.path.join(PRIMARY_DATA_DIR, 'approved_batch1_pids.json')
BATCH1_DATA_FILE = os.path.join(PRIMARY_DATA_DIR, 'cnb_batch1_500.json')
CURATED_2000_FILE = os.path.join(PRIMARY_DATA_DIR, 'caste_no_bar_2000_curated.json')
STATE_FILE = os.path.join(PRIMARY_DATA_DIR, 'dispatch_cnb_2000_session_state.json')
LIVE_STATUS_FILE = os.path.join(PRIMARY_DATA_DIR, 'dispatch_cnb_2000_live_status.json')

MASTER_FILES = [
    os.path.join(PRIMARY_DATA_DIR, 'shaadi_outreach_master.json'),
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json'
]

LOG_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs'
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_cnb_2000.log')
PID_FILE = os.path.join(LOG_DIR, 'dispatch_cnb_2000.pid')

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
        p = os.path.join(d, 'dispatch_cnb_2000_live_status.json')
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
    if any(ch in s for ch in ("(", ")", "/", "\\")) or any(ch.isdigit() for ch in s):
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
    return generate_high_eq_personalized_note(c)


def send_chat_message(target_pid, text_msg, dry_run=False):
    if dry_run:
        return True, "dry_run_msg_id"

    rand_hex = hex(random.randint(0x10000000, 0xffffffff))[2:]
    ts_ms = str(int(time.time() * 1000))
    msg_id = f'web-{MEMBER_ID}-{target_pid}-{rand_hex[:4]}-{rand_hex[4:]}-{ts_ms}'

    payload = {
        'message_id': msg_id,
        'recipient_id': target_pid,
        'type': 'chat',
        'status': 'sent',
        'client_time': ts_ms,
        'server_time': ts_ms,
        'message': text_msg,
        'raw_message': text_msg
    }

    url = f'https://ww4.shaadi.com/api/messages/{MEMBER_ID}'
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(), method='POST')

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            sent_id = res.get('data', {}).get('msg_id', msg_id)
            return True, sent_id
    except Exception as ex:
        return False, str(ex)[:80]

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

            if code in (200, 201) and (d.get('affected_rows', 0) >= 1 or d.get('status') == 'success'):
                return True, "connected", pid
            
            if 'member_contacted_today' in err_msg or 'already' in err_msg.lower() or 'filtered_contacted' in err_msg:
                return True, "already_sent", pid
                
            if any(term in err_msg.lower() for term in ['quota', 'limit_exceeded', 'maximum requests', 'exhausted', 'upgrade to continue', 'daily_limit', 'daily limit']):
                return False, f"quota_exceeded: {err_msg}", pid

            return False, f"api_error_{code}: {err_msg[:120]}", pid

    except urllib.error.HTTPError as e:
        err_body = e.read().decode('utf-8', errors='ignore')
        if any(term in err_body.lower() for term in ['quota', 'limit_exceeded', 'maximum requests', 'daily_limit', 'daily limit']):
            return False, f"quota_exceeded: {err_body[:100]}", pid
        if 'member_contacted_today' in err_body or 'already' in err_body.lower() or 'filtered_contacted' in err_body:
            return True, "already_sent", pid
        return False, f"http_error_{e.code}: {err_body[:120]}", pid
    except Exception as ex:
        return False, f"exception: {str(ex)[:120]}", pid

def get_master_contacted_pids():
    contacted = set()
    for mf in MASTER_FILES:
        if os.path.exists(mf):
            try:
                with open(mf, 'r', encoding='utf-8') as f:
                    master = json.load(f)
                for r in master:
                    p = r.get('Profile_ID') or r.get('PID')
                    # only consider truly sent
                    st = r.get('Outreach_Status') or r.get('Response_Status') or ''
                    if p and st in ('SENT', 'connected', 'already_sent', 'Delivered', 'Accepted', 'Invited', 'Awaiting Reply'):
                        contacted.add(p)
            except Exception:
                pass
    return contacted

def update_master_file(path, record):
    try:
        master = []
        if os.path.exists(path):
            for _ in range(5):
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        master = json.load(f)
                    break
                except Exception:
                    time.sleep(0.2)
        
        idx = next((i for i, r in enumerate(master) if (r.get('Profile_ID') == record['PID'] or r.get('PID') == record['PID'])), None)
        if idx is not None:
            master[idx].update(record)
        else:
            master.append(record)
            
        tmp_path = path + f".tmp_{os.getpid()}"
        with open(tmp_path, 'w', encoding='utf-8') as f:
            json.dump(master, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, path)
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
    return {'dispatched_pids': [], 'failed_pids': [], 'last_run': None, 'day_sent': 0, 'current_day': datetime.now().strftime("%Y-%m-%d")}

def save_session_state(state):
    state['last_run'] = datetime.now().isoformat()
    try:
        with open(STATE_FILE, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2)
    except Exception:
        pass

def daemonize():
    try:
        pid = os.fork()
        if pid > 0:
            sys.exit(0)
    except OSError as e:
        sys.stderr.write(f"Fork #1 failed: {e}\n")
        sys.exit(1)

    os.setsid()
    os.umask(0)

    try:
        pid = os.fork()
        if pid > 0:
            sys.exit(0)
    except OSError as e:
        sys.stderr.write(f"Fork #2 failed: {e}\n")
        sys.exit(1)

    sys.stdout.flush()
    sys.stderr.flush()

    with open(PID_FILE, 'w') as f:
        f.write(str(os.getpid()))

def run_dispatch_loop(args):
    batch_num = getattr(args, 'batch', 2)
    batch_data_file = os.path.join(PRIMARY_DATA_DIR, f'cnb_batch{batch_num}_500.json')
    batch_approved_file = os.path.join(PRIMARY_DATA_DIR, f'approved_batch{batch_num}_pids.json')

    log("=" * 70)
    log(f"🚀 STARTING AUTONOMOUS 200/DAY DISPATCH DAEMON (BATCH {batch_num}: 500 CANDIDATES)")
    log("=" * 70)

    state = load_session_state()
    today_str = datetime.now().strftime("%Y-%m-%d")
    if state.get('current_day') != today_str:
        state['current_day'] = today_str
        state['day_sent'] = 0
        save_session_state(state)

    # 1. Load candidate dictionary
    all_candidates = []
    if os.path.exists(batch_data_file):
        with open(batch_data_file, 'r', encoding='utf-8') as f:
            all_candidates.extend(json.load(f))
    for b in range(1, 5):
        obf = os.path.join(PRIMARY_DATA_DIR, f'cnb_batch{b}_500.json')
        if obf != batch_data_file and os.path.exists(obf):
            with open(obf, 'r', encoding='utf-8') as f:
                all_candidates.extend(json.load(f))
    if os.path.exists(CURATED_2000_FILE):
        with open(CURATED_2000_FILE, 'r', encoding='utf-8') as f:
            all_candidates.extend(json.load(f))
            
    candidate_map = {c['PID']: c for c in all_candidates if 'PID' in c}

    # 2. Determine target PIDs
    target_pids = []
    if os.path.exists(batch_approved_file):
        try:
            with open(batch_approved_file, 'r', encoding='utf-8') as f:
                target_pids = json.load(f)
            log(f"📋 Loaded {len(target_pids)} approved profiles from Batch {batch_num} approved file")
        except Exception as e:
            log(f"⚠️ Error loading {batch_approved_file}: {e}")

    if not target_pids and os.path.exists(batch_data_file):
        with open(batch_data_file, 'r', encoding='utf-8') as f:
            b_data = json.load(f)
        target_pids = [c['PID'] for c in b_data if 'PID' in c]
        log(f"📋 Loaded {len(target_pids)} profiles directly from {batch_data_file}")

    # Deduplicate against outreach master
    master_contacted = get_master_contacted_pids()
    log(f"🔍 Master database contains {len(master_contacted)} successfully contacted profiles")

    already_done = set(state.get('dispatched_pids', []))
    already_done.update(master_contacted)

    remaining_pids = [p for p in target_pids if p not in already_done]

    log(f"📊 Batch {batch_num} Target Candidates: {len(target_pids)}")
    log(f"✅ Filtered Out Already Contacted: {len(target_pids) - len(remaining_pids)}")
    log(f"🎯 Fresh Uncontacted Candidates Ready: {len(remaining_pids)}")
    log(f"⚡ Daily Target Rate: {args.daily_limit}/day | Sent Today: {state.get('day_sent', 0)}")

    consecutive_quota_errors = 0

    while remaining_pids:
        today_str = datetime.now().strftime("%Y-%m-%d")
        if state.get('current_day') != today_str:
            state['current_day'] = today_str
            state['day_sent'] = 0
            consecutive_quota_errors = 0
            save_session_state(state)
            log(f"🌅 New Day ({today_str}) detected! Daily counter reset to 0/{args.daily_limit}.")

        # Check daily limit
        if state['day_sent'] >= args.daily_limit:
            log(f"🛑 Daily quota of {args.daily_limit} invitations REACHED for today ({today_str}).")
            if args.no_wait:
                log("Flag --no-wait set. Exiting dispatch engine.")
                break
            
            sleep_secs = seconds_until_midnight_renewal()
            hours = sleep_secs // 3600
            mins = (sleep_secs % 3600) // 60
            secs = sleep_secs % 60
            log(f"🌙 Entering Standby: Sleeping {sleep_secs}s ({hours}h {mins}m {secs}s) until 12:01:05 AM IST midnight renewal...")
            write_live_status({
                'status': 'sleeping_until_midnight',
                'batch': f'Batch {batch_num}',
                'total_approved': len(target_pids),
                'dispatched_today': state['day_sent'],
                'remaining': len(remaining_pids),
                'wake_up_seconds': sleep_secs
            })
            time.sleep(sleep_secs)
            log("☀️ WAKING UP FOR NEW CALENDAR DAY! Resuming outreach loop...")
            continue

        pid = remaining_pids.pop(0)
        c = candidate_map.get(pid, {})
        name = c.get('Name') or 'Candidate'
        income = c.get('Income') or 'N/A'
        city = c.get('City') or c.get('Location') or 'N/A'
        age = c.get('Age') or 'N/A'
        height = c.get('Height') or 'N/A'

        # SC/ST Check
        if is_sc_st(c.get('Caste'), c.get('Subcaste'), pid):
            log(f"⚠️ Skipping {pid} ({name}) - SC/ST exclusion gate matched.")
            already_done.add(pid)
            state['dispatched_pids'].append(pid)
            save_session_state(state)
            continue

        log(f"\n[{state['day_sent'] + 1}/{args.daily_limit}] Sending to {pid} ({name}) | {age}y | {height} | {income} | {city}")

        note = build_high_eq_note(c)
        success, outcome, _ = send_invitation(pid, note, dry_run=args.dry_run)

        record = {
            'PID': pid,
            'Profile_ID': pid,
            'Full_Name': name,
            'Name': name,
            'age': age,
            'Age': age,
            'Height': height,
            'Annual_Salary': income,
            'Income': income,
            'City': city,
            'Location': city,
            'Managed_By': c.get('Managed_By') or c.get('managed_by') or 'Self',
            'Outreach_Status': 'SENT' if success else 'FAILED',
            'Response_Status': 'Delivered' if success else 'Failed',
            'Outreach_Outcome': outcome,
            'Outreach_Timestamp': datetime.now().isoformat(),
            'Sent_Timestamp': datetime.now().isoformat(),
            'Batch': f'CNB_Batch{batch_num}_500',
            'Note_Sent': note
        }

        for mf in MASTER_FILES:
            update_master_file(mf, record)

        if success:
            consecutive_quota_errors = 0
            chat_ok, chat_res = send_chat_message(pid, note, dry_run=args.dry_run)
            if chat_ok:
                log(f"  💌 CHAT DELIVERED: Direct message sent to {name} ({pid}) [MsgID: {chat_res}]")
                record['Chat_Msg_ID'] = chat_res
            log(f"  ✅ SUCCESS: Request sent to {name} ({pid}) [{outcome}]. Sent today: {state['day_sent'] + 1}/{args.daily_limit}")
            state['dispatched_pids'].append(pid)
            state['day_sent'] += 1
            save_session_state(state)
            write_live_status({
                'status': 'sending',
                'batch': f'Batch {batch_num}',
                'total_approved': len(target_pids),
                'dispatched_today': state['day_sent'],
                'daily_limit': args.daily_limit,
                'remaining': len(remaining_pids),
                'current_candidate': {'pid': pid, 'name': name, 'income': income, 'city': city}
            })

            # Human anti-bot pacing
            delay = round(random.uniform(14.0, 22.0), 1)
            log(f"  ⏱️ Human pacing pause: sleeping {delay}s...")
            time.sleep(delay)
        else:
            if "quota_exceeded" in outcome:
                consecutive_quota_errors += 1
                remaining_pids.insert(0, pid)  # Put candidate back at front
                log(f"🛑 Shaadi API returned: {outcome}")

                # If early in day (sent < 50), might be temporary midnight sync delay; back off and retry
                if state['day_sent'] < 50 and consecutive_quota_errors <= 3:
                    backoff = consecutive_quota_errors * 180 # 3m, 6m, 9m
                    log(f"⏳ Early-day quota delay detected (attempt {consecutive_quota_errors}/3). Waiting {backoff}s before retrying...")
                    time.sleep(backoff)
                    continue

                # Genuine daily quota reached
                log("🛑 Confirmed daily quota limit reached on Shaadi platform.")
                state['day_sent'] = args.daily_limit
                save_session_state(state)
                if args.no_wait:
                    break
                sleep_secs = seconds_until_midnight_renewal()
                hours = sleep_secs // 3600
                mins = (sleep_secs % 3600) // 60
                log(f"🌙 Entering Standby: Sleeping {sleep_secs}s ({hours}h {mins}m) until 12:01:05 AM IST midnight renewal...")
                write_live_status({
                    'status': 'sleeping_until_midnight',
                    'batch': f'Batch {batch_num}',
                    'reason': 'shaadi_quota_reached',
                    'dispatched_today': state['day_sent'],
                    'remaining': len(remaining_pids),
                    'wake_up_seconds': sleep_secs
                })
                time.sleep(sleep_secs)
                log("☀️ WAKING UP FOR NEW CALENDAR DAY! Resuming outreach loop...")
            else:
                log(f"  ❌ ERROR sending to {pid}: {outcome}")
                state['failed_pids'].append(pid)
                save_session_state(state)
                time.sleep(5.0)

    log("\n" + "=" * 70)
    log(f"🎉 BATCH {batch_num} DISPATCH RUN COMPLETE: All approved invitations delivered.")
    log("=" * 70)

def main():
    parser = argparse.ArgumentParser(description="Autonomous 200/Day Dispatch Daemon for Curated Batches")
    parser.add_argument("--batch", type=int, default=2, choices=[1, 2, 3, 4], help="Batch number to dispatch (1, 2, 3, 4; default: 2)")
    parser.add_argument("--daily-limit", type=int, default=200, help="Max requests to send per day (default: 200)")
    parser.add_argument("--dry-run", action="store_true", help="Simulate dispatches without calling Shaadi API")
    parser.add_argument("--no-wait", action="store_true", help="Do not wait for midnight renewal if limit hit")
    parser.add_argument("--daemon", action="store_true", help="Run as detached background daemon")
    args = parser.parse_args()

    if args.daemon:
        daemonize()

    run_dispatch_loop(args)

if __name__ == '__main__':
    main()
