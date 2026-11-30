#!/usr/bin/env python3
"""
NRI Batch 4 (Top 200) High-Acceptance Outreach Dispatcher
- Single-instance PID lock via fcntl.flock prevents duplicate concurrent runs
- Triple-channel outreach:
  1. Live Profile Touch + Freshness Re-Check (decorator=full)
  2. Connect Invitation via body.message.personalized_message (fixes Batch 3 note drop!)
  3. Direct High-EQ Chat Message via /api/messages/MSHj5543545
- Canonical Capitalized shaadi_outreach_master.json synchronization
- Strict NO "NAMASTE"/"NAMASTHE" & SC/ST assertions before every send
"""

import os
import sys
import json
import time
import fcntl
import random
import re
import argparse
import subprocess
import urllib.request
import urllib.error
from permanent_outreach_shield import verify_can_contact, record_outreach_sent
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOG_DIR = os.path.join(TOOLKIT_DIR, 'logs')
MAIN_DATA_DIR = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'
os.makedirs(LOG_DIR, exist_ok=True)

INPUT_FILE = os.path.join(DATA_DIR, 'nri_batch4_200_curated.json')
STATE_FILE = os.path.join(DATA_DIR, 'dispatch_nri_batch4_200_state.json')
LIVE_STATUS_FILE = os.path.join(DATA_DIR, 'dispatch_nri_batch4_200_live_status.json')
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_nri_batch4_200.log')
LOCK_FILE = os.path.join(LOG_DIR, 'dispatch_nri_batch4_200.lock')
PORTAL_BUILDER = os.path.join(SCRIPT_DIR, 'build_nri_batch4_portal.py')

MASTER_FILES = [
    os.path.join(DATA_DIR, 'shaadi_outreach_master.json'),
    os.path.join(MAIN_DATA_DIR, 'shaadi_outreach_master.json'),
]

MEMBER_ID = 'MSHj5543545'
WHITELIST_PIDS = {'DSHr9888940'}
SC_PATTERNS = re.compile(
    r'\b(?:sc|st|scheduled\s*caste|scheduled\s*tribe|madiga|mala|dalit|meghwal|valmiki|jatav|mahar|chamar|paraiyar|lambada|banjara)\b',
    re.IGNORECASE
)


def load_session():
    for path in [os.path.join(DATA_DIR, 'shaadi_session.json'), os.path.join(MAIN_DATA_DIR, 'shaadi_session.json')]:
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    s = json.load(f)
                if s.get('access_token'):
                    return s['access_token'], s.get('app_key', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
            except Exception:
                pass
    raise RuntimeError("No valid shaadi_session.json found")


TOKEN, APP_KEY = load_session()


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


def send_beacon_and_verify(target_pid, dry_run=False):
    """Touch profile via decorator=full and verify live connectability right before dispatch."""
    if dry_run:
        return True, "dry_run_beacon", True
    url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={MEMBER_ID},{target_pid}&decorator=full"
    try:
        req = urllib.request.Request(url, headers=get_headers())
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode('utf-8')).get('data', {}).get(target_pid, {})
            if not data:
                return True, "touched", True
            conn = data.get('connect', {})
            cstatus = (conn.get('connect_status') or '').strip()
            cstate = (conn.get('status') or '').strip()
            if cstate in ('Contacted', 'Declined', 'Accepted', 'Cancelled') or cstatus not in ('not_contacted', 'member_filtered', ''):
                return True, f"already_{cstatus or cstate}", False
            return True, "touched", True
    except Exception as e:
        return False, str(e)[:80], True


def send_invitation(target_pid, note, dry_run=False):
    if dry_run:
        return True, "dry_run_connected"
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
        with urllib.request.urlopen(req, timeout=16) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            conn = data.get('connect', {})
            code = conn.get('code', 0)
            d = conn.get('data', {})
            err = conn.get('error', {})
            err_msg = str(err.get('message') or err.get('message_shortcode') or err or '')
            if code in (200, 201) and (d.get('affected_rows', 0) >= 1 or d.get('status') == 'success' or not err):
                return True, "connected"
            if 'already' in err_msg.lower() or 'contacted' in err_msg.lower():
                if 'filtered_contacted' in err_msg.lower():
                    return False, f"connect_code_{code}: {err_msg}"
                return True, f"already_contacted: {err_msg}"
            if any(k in err_msg.lower() for k in ['quota', 'limit_exceeded', 'maximum requests', 'upgrade to continue', 'daily_limit', 'daily limit', 'invitation limit']):
                return False, f"quota_exceeded: {err_msg}"
            return False, f"connect_code_{code}: {err_msg}"
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8', errors='ignore')
        if any(k in body.lower() for k in ['quota', 'limit_exceeded', 'daily limit', 'maximum requests']):
            return False, f"quota_exceeded_http_{e.code}"
        return False, f"http_error_{e.code}: {body[:120]}"
    except Exception as e:
        return False, f"exception: {str(e)[:80]}"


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
    except urllib.error.HTTPError as e:
        err_b = e.read().decode('utf-8', errors='ignore')
        return False, f"HTTP_{e.code}: {err_b[:100]}"
    except Exception as ex:
        return False, f"exception: {str(ex)[:100]}"


