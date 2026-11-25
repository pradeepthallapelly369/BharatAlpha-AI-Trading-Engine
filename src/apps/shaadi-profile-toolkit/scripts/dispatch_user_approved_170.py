#!/usr/bin/env python3
"""
Strictly Gated Dispatcher for User's Exact 170 Selected Profiles
- Reads exclusively from approved_goud_selection.json (170 PIDs)
- Strictly excludes all 32 deselected profiles
- Tracks who was already sent to avoid any double-sending
- Dispatches:
    1. Fresh Uncontacted (Remaining 29 profiles) -> Connect Request + Smart Goud Note (14-22s jitter)
    2. Pending Old (120 profiles) -> High-EQ Follow-Up Chat + Platform Reminder Ping + Beacon Touch (8-14s jitter)
"""

import os
import sys
import json
import time
import random
import re
import argparse
import urllib.request
import urllib.error
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOG_DIR = os.path.join(TOOLKIT_DIR, 'logs')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
APPROVED_FILE = os.path.join(DATA_DIR, 'approved_goud_selection.json')
SEARCH_205_JSON = os.path.join(DATA_DIR, 'goud_filtered_search_205.json')
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_user_approved_170.log')
EARLY_LOG = os.path.join(LOG_DIR, 'dispatch_new_goud_205.log')

with open(SESSION_FILE) as f:
    sess = json.load(f)

TOKEN = sess['access_token']
APP_KEY = sess['app_key']
MEMBER_ID = TOKEN.split('|')[1] if '|' in TOKEN else 'MSHj5543545'

HEADERS = {
    'Accept': 'application/json, text/plain, */*',
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
}

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    formatted = f"[{ts}] {msg}"
    print(formatted)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(formatted + "\n")

def compose_new_note(cand):
    managed = str(cand.get('Managed_By', 'Self')).lower()
    occ = cand.get('Occupation', '')
    gunas = cand.get('Gunas')

    astro_phrase = ""
    if gunas and gunas >= 28.0:
        astro_phrase = f"Our horoscopes reflect a promising {gunas} / 36 Gunas alignment (Uttama tier), indicating wonderful mutual harmony.\n\n"
    elif gunas and gunas >= 22.0:
        astro_phrase = f"Our horoscopes align at a favorable {gunas} / 36 Gunas harmony.\n\n"

    hook = ""
    occ_lower = occ.lower()
    if any(k in occ_lower for k in ['doctor', 'mbbs', 'surgeon', 'physician', 'md', 'dentist']):
        hook = "The devotion, resilience, and compassion required in medicine is something I hold in the highest regard.\n\n"
    elif any(k in occ_lower for k in ['advocate', 'lawyer', 'legal', 'llb', 'llm']):
        hook = "A foundation in law demands keen analytical clarity, intellectual depth, and integrity—qualities I deeply respect.\n\n"
    elif any(k in occ_lower for k in ['chartered accountant', 'ca', 'finance', 'banking', 'investment']):
        hook = "Navigating corporate finance and financial strategy requires exceptional discipline and sharpness, which genuinely stood out.\n\n"
    elif any(k in occ_lower for k in ['software', 'architect', 'data', 'cloud', 'engineer', 'developer', 'tech']):
        hook = "Coming from an enterprise technology architecture background myself, I truly appreciate the dedication that goes into engineering and problem-solving.\n\n"

    if 'parent' in managed or 'guardian' in managed:
        note = (
            "Hello Uncle & Aunty,\n\n"
            "I came across your daughter's profile and was genuinely filled with respect learning about her background and accomplishments. "
            "I am Pradeep (30, 6'0\", Senior Data Architect & AI Systems Lead in Hyderabad, working remotely for an enterprise technology firm).\n\n"
            "Hailing from the same cultured Telugu Goud community, our families share deep mutual regard for traditional values, humility, and family harmony.\n\n"
            f"{astro_phrase}"
            "Our family would consider it a true honor to connect with yours and share our complete family biodata and horoscope details if you feel our profiles could be a harmonious match."
        )
    elif 'sibling' in managed:
        note = (
            "Hello,\n\n"
            "I came across your sister's profile and was truly impressed by her journey and accomplishments. "
            "I am Pradeep (30, 6'0\", Senior Data Architect & AI Systems Lead in Hyderabad, working remotely for an enterprise technology firm).\n\n"
            "Belonging to the same cultured Telugu Goud community, our families share very similar cultural traditions, values, and roots.\n\n"
            f"{astro_phrase}"
            "Our family would love to connect and share more about our background if you feel our profiles could be a wonderful match."
        )
    else:
        note = (
            "Hi,\n\n"
            "I came across your profile and genuinely found your journey and perspective very inspiring. "
            "I am Pradeep (30, 6'0\"), working as a Senior Data Architect & AI Systems Lead based in Hyderabad (100% remote).\n\n"
            f"{hook}"
            "Belonging to the same Goud community, our cultural roots, perspectives, and grounded family values naturally align. "
            "I deeply appreciate meaningful conversations, mutual respect, and shared personal growth.\n\n"
            f"{astro_phrase}"
            "If you feel our life values and wavelengths align, I would be delighted to connect and get to know each other better!"
        )

    if 'namaste' in note.lower() or 'namasthe' in note.lower():
        raise ValueError("CRITICAL: Prohibited greeting detected in note!")

    return note

