#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Autonomous Two-Phase Dispatch Engine for Finalized Goud & Caste No Bar Candidates (>15 LPA, 23-30 Yrs, Never Married)
- Phase 1: Dispatches today's quota (Target: All approved candidates up to daily quota limit)
- Phase 2: If daily quota is completed, sleeps until 12:01:05 AM IST midnight renewal, then automatically resumes and dispatches remaining profiles
- Priority 1: Goud Community
- Priority 2: Caste No Bar (Super Elite >= 30L / Global NRI first, then 15L-30L)
- High-EQ recipient-aware messaging with STRICT NO NAMASTE rule
- Human anti-bot pacing (14-22s random jitter after each successful dispatch)
- Real-time disk persistence, state management, and Master Lakehouse sync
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
CURATED_FILE = os.path.join(PRIMARY_DATA_DIR, 'goud_cnb_above_15lpa_curated.json')
STATE_FILE = os.path.join(PRIMARY_DATA_DIR, 'dispatch_15lpa_session_state.json')

MASTER_FILES = [
    os.path.join(PRIMARY_DATA_DIR, 'shaadi_outreach_master.json'),
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json'
]

LOG_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs'
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_finalized_15lpa.log')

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

    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(), method='POST')
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            conn_res = data.get('connect', {})
            code = conn_res.get('code')
            d = conn_res.get('data', {})
            err = conn_res.get('error', {})
            raw_s = str(conn_res).lower()

            if code == 200 and (d.get('affected_rows', 0) >= 1 or d.get('status') == 'success'):
                return True, "success", pid
            elif any(k in raw_s for k in ['member_contacted', 'member_filtered_contacted', 'already', 'contacted_today']):
                return False, "already_contacted", pid
            elif 'declined' in raw_s:
                return False, "declined", pid
            elif any(k in raw_s for k in ['limit_exceeded', 'request_connect_limit', 'quota', 'daily limit', 'limit reached', 'maximum requests', 'contact limit', 'exceeded']):
                return False, "daily_quota_limit", pid
            else:
                msg = err.get('message') or str(conn_res)
                return False, f"api_error_{code}: {msg}", pid
    except urllib.error.HTTPError as e:
        err_b = e.read().decode('utf-8') if e.fp else ""
        raw_s = err_b.lower()
        if any(k in raw_s for k in ['member_contacted', 'member_filtered_contacted', 'already', 'contacted_today']):
            return False, "already_contacted", pid
        if 'declined' in raw_s:
            return False, "declined", pid
        if any(k in raw_s for k in ['limit_exceeded', 'request_connect_limit', 'quota', 'daily limit', 'limit reached', 'maximum requests', 'contact limit', 'exceeded']):
            return False, "daily_quota_limit", pid
        return False, f"http_error_{e.code}: {err_b[:120]}", pid
    except Exception as e:
        return False, f"exception: {str(e)}", pid

