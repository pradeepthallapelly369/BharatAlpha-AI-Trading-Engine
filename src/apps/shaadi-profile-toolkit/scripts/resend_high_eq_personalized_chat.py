#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Deliver Deep High-EQ Personalized Chat Messages to Contacted Candidates
- Targets candidates dispatched in today's Batch 1 run (150 profiles)
- Generates 100% custom, role-specific, education-specific, and bio-reflective message per candidate
- Sends directly via Shaadi Chat API (https://ww4.shaadi.com/api/messages/{MEMBER_ID})
- Strict NO NAMASTE enforcement
- Updates Master Outreach Lakehouse with atomic safe writes
- Safe human anti-bot pacing (8-14s jitter)
"""

import os, sys, json, time, random, re, argparse, urllib.request
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from high_eq_personalization_engine import generate_high_eq_personalized_note

DATA_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'
]
PRIMARY_DATA_DIR = DATA_DIRS[0]

STATE_FILE = os.path.join(PRIMARY_DATA_DIR, 'dispatch_cnb_2000_session_state.json')
CURATED_FILE = os.path.join(PRIMARY_DATA_DIR, 'caste_no_bar_2000_curated.json')
CHAT_TRACKER_FILE = os.path.join(PRIMARY_DATA_DIR, 'personalized_chat_dispatched.json')

MASTER_FILES = [
    os.path.join(PRIMARY_DATA_DIR, 'shaadi_outreach_master.json'),
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json'
]

LOG_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs'
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'personalized_chat_resend.log')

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

def send_chat_message(target_pid, text_msg, dry_run=False):
    if dry_run:
        log(f"  [DRY-RUN] Would send chat message to {target_pid} ({len(text_msg)} chars)")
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
        return False, f"HTTP_{e.code}: {err_b[:120]}"
    except Exception as ex:
        return False, f"Exception: {str(ex)[:120]}"

def atomic_save_json(filepath, data):
    tmp_path = filepath + f".tmp_{os.getpid()}"
    try:
        with open(tmp_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, filepath)
    except Exception as e:
        log(f"⚠️ Error saving {filepath}: {e}")
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass

def main():
    parser = argparse.ArgumentParser(description="Deliver Personalized High-EQ Chat Messages")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without calling Shaadi API")
    parser.add_argument("--limit", type=int, default=0, help="Max candidates to send to (0 = all)")
    args = parser.parse_args()

    log("=" * 75)
    log("💌 STARTING HIGH-EQ PERSONALIZED CHAT MESSAGE DELIVERY ENGINE")
    log("=" * 75)

    # 1. Load candidate dictionary
    with open(CURATED_FILE, 'r', encoding='utf-8') as f:
        candidates = json.load(f)
    candidate_map = {c['PID']: c for c in candidates if 'PID' in c}

    # 2. Load already dispatched PIDs
    with open(STATE_FILE, 'r', encoding='utf-8') as f:
        state = json.load(f)
    dispatched_pids = [p for p in state.get('dispatched_pids', []) if p != '1SH47005806']

    # 3. Load chat tracker
    already_chatted = set()
    if os.path.exists(CHAT_TRACKER_FILE):
        try:
            with open(CHAT_TRACKER_FILE, 'r') as f:
                already_chatted = set(json.load(f))
        except Exception:
            pass

    targets = [p for p in dispatched_pids if p not in already_chatted and p in candidate_map]
    if args.limit > 0:
        targets = targets[:args.limit]

    log(f"📊 Dispatched Today: {len(dispatched_pids)} | Already Chatted: {len(already_chatted)} | Targets Remaining: {len(targets)}")

    if not targets:
        log("🎉 All dispatched candidates have already received their high-EQ personalized message!")
        return

    # In-memory master caches
    master_caches = {}
    if not args.dry_run:
        for mf in MASTER_FILES:
            if os.path.exists(mf):
                try:
                    with open(mf, 'r', encoding='utf-8') as f:
                        master_caches[mf] = json.load(f)
                except Exception as e:
                    log(f"⚠️ Could not load {mf}: {e}")

    sent_count = 0
    for i, pid in enumerate(targets, start=1):
        c = candidate_map[pid]
        raw_name = c.get('Name') or 'Candidate'
        occ = c.get('Occupation') or 'Professional'
        city = c.get('City') or c.get('Location') or 'N/A'

        note = generate_high_eq_personalized_note(c)
        log(f"\n[{i}/{len(targets)}] Delivering custom message to {pid} ({raw_name}) | {occ} | {city}")

        success, res = send_chat_message(pid, note, dry_run=args.dry_run)

        if success:
            log(f"  ✅ DELIVERED to {raw_name} ({pid}) [MsgID: {res}]")
            already_chatted.add(pid)
            sent_count += 1

            if not args.dry_run:
                atomic_save_json(CHAT_TRACKER_FILE, list(already_chatted))

                # Update in-memory masters
                for mf, master in master_caches.items():
                    idx = next((k for k, r in enumerate(master) if (r.get('Profile_ID') == pid or r.get('PID') == pid)), None)
                    if idx is not None:
                        master[idx]['Personalized_Chat_Sent'] = True
                        master[idx]['Personalized_Note'] = note
                        master[idx]['Chat_Msg_ID'] = res
                        master[idx]['Personalized_Timestamp'] = datetime.now().isoformat()

                # Sync masters every 5 sends or on last target
                if sent_count % 5 == 0 or i == len(targets):
                    for mf, master in master_caches.items():
                        atomic_save_json(mf, master)
                    log(f"  💾 Master lakehouse synced ({sent_count} deliveries)")

                # Safe anti-bot human pacing (8-14s)
                delay = round(random.uniform(8.0, 14.0), 1)
                log(f"  ⏱️ Pacing pause: sleeping {delay}s...")
                time.sleep(delay)
        else:
            log(f"  ❌ FAILED for {pid}: {res}")
            time.sleep(3.0)

    # Final sync
    if not args.dry_run:
        for mf, master in master_caches.items():
            atomic_save_json(mf, master)

    log("\n" + "=" * 75)
    log(f"🎉 COMPLETED: Successfully delivered {sent_count} personalized high-EQ messages!")
    log("=" * 75)

if __name__ == '__main__':
    main()
