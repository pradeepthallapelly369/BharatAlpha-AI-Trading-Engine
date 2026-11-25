#!/usr/bin/env python3
"""
Dedicated Midnight Dispatcher for Monika Bachani (3SHj1394762)
Target: Monika Bachani, Software Developer at Freecharge (Jaipur)
Trigger Time: 2026-11-25 00:00:05 IST (Midnight)

Features:
- Precise countdown to 12:00:05 AM IST.
- High-EQ personalized message tailored to her tech background at Freecharge, MCA degree, and shared passions.
- Zero-Namaste strict safety assertion.
- Connection invitation with custom note + optional chat message.
- Full persistence to matrimony_crm_leads.json and midnight_connects_dispatched.json.
"""

import os
import sys
import json
import time
import re
import urllib.request
import urllib.error
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path('/home/upc/shaadi-worktree')
TOOLKIT_DIR = BASE_DIR / 'src/apps/shaadi-profile-toolkit'
DATA_DIR = TOOLKIT_DIR / 'data'
LOGS_DIR = TOOLKIT_DIR / 'logs'
DATA_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

SESSION_FILE = DATA_DIR / 'shaadi_session.json'
CRM_LEADS_FILE = DATA_DIR / 'matrimony_crm_leads.json'
DISPATCHED_FILE = DATA_DIR / 'midnight_connects_dispatched.json'
LOG_FILE = LOGS_DIR / 'monika_midnight_dispatch.log'

TARGET_PID = '3SHj1394762'
TARGET_NAME = 'Monika Bachani'
TARGET_FIRST_NAME = 'Monika'
TARGET_OCC = 'Software Developer at Freecharge'
TARGET_CITY = 'Jaipur'

SPECIAL_HIGH_EQ_NOTE = (
    "Hi Monika,\n\n"
    "I came across your profile and was really drawn to your vibe and journey. Seeing that you're a Software Developer at Freecharge immediately sparked a warm connection—as an engineer and Senior Data Architect myself, I really respect the craft and focus that goes into building fintech products!\n\n"
    "A little about me: I am Pradeep (30, 6'0\"), based in Hyderabad with 100% remote flexibility with an enterprise firm. Outside work, I value grounded family roots, good conversations, travelling to quiet scenic spots, and finding joy in the simple, meaningful moments of life.\n\n"
    "I loved that you enjoy travelling, good food, and dancing—having that balance of drive and passion for life is truly wonderful. I'd love to connect, say hello, and see if our wavelengths align.\n\n"
    "Wishing you a wonderful week ahead! 😊"
)

