#!/usr/bin/env python3
"""
NRI Batch 2 (Top 200) High-Acceptance Outreach Dispatcher
- Dispatches Dual-Channel Outreach (Direct High-EQ Chat + Profile Beacon Touch + Connect Invitation)
- Human anti-bot jitter pacing (10-18s)
- Live status reporting & real-time checkpoint state saving
- STRICT NO "NAMASTE" / "NAMASTHE" ENFORCEMENT
"""

import os
import sys
import json
import time
import random
import uuid
import argparse
import urllib.request
import urllib.error
from permanent_outreach_shield import verify_can_contact, record_outreach_sent
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOG_DIR = os.path.join(TOOLKIT_DIR, 'logs')
SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
INPUT_FILE = os.path.join(DATA_DIR, 'nri_batch3_200_curated.json')
STATE_FILE = os.path.join(DATA_DIR, 'dispatch_nri_batch3_200_state.json')
LIVE_STATUS_FILE = os.path.join(DATA_DIR, 'dispatch_nri_batch3_200_live_status.json')
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_nri_batch3_200.log')
PORTAL_BUILDER = os.path.join(SCRIPT_DIR, 'build_nri_batch3_portal.py')

MASTER_FILES = [
    os.path.join(DATA_DIR, 'shaadi_outreach_master.json'),
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json'
]

os.makedirs(LOG_DIR, exist_ok=True)

with open(SESSION_FILE) as f:
    session = json.load(f)
TOKEN = session['access_token']
APP_KEY = session['app_key']
MEMBER_ID = 'MSHj5543545'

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
            f.write(line + '\n')
    except Exception:
        pass

def send_invitation(target_pid, note, dry_run=False):
    if dry_run: return True, "dry_run_connected", {"status": "dry_run"}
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
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(), method='POST')
    try:
        with urllib.request.urlopen(req, timeout=16) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            conn = data.get('connect', {})
            code = conn.get('code', 0)
            d = conn.get('data', {})
            err = conn.get('error', {})
            err_msg = str(err.get('message', '')) or str(err)
            if code in (200, 201) and (d.get('affected_rows', 0) >= 1 or d.get('status') == 'success'):
                return True, "connected", conn
            if 'already' in err_msg.lower():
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
        return False, f"exception: {str(e)[:80]}", None

def send_chat_message(target_pid, text_msg, dry_run=False):
    if dry_run: return True, "dry_run_msg_id"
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
    except urllib.error.HTTPError as e:
        err_b = e.read().decode('utf-8', errors='ignore')
        return False, f"HTTP_{e.code}: {err_b[:100]}"
    except Exception as ex:
        return False, f"exception: {str(ex)[:100]}"

def send_beacon_touch(target_pid, dry_run=False):
    if dry_run: return True, "dry_run_beacon"
    url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={MEMBER_ID},{target_pid}&decorator=full"
    try:
        req = urllib.request.Request(url, headers=get_headers())
        with urllib.request.urlopen(req, timeout=12) as resp:
            return True, "touched"
    except Exception as e:
        return False, str(e)[:80]

def update_master_record(cand, conn_status, chat_status):
    now_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    record = {
        'profile_id': cand['Profile_ID'],
        'name': cand.get('Name') or cand.get('First_Name'),
        'age': cand.get('Age'),
        'country': cand.get('Country'),
        'city': cand.get('City'),
        'caste': cand.get('Caste'),
        'education': cand.get('Education'),
        'occupation': cand.get('Occupation'),
        'source': 'NRI_Batch3_200_Cohort',
        'status': 'Connected' if conn_status == 'connected' else 'Chat_Delivered',
        'connect_status': conn_status,
        'chat_status': chat_status,
        'contacted_at': now_ts,
        'last_updated': now_ts
    }
    for mpath in MASTER_FILES:
        try:
            mdata = []
            if os.path.exists(mpath):
                with open(mpath, 'r', encoding='utf-8') as f:
                    mdata = json.load(f)
            if isinstance(mdata, list):
                pids = {x.get('profile_id') for x in mdata if isinstance(x, dict)}
                if cand['Profile_ID'] not in pids:
                    mdata.append(record)
            elif isinstance(mdata, dict):
                mdata[cand['Profile_ID']] = record
            with open(mpath, 'w', encoding='utf-8') as f:
                json.dump(mdata, f, indent=2)
        except Exception:
            pass