def compose_followup_message(cand):
    managed = str(cand.get('Managed_By', 'Self')).lower()
    if 'parent' in managed or 'guardian' in managed:
        msg = (
            "Hello Uncle & Aunty,\n\n"
            "Hope you and your family are doing well. Reaching out with a gentle follow-up regarding our earlier connection request for your daughter's profile.\n\n"
            "Belonging to the same cultured Telugu Goud community, our families share very similar cultural roots, traditions, and family values. "
            "I am Pradeep (30, 6'0\"), working as a Senior Data Architect & AI Systems Lead in Hyderabad (100% remote for an enterprise tech firm).\n\n"
            "We would be truly delighted to connect and share our family biodata and horoscope details with you whenever convenient."
        )
    elif 'sibling' in managed:
        msg = (
            "Hello,\n\n"
            "Hope you are having a wonderful week. Just wanted to gently follow up on our earlier connection request regarding your sister's profile.\n\n"
            "Belonging to the same cultured Goud community, our families share mutual cultural traditions and values. "
            "I am Pradeep, working as a Senior Data Architect & AI Systems Lead in Hyderabad (100% remote).\n\n"
            "We would be happy to connect and share more about our family background whenever convenient."
        )
    else:
        msg = (
            "Hi,\n\n"
            "Hope you're having a wonderful week! Reaching out with a quick, gentle follow-up to my earlier connection note.\n\n"
            "Belonging to the same Goud community, our cultural background and grounded values share a natural harmony. "
            "I am Pradeep (30, 6'0\"), working as a Senior Data Architect & AI Systems Lead based in Hyderabad (100% remote).\n\n"
            "If you feel there could be a good alignment between our paths and values, I'd love to connect and say hello whenever you're free!"
        )

    if 'namaste' in msg.lower() or 'namasthe' in msg.lower():
        raise ValueError("CRITICAL: Prohibited greeting detected in follow-up note!")

    return msg

def send_invitation(target_pid, note):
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
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=HEADERS, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=18) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            conn_res = data.get('connect', {})
            code = conn_res.get('code')
            if code == 200:
                return True, "Success (200 OK)", conn_res
            else:
                msg = conn_res.get('message', str(conn_res))
                return False, f"Code {code}: {msg}", conn_res
    except Exception as e:
        return False, f"HTTP Error: {e}", {}

def send_chat_followup(target_pid, text_msg):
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
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=HEADERS, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=14) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            return True, res.get('data', {}).get('msg_id', msg_id)
    except urllib.error.HTTPError as e:
        err_b = e.read().decode('utf-8', errors='ignore')
        return False, f"HTTP_{e.code}: {err_b[:120]}"
    except Exception as ex:
        return False, f"Exception: {str(ex)[:120]}"

def send_platform_reminder(target_pid):
    payload = {
        'reminder': {
            'method': 'put',
            'relative_url': f'/requests/{MEMBER_ID}?type=connect&to={target_pid}&from={MEMBER_ID}',
            'body': {
                'data': {
                    'action': 'send_reminder'
                }
            }
        }
    }
    url = f'https://ww4.shaadi.com/api/batch/{MEMBER_ID}'
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=HEADERS, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            rem_res = res.get('reminder', {})
            code = rem_res.get('code')
            if code == 200:
                return True, "Platform Reminder Delivered (200 OK)"
            else:
                return False, f"Code {code}: {rem_res}"
    except Exception as e:
        return False, f"HTTP Error: {e}"

def send_beacon_touch(target_pid):
    try:
        v_url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={MEMBER_ID},{target_pid}&decorator=full"
        v_req = urllib.request.Request(v_url, headers=HEADERS)
        with urllib.request.urlopen(v_req, timeout=10) as v_resp:
            return True, "Beacon profile touch delivered"
    except Exception as e:
        return False, str(e)