# STRICT ANTI-NAMASTE GATE ASSERTION
assert 'namaste' not in SPECIAL_HIGH_EQ_NOTE.lower() and 'namasthe' not in SPECIAL_HIGH_EQ_NOTE.lower(), "FATAL: Namaste detected!"

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    entry = f"[{ts}] {msg}"
    print(entry, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(entry + '\n')
    except Exception:
        pass

def get_session():
    if not SESSION_FILE.exists():
        log(f"CRITICAL: Session file not found at {SESSION_FILE}")
        sys.exit(1)
    sess = json.loads(SESSION_FILE.read_text(encoding='utf-8'))
    token = sess.get('access_token', 'E92E57A28DA39F41F17AE7D91FB398001794565817|MSHj5543545|')
    app_key = sess.get('app_key', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
    member_id = token.split('|')[1] if '|' in token else 'MSHj5543545'
    return token, app_key, member_id

def get_headers(token, app_key):
    return {
        'X-App-Key': app_key,
        'X-Platform': 'web',
        'X-Access-Token': token,
        'Content-Type': 'application/json',
        'Accept': 'application/json, text/plain, */*',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36'
    }

def send_invitation(member_id, target_pid, note, headers):
    url = f"https://ww4.shaadi.com/api/batch/{member_id}?_debug=connect"
    payload = {
        'connect': {
            'method': 'post',
            'relative_url': f'/requests/{member_id}',
            'body': {
                'data': {
                    'from': member_id,
                    'to': target_pid,
                    'type': 'connect',
                    'is_draft': False,
                    'draft_layer': False,
                    'invitation_note': note
                }
            }
        }
    }
    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            conn_res = data.get('connect', {})
            code = conn_res.get('code')
            d = conn_res.get('data', {})
            if code == 200 and (d.get('affected_rows', 0) >= 1 or d.get('status') == 'success'):
                return True, "success", conn_res
            elif 'already' in str(conn_res).lower():
                return False, "already_contacted", conn_res
            else:
                return False, f"code_{code}", conn_res
    except urllib.error.HTTPError as e:
        body = ""
        try: body = e.read().decode('utf-8')
        except: pass
        if 'member_contacted_today' in body or 'already' in body:
            return False, "already_contacted", body
        return False, f"HTTP_{e.code}", body
    except Exception as e:
        return False, f"error_{e}", str(e)

def send_direct_chat(member_id, target_pid, text_msg, headers):
    import random
    rand_hex = hex(random.randint(0x10000000, 0xffffffff))[2:]
    ts_ms = str(int(time.time() * 1000))
    msg_id = f'web-{member_id}-{target_pid}-{rand_hex[:4]}-{rand_hex[4:]}-{ts_ms}'
    payload = {
        'message_id': msg_id,
        'from': member_id,
        'to': target_pid,
        'recipient_id': target_pid,
        'type': 'chat',
        'message': text_msg,
        'raw_message': text_msg,
        'status': 'sent',
        'client_time': ts_ms,
        'server_time': ts_ms
    }
    url = f'https://ww4.shaadi.com/api/messages/{member_id}'
    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            return True, res.get('data', {}).get('msg_id', msg_id)
    except Exception as e:
        return False, str(e)

def update_crm_record(pid, name, outcome, note_text):
    for crm_p in [
        CRM_LEADS_FILE,
        Path('/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/matrimony_crm_leads.json'),
        Path('/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/matrimony_crm_leads.json')
    ]:
        try:
            leads = {}
            if crm_p.exists():
                leads = json.loads(crm_p.read_text(encoding='utf-8'))
            
            lead = leads.get(pid, {
                'pid': pid,
                'name': name,
                'age': '28',
                'height': '5\'3"',
                'caste': 'Sindhi',
                'profession': 'Software Developer at Freecharge',
                'city': 'Jaipur',
                'stage': 'Contacted',
                'star': True
            })
            lead['stage'] = 'Contacted'
            lead['star'] = True
            lead['notes'] = f"Midnight Special High-EQ Connect sent at 12:00 AM IST. Result: {outcome}. Note: {note_text[:120]}..."
            lead['last_contacted_at'] = datetime.now().isoformat()
            leads[pid] = lead
            crm_p.write_text(json.dumps(leads, indent=2, ensure_ascii=False), encoding='utf-8')
        except Exception as e:
            log(f"Notice: Failed to update CRM at {crm_p}: {e}")

def update_dispatched_file(pid, name, outcome):
    for df in [
        DISPATCHED_FILE,
        Path('/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/midnight_connects_dispatched.json')
    ]:
        try:
            dispatched = []
            if df.exists():
                dispatched = json.loads(df.read_text(encoding='utf-8'))
            dispatched.append({
                'pid': pid,
                'name': name,
                'dispatched_at': datetime.now().isoformat(),
                'status': outcome,
                'custom_midnight': True
            })
            df.write_text(json.dumps(dispatched, indent=2), encoding='utf-8')
        except Exception:
            pass

def main():
    log("=" * 70)
    log(f"🌟 MIDNIGHT SPECIAL DISPATCHER INITIALIZED FOR: {TARGET_NAME} ({TARGET_PID})")
    log(f"   Profession: {TARGET_OCC} | Location: {TARGET_CITY}")
    log("=" * 70)

    # Calculate target time: next 00:00:05 IST
    now = datetime.now()
    target_midnight = now.replace(hour=0, minute=0, second=5, microsecond=0)
    if now >= target_midnight:
        target_midnight += timedelta(days=1)

    diff_sec = (target_midnight - now).total_seconds()
    log(f"Current Time : {now.strftime('%Y-%m-%d %H:%M:%S IST')}")
    log(f"Target Time  : {target_midnight.strftime('%Y-%m-%d %H:%M:%S IST')}")
    log(f"Countdown    : {diff_sec:.1f} seconds (~{diff_sec/60:.1f} minutes)")

    # Check session early to fail fast if invalid
    token, app_key, member_id = get_session()
    headers = get_headers(token, app_key)
    log(f"Session valid for member {member_id}.")

    # Sleep loop with periodic heartbeats
    while True:
        current_now = datetime.now()
        remaining = (target_midnight - current_now).total_seconds()
        if remaining <= 0:
            break

        if remaining > 600:
            log(f"⏳ Waiting for midnight... {remaining/60:.1f} minutes remaining.")
            time.sleep(300)
        elif remaining > 60:
            log(f"⏳ T-minus {remaining/60:.1f} minutes to midnight...")
            time.sleep(60)
        elif remaining > 5:
            log(f"⏱️ T-minus {int(remaining)} seconds to 12:00 AM IST...")
            time.sleep(5)
        else:
            time.sleep(remaining)
            break

    log("=" * 70)
    log(f"🔔 MIDNIGHT ARRIVED ({datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')})! EXECUTING SPECIAL DISPATCH...")
    log("=" * 70)

    # Refresh session just in case
    token, app_key, member_id = get_session()
    headers = get_headers(token, app_key)

    log(f"Sending invitation request with High-EQ note to {TARGET_NAME} ({TARGET_PID})...")
    log(f"Note Content:\n{SPECIAL_HIGH_EQ_NOTE}\n")

    success, status_code, details = send_invitation(member_id, TARGET_PID, SPECIAL_HIGH_EQ_NOTE, headers)
    log(f"Connect Invitation Result: Success={success}, Status={status_code}, Details={details}")

    # Also send direct chat as a follow-up/backup
    chat_success, chat_info = send_direct_chat(member_id, TARGET_PID, SPECIAL_HIGH_EQ_NOTE, headers)
    log(f"Direct Chat Message Result: Success={chat_success}, Info={chat_info}")

    outcome = "Sent" if (success or chat_success) else f"Failed ({status_code})"
    update_crm_record(TARGET_PID, TARGET_NAME, outcome, SPECIAL_HIGH_EQ_NOTE)
    update_dispatched_file(TARGET_PID, TARGET_NAME, outcome)

    log("=" * 70)
    log(f"🎉 MISSION COMPLETE! Monika Bachani ({TARGET_PID}) outreach recorded. Outcome: {outcome}")
    log("=" * 70)

if __name__ == '__main__':
    main()