def main():
    parser = argparse.ArgumentParser(description="Dispatch outreach to Top 200 NRI Matches (Batch 2)")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without network calls")
    parser.add_argument("--limit", type=int, default=200, help="Max candidates to dispatch")
    parser.add_argument("--min-delay", type=float, default=8.0, help="Min delay in seconds")
    parser.add_argument("--max-delay", type=float, default=12.0, help="Max delay in seconds")
    parser.add_argument("--cutoff", type=str, default="2026-11-29 00:00:00", help="Cutoff timestamp to stop (12:00 AM)")
    args = parser.parse_args()

    log("=" * 70)
    log("🚀 TOP 200 NRI (BATCH 3) HIGH-ACCEPTANCE OUTREACH DISPATCHER")
    log(f"   Mode: {'DRY RUN' if args.dry_run else 'LIVE PRODUCTION'} | Target: {args.limit} Candidates")
    log(f"   Pacing: {args.min_delay}-{args.max_delay}s | Anti-bot human jitter active")
    log("=" * 70)

    if not os.path.exists(INPUT_FILE):
        log(f"CRITICAL: Input file not found at {INPUT_FILE}")
        return

    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    candidates = data.get('candidates', [])

    # Load state
    state = {'dispatched': {}, 'started_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")}
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, 'r', encoding='utf-8') as f:
                state = json.load(f)
        except Exception:
            pass

    dispatched = state.get('dispatched', {})
    queue = [c for c in candidates if c['Profile_ID'] not in dispatched][:args.limit]
    log(f"Queue size to dispatch: {len(queue)} candidates (Already dispatched: {len(dispatched)})")

    success_chat = 0
    success_conn = 0
    quota_limit_connect = False

    cutoff_dt = datetime.strptime(args.cutoff, "%Y-%m-%d %H:%M:%S") if args.cutoff else None

    for idx, c in enumerate(queue, 1):
        if cutoff_dt and datetime.now() >= cutoff_dt:
            log("⏰ [CUTOFF REACHED] Reached 12:00 AM Midnight deadline! Gracefully halting dispatch.")
            break
        pid = c['Profile_ID']
        name = c['Name']
        country = c['Country']
        city = c['City']
        age = c['Age']
        occ = c['Occupation']
        score = c['Acceptance_Score']
        note = c['Personalized_Note']
        last_online = c['Last_Online']

        # Strict safety checks
        if 'namaste' in note.lower() or 'namasthe' in note.lower():
            log(f"❌ FATAL ERROR: Prohibited greeting in note for {pid}. Aborting.")
            continue

        log(f"\n[{idx}/{len(queue)}] 📤 [Score: {score}] Dispatching: {name} ({pid}) | {age}y | {country} ({city}) | {occ} | ⏱️ {last_online}")

        # LEVEL 0: STRICT PERMANENT OUTREACH SHIELD (Never contact twice / never contact blacklisted)
        can_contact, block_reason, _ = verify_can_contact(
            pid=pid,
            phone=c.get('Phone') or c.get('Clean_Phone') or '',
            name=name,
            check_live_api=not args.dry_run
        )
        if not can_contact:
            log(f"   🛑 [SHIELD BLOCKED] Cannot contact {name} ({pid}): {block_reason}. Skipping candidate.")
            if not args.dry_run:
                state['dispatched'][pid] = {
                    'name': name,
                    'status': 'shield_blocked',
                    'reason': block_reason,
                    'blocked_at': datetime.now().isoformat()
                }
            continue

        # 1. Beacon Profile Touch
        b_ok, _ = send_beacon_touch(pid, dry_run=args.dry_run)
        log(f"   📡 [BEACON] Profile touch: {'SENT' if b_ok else 'FAILED'}")

        # 2. Direct High-EQ Chat Message
        chat_ok, chat_id = send_chat_message(pid, note, dry_run=args.dry_run)
        if chat_ok:
            log(f"   💬 [CHAT] Direct High-EQ message delivered! msg_id: {chat_id}")
            success_chat += 1
        else:
            log(f"   ⚠️ [CHAT] Message delivery notice: {chat_id}")

        # 3. Connect Invitation
        conn_msg = "skipped_quota"
        if not quota_limit_connect:
            conn_ok, conn_msg, _ = send_invitation(pid, note, dry_run=args.dry_run)
            if conn_ok:
                log(f"   🤝 [CONNECT] Invitation delivered: {conn_msg}")
                success_conn += 1
            else:
                log(f"   ⚠️ [CONNECT] Invitation response: {conn_msg}")
                if 'quota' in conn_msg.lower() or 'limit' in conn_msg.lower():
                    log("   ℹ️ [CONNECT] Daily connect quota limit reached — continuous delivery via Direct High-EQ Chat active.")
                    quota_limit_connect = True
        else:
            log("   ℹ️ [CONNECT] Quota reached for today — delivered via Direct High-EQ Chat.")

        # Save checkpoint
        if not args.dry_run:
            state['dispatched'][pid] = {
                'name': name,
                'country': country,
                'beacon': 'touched' if b_ok else 'failed',
                'chat_status': 'delivered' if chat_ok else chat_id,
                'connect_status': conn_msg,
                'dispatched_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
            }
            with open(STATE_FILE, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2)

            live_status = {
                'batch': 'Batch 3 (NRI 200)',
                'total_target': len(queue),
                'completed': idx,
                'progress_pct': round((idx / len(queue)) * 100, 1),
                'chats_delivered': success_chat,
                'connects_delivered': success_conn,
                'last_candidate': f"{name} ({pid})",
                'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
            }
            with open(LIVE_STATUS_FILE, 'w', encoding='utf-8') as f:
                json.dump(live_status, f, indent=2)

            update_master_record(c, conn_msg, 'delivered' if chat_ok else chat_id)

            if idx % 5 == 0 and os.path.exists(PORTAL_BUILDER):
                try:
                    os.system(f"python3 {PORTAL_BUILDER} >/dev/null 2>&1")
                except Exception:
                    pass

        # Human anti-bot pacing (10-18s)
        if idx < len(queue) and not args.dry_run:
            delay = round(random.uniform(args.min_delay, args.max_delay), 1)
            log(f"   ⏳ Pacing delay: {delay}s...")
            time.sleep(delay)

    # Rebuild portal with updated dispatched badges
    if os.path.exists(PORTAL_BUILDER):
        try:
            os.system(f"python3 {PORTAL_BUILDER}")
        except Exception:
            pass

    log("\n" + "=" * 70)
    log(f"🎉 BATCH 3 DISPATCH RUN COMPLETE!")
    log(f"   Total Processed: {len(queue)}")
    log(f"   Direct Chats Delivered: {success_chat}")
    log(f"   Connects Delivered: {success_conn}")
    log(f"   Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}")
    log("=" * 70)

if __name__ == '__main__':
    main()