def update_master_record(cand, conn_status, chat_ok):
    """Persist canonical capitalized schema record to shaadi_outreach_master.json."""
    now_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    pid = cand['Profile_ID']
    is_conn = conn_status == 'connected'
    rec = {
        'Profile_ID': pid,
        'Full_Name': cand.get('Name') or cand.get('First_Name'),
        'age': cand.get('Age'),
        'Height': cand.get('Height', ''),
        'City': cand.get('City', ''),
        'State': cand.get('State', ''),
        'Country': cand.get('Country', ''),
        'Education': cand.get('Education', ''),
        'Occupation': cand.get('Occupation', ''),
        'Annual_Salary': cand.get('Income', 'Not specified'),
        'Caste': cand.get('Caste', ''),
        'Mother_Tongue': cand.get('Mother_Tongue', ''),
        'Managed_By': cand.get('Managed_By', 'Self'),
        'Batch': 'NRI_Batch4_200_Cohort',
        'Delivery_Status': 'Delivered' if (is_conn or chat_ok) else 'Failed',
        'Response_Status': 'Awaiting Reply' if (is_conn or chat_ok) else 'Failed',
        'Connect_Status': conn_status,
        'Chat_Status': 'delivered' if chat_ok else 'failed',
        'Sent_Timestamp': now_ts,
        'Profile_URL': cand.get('Shaadi_URL', f"https://my.shaadi.com/profile?profileid={pid}"),
        'Photo_Thumbnail': cand.get('Main_Photo', ''),
        'Photo_List': cand.get('Photos', []),
        'Photo_Count': cand.get('Photo_Count', 0),
        'Photo_Status': 'show_photo' if cand.get('Photo_Count', 0) > 0 else 'photo_request',
        'Viewed_Status': 'Unopened',
        'Last_Online': cand.get('Last_Online', ''),
        'Last_Sync': now_ts,
        'Kundali_Score': cand.get('Kundali_Score')
    }
    for mpath in set(MASTER_FILES):
        try:
            mdata = []
            if os.path.exists(mpath):
                with open(mpath, 'r', encoding='utf-8') as f:
                    mdata = json.load(f)
            if isinstance(mdata, list):
                existing = {x.get('Profile_ID') or x.get('profile_id') for x in mdata if isinstance(x, dict)}
                if pid not in existing:
                    mdata.append(rec)
                    with open(mpath, 'w', encoding='utf-8') as f:
                        json.dump(mdata, f, indent=2, ensure_ascii=False)
        except Exception:
            pass


def mirror_data_file(filename, payload):
    for d in {DATA_DIR, MAIN_DATA_DIR}:
        try:
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, filename), 'w', encoding='utf-8') as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
        except Exception:
            pass


def send_chat_bubbles(target_pid, bubbles, dry_run=False):
    sent_ids = []
    for idx_b, b in enumerate(bubbles):
        ok, res_id = send_chat_message(target_pid, b, dry_run=dry_run)
        if not ok:
            return False, res_id
        sent_ids.append(res_id)
        if idx_b < len(bubbles) - 1 and not dry_run:
            time.sleep(0.6)
    return True, sent_ids[-1] if sent_ids else ""


