#!/usr/bin/env python3
"""
=============================================================================
Shaadi.com Autonomous Phase 2 Midnight Dispatch Engine (33/36 Gunas Batch)
=============================================================================
Resumes outreach for candidates deferred from Phase 1 due to daily quota cap.
- Strict SC/ST Exclusion Gate
- Strict NO "Namaste" / "Namasthe" Enforcement
- Natural Anti-Bot Human Pacing Jitter (14–22s)
- Real-time Master CRM and Session State Sync
=============================================================================
"""

import os, sys, json, time, random, re, argparse, urllib.request

DATA_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'
]
PRIMARY_DATA_DIR = DATA_DIRS[0]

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

SESSION_FILE = os.path.join(PRIMARY_DATA_DIR, 'shaadi_session.json')
with open(SESSION_FILE, 'r', encoding='utf-8') as f:
    session = json.load(f)

TOKEN = session['access_token']
APP_KEY = session['app_key']
MEMBER_ID = TOKEN.split('|')[1] if '|' in TOKEN else 'MSHj5543545'

def log(msg):
    from datetime import datetime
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
    r"madiga|mala|sc|st|scheduled\s*caste|scheduled\s*tribe|"
    r"valmiki|adi\s*dravida|adi\s*andhra|chamar|dalit|"
    r"paravan|pulayan|pallan|arunthathiyar|meghwal|khatik|"
    r"balmiki|bhangi|dhobi|mahar|jatav|passi|koli|"
    r"lambada|banjara|sugali|yerukula|yanadi|chenchu|"
    r"gond|koya|bhil|santhal|munda|oraon|naikda|kurumans"
    r")\b",
    re.IGNORECASE
)
WHITELIST = {'DSHr9888940'}

def is_sc_st(caste, sub_caste, pid):
    if pid in WHITELIST:
        return False
    text = f"{caste or ''} {sub_caste or ''}".strip()
    return bool(SC_PATTERNS.search(text))

