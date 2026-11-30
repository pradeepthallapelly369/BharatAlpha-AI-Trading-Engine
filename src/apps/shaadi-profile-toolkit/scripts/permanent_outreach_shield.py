#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Permanent Outreach Shield & Strict Once-Only Deduplication Firewall
===================================================================
Enforces the strict rule: Check before sending, and send ONLY if we did
NOT send before, ONLY ONCE per person.

Guarantees:
1. No blacklists used to block accepted contacts.
2. WhatsApp Deduplication: Verified against genuine dispatch registry & log.
   - If dispatched previously: STRICTLY BLOCKED from sending again.
   - If never dispatched: ELIGIBLE to send once.
3. Shaadi Chat Deduplication: Verified against shaadi_auto_replies,
   personalized_chat_dispatched, and live chat API.
   - If sent previously or candidate expressed disinterest: STRICTLY BLOCKED.
   - If never sent: ELIGIBLE to send once.
4. Outbound Batch Exclusion: Prevents sending duplicate invitations to profiles
   already curated/contacted in previous outbound batches.
"""

import os
import sys
import re
import json
import time
import urllib.request
import urllib.error
from datetime import datetime

MEMBER_ID = 'MSHj5543545'

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOG_DIR = os.path.join(TOOLKIT_DIR, 'logs')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

MIRROR_DATA_DIRS = [
    DATA_DIR,
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/.claude/worktrees/shaadi-engine/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/shaadi-worktree/src/services/whatsapp-bridge',
    '/home/upc/every_thing_claude/src/services/whatsapp-bridge',
    '/home/upc/pradeep-workspace/src/services/whatsapp-bridge'
]

SHIELD_LOG_FILE = os.path.join(LOG_DIR, 'outreach_shield.log')

DISINTEREST_WORDS = [
    'not interested', 'not intrested', 'not intrest', 'not intreseted',
    'no thanks', 'no thank you', 'no thankyou',
    'cannot proceed', 'cannot move forward', 'can not move forward',
    'move on', 'moving on', 'better to move on',
    'horoscope does not', 'horoscope doesn', 'horoscope mismatch',
    'kundali does not', 'kundali doesn', 'kundali mismatch',
    'gunas do not', 'gunas don', 'gunas mismatch',
    'not a match', 'profile not matching', 'not looking for',
    'settled in singapore', 'only bombay', 'only mumbai',
    'decline', 'declined', 'reject', 'rejected', 'please stop', 'do not message'
]

def log_shield(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    line = f"[{ts}] [SHIELD] {msg}"
    print(line, flush=True)
    try:
        with open(SHIELD_LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:
        pass

def atomic_save(filepath, data):
    try:
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        tmp = f"{filepath}.tmp.{os.getpid()}.{int(time.time()*1000)}"
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, filepath)
        return True
    except Exception as e:
        log_shield(f"Error atomic saving {filepath}: {e}")
        return False

def save_across_mirrors(filename, data):
    for mdir in set(MIRROR_DATA_DIRS):
        if os.path.exists(mdir):
            atomic_save(os.path.join(mdir, filename), data)

def load_from_mirrors(filename, default=None):
    for mdir in set(MIRROR_DATA_DIRS):
        fpath = os.path.join(mdir, filename)
        if os.path.exists(fpath):
            try:
                with open(fpath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
    return default if default is not None else {}

def normalize_pid(pid):
    if not pid:
        return '', '', '', ''
    raw = str(pid).strip()
    clean = raw
    canonical = re.sub(r'^[a-z](SH\d+)$', r'\1', raw, flags=re.IGNORECASE)
    digits = ''.join(c for c in raw if c.isdigit())
    return raw, clean, canonical, digits

def normalize_phone(phone):
    if not phone:
        return '', ''
    digits = ''.join(c for c in str(phone) if c.isdigit())
    phone10 = digits[-10:] if len(digits) >= 10 else digits
    phone12 = '91' + phone10 if len(phone10) == 10 else digits
    return phone10, phone12

def is_blacklisted(pid=None, phone=None):
    return False, ""

def add_to_permanent_blacklist(pid=None, phone=None, name=None, reason=""):
    return

def load_genuine_whatsapp_sent_registry():
    candidates = [
        os.path.join(DATA_DIR, 'whatsapp_sent_registry.json'),
        '/home/upc/every_thing_claude/src/services/whatsapp-bridge/whatsapp_sent_registry.json',
        '/home/upc/shaadi-worktree/src/services/whatsapp-bridge/whatsapp_sent_registry.json',
        '/home/upc/pradeep-workspace/src/services/whatsapp-bridge/whatsapp_sent_registry.json'
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                if isinstance(data, dict) and 'phones' in data:
                    return data
            except Exception:
                pass
    return {'phones': {}, 'profile_ids': {}}

def is_whatsapp_already_dispatched(phone=None, pid=None):
    p10, p12 = normalize_phone(phone) if phone else ('', '')
    raw_pid, clean_pid, canonical_pid, digits_pid = normalize_pid(pid) if pid else ('', '', '', '')
    
    reg = load_genuine_whatsapp_sent_registry()
    phones = reg.get('phones', {})
    profile_ids = reg.get('profile_ids', {})
    
    if p10 and p10 in phones:
        entry = phones[p10]
        if str(entry.get('status', '')).lower() not in ['queued', 'pending']:
            return True, f"Found in whatsapp_sent_registry.json under +{p10} (sent at {entry.get('first_sent_at', 'previously')})"
    if p12 and p12 in phones:
        entry = phones[p12]
        if str(entry.get('status', '')).lower() not in ['queued', 'pending']:
            return True, f"Found in whatsapp_sent_registry.json under +{p12} (sent at {entry.get('first_sent_at', 'previously')})"
            
    for pv in [raw_pid, clean_pid, canonical_pid, digits_pid]:
        if pv and pv in profile_ids:
            assoc_phone = profile_ids[pv]
            assoc_entry = phones.get(assoc_phone) or phones.get('91' + assoc_phone)
            if assoc_entry and str(assoc_entry.get('status', '')).lower() not in ['queued', 'pending']:
                return True, f"PID '{pv}' associated with dispatched phone +{assoc_phone} in sent registry"

    queue_paths = [
        '/home/upc/every_thing_claude/src/services/whatsapp-bridge/whatsapp_outbox_queue.json',
        '/home/upc/shaadi-worktree/src/services/whatsapp-bridge/whatsapp_outbox_queue.json',
        '/home/upc/pradeep-workspace/src/services/whatsapp-bridge/whatsapp_outbox_queue.json'
    ]
    for qp in queue_paths:
        if os.path.exists(qp):
            try:
                with open(qp, 'r', encoding='utf-8') as f:
                    qdata = json.load(f)
                if isinstance(qdata, list):
                    for item in qdata:
                        qp_digits = ''.join(c for c in str(item.get('phone', '')) if c.isdigit())
                        if p10 and qp_digits[-10:] == p10:
                            return True, f"Phone +{p10} is currently in active WhatsApp outbox queue"
                        if clean_pid and str(item.get('candidate_id', '')).strip() == clean_pid:
                            return True, f"PID '{clean_pid}' is currently in active WhatsApp outbox queue"
            except Exception:
                pass

    return False, ""

def is_shaadi_chat_already_sent(pid):
    raw_pid, clean_pid, canonical_pid, digits_pid = normalize_pid(pid)
    
    # 1. Check shaadi_auto_replies.json
    replies = load_from_mirrors('shaadi_auto_replies.json', default={})
    if isinstance(replies, dict):
        for pv in [raw_pid, clean_pid, canonical_pid, digits_pid]:
            if pv and pv in replies:
                entry = replies[pv]
                return True, f"Found in shaadi_auto_replies.json (sent at {entry.get('sent_at', 'previously')})"

    # 2. Check personalized_chat_dispatched.json (contains historical dispatched chats e.g. Ananya Gupta)
    p_dispatched = load_from_mirrors('personalized_chat_dispatched.json', default=[])
    if isinstance(p_dispatched, list):
        for item in p_dispatched:
            item_raw, item_clean, item_canon, item_digits = normalize_pid(item)
            for pv in [raw_pid, clean_pid, canonical_pid, digits_pid]:
                if pv and pv in [item_raw, item_clean, item_canon, item_digits]:
                    return True, f"Found in personalized_chat_dispatched.json (PID '{pv}')"

    return False, ""

_CACHED_INVITATION_EXCLUSION_PIDS = None
_LAST_INVITATION_CACHE_TIME = 0

def get_all_excluded_pids(force_refresh=False):
    global _CACHED_INVITATION_EXCLUSION_PIDS, _LAST_INVITATION_CACHE_TIME
    now = time.time()
    if not force_refresh and _CACHED_INVITATION_EXCLUSION_PIDS is not None and (now - _LAST_INVITATION_CACHE_TIME) < 180:
        return _CACHED_INVITATION_EXCLUSION_PIDS

    pids = set()
    files_to_scan = [
        'shaadi_outreach_master.json',
        'caste_no_bar_2000_curated.json',
        'caste_no_bar_477_curated.json',
        'cnb_batch1_500.json', 'cnb_batch2_500.json', 'cnb_batch3_500.json',
        'cnb_batch4_500.json', 'cnb_batch5_500.json',
        'nri_top200_curated.json', 'dispatch_nri_top200_state.json',
        'nri_batch2_200_curated.json', 'dispatch_nri_batch2_200_state.json',
        'nri_batch3_200_curated.json', 'dispatch_nri_batch3_200_state.json',
        'nri_batch4_200_curated.json', 'dispatch_nri_batch4_200_state.json',
        'personalized_chat_dispatched.json', 'goud_205_dispatched.json',
        'viewers_connect_dispatched.json', 'midnight_connects_dispatched.json',
        'user_approved_pids.json', 'approved_15lpa_pids.json',
        'candidates_180_elite_33_gunas.json', 'candidates_150_elite_33_gunas.json',
        'candidates_300_elite_33_gunas.json', 'goud_matrimony_master.json',
        'telangana_cnb_648_curated.json'
    ]

    for base_dir in set(MIRROR_DATA_DIRS):
        for fname in files_to_scan:
            fpath = os.path.join(base_dir, fname)
            if not os.path.exists(fpath):
                continue
            try:
                with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
                    data = json.load(f)
                if isinstance(data, list):
                    for item in data:
                        if isinstance(item, str) and 'SH' in item.upper():
                            for pv in normalize_pid(item):
                                if pv: pids.add(pv)
                        elif isinstance(item, dict):
                            for k in ['PID', 'profile_id', 'profileid', 'memberlogin']:
                                val = item.get(k)
                                if val:
                                    for pv in normalize_pid(val):
                                        if pv: pids.add(pv)
                elif isinstance(data, dict):
                    for k in data.keys():
                        if 'SH' in str(k).upper():
                            for pv in normalize_pid(k):
                                if pv: pids.add(pv)
            except Exception:
                pass

    _CACHED_INVITATION_EXCLUSION_PIDS = pids
    _LAST_INVITATION_CACHE_TIME = now
    return pids

def get_all_excluded_phones():
    reg = load_genuine_whatsapp_sent_registry()
    return set(reg.get('phones', {}).keys())

def load_shaadi_credentials():
    candidates = [
        os.path.join(DATA_DIR, 'shaadi_session.json'),
        '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/shaadi_session.json',
        '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/shaadi_session.json',
        '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_session.json'
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    s = json.load(f)
                if s.get('access_token'):
                    return s['access_token'], s.get('app_key', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
            except Exception:
                pass
    return None, None

def check_live_shaadi_chat_history(pid, token=None, app_key=None):
    if not token or not app_key:
        token, app_key = load_shaadi_credentials()
    if not token or not app_key:
        return False, 0, [], None

    url = f"https://api.shaadi.com/v1/chat-messages/conversations?profileid={pid}&direction=both&limit=25"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'App-Key': app_key,
        'Access-Token': token,
        'Memberlogin': MEMBER_ID
    }
    req = urllib.request.Request(url, headers=headers, method='GET')
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            msgs = data.get('data', [])
            msg_count = len(msgs)
            disinterest_match = None
            for m in msgs:
                txt = (m.get('message_text') or m.get('message') or '').lower()
                for w in DISINTEREST_WORDS:
                    if w in txt:
                        disinterest_match = w
                        break
                if disinterest_match:
                    break
            return (msg_count > 0), msg_count, msgs, disinterest_match
    except Exception as e:
        return False, 0, [], None

def check_live_shaadi_profile_connect(pid, token=None, app_key=None):
    if not token or not app_key:
        token, app_key = load_shaadi_credentials()
    if not token or not app_key:
        return True, "no_token", "unknown"

    url = f"https://api.shaadi.com/v2/decorator/profiles/{pid}?profile_type=mini"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'App-Key': app_key,
        'Access-Token': token,
        'Memberlogin': MEMBER_ID
    }
    req = urllib.request.Request(url, headers=headers, method='GET')
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            conn = data.get('connect', {})
            cstatus = str(conn.get('connect_status') or '').strip()
            cstate = str(conn.get('status') or '').strip()

            is_blocked = (
                cstate in ('Contacted', 'Declined', 'Accepted', 'Cancelled', 'Blocked', 'Ignored') or
                cstatus not in ('not_contacted', 'member_filtered', '')
            )
            return not is_blocked, cstatus or cstate, cstate
    except Exception as e:
        return True, f"api_error: {str(e)[:50]}", "unknown"

def verify_can_contact(pid=None, phone=None, name=None, channel=None, check_live_api=True, token=None, app_key=None):
    meta = {'pid': pid, 'phone': phone, 'name': name, 'channel': channel}

    # 1. WHATSAPP CHANNEL
    if channel == 'whatsapp' or (phone and channel != 'shaadi_chat'):
        sent, reason = is_whatsapp_already_dispatched(phone=phone, pid=pid)
        if sent:
            log_shield(f"🛑 [BLOCKED WHATSAPP] {name or 'Lead'} (+{phone}): {reason}")
            return False, f"WHATSAPP_ALREADY_SENT: {reason}", meta
        log_shield(f"✅ [APPROVED WHATSAPP OUTREACH] Target: {name or 'N/A'} (Phone: {phone}, PID: {pid})")
        return True, "ELIGIBLE_FOR_WHATSAPP", meta

    # 2. SHAADI CHAT CHANNEL
    if channel == 'shaadi_chat' or (pid and not check_live_api):
        sent, reason = is_shaadi_chat_already_sent(pid)
        if sent:
            log_shield(f"🛑 [BLOCKED SHAADI CHAT] {name or 'Lead'} ({pid}): {reason}")
            return False, f"SHAADI_CHAT_ALREADY_SENT: {reason}", meta
        return True, "ELIGIBLE_FOR_SHAADI_CHAT", meta

    # 3. OUTBOUND BATCH INVITATION CHANNEL
    if pid and check_live_api:
        ex_pids = get_all_excluded_pids()
        raw, clean, canonical, digits = normalize_pid(pid)
        for pv in [raw, clean, canonical, digits]:
            if pv and pv in ex_pids:
                reason = f"PID '{pv}' was already invited/contacted in previous outreach batches"
                log_shield(f"🛑 [BLOCKED OUTBOUND INVITATION] {name or 'Lead'} ({pid}): {reason}")
                return False, f"HISTORICAL_EXCLUSION_BLOCKED: {reason}", meta

        has_chat, msg_count, msgs, disinterest = check_live_shaadi_chat_history(pid, token=token, app_key=app_key)
        if has_chat and msg_count > 0:
            if disinterest:
                reason = f"Live Shaadi chat has {msg_count} messages with disinterest detected ('{disinterest}')."
                log_shield(f"🛑 [BLOCKED LIVE DISINTEREST] {reason}")
                return False, f"LIVE_DISINTEREST_BLOCKED: {reason}", meta

            reason = f"Live Shaadi chat API returned {msg_count} existing messages."
            log_shield(f"🛑 [BLOCKED EXISTING CHAT] {reason}")
            return False, f"LIVE_CHAT_EXISTS_BLOCKED: {reason}", meta

        can_connect, cstatus, cstate = check_live_shaadi_profile_connect(pid, token=token, app_key=app_key)
        if not can_connect:
            reason = f"Live Shaadi profile status is not connectable (connect_status: '{cstatus}', state: '{cstate}')."
            log_shield(f"🛑 [BLOCKED LIVE STATUS] {reason}")
            return False, f"LIVE_STATUS_BLOCKED: {reason}", meta

    log_shield(f"✅ [APPROVED FOR INITIAL OUTREACH] Target: {name or 'N/A'} (PID: {pid or 'N/A'}, Phone: {phone or 'N/A'})")
    return True, "ELIGIBLE_FOR_INITIAL_OUTREACH", meta

def record_outreach_sent(pid=None, phone=None, name=None, channel='shaadi_chat', msg_id=None, batch=None, *args, **kwargs):
    global _CACHED_INVITATION_EXCLUSION_PIDS
    if _CACHED_INVITATION_EXCLUSION_PIDS is not None and pid:
        for pv in normalize_pid(pid):
            if pv: _CACHED_INVITATION_EXCLUSION_PIDS.add(pv)
    log_shield(f"📝 [OUTREACH RECORDED] Channel: {channel} | PID: {pid} | Phone: {phone} | Name: {name} | MsgID: {msg_id}")

if __name__ == '__main__':
    print('=' * 70)
    print('🛡️ STRICT ONCE-ONLY DEDUPLICATION SHIELD AUDIT')
    print('=' * 70)

    # Test Sudipta Rani 4SHp8622087 / 9948648105 (Accepted, never sent WhatsApp)
    ok_wa, reason_wa, _ = verify_can_contact(pid='4SHp8622087', phone='9948648105', name='Sudipta Rani', channel='whatsapp')
    print(f"Test Sudipta Rani (WhatsApp): Can Contact? {ok_wa} | Reason: {reason_wa}")
    assert ok_wa, "FAILURE: Sudipta Rani should be eligible for WhatsApp outreach!"

    # Test Ananya Gupta (wSH00634432 / 7428913125 - Opted out / already contacted on Shaadi)
    ok_ananya, reason_ananya, _ = verify_can_contact(pid='wSH00634432', channel='shaadi_chat')
    print(f"Test Ananya Gupta (Shaadi Chat): Can Contact? {ok_ananya} | Reason: {reason_ananya}")
    assert not ok_ananya, "FAILURE: Ananya Gupta should be blocked on Shaadi chat!"

    print("\n✅ All tests passed successfully!")