def main():
    parser = argparse.ArgumentParser(description="Dispatch High-EQ Chat + Connect Request to Top 200 NRI Batch 4")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without network calls")
    parser.add_argument("--limit", type=int, default=200, help="Max candidates to dispatch")
    parser.add_argument("--min-delay", type=float, default=8.0, help="Min pacing delay in seconds")
    parser.add_argument("--max-delay", type=float, default=12.0, help="Max pacing delay in seconds")
    parser.add_argument("--stop-on-quota", action="store_true", help="Stop completely when daily connect quota is hit")
    parser.add_argument("--resend-readable", action="store_true", help="Send clean multi-bubble readable follow-up to Batch 4 candidates")
    parser.add_argument("--retry-connects", action="store_true", help="Retry connect invitations that previously hit skipped_quota/quota_exceeded")
    args = parser.parse_args()

    # Exclusive lock prevents accidental double-run
    lock_fh = open(LOCK_FILE, 'w')
    try:
        fcntl.flock(lock_fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        lock_fh.write(str(os.getpid()))
        lock_fh.flush()
    except IOError:
        log("❌ ERROR: Another instance of dispatch_nri_batch4_200.py is already running. Exiting cleanly.")
        sys.exit(1)

    log("=" * 72)
    mode_tag = "RESEND READABLE BUBBLES" if args.resend_readable else "HIGH-EQ CONNECT + CHAT"
    log(f"🚀 TOP 200 NRI (BATCH 4) {mode_tag} DISPATCHER")
    log(f"   Mode: {'DRY RUN' if args.dry_run else 'LIVE PRODUCTION'} | Limit: {args.limit} | Pacing: {args.min_delay}-{args.max_delay}s")
    log("=" * 72)

    if not os.path.exists(INPUT_FILE):
        log(f"CRITICAL: Input file not found at {INPUT_FILE}")
        return

    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        candidates = json.load(f).get('candidates', [])

    state = {'dispatched': {}, 'readable_sent': {}, 'started_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")}
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
                if isinstance(loaded.get('dispatched'), dict):
                    state = loaded
                    state.setdefault('readable_sent', {})
        except Exception:
            pass

    dispatched = state['dispatched']
    readable_sent = state['readable_sent']

    if args.resend_readable:
        log('❌ FATAL POLICY VIOLATION: Resending messages is strictly prohibited under Once-Only rules. Aborting.')
        sys.exit(1)
    queue = [c for c in candidates if c['Profile_ID'] not in dispatched][:args.limit]

    log(f"Queue to process: {len(queue)} candidates")

    success_chat = 0
    success_conn = 0
    skipped_stale = 0
    quota_limit_connect = False

    for idx, c in enumerate(queue, 1):
        pid = c['Profile_ID']
        name = c['Name']
        country = c['Country']
        city = c['City']
        age = c['Age']
        occ = c['Occupation']
        score = c['Acceptance_Score']
        note = c['Personalized_Note']
        bubbles = c.get('Followup_Bubbles') if args.resend_readable else c.get('Message_Bubbles')
        if not bubbles:
            bubbles = [p.strip() for p in note.split('\n\n') if p.strip()]
        caste = c.get('Caste', '')
        last_online = c.get('Last_Online', '')

        # Safety checks
        if any('namaste' in b.lower() or 'namasthe' in b.lower() for b in bubbles):
            log(f"❌ FATAL SAFETY SKIP: Prohibited greeting in note for {pid}.")
            continue
        if pid not in WHITELIST_PIDS and SC_PATTERNS.search(f"{caste} {name}"):
            log(f"❌ FATAL SAFETY SKIP: SC/ST gate triggered for {pid}.")
            continue

        log(f"\n[{idx}/{len(queue)}] 📤 [Score: {score}] {name} ({pid}) | {age}y | {city}, {country} | {occ}")

        if args.resend_readable:
            # Skip any candidate who declined since initial send
            prev_conn = dispatched.get(pid, {}).get('connect_status', '')
            if args.retry_connects and prev_conn != 'connected' and not quota_limit_connect:
                conn_ok, conn_msg = send_invitation(pid, note, dry_run=args.dry_run)
                if conn_ok:
                    log(f"   🤝 [RETRY CONNECT] Delivered: {conn_msg}")
                    success_conn += 1
                    if not args.dry_run and pid in dispatched:
                        dispatched[pid]['connect_status'] = conn_msg
                else:
                    log(f"   ⚠️ [RETRY CONNECT] {conn_msg}")
                    if 'quota' in conn_msg.lower() or 'limit' in conn_msg.lower():
                        quota_limit_connect = True

            chat_ok, chat_id = send_chat_bubbles(pid, bubbles, dry_run=args.dry_run)
            if chat_ok:
                log(f"   💬 [READABLE BUBBLES x{len(bubbles)}] Delivered! last msg_id: {chat_id}")
                success_chat += 1
            else:
                log(f"   ⚠️ [READABLE BUBBLES] Notice: {chat_id}")

            if not args.dry_run:
                readable_sent[pid] = {
                    'name': name,
                    'bubbles_count': len(bubbles),
                    'status': 'delivered' if chat_ok else chat_id,
                    'sent_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
                }
                mirror_data_file('dispatch_nri_batch4_200_state.json', state)

                live_status = {
                    'batch': 'Batch 4 (NRI 200) — Readable Multi-Bubble Rewrite',
                    'total_target': len(queue),
                    'completed': idx,
                    'progress_pct': round((idx / len(queue)) * 100, 1) if queue else 100.0,
                    'chats_delivered': success_chat,
                    'connects_delivered': success_conn,
                    'last_candidate': f"{name} ({pid})",
                    'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
                }
                mirror_data_file('dispatch_nri_batch4_200_live_status.json', live_status)

                if idx % 20 == 0 and os.path.exists(PORTAL_BUILDER):
                    subprocess.run([sys.executable, PORTAL_BUILDER], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            # Standard fresh dispatch path
            b_ok, b_msg, is_fresh = send_beacon_and_verify(pid, dry_run=args.dry_run)
            log(f"   📡 [BEACON] Profile touch: {b_msg}")
            if not is_fresh:
                log(f"   ⏭️ [SKIPPED] Live state already {b_msg} — preserving clean outreach.")
                skipped_stale += 1
                if not args.dry_run:
                    state['dispatched'][pid] = {
                        'name': name, 'country': country, 'beacon': b_msg,
                        'chat_status': 'skipped_stale', 'connect_status': b_msg,
                        'dispatched_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
                    }
                    mirror_data_file('dispatch_nri_batch4_200_state.json', state)
                continue

            conn_msg = "skipped_quota"
            conn_ok = False
            if not quota_limit_connect:
                conn_ok, conn_msg = send_invitation(pid, note, dry_run=args.dry_run)
                if conn_ok:
                    log(f"   🤝 [CONNECT] High-EQ Invitation delivered: {conn_msg}")
                    success_conn += 1
                else:
                    log(f"   ⚠️ [CONNECT] Invitation response: {conn_msg}")
                    if 'quota' in conn_msg.lower() or 'limit' in conn_msg.lower():
                        quota_limit_connect = True
                        log("   ℹ️ [QUOTA] Daily connect quota reached.")
                        if args.stop_on_quota:
                            log("   🛑 --stop-on-quota active. Stopping cleanly before chat.")
                            break
            else:
                log("   ℹ️ [CONNECT] Quota reached for today — continuing with Direct High-EQ Chat.")

            chat_ok, chat_id = send_chat_bubbles(pid, bubbles, dry_run=args.dry_run)
            if chat_ok:
                log(f"   💬 [CHAT x{len(bubbles)} bubbles] High-EQ messages delivered! last msg_id: {chat_id}")
                success_chat += 1
            else:
                log(f"   ⚠️ [CHAT] Message notice: {chat_id}")

            if not args.dry_run:
                state['dispatched'][pid] = {
                    'name': name,
                    'country': country,
                    'connect_bucket': c.get('Connect_Bucket', ''),
                    'beacon': 'touched' if b_ok else 'failed',
                    'chat_status': 'delivered' if chat_ok else chat_id,
                    'connect_status': conn_msg,
                    'dispatched_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
                }
                readable_sent[pid] = {
                    'name': name,
                    'bubbles_count': len(bubbles),
                    'status': 'delivered' if chat_ok else chat_id,
                    'sent_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
                }
                mirror_data_file('dispatch_nri_batch4_200_state.json', state)

                live_status = {
                    'batch': 'Batch 4 (NRI 200)',
                    'total_target': len(queue),
                    'completed': idx,
                    'progress_pct': round((idx / len(queue)) * 100, 1) if queue else 100.0,
                    'chats_delivered': success_chat,
                    'connects_delivered': success_conn,
                    'skipped_stale': skipped_stale,
                    'last_candidate': f"{name} ({pid})",
                    'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
                }
                mirror_data_file('dispatch_nri_batch4_200_live_status.json', live_status)
                update_master_record(c, conn_msg, chat_ok)

                if idx % 10 == 0 and os.path.exists(PORTAL_BUILDER):
                    subprocess.run([sys.executable, PORTAL_BUILDER], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        if idx < len(queue) and not args.dry_run:
            delay = round(random.uniform(args.min_delay, args.max_delay), 1)
            log(f"   ⏳ Pacing delay: {delay}s...")
            time.sleep(delay)

    if os.path.exists(PORTAL_BUILDER) and not args.dry_run:
        subprocess.run([sys.executable, PORTAL_BUILDER], check=False)

    log("\n" + "=" * 72)
    log("🎉 BATCH 4 DISPATCH RUN COMPLETE!")
    log(f"   Total Queue: {len(queue)} | Connects: {success_conn} | Chats: {success_chat} | Skipped Stale: {skipped_stale}")
    log("=" * 72)


if __name__ == '__main__':
    main()