def sync_to_masters(candidate, note, status_val):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    record = {
        "Profile_ID": candidate['PID'],
        "Full_Name": candidate.get('Name') or candidate['PID'],
        "age": candidate.get('Age', ''),
        "Height": candidate.get('Height', ''),
        "City": candidate.get('City', ''),
        "State": candidate.get('State', '') or candidate.get('Country', 'India'),
        "Education": candidate.get('Education', ''),
        "Occupation": candidate.get('Occupation', ''),
        "Annual_Salary": candidate.get('Income', ''),
        "Caste": candidate.get('Caste', ''),
        "Response_Status": "Invited" if status_val == "success" else status_val.capitalize(),
        "Delivery_Status": "Delivered" if status_val == "success" else "Failed",
        "Sent_Timestamp": ts,
        "Profile_URL": f"https://my.shaadi.com/profile?profileid={candidate['PID']}",
        "Personalized_Note": note
    }

    for mf in MASTER_FILES:
        try:
            m_data = []
            if os.path.exists(mf):
                with open(mf, 'r', encoding='utf-8') as f:
                    m_data = json.load(f)
            
            updated = False
            for i, r in enumerate(m_data):
                if (r.get('Profile_ID') or r.get('profileid')) == candidate['PID']:
                    m_data[i].update(record)
                    updated = True
                    break
            if not updated:
                m_data.append(record)

            tmp_mf = mf + '.tmp'
            with open(tmp_mf, 'w', encoding='utf-8') as f:
                json.dump(m_data, f, indent=2, ensure_ascii=False)
            os.replace(tmp_mf, mf)
        except Exception:
            pass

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
        "total_approved": 0,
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
            with open(os.path.join(d, 'dispatch_15lpa_session_state.json'), 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

def main():
    parser = argparse.ArgumentParser(description="Autonomous Two-Phase Dispatch Engine for Finalized 15LPA Candidates")
    parser.add_argument("--dry-run", action="store_true", help="Simulate dispatches without calling live API")
    parser.add_argument("--limit", type=int, default=200, help="Max profiles to dispatch today before pause")
    args = parser.parse_args()

    log("="*72)
    log("🚀 AUTONOMOUS DISPATCH ENGINE: FINALIZED GOUD & CASTE NO BAR (>15 LPA)")
    log(f"Mode: {'SIMULATION (DRY-RUN)' if args.dry_run else 'LIVE DISPATCH'}")
    log(f"Today Quota Target: {args.limit} | Resumption: 12:01 AM IST Midnight Renewal")
    log("="*72)

    # 1. Load curated candidates
    with open(CURATED_FILE, 'r', encoding='utf-8') as f:
        all_candidates = json.load(f)
    cand_by_pid = {c['PID']: c for c in all_candidates}

    # 2. Load user approved PIDs
    approved_pids = []
    if os.path.exists(APPROVED_FILE):
        try:
            with open(APPROVED_FILE, 'r', encoding='utf-8') as f:
                approved_pids = json.load(f)
        except Exception:
            pass

    if not approved_pids:
        log("No specific user_approved_pids.json found. Defaulting to all curated candidates.")
        approved_pids = [c['PID'] for c in all_candidates]

    log(f"Loaded {len(approved_pids)} approved candidate PIDs from {APPROVED_FILE}")

    # 3. Pre-load Master to check past contact/delivery status
    master_known = {}
    for mf in MASTER_FILES:
        if os.path.exists(mf):
            try:
                with open(mf, 'r', encoding='utf-8') as f:
                    for item in json.load(f):
                        p = item.get('Profile_ID') or item.get('profileid') or item.get('PID')
                        ds = str(item.get('Delivery_Status') or '').lower()
                        rs = str(item.get('Response_Status') or '').lower()
                        if p and (ds in ['delivered', 'failed'] or rs in ['invited', 'declined', 'contacted']):
                            master_known[str(p).strip()] = (ds, rs)
            except Exception:
                pass

    # Sort approved candidates: Priority 1: Gouds, Priority 2: CNB High Salary first
    approved_candidates = [cand_by_pid[p] for p in approved_pids if p in cand_by_pid]

    def sort_prio(c):
        is_g = "Goud" in c.get('Cohort', '')
        prio = 1 if is_g else 2
        inc = str(c.get('Income', '')).lower()
        inc_w = 0
        if 'crore' in inc: inc_w = 100
        elif '50 lakh' in inc: inc_w = 50
        elif '30 lakh' in inc: inc_w = 30
        elif '20 lakh' in inc: inc_w = 20
        elif '15 lakh' in inc: inc_w = 15
        elif any(curr in inc for curr in ['usd', 'eur', 'gbp', 'aed', 'aud', 'cad']): inc_w = 60
        return (prio, -inc_w)

    sorted_candidates = sorted(approved_candidates, key=sort_prio)
    gouds = [c for c in sorted_candidates if "Goud" in c.get('Cohort', '')]
    cnb = [c for c in sorted_candidates if "Goud" not in c.get('Cohort', '')]

    log(f"Dispatch Roster: Total {len(sorted_candidates)} candidates")
    log(f"  • Priority 1 (Goud Community): {len(gouds)} candidates")
    log(f"  • Priority 2 (Caste No Bar): {len(cnb)} candidates")

    state = load_or_init_state()
    state["total_approved"] = len(sorted_candidates)
    save_state(state)

    delivered_all = set(state['delivered_today'] + state['delivered_midnight'])
    already_done = delivered_all | set(state['already_contacted']) | set([x['pid'] for x in state['failed']])

    # =========================================================================
    # PHASE 1: DISPATCH TODAY'S QUOTA
    # =========================================================================
    log("\n" + "="*72)
    log(f"📍 PHASE 1: DISPATCHING TODAY'S QUOTA (TARGET: UP TO {args.limit})")
    log("="*72)

    today_delivered_count = len(state['delivered_today'])
    quota_exhausted = state['stats'].get('daily_quota_hit', False)

    for idx, c in enumerate(sorted_candidates, 1):
        if today_delivered_count >= args.limit:
            log(f"🎯 Reached today's quota limit of {args.limit} invitations!")
            break

        if quota_exhausted:
            log("🛑 Daily quota is currently exhausted on Shaadi account.")
            break

        pid = c['PID']
        if pid in already_done:
            continue

        if is_sc_st(c.get('Caste'), c.get('Sub_Caste'), pid):
            log(f"⚠️ [SC/ST GATE] Excluding {pid} ({c.get('Caste')})")
            already_done.add(pid)
            continue

        # Fast pre-check: Was this profile already contacted/declined in master?
        if pid in master_known:
            ds, rs = master_known[pid]
            log(f"[{idx:03d}/{len(sorted_candidates)}] {pid} ({c.get('Name')}) previously processed (Status: {ds}/{rs}). Skipping.")
            state['already_contacted'].append(pid)
            state['stats']['already_contacted'] += 1
            already_done.add(pid)
            continue

        note = build_high_eq_note(c)
        log(f"[{idx:03d}/{len(sorted_candidates)}] Dispatching to {pid} ({c.get('Name')}) | {c.get('Cohort')} | {c.get('Income')}")

        ok, reason, _ = send_invitation(pid, note, dry_run=args.dry_run)

        if ok:
            today_delivered_count += 1
            state['delivered_today'].append(pid)
            state['stats']['success'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, "success")
            log(f"  ✅ SUCCESS: Delivered invitation to {pid}! Today Delivered: {today_delivered_count}/{args.limit}")

            # Anti-bot human pacing (14-22s random jitter) ONLY after successful send
            if not args.dry_run and today_delivered_count < args.limit and not quota_exhausted:
                jitter = random.uniform(14.0, 22.0)
                log(f"  ⏳ Pacing jitter: sleeping {jitter:.1f}s...")
                time.sleep(jitter)

        elif reason == 'daily_quota_limit':
            log(f"  ⚠️ DAILY QUOTA REACHED on Shaadi.com while sending to {pid}!")
            quota_exhausted = True
            state['stats']['daily_quota_hit'] = True
            save_state(state)
            break
        elif reason == 'already_contacted':
            log(f"  ℹ️ Already contacted previously on Shaadi: {pid}")
            state['already_contacted'].append(pid)
            state['stats']['already_contacted'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, "already_contacted")
        elif reason == 'declined':
            log(f"  ℹ️ Previously declined on Shaadi: {pid}")
            state['already_contacted'].append(pid)
            state['stats']['already_contacted'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, "declined")
        else:
            log(f"  ❌ FAILED for {pid}: {reason}")
            state['failed'].append({'pid': pid, 'reason': reason, 'timestamp': datetime.now().isoformat()})
            state['stats']['failed'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, f"failed: {reason}")

        save_state(state)

    log(f"\n📊 Phase 1 Summary: Successfully dispatched {today_delivered_count} invitations today.")
    
    # Check remaining candidates
    remaining_candidates = [c for c in sorted_candidates if c['PID'] not in already_done]
    log(f"Remaining candidates pending for Phase 2: {len(remaining_candidates)} / {len(sorted_candidates)}")

    if not remaining_candidates:
        log("🎉 All candidates have been successfully processed! No Phase 2 needed.")
        state['phase'] = 'completed'
        save_state(state)
        return

    # =========================================================================
    # MIDNIGHT SLEEP UNTIL 12:01 AM IST
    # =========================================================================
    now = datetime.now()
    tomorrow = now.date() + timedelta(days=1)
    target_time = datetime.combine(tomorrow, dt_time(0, 1, 5)) # 12:01:05 AM IST
    sleep_seconds = (target_time - now).total_seconds()

    log("\n" + "="*72)
    log(f"🌙 PAUSING DISPATCH ENGINE UNTIL 12:01 AM IST MIDNIGHT QUOTA RENEWAL")
    log(f"Current Time  : {now.strftime('%Y-%m-%d %H:%M:%S IST')}")
    log(f"Wakeup Time   : {target_time.strftime('%Y-%m-%d %H:%M:%S IST')}")
    log(f"Sleep Duration: {sleep_seconds:.1f} seconds ({sleep_seconds/3600:.2f} hours)")
    log("==========================================================================")

    state['phase'] = 'sleeping_until_12_01_am'
    state['wakeup_time'] = target_time.strftime('%Y-%m-%d %H:%M:%S IST')
    save_state(state)

    while not args.dry_run:
        rem = (target_time - datetime.now()).total_seconds()
        if rem <= 10:
            if rem > 0:
                time.sleep(rem)
            break
        step = min(rem - 5, 900) # Heartbeat every 15 minutes
        log(f"⏳ Standby countdown: {rem/3600:.2f}h remaining until 12:01:05 AM IST renewal...")
        time.sleep(step)

    # =========================================================================
    # PHASE 2: MIDNIGHT DISPATCH FOR REMAINING CANDIDATES
    # =========================================================================
    log("\n" + "="*72)
    log("🌅 WAKING UP: 12:01 AM IST MIDNIGHT QUOTA RENEWAL ACTIVE!")
    log(f"Starting Phase 2 Dispatch for {len(remaining_candidates)} Remaining Candidates")
    log("="*72)

    state['phase'] = 'phase_2_midnight'
    save_state(state)

    midnight_delivered_count = 0
    for idx, c in enumerate(remaining_candidates, 1):
        pid = c['PID']
        if pid in already_done:
            continue

        if is_sc_st(c.get('Caste'), c.get('Sub_Caste'), pid):
            log(f"⚠️ [SC/ST GATE] Excluding {pid} ({c.get('Caste')})")
            already_done.add(pid)
            continue

        note = build_high_eq_note(c)
        log(f"[Midnight {idx:03d}/{len(remaining_candidates)}] Dispatching to {pid} ({c.get('Name')}) | {c.get('Cohort')} | {c.get('Income')}")

        ok, reason, _ = send_invitation(pid, note, dry_run=args.dry_run)

        if ok:
            midnight_delivered_count += 1
            state['delivered_midnight'].append(pid)
            state['stats']['success'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, "success")
            log(f"  ✅ SUCCESS: Delivered invitation to {pid}! Midnight Delivered: {midnight_delivered_count}")

            # Anti-bot human pacing (14-22s random jitter)
            if not args.dry_run and idx < len(remaining_candidates):
                jitter = random.uniform(14.0, 22.0)
                log(f"  ⏳ Pacing jitter: sleeping {jitter:.1f}s...")
                time.sleep(jitter)

        elif reason == 'daily_quota_limit':
            log(f"  ⚠️ DAILY QUOTA REACHED on Shaadi.com during Phase 2 on {pid}!")
            state['stats']['daily_quota_hit'] = True
            save_state(state)
            break
        elif reason == 'already_contacted':
            log(f"  ℹ️ Already contacted previously on Shaadi: {pid}")
            state['already_contacted'].append(pid)
            state['stats']['already_contacted'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, "already_contacted")
        elif reason == 'declined':
            log(f"  ℹ️ Previously declined on Shaadi: {pid}")
            state['already_contacted'].append(pid)
            state['stats']['already_contacted'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, "declined")
        else:
            log(f"  ❌ FAILED for {pid}: {reason}")
            state['failed'].append({'pid': pid, 'reason': reason, 'timestamp': datetime.now().isoformat()})
            state['stats']['failed'] += 1
            already_done.add(pid)
            sync_to_masters(c, note, f"failed: {reason}")

        save_state(state)

    log("\n" + "="*72)
    log(f"🏁 ALL TWO-PHASE DISPATCHES COMPLETED!")
    log(f"Phase 1 Delivered : {today_delivered_count}")
    log(f"Phase 2 Delivered : {midnight_delivered_count}")
    log(f"Total Successful  : {len(state['delivered_today']) + len(state['delivered_midnight'])}")
    log("="*72)

    state['phase'] = 'completed'
    save_state(state)

if __name__ == '__main__':
    main()
