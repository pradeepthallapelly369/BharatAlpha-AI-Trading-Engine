#!/usr/bin/env python3
"""
Dual Outreach Day 2 Quota Dispatcher for Approved Telangana Candidates
Delivers official Connect Invitations using today's fresh 200 quota to candidates
who already received direct chat yesterday.

Strict Safety Gates:
- STRICT NO "NAMASTE" / "NAMASTHE"
- STRICT SC/ST EXCLUSION
- Human pacing: 20-35s jitter between requests
"""

import os
import sys
import json
import time
import random
import urllib.request
import urllib.error
import argparse
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOG_DIR = os.path.join(TOOLKIT_DIR, 'logs')
os.makedirs(LOG_DIR, exist_ok=True)

sys.path.insert(0, SCRIPT_DIR)
from high_eq_personalization_engine import generate_high_eq_personalized_note

CURATED_FILE = os.path.join(DATA_DIR, 'telangana_cnb_648_curated.json')
STATE_FILE = os.path.join(DATA_DIR, 'dispatch_telangana_449_state.json')
LIVE_STATUS_FILE = os.path.join(DATA_DIR, 'dispatch_telangana_449_live_status.json')
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_telangana_day2.log')
SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')

MASTER_FILES = [
    os.path.join(DATA_DIR, 'shaadi_outreach_master.json'),
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json'
]

with open(SESSION_FILE, 'r', encoding='utf-8') as f:
    session = json.load(f)

TOKEN = session['access_token']
APP_KEY = session['app_key']
MEMBER_ID = TOKEN.split('|')[1] if '|' in TOKEN else 'MSHj5543545'

def get_headers():
    return {
        'Accept': 'application/json, text/plain, */*',
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': TOKEN,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
    }

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + "\n")
    except Exception:
        pass

def send_invitation(target_pid, note, dry_run=False):
    if dry_run:
        return True, "dry_run_connected", {"status": "dry_run"}

    url = f"https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect"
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
        with urllib.request.urlopen(req, timeout=18) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            conn = data.get('connect', {})
            code = conn.get('code', 0)
            d = conn.get('data', {})
            err = conn.get('error', {})
            err_msg = str(err.get('message', '')) or str(err)

            if code in (200, 201) and (d.get('affected_rows', 0) >= 1 or d.get('status') == 'success'):
                return True, "connected", conn

            if 'already' in err_msg.lower() or 'contacted_today' in err_msg.lower() or 'filtered_contacted' in err_msg.lower():
                return True, "already_contacted", conn

            if any(k in err_msg.lower() for k in ['quota', 'limit_exceeded', 'maximum requests', 'upgrade to continue', 'daily_limit', 'daily limit']):
                return False, f"quota_exceeded: {err_msg}", conn

            return False, f"connect_code_{code}: {err_msg}", conn
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8', errors='ignore')
        if any(k in body.lower() for k in ['quota', 'limit_exceeded', 'daily limit']):
            return False, f"quota_exceeded_http_{e.code}", None
        return False, f"http_error_{e.code}: {e.reason}", None
    except Exception as e:
        return False, f"exception: {str(e)}", None

def get_tier(c):
    caste = str(c.get('Caste', '')).lower()
    gunas = float(c.get('Gunas', 0) or 0)
    income = str(c.get('Annual_Salary', '')).lower()
    occ = str(c.get('Occupation', '')).lower()
    if 'goud' in caste or 'gowda' in caste:
        return 1
    if gunas >= 28.0:
        return 2
    if any(k in income for k in ['15', '20', '25', '30', '40', '50', 'crore']) or any(k in occ for k in ['software', 'engineer', 'lead', 'architect', 'manager', 'vp', 'director', 'doctor', 'physician']):
        return 3
    return 4

def update_master_record(cand, conn_status):
    now_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    record = {
        'profile_id': cand['Profile_ID'],
        'name': cand.get('Name') or cand.get('First_Name'),
        'age': cand.get('Age'),
        'height': cand.get('Height'),
        'caste': cand.get('Caste'),
        'education': cand.get('Education'),
        'occupation': cand.get('Occupation'),
        'income': cand.get('Annual_Salary'),
        'city': cand.get('City'),
        'state': cand.get('State'),
        'source': 'Telangana_Approved_Batch2',
        'status': 'Connected' if conn_status == 'connected' else conn_status,
        'contacted_at': now_ts,
        'last_updated': now_ts
    }
    for mpath in MASTER_FILES:
        try:
            mdata = {}
            if os.path.exists(mpath):
                with open(mpath, 'r', encoding='utf-8') as f:
                    mdata = json.load(f)
            mdata[cand['Profile_ID']] = record
            with open(mpath, 'w', encoding='utf-8') as f:
                json.dump(mdata, f, indent=2)
        except Exception:
            pass

