#!/usr/bin/env python3
"""
High-EQ Follow-Up Dispatcher for Previously Contacted Goud 205 Candidates
- Targets 142 Previously Contacted Candidates who have NOT replied / NOT accepted yet
- Smartly mentions Goud community / same caste connection
- Strictly follows Zero Namaste Rule:
    * Parents: "Hello Uncle & Aunty,"
    * Self: "Hi,"
    * Sibling: "Hello, I came across your sister's profile..."
- Delivers:
    1. High-EQ Follow-up Chat Message via Shaadi Chat API
    2. Official Shaadi Platform Reminder Ping
    3. Profile View Beacon Touch (bumps Pradeep to top of recent visitors)
- Human pacing: 8.0s - 14.0s jitter delay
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
SEARCH_205_JSON = os.path.join(DATA_DIR, 'goud_filtered_search_205.json')
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_followup_goud_205.log')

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

def compose_followup_message(cand):
    managed = str(cand.get('Managed_By', 'Self')).lower()
    occ = cand.get('Occupation', '')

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

    # STRICT ZERO NAMASTE ASSERTION
    if 'namaste' in msg.lower() or 'namasthe' in msg.lower():
        raise ValueError("CRITICAL: Prohibited greeting detected in follow-up note!")

    return msg

def check_live_status(pids):
    status_map = {}
    for i in range(0, len(pids), 10):
        chunk = pids[i:i+10]
        p_param = f"{MEMBER_ID}," + ','.join(chunk)
        url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={p_param}&decorator=full"
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode()).get('data', {})
                for pid in chunk:
                    if pid in data and pid != MEMBER_ID:
                        item = data[pid]
                        conn = item.get('connect', {})
                        rel = item.get('relationship_actions', {})
                        if conn.get('accepted_date'):
                            status_map[pid] = 'accepted'
                        elif conn.get('status') == 'Declined' or conn.get('deleted_by_to') == 1:
                            status_map[pid] = 'declined'
                        else:
                            status_map[pid] = 'pending'
        except Exception as e:
            log(f"Notice polling chunk: {e}")
        time.sleep(0.2)
    return status_map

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
    parser = argparse.ArgumentParser(description="Follow up with old Goud 205 candidates who haven't replied.")
    parser.add_argument('--limit', type=int, default=142, help="Maximum profiles to follow up with")
    parser.add_argument('--dry-run', action='store_true', help="Simulate follow-up without sending")
    args = parser.parse_args()

    log("=" * 65)
    log("🚀 LAUNCHING GOUD 205 GENTLE FOLLOW-UP ENGINE (SMART CASTE MENTION)")
    log("=" * 65)

    if not os.path.exists(SEARCH_205_JSON):
        log("Error: goud_filtered_search_205.json not found.")
        return

    with open(SEARCH_205_JSON) as f:
        d205 = json.load(f)

    candidates = d205.get('all_matching_candidates', [])
    old_candidates = [c for c in candidates if c.get('Contacted_Status') == 'Contacted']

    log(f"Found {len(old_candidates)} previously contacted candidates in 205 search pool.")
    old_pids = [c['Profile_ID'] for c in old_candidates]

    log("Checking live response & acceptance statuses via Shaadi API...")
    status_map = check_live_status(old_pids)

    accepted_pids = {p for p, s in status_map.items() if s == 'accepted'}
    declined_pids = {p for p, s in status_map.items() if s == 'declined'}
    pending_pids = {p for p, s in status_map.items() if s == 'pending'}

    log(f"Live Status Results: {len(accepted_pids)} Accepted | {len(declined_pids)} Declined | {len(pending_pids)} Pending (Awaiting Reply)")

    # Filter to candidates awaiting reply
    pending_candidates = [c for c in old_candidates if c['Profile_ID'] in pending_pids]
    queue_to_process = pending_candidates[:args.limit]
    log(f"Actionable follow-up queue: {len(queue_to_process)} candidates (Batch limit: {args.limit})...\n")

    followed_up_count = 0
    for idx, cand in enumerate(queue_to_process, 1):
        pid = cand['Profile_ID']
        managed = cand.get('Managed_By', 'Self')
        msg = compose_followup_message(cand)

        log(f"[{idx}/{len(queue_to_process)}] 📬 Following up with: {pid} | Managed: {managed}")
        log(f"   Follow-up message preview:\n{msg}\n")

        if args.dry_run:
            log(f"   [DRY RUN] Chat follow-up, reminder, and beacon touch simulated for {pid}.")
            followed_up_count += 1
        else:
            # 1. Send High-EQ Chat follow-up
            chat_ok, chat_status = send_chat_followup(pid, msg)
            if chat_ok:
                log(f"   ✅ [CHAT DELIVERED] High-EQ follow-up message delivered: {pid} (msg_id: {chat_status})")
            else:
                log(f"   ⚠️ [CHAT NOTICE] {pid}: {chat_status}")

            # 2. Send official platform reminder
            rem_ok, rem_status = send_platform_reminder(pid)
            if rem_ok:
                log(f"   ✅ [REMINDER SENT] Platform reminder ping sent: {pid}")
            else:
                log(f"   ⚠️ [REMINDER NOTICE] {pid}: {rem_status}")

            # 3. Send visitor beacon touch
            b_ok, b_status = send_beacon_touch(pid)
            if b_ok:
                log(f"   📡 [BEACON TOUCH] Visitor notification triggered: {pid}")

            followed_up_count += 1

            # Pacing delay
            if idx < len(queue_to_process):
                jitter = random.uniform(8.0, 14.0)
                log(f"   ⏳ Pacing delay: waiting {jitter:.1f}s before next follow-up...")
                time.sleep(jitter)

    log("=" * 65)
    log(f"FOLLOW-UP COMPLETE. Successfully processed: {followed_up_count} / {len(queue_to_process)}")
    log("=" * 65)

if __name__ == '__main__':
    main()