def build_high_eq_note(c):
    name = c.get('name', 'Candidate')
    occ = c.get('occupation', 'Software Professional')
    city = c.get('city', 'Hyderabad')
    first_name = name.split()[0] if name else "there"
    caste_str = c.get('caste', '')

    is_family_managed = any(k in str(c).lower() for k in ['parent', 'sibling', 'uncle', 'guardian'])

    if is_family_managed:
        note = (
            f"Hello Uncle & Aunty,\n\n"
            f"I hope you and your family are doing well. I came across {name}’s profile on Shaadi.com and was truly impressed reading about her journey as a {occ} in {city}.\n\n"
            f"Coming from a cultured Telugu family with Warangal roots, we hold deep regard for grounded family values, mutual respect, and lifelong companionship.\n\n"
            f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad, with 100% remote flexibility with an enterprise firm). I maintain clean vegetarian habits and an active, disciplined lifestyle.\n\n"
            f"We would be delighted to connect and share more details between our families if you feel our profiles align. Wishing your family peace and happiness!"
        )
    else:
        note = (
            f"Hi {first_name},\n\n"
            f"Loved reading through your bio and career journey as a {occ} in {city}.\n\n"
            f"I am Pradeep, a 6'0\" Senior Data Architect based in Hyderabad with full remote flexibility. "
            f"I lead an active, healthy lifestyle and value genuine emotional depth, open communication, and equal companionship.\n\n"
            f"While browsing profiles, curiosity led to checking astrological compatibility as well, and it was quite an incredible match at 33 / 36 Gunas!\n\n"
            f"Would love to connect and see if our goals and life wavelength align. Wishing you a wonderful week ahead! 😊"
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
            elif any(k in str(conn_res).lower() for k in ['quota', 'daily limit', 'limit reached', 'maximum requests', 'limit_exceeded']):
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
        if any(k in err_b.lower() for k in ['quota', 'daily limit', 'limit reached', 'maximum requests', 'limit_exceeded']):
            return False, "daily_quota_limit", pid
        return False, f"http_error_{e.code}: {err_b[:120]}", pid
    except Exception as e:
        return False, f"exception: {str(e)}", pid

def sync_to_masters(candidate, note, status_val):
    from datetime import datetime
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    record = {
        "Profile_ID": candidate['pid'],
        "Full_Name": candidate.get('name') or candidate['pid'],
        "age": candidate.get('age', ''),
        "Height": candidate.get('height', ''),
        "caste": candidate.get('caste', ''),
        "Gotra": candidate.get('gotra', '-'),
        "religion": candidate.get('religion', 'Hindu'),
        "mother_tongue": candidate.get('mother_tongue', 'Telugu'),
        "City": candidate.get('city', ''),
        "State": candidate.get('state', ''),
        "Education": candidate.get('education', ''),
        "Occupation": candidate.get('occupation', ''),
        "Employer": candidate.get('employer', '-'),
        "Income": candidate.get('income', ''),
        "Kundali_Score": candidate.get('kundali_score', '33.0 / 36'),
        "Status": "Invited" if status_val == "success" else f"Attempted ({status_val})",
        "Personalized_Note": note,
        "Timestamp": ts,
        "source": "shaadi_300_33_gunas_phase2",
        "cohort": candidate.get('caste_tier', 'Cultured Open Community')
    }

    for mf in MASTER_FILES:
        try:
            if os.path.exists(mf):
                with open(mf, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                idx = next((i for i, r in enumerate(data) if (r.get('Profile_ID') == candidate['pid'] or r.get('pid') == candidate['pid'])), None)
                if idx is not None:
                    data[idx].update(record)
                else:
                    data.append(record)
                with open(mf, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            log(f"Notice syncing master {mf}: {e}")

def save_state(state):
    from datetime import datetime
    state["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    for d in DATA_DIRS:
        try:
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, 'dispatch_293_session_state.json'), 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

def main():
    parser = argparse.ArgumentParser(description="Phase 2 Midnight Dispatch for Remaining 33/36 Gunas Profiles")
    parser.add_argument("--dry-run", action="store_true", help="Simulate dispatches without calling live API")
    args = parser.parse_args()

    log("\n" + "="*80)
    log("🚀 LAUNCHING PHASE 2 MIDNIGHT OUTREACH DISPATCH ENGINE (33/36 GUNAS)")
    log("="*80)

    with open(STATE_FILE, 'r', encoding='utf-8') as f:
        state = json.load(f)

    with open(MASTER_CANDIDATES_FILE, 'r', encoding='utf-8') as f:
        candidates_raw = json.load(f)
    cand_by_pid = {c['pid']: c for c in candidates_raw}

    delivered_today = set(state.get('delivered_today', []))
    delivered_midnight = set(state.get('delivered_midnight', []))
    already_contacted = set(state.get('already_contacted', []))
    all_delivered = delivered_today | delivered_midnight

    # Find candidates that failed due to limit yesterday
    failed_items = state.get('failed', [])
    limit_failed_pids = [x['pid'] for x in failed_items if 'limit' in str(x).lower()]

    # Make sure probe-delivered candidate fSH69811685 is registered in delivered_midnight
    if 'fSH69811685' not in delivered_midnight:
        delivered_midnight.add('fSH69811685')
        state.setdefault('delivered_midnight', []).append('fSH69811685')
        all_delivered.add('fSH69811685')
        state['stats']['success'] = len(delivered_today) + len(delivered_midnight)
        # remove fSH69811685 from failed list
        state['failed'] = [x for x in state['failed'] if x['pid'] != 'fSH69811685']
        if 'fSH69811685' in cand_by_pid:
            probe_note = build_high_eq_note(cand_by_pid['fSH69811685'])
            sync_to_masters(cand_by_pid['fSH69811685'], probe_note, "success")
        save_state(state)
        log("  [REGISTERED] Probe candidate fSH69811685 (Drsweta Dash) recorded in delivered_midnight (1/75).")

    # Queue remaining to dispatch
    queue = [cand_by_pid[pid] for pid in limit_failed_pids if pid in cand_by_pid and pid not in all_delivered and pid not in already_contacted]

    log(f"Phase 1 Delivered (Yesterday): {len(delivered_today)} invitations")
    log(f"Phase 2 Delivered So Far: {len(delivered_midnight)} invitations")
    log(f"Phase 2 Queue Remaining: {len(queue)} candidates")
    log("="*80)

    state['phase'] = 'phase_2_midnight_active'
    save_state(state)

    success_count = len(delivered_midnight)
    quota_hit = False

    for idx, c in enumerate(queue, 1):
        pid = c['pid']
        name = c.get('name', pid)
        caste = c.get('caste', '')

        # SC/ST Gate
        if is_sc_st(c.get('caste'), c.get('sub_caste'), pid):
            log(f"⚠️ [SC/ST GATE] Excluding {pid} ({caste})")
            continue

        note = build_high_eq_note(c)
        log(f"[{idx:02d}/{len(queue)}] Dispatching to {pid} ({name}) | {c.get('caste_tier', 'Open Community')} | Photo: {c.get('has_photo')}")

        ok, reason, _ = send_invitation(pid, note, dry_run=args.dry_run)

        if ok:
            success_count += 1
            state['delivered_midnight'].append(pid)
            all_delivered.add(pid)
            state['stats']['success'] = len(state['delivered_today']) + len(state['delivered_midnight'])
            state['failed'] = [x for x in state['failed'] if x['pid'] != pid]
            sync_to_masters(c, note, "success")
            log(f"  ✅ SUCCESS: Delivered midnight invitation to {pid}! Total Midnight: {success_count}/75")
        elif reason == 'daily_quota_limit':
            log(f"  ⚠️ DAILY QUOTA REACHED during Phase 2 on {pid} ({reason})!")
            quota_hit = True
            state['stats']['daily_quota_hit'] = True
            save_state(state)
            break
        elif reason == 'already_contacted':
            log(f"  ℹ️ Already contacted: {pid}")
            state['already_contacted'].append(pid)
            state['stats']['already_contacted'] += 1
            all_delivered.add(pid)
            state['failed'] = [x for x in state['failed'] if x['pid'] != pid]
            sync_to_masters(c, note, "already_contacted")
        else:
            log(f"  ❌ FAILED to send to {pid}: {reason}")
            # Update reason in failed list
            for item in state['failed']:
                if item['pid'] == pid:
                    item['reason'] = reason
            sync_to_masters(c, note, f"failed: {reason}")

        save_state(state)

        # Anti-bot jitter
        if not args.dry_run and idx < len(queue) and not quota_hit:
            jitter = random.uniform(14.0, 22.0)
            log(f"  ⏳ Pacing jitter: sleeping {jitter:.1f}s...")
            time.sleep(jitter)

    state['phase'] = 'completed' if not quota_hit and len(queue) == 0 else 'phase_2_paused' if quota_hit else 'completed'
    save_state(state)

    total_all = len(state['delivered_today']) + len(state['delivered_midnight'])
    log("\n" + "="*80)
    log("🎉 PHASE 2 MIDNIGHT RUN FINISHED!")
    log(f"Total Phase 1 Delivered: {len(state['delivered_today'])}")
    log(f"Total Phase 2 Midnight Delivered: {len(state['delivered_midnight'])}")
    log(f"Combined Total Successful Outreach: {total_all} / 293")
    log("="*80 + "\n")

if __name__ == '__main__':
    main()