def main():
    parser = argparse.ArgumentParser(description="Day 2 Connect Quota Dispatcher for Approved Telangana Candidates")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without network calls")
    parser.add_argument("--limit", type=int, default=200, help="Max connect invites to send today (default 200)")
    parser.add_argument("--min-delay", type=float, default=20.0, help="Min delay in seconds between requests")
    parser.add_argument("--max-delay", type=float, default=35.0, help="Max delay in seconds between requests")
    args = parser.parse_args()

    log("=" * 70)
    log("🚀 TELANGANA 449 — DAY 2 CONNECT QUOTA DISPATCHER")
    log(f"   Mode: {'DRY RUN' if args.dry_run else 'LIVE PRODUCTION'} | Quota Target: {args.limit}")
    log("=" * 70)

    if not os.path.exists(STATE_FILE):
        log(f"Error: State file not found at {STATE_FILE}")
        return

    with open(STATE_FILE, 'r', encoding='utf-8') as f:
        state = json.load(f)

    with open(CURATED_FILE, 'r', encoding='utf-8') as f:
        curated_data = json.load(f)
    candidates = curated_data.get('candidates', [])
    cand_map = {c['Profile_ID']: c for c in candidates}

    dispatched = state.get('dispatched', {})
    skipped_pids = [pid for pid, info in dispatched.items() if info.get('connect_status') != 'connected']

    # Filter out exclusions
    queue = []
    for pid in skipped_pids:
        c = cand_map.get(pid)
        if not c:
            continue
        if c.get('Is_SC_ST') or c.get('Is_Thallapelly'):
            log(f"⚠️ SAFETY GATE: Skipping excluded candidate {pid}")
            continue
        queue.append(c)

    queue.sort(key=get_tier)
    log(f"Loaded {len(queue)} approved candidates needing Connect Invitation today.")

    tier1 = [c for c in queue if get_tier(c) == 1]
    tier2 = [c for c in queue if get_tier(c) == 2]
    tier3 = [c for c in queue if get_tier(c) == 3]
    tier4 = [c for c in queue if get_tier(c) == 4]
    log(f"  • Tier 1 (Goud Community): {len(tier1)}")
    log(f"  • Tier 2 (28+ Gunas Uttama): {len(tier2)}")
    log(f"  • Tier 3 (Tech, Doctors, 15+ LPA): {len(tier3)}")
    log(f"  • Tier 4 (Other Curated Matches): {len(tier4)}")

    sent_count = 0
    quota_hit = False

    for idx, cand in enumerate(queue, 1):
        if sent_count >= args.limit:
            log(f"🏁 Reached requested quota limit ({sent_count}/{args.limit}). Finishing run.")
            break

        pid = cand['Profile_ID']
        name = cand.get('Name') or cand.get('First_Name') or 'Candidate'
        occ = cand.get('Occupation', 'N/A')
        city = cand.get('City', 'Telangana')
        gunas = cand.get('Gunas', 'N/A')
        tier = get_tier(cand)
        managed = cand.get('Managed_By', 'Self')

        note = generate_high_eq_personalized_note(cand)

        # Safety Gates
        if 'namaste' in note.lower() or 'namasthe' in note.lower():
            log(f"❌ FATAL ERROR: Prohibited greeting in note for {pid}. Aborting note.")
            continue
        if cand.get('Is_SC_ST'):
            log(f"❌ FATAL ERROR: SC/ST candidate gate triggered for {pid}. Skipping.")
            continue

        log(f"\n[{idx}/{len(queue)}] 📤 [Tier {tier}] Sending Connect to: {name} ({pid}) | {occ} in {city} | {managed} | Gunas: {gunas}")

        conn_ok, conn_msg, conn_res = send_invitation(pid, note, dry_run=args.dry_run)
        if conn_ok:
            log(f"   ✅ [CONNECT] Invitation delivered: {conn_msg}")
            sent_count += 1
            if not args.dry_run:
                state['dispatched'][pid]['connect_status'] = 'connected'
                state['dispatched'][pid]['connect_sent_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
                with open(STATE_FILE, 'w', encoding='utf-8') as f:
                    json.dump(state, f, indent=2)
                update_master_record(cand, 'connected')
        else:
            log(f"   ⚠️ [CONNECT] Invitation response: {conn_msg}")
            if 'quota' in conn_msg.lower() or 'limit' in conn_msg.lower():
                log("🛑 Connect quota limit exceeded on Shaadi platform for today. Stopping cleanly.")
                quota_hit = True
                break

        # Human pacing delay
        if idx < len(queue) and sent_count < args.limit and not args.dry_run:
            delay = round(random.uniform(args.min_delay, args.max_delay), 1)
            log(f"   ⏳ Pacing cooldown: {delay}s...")
            time.sleep(delay)

    log("\n" + "=" * 70)
    log(f"🎉 BATCH COMPLETE: Successfully delivered {sent_count} Connect Invitations today!")
    log(f"   Remaining in queue: {len(queue) - sent_count}")
    log("=" * 70)

if __name__ == '__main__':
    main()