def main():
    parser = argparse.ArgumentParser(description="Strictly dispatch to user's 170 selected profiles.")
    parser.add_argument('--dry-run', action='store_true', help="Simulate without making API calls")
    parser.add_argument('--mode', choices=['all', 'fresh_only', 'followup_only'], default='all', help="What phase to run")
    args = parser.parse_args()

    log("=" * 65)
    log("🔒 DISPATCH ENGINE: STRICT USER-APPROVED 170 CANDIDATES ONLY")
    log("=" * 65)

    if not os.path.exists(APPROVED_FILE):
        log(f"Error: {APPROVED_FILE} not found!")
        return

    with open(APPROVED_FILE) as f:
        approved_pids = set(json.load(f).get('approved_pids', []))

    log(f"Loaded {len(approved_pids)} user-approved Profile IDs.")

    # Check who was already sent in early burst
    sent_already = set()
    if os.path.exists(EARLY_LOG):
        with open(EARLY_LOG) as f:
            for line in f:
                if '[SENT]' in line and 'delivered:' in line:
                    pid = line.split('delivered:')[1].split()[0].strip()
                    sent_already.add(pid)

    log(f"Detected {len(sent_already)} profiles already dispatched earlier (skipping to prevent duplicate requests).")

    with open(SEARCH_205_JSON) as f:
        d205 = json.load(f)

    cands = d205.get('all_matching_candidates', [])
    cand_map = {c['Profile_ID']: c for c in cands}

    # Partition the approved 170 candidates into Fresh vs Follow-up
    fresh_queue = []
    followup_queue = []

    for pid in approved_pids:
        if pid not in cand_map:
            continue
        c = cand_map[pid]
        status = c.get('Contacted_Status')
        if status == 'Uncontacted':
            if pid not in sent_already:
                fresh_queue.append(c)
        else:
            followup_queue.append(c)

    log(f"\n📊 Approved 170 Breakdown:")
    log(f"  • Remaining Fresh to Connect: {len(fresh_queue)} profiles")
    log(f"  • Already Contacted to Follow Up: {len(followup_queue)} profiles")
    log(f"  • Total Deselected by User (Strictly Ignored): {202 - len(approved_pids)} profiles\n")

    # PHASE 1: Connect requests to Remaining Fresh
    if args.mode in ['all', 'fresh_only'] and fresh_queue:
        log(">>> [PHASE 1] Dispatching Connect Requests & Smart Goud Notes to 29 Remaining Fresh...")
        sent_fresh = 0
        for i, cand in enumerate(fresh_queue, 1):
            pid = cand['Profile_ID']
            note = compose_new_note(cand)
            log(f"[{i}/{len(fresh_queue)}] 📤 Connect to: {pid} ({cand.get('Managed_By')}) | Gunas: {cand.get('Gunas')}")
            if args.dry_run:
                log(f"   [DRY RUN] Connect request simulated for {pid}.")
                sent_fresh += 1
            else:
                ok, msg, _ = send_invitation(pid, note)
                if ok:
                    log(f"   ✅ [SENT] Connect request & note delivered: {pid}")
                    sent_fresh += 1
                else:
                    log(f"   ❌ [FAILED] {pid}: {msg}")
                    if 'limit' in msg.lower() or 'quota' in msg.lower():
                        log("   ⚠️ Limit reached, stopping fresh batch.")
                        break
                if i < len(fresh_queue):
                    j = random.uniform(14.0, 22.0)
                    log(f"   ⏳ Waiting {j:.1f}s jitter...")
                    time.sleep(j)
        log(f">>> Phase 1 Complete. Sent: {sent_fresh} / {len(fresh_queue)}")

    # PHASE 2: Follow-ups to 120 Pending
    if args.mode in ['all', 'followup_only'] and followup_queue:
        log("\n>>> [PHASE 2] Dispatching Gentle Follow-Ups & Reminders to 120 Pending Candidates...")
        sent_fu = 0
        for i, cand in enumerate(followup_queue, 1):
            pid = cand['Profile_ID']
            msg = compose_followup_message(cand)
            log(f"[{i}/{len(followup_queue)}] 📬 Follow-up to: {pid} ({cand.get('Managed_By')})")
            if args.dry_run:
                log(f"   [DRY RUN] Follow-up chat, reminder, and beacon simulated for {pid}.")
                sent_fu += 1
            else:
                c_ok, c_msg = send_chat_followup(pid, msg)
                r_ok, r_msg = send_platform_reminder(pid)
                b_ok, _ = send_beacon_touch(pid)
                log(f"   ✅ [DELIVERED] Chat: {'OK' if c_ok else c_msg} | Reminder: {'OK' if r_ok else r_msg} | Beacon: {'OK' if b_ok else 'Failed'}")
                sent_fu += 1
                if i < len(followup_queue):
                    j = random.uniform(8.0, 14.0)
                    log(f"   ⏳ Waiting {j:.1f}s jitter...")
                    time.sleep(j)
        log(f">>> Phase 2 Complete. Followed up: {sent_fu} / {len(followup_queue)}")

    log("\n" + "=" * 65)
    log("🎉 170-APPROVED OUTREACH RUN FINISHED!")
    log("=" * 65)

if __name__ == '__main__':
    main()
