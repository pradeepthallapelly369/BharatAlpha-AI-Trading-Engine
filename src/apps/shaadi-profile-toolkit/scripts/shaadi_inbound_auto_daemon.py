#!/usr/bin/env python3
import os
import re
import sys
import json
import time
import random
import argparse
import urllib.request
import urllib.error
import subprocess
from permanent_outreach_shield import (
    is_blacklisted,
    add_to_permanent_blacklist,
    verify_can_contact,
    record_outreach_sent
)
from datetime import datetime
try:
    from whatsapp_crm_sync import sync_contact_to_crm
except Exception:
    sync_contact_to_crm = None


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(SCRIPT_DIR, 'src/apps')):
    BASE_DIR = SCRIPT_DIR
else:
    BASE_DIR = '/home/upc/every_thing_claude' 
TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOG_DIR = os.path.join(BASE_DIR, 'logs')
SERVICE_DIR = os.path.join(BASE_DIR, 'src/services/whatsapp-bridge')
os.makedirs(LOG_DIR, exist_ok=True)

CONFIG_FILE = os.path.join(DATA_DIR, 'inbound_auto_config.json')
SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
AUTO_REPLIES_FILE = os.path.join(DATA_DIR, 'shaadi_auto_replies.json')
WHATSAPP_QUEUE_FILE = os.path.join(SERVICE_DIR, 'whatsapp_outbox_queue.json')
WHATSAPP_DISPATCHED_FILE = os.path.join(DATA_DIR, 'whatsapp_dispatched.json')
ACCEPTED_DUMP_FILE = os.path.join(DATA_DIR, 'inbox_accepted_live_dump.json')
PHONE_DIR_FILE = os.path.join(DATA_DIR, 'shaadi_phone_directory.json')
MASTER_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')

MIRROR_DATA_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data'
]

def save_json_with_mirrors(filepath, data):
    save_json(filepath, data)
    fname = os.path.basename(filepath)
    for mdir in MIRROR_DATA_DIRS:
        if os.path.exists(mdir):
            try:
                save_json(os.path.join(mdir, fname), data)
            except Exception:
                pass

def trigger_portal_build():
    build_script = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/scripts/build_unified_command_portal.py'
    if not os.path.exists(build_script):
        build_script = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/scripts/build_unified_command_portal.py'
    if os.path.exists(build_script):
        try:
            import subprocess
            subprocess.run([sys.executable, build_script], check=True)
            log("✓ Portals and WhatsApp CRM regenerated successfully!")
        except Exception as e:
            log(f"Error rebuilding portal: {e}")
SENT_REGISTRY_FILE = os.path.join(DATA_DIR, 'whatsapp_sent_registry.json')
BRIDGE_SENT_REGISTRY_FILE = os.path.join(SERVICE_DIR, 'whatsapp_sent_registry.json')

SENT_REGISTRY_FILES = [
    SENT_REGISTRY_FILE,
    BRIDGE_SENT_REGISTRY_FILE,
    '/home/upc/pradeep-workspace/src/services/whatsapp-bridge/whatsapp_sent_registry.json',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json',
    '/home/upc/shaadi-worktree/src/services/whatsapp-bridge/whatsapp_sent_registry.json',
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json'
]
SENT_REGISTRY_BACKUPS = [
    '/home/upc/pradeep-workspace/src/services/whatsapp-bridge/whatsapp_sent_registry_master_backup.json',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry_master_backup.json',
    '/home/upc/shaadi-worktree/src/services/whatsapp-bridge/whatsapp_sent_registry_master_backup.json',
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry_master_backup.json'
]

LOG_FILE = os.path.join(LOG_DIR, 'inbound_auto_daemon.log')

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f'[{ts}] {msg}'
    print(line)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + chr(10))
    except Exception:
        pass

def load_json(filepath, default=None):
    if not os.path.exists(filepath):
        return default if default is not None else {}
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        log(f'Error loading {filepath}: {e}')
        return default if default is not None else {}

def atomic_save_json(filepath, data):
    try:
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        tmp_path = f"{filepath}.tmp.{os.getpid()}.{int(time.time()*1000)}"
        with open(tmp_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, filepath)
        return True
    except Exception as e:
        log(f'Error atomic saving {filepath}: {e}')
        return False

def save_json(filepath, data):
    return atomic_save_json(filepath, data)

def load_sent_registry():
    best_reg = {'phones': {}, 'profile_ids': {}, 'updated_at': datetime.now().isoformat()}
    max_count = 0

    candidates = list(dict.fromkeys(SENT_REGISTRY_FILES + SENT_REGISTRY_BACKUPS))
    for fpath in candidates:
        if os.path.exists(fpath):
            try:
                with open(fpath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        p_count = len(data.get('phones', {}))
                        if p_count > max_count:
                            max_count = p_count
                            best_reg = data
            except Exception as e:
                log(f"Notice: Failed to load registry candidate {fpath}: {e}")

    # Auto-heal any empty/missing live files if best_reg is populated
    if max_count >= 200:
        for fpath in SENT_REGISTRY_FILES:
            try:
                if not os.path.exists(fpath) or os.path.getsize(fpath) < 100:
                    atomic_save_json(fpath, best_reg)
            except Exception:
                pass

    if 'phones' not in best_reg: best_reg['phones'] = {}
    if 'profile_ids' not in best_reg: best_reg['profile_ids'] = {}

    return best_reg

def save_sent_registry(reg):
    if not isinstance(reg, dict):
        log("CRITICAL: save_sent_registry called with non-dict. Aborting save.")
        return

    # Anti-shrinkage protection
    current_reg = load_sent_registry()
    curr_phones = current_reg.get('phones', {})
    curr_pids = current_reg.get('profile_ids', {})

    new_phones = reg.setdefault('phones', {})
    new_pids = reg.setdefault('profile_ids', {})

    if len(new_phones) < len(curr_phones):
        log(f"PROTECTION: Incoming registry ({len(new_phones)}) < disk registry ({len(curr_phones)}). Merging.")
        for k, v in curr_phones.items():
            if k not in new_phones:
                new_phones[k] = v
        for k, v in curr_pids.items():
            if k not in new_pids:
                new_pids[k] = v
        reg['phones'] = new_phones
        reg['profile_ids'] = new_pids

    reg['updated_at'] = datetime.now().isoformat()

    all_paths = list(dict.fromkeys(SENT_REGISTRY_FILES + SENT_REGISTRY_BACKUPS))
    for fpath in all_paths:
        try:
            atomic_save_json(fpath, reg)
        except Exception as e:
            log(f"Notice: Failed saving registry to {fpath}: {e}")

def is_already_sent_history(phone=None, pid=None):
    # Check Layer 0: Permanent Blacklist
    bl_hit, bl_reason = is_blacklisted(pid=pid, phone=phone)
    if bl_hit:
        return True, f"PERMANENT BLACKLIST BLOCK: {bl_reason}"
    reg = load_sent_registry()
    wa_dispatched = load_json(WHATSAPP_DISPATCHED_FILE, default={})
    queue = load_json(WHATSAPP_QUEUE_FILE, default=[])
    if not isinstance(queue, list):
        queue = []

    phone_dir_path = os.path.join(DATA_DIR, "shaadi_phone_directory.json")
    phone_dir = load_json(phone_dir_path, default={})

    # Helper to check if an entry in sent_registry is actually delivered
    def is_reg_delivered(entry):
        if not entry or not isinstance(entry, dict):
            return False
        st = str(entry.get("status", "")).lower()
        if st in ["queued", "queued_for_dispatch", "pending"]:
            return False
        return entry.get("send_count", 0) > 0 or entry.get("message_id") not in [None, "", "queued"]

    # Check PID across ALL sources
    if pid:
        pid_clean = str(pid).strip()
        pid_digits = "".join(c for c in pid_clean if c.isdigit())

        # 1. wa_dispatched (ONLY if genuinely dispatched, not merely queued)
        if pid_clean in wa_dispatched:
            st = str(wa_dispatched[pid_clean].get("status", "unknown")).lower()
            if st not in ["queued", "queued_for_dispatch", "pending"]:
                return True, f"PID {pid_clean} in whatsapp_dispatched.json (status: {st})"
            # If merely queued, check if currently sitting in active outbox queue
            if any(str(q.get("candidate_id", "")).strip() == pid_clean for q in queue):
                return True, f"PID {pid_clean} currently in outbox queue"

        # 2. Sent registry profile_ids
        if pid_clean in reg.get("profile_ids", {}):
            assoc_p = reg["profile_ids"][pid_clean]
            assoc_entry = reg.get("phones", {}).get(assoc_p, {}) or reg.get("phones", {}).get("91" + assoc_p, {})
            if is_reg_delivered(assoc_entry):
                return True, f"PID {pid_clean} delivered in sent_registry"

        # 3. Digit match in wa_dispatched or sent_registry
        if pid_digits and len(pid_digits) >= 6:
            for k, v in wa_dispatched.items():
                if pid_digits in k:
                    st = str(v.get("status", "")).lower()
                    if st not in ["queued", "queued_for_dispatch", "pending"]:
                        return True, f"PID digits {pid_digits} in whatsapp_dispatched under {k} (status: {v.get("status")})"
            if pid_digits in reg.get("profile_ids", {}):
                assoc_p = reg["profile_ids"][pid_digits]
                assoc_entry = reg.get("phones", {}).get(assoc_p, {}) or reg.get("phones", {}).get("91" + assoc_p, {})
                if is_reg_delivered(assoc_entry):
                    return True, f"PID digits {pid_digits} delivered in sent_registry"

        # 4. Outbox queue
        for q_item in queue:
            if str(q_item.get("candidate_id", "")).strip() == pid_clean:
                return True, f"PID {pid_clean} currently in outbox queue"

        # 5. shaadi_phone_directory
        for p10, pinfo in phone_dir.items():
            if isinstance(pinfo, dict) and str(pinfo.get("pid", "")).strip() == pid_clean:
                st = str(pinfo.get("status", "")).lower()
                if st in ["whatsapp dispatched", "replied", "sent", "inbound whatsapp lead"]:
                    assoc_entry = reg.get("phones", {}).get(p10, {}) or reg.get("phones", {}).get("91" + p10, {})
                    if is_reg_delivered(assoc_entry):
                        return True, f"PID {pid_clean} delivered in shaadi_phone_directory.json"

    # Check Phone across ALL sources
    if phone:
        digits = "".join(c for c in str(phone) if c.isdigit())
        phone10 = digits[-10:] if len(digits) >= 10 else digits
        phone12 = "91" + phone10

        # 1. Sent registry
        p_entry = reg.get("phones", {}).get(phone10) or reg.get("phones", {}).get(phone12)
        if is_reg_delivered(p_entry):
            return True, f"Phone +{phone12} delivered in sent_registry"

        # 2. wa_dispatched
        for dpid, dinfo in wa_dispatched.items():
            dp = str(dinfo.get("phone", ""))
            dp_digits = "".join(c for c in dp if c.isdigit())
            if dp_digits[-10:] == phone10:
                st = str(dinfo.get("status", "unknown")).lower()
                if st not in ["queued", "queued_for_dispatch", "pending"]:
                    return True, f"Phone +{phone12} in whatsapp_dispatched under {dpid} (status: {st})"
                if any("".join(c for c in str(q.get("phone", "")) if c.isdigit())[-10:] == phone10 for q in queue):
                    return True, f"Phone +{phone12} currently in outbox queue"

        # 3. Outbox queue
        for q_item in queue:
            qp = str(q_item.get("phone", ""))
            qp_digits = "".join(c for c in qp if c.isdigit())
            if qp_digits[-10:] == phone10:
                return True, f"Phone +{phone12} currently in outbox queue"

        # 4. shaadi_phone_directory
        pinfo = phone_dir.get(phone10) or phone_dir.get(phone12)
        if pinfo and isinstance(pinfo, dict):
            st = str(pinfo.get("status", "")).lower()
            if st in ["whatsapp dispatched", "replied", "sent", "inbound whatsapp lead"]:
                if is_reg_delivered(p_entry):
                    return True, f"Phone +{phone12} delivered in shaadi_phone_directory.json"

        # 5. Fallback bridge log scan (recent log entries)
        bridge_log_paths = [
            os.path.join(LOG_DIR, "whatsapp_bridge.log"),
            "/home/upc/pradeep-workspace/logs/whatsapp_bridge.log",
            "/home/upc/every_thing_claude/logs/whatsapp_bridge.log"
        ]
        for lp in bridge_log_paths:
            if os.path.exists(lp):
                try:
                    with open(lp, "r", encoding="utf-8", errors="ignore") as lf:
                        lf.seek(max(0, os.path.getsize(lp) - 2000000))
                        content = lf.read()
                        if f"Dispatched to +{phone10} successfully" in content or f"Dispatched to +{phone12} successfully" in content:
                            return True, f"Phone +{phone12} found confirmed dispatched in {os.path.basename(lp)}"
                except Exception:
                    pass

    return False, ""

SC_PATTERNS = re.compile(
    r'(?:'
    r'sc|st|scheduled\s*caste|scheduled\s*tribe|'
    r'madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|'
    r'meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|'
    r'bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|'
    r'namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|'
    r'meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|'
    r'lambada|banjara|sugali|yerukula|yanadi|chenchu|koya'
    r')',
    re.IGNORECASE
)

def is_sc_st(profile):
    if not isinstance(profile, dict):
        return False
    fields = [
        str(profile.get('caste', '') or ''),
        str(profile.get('Caste', '') or ''),
        str(profile.get('sub_caste', '') or ''),
        str(profile.get('Sub_Caste', '') or ''),
        str(profile.get('community', '') or ''),
        str(profile.get('Community', '') or '')
    ]
    combined = ' '.join(fields)
    return bool(SC_PATTERNS.search(combined))

def cancel_connection(member_id, target_pid, token, app_key):
    payload = {
        'cancel': {
            'method': 'put',
            'relative_url': f'/requests/{member_id}',
            'body': {
                'data': {
                    'action': 'cancelled'
                }
            },
            'query': {
                'from': member_id,
                'to': target_pid,
                'type': 'connect'
            }
        }
    }
    url = f'https://ww4.shaadi.com/api/batch/{member_id}?_debug=cancel'
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(token, app_key), method='POST')
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            log(f'-> [AUTO_CANCEL_SC] Cancelled connection for SC profile {target_pid}: {res}')
            return True
    except Exception as e:
        log(f'Error auto-cancelling connection for {target_pid}: {e}')
        return False

def get_headers(token, app_key):
    return {
        'X-App-Key': app_key,
        'X-Platform': 'web',
        'X-Access-Token': token,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
    }

def fetch_live_accepted(member_id, token, app_key, max_pages=25):
    all_accepted = []
    seen_ids = set()
    for page in range(1, max_pages + 1):
        payload = {
            'accepted': {
                'method': 'get',
                'relative_url': f'/inbox/{member_id}?type=connect&action=accepted&page={page}'
            }
        }
        url = f'https://ww4.shaadi.com/api/batch/{member_id}'
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(token, app_key), method='POST')
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                res = json.loads(resp.read().decode('utf-8'))
                items = res.get('accepted', {}).get('data', [])
                if not items:
                    break
                for item in items:
                    pb = item.get('profileBrief', {})
                    brief_id = pb.get('id')
                    conn = item.get('connect', {})
                    pid = conn.get('to') or conn.get('from') or brief_id
                    if pid and pid in seen_ids:
                        continue
                    if pid:
                        seen_ids.add(pid)
                    all_accepted.append(item)
                if len(items) < 10:
                    break
        except Exception as e:
            log(f'Error fetching live accepted inbox (page {page}): {e}')
            break
    return all_accepted

def check_chat_replies_status(member_id, target_pid, token, app_key):
    # Check Permanent Blacklist
    bl_hit, bl_reason = is_blacklisted(pid=target_pid)
    if bl_hit:
        return True, "", "chat", [], True

    url = f"https://ww4.shaadi.com/api/messages/{member_id}?recipient_ids={target_pid}&type=unified"
    req = urllib.request.Request(url, headers=get_headers(token, app_key), method="GET")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8")).get("data", {}).get(target_pid, {})
            msgs = data.get("messages", [])
            sent_replies = [m for m in msgs if m.get("from") == member_id and m.get("type") == "chat"]
            her_msgs = [m for m in msgs if m.get("from") == target_pid]
            latest_inbound_id = her_msgs[0].get("message_id") if her_msgs else ""
            latest_inbound_type = her_msgs[0].get("type", "chat") if her_msgs else "chat"

            # A. Scan for disinterest / negative sentiment in candidate messages
            DISINTEREST_KEYWORDS = [
                'not interested', 'no interest', 'move on', 'not looking', 'profile mismatch',
                'already found', 'got engaged', 'not matching', 'decline', 'declined',
                'all the best', 'good luck', 'all d best', 'stop messaging', "don't message",
                'dont message', 'wrong person', 'looking for someone', 'location preference',
                'horoscope mismatch', 'kundali mismatch', 'not suitable', 'sorry', 'settled in',
                'already married', 'not compatible'
            ]
            for m in her_msgs:
                txt = (m.get("message_text") or m.get("message") or "").lower()
                for kw in DISINTEREST_KEYWORDS:
                    if kw in txt:
                        log(f"🚫 [DISINTEREST DETECTED] Candidate {target_pid} stated: '{kw}' in message '{txt[:80]}'. Auto-blacklisting!")
                        add_to_permanent_blacklist(pid=target_pid, reason=f"Candidate stated disinterest in chat: '{kw}'")
                        if latest_inbound_id:
                            mark_message_as_read(member_id, target_pid, latest_inbound_id, latest_inbound_type, token, app_key)
                        return True, latest_inbound_id, latest_inbound_type, msgs, True

            # B. Strict Once-Only Policy: If we have sent ANY chat message previously, NEVER send another!
            if len(sent_replies) >= 1:
                if latest_inbound_id:
                    mark_message_as_read(member_id, target_pid, latest_inbound_id, latest_inbound_type, token, app_key)
                return True, latest_inbound_id, latest_inbound_type, msgs, False

            # C. If she has sent messages and we haven't replied yet, but haven't sent any chat
            if her_msgs:
                return False, latest_inbound_id, latest_inbound_type, msgs, False
            else:
                # If she has not sent any message yet (accepted without message), check if already replied
                has_replied = any(
                    ("8886551138" in (m.get("message_text") or "") or
                     "WhatsApp" in (m.get("message_text") or "") or
                     "positive response" in (m.get("message_text") or ""))
                    for m in sent_replies
                )
                return has_replied, "", "chat", msgs, False
    except Exception as e:
        log(f"Error checking chat status for {target_pid}: {e}")
        return False, "", "chat", [], False

def mark_message_as_read(member_id, target_pid, msg_id, msg_type, token, app_key):
    if not msg_id:
        return
    ts_ms = str(int(time.time() * 1000))
    payload = {
        'message_id': msg_id,
        'recipient_id': target_pid,
        'type': msg_type,
        'status': 'read',
        'client_time': ts_ms,
        'server_time': ts_ms
    }
    url = f'https://ww4.shaadi.com/api/messages/{member_id}'
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(token, app_key), method='POST')
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            log(f'-> Marked inbound message {msg_id} as read for {target_pid}.')
    except Exception as e:
        log(f'Error marking message as read for {target_pid}: {e}')

def send_shaadi_chat_reply(member_id, target_pid, text_msg, token, app_key):
    rand_hex = hex(random.randint(0x10000000, 0xffffffff))[2:]
    ts_ms = str(int(time.time() * 1000))
    msg_id = f'web-{member_id}-{target_pid}-{rand_hex[:4]}-{rand_hex[4:]}-{ts_ms}'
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
    url = f'https://ww4.shaadi.com/api/messages/{member_id}'
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(token, app_key), method='POST')
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            sent_msg_id = res.get('data', {}).get('msg_id', msg_id)
            log(f'-> SENT SHAADI CHAT REPLY to {target_pid}: msg_id={sent_msg_id}')
            return True, sent_msg_id
    except Exception as e:
        log(f'Error sending Shaadi chat reply to {target_pid}: {e}')
        return False, None

def unmask_contact_details(member_id, target_pid, token, app_key):
    payload = {
        'contacts': {
            'method': 'get',
            'relative_url': f'/contacts/{member_id}?profileids={target_pid}'
        }
    }
    url = f'https://ww4.shaadi.com/api/batch/{member_id}'
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(token, app_key), method='POST')
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            c_data = res.get('contacts', {}).get('data', {}).get(target_pid, {})
            details = c_data.get('details', {})
            mobile = details.get('mobile') or details.get('telephone') or ''
            email = c_data.get('email_privacy', {}).get('emailid') or c_data.get('email', {}).get('emailid') or ''
            digits = ''.join(c for c in mobile if c.isdigit())
            if len(digits) < 10 or 'X' in str(mobile).upper():
                mobile = ''  # Masked or incomplete
            return mobile, email
    except Exception as e:
        log(f'Error unmasking contact for {target_pid}: {e}')
        return '', ''

def queue_whatsapp_message(phone, name, pid, message):
    clean_phone = "".join(c for c in phone if c.isdigit())
    if len(clean_phone) < 10:
        log(f"Notice: Invalid or incomplete phone number '{phone}' for {name} ({pid}), skipping queue.")
        return False
    if len(clean_phone) == 10:
        clean_phone = "91" + clean_phone
    phone10 = clean_phone[-10:]

    # STRICT ONCE-ONLY DEDUPLICATION CHECK
    already_sent, reason = is_already_sent_history(phone=clean_phone, pid=pid)
    if already_sent:
        log(f"🛑 [STRICT DEDUPLICATION] Refusing to queue WhatsApp message for {name} ({pid}) at +{clean_phone} - ALREADY SENT IN HISTORY ({reason}).")
        return False

    queue = load_json(WHATSAPP_QUEUE_FILE, default=[])
    if not isinstance(queue, list):
        queue = []

    for item in queue:
        item_phone = "".join(c for c in str(item.get("phone", "")) if c.isdigit())
        if item_phone[-10:] == phone10 or (pid and item.get("candidate_id") == pid):
            log(f"Message already in active WhatsApp queue for {name} (+{clean_phone}), skipping.")
            return False

    now_iso = datetime.now().isoformat()

    queue.append({
        "phone": clean_phone,
        "name": name,
        "candidate_id": pid,
        "message": message,
        "timestamp": now_iso
    })
    save_json(WHATSAPP_QUEUE_FILE, queue)
    log(f"-> QUEUED AUTONOMOUS WHATSAPP MESSAGE for {name} ({pid}) at +{clean_phone} into active outbox queue")
    return True

def run_inbound_cycle():
    config = load_json(CONFIG_FILE, default={})
    member_id = config.get('shaadi_member_id', 'MSHj5543545')
    session_data = load_json(SESSION_FILE, default={})
    token = os.getenv('SHAADI_ACCESS_TOKEN') or session_data.get('access_token')
    if not token:
        log('No valid Shaadi access token found in session file.')
        return

    app_key = os.getenv('SHAADI_APP_KEY') or session_data.get('app_key') or '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'
    my_whatsapp = config.get('my_whatsapp_number', '+91 8886551138')
    templates = config.get('templates', {})

    wa_dispatched = load_json(WHATSAPP_DISPATCHED_FILE, default={})
    shaadi_replies = load_json(AUTO_REPLIES_FILE, default={})
    accepted_dump = load_json(ACCEPTED_DUMP_FILE, default={})
    phone_dir = load_json(PHONE_DIR_FILE, default={})
    master = load_json(MASTER_FILE, default=[])
    master_by_pid = {r.get('Profile_ID') or r.get('PID'): r for r in master if (r.get('Profile_ID') or r.get('PID'))}

    accepted_items = fetch_live_accepted(member_id, token, app_key, max_pages=35)
    log(f'Scanned live inbox: found {len(accepted_items)} accepted connections.')

    needs_portal_rebuild = False

    for item in accepted_items:
        pb = item.get('profileBrief', {})
        brief_id = pb.get('id')
        conn = item.get('connect', {})
        
        target_pid = conn.get('to') or conn.get('from') or brief_id
        if target_pid == member_id:
            target_pid = conn.get('from') or brief_id
        if not target_pid:
            continue

        name_obj = pb.get('Name', {})
        name = name_obj.get('displayName') if isinstance(name_obj, dict) else (str(name_obj) if name_obj else target_pid)
        posted_by = item.get('account', {}).get('posted_by', '')
        caste = pb.get('caste', '')
        sub_caste = pb.get('sub_caste', '')
        age = pb.get('age', 26)
        height = pb.get('height', '5ft 4in')
        city = pb.get('location', {}).get('city', '') if isinstance(pb.get('location'), dict) else ''
        state = pb.get('location', {}).get('state', '') if isinstance(pb.get('location'), dict) else ''
        income = pb.get('education_and_career', {}).get('annual_income', '') if isinstance(pb.get('education_and_career'), dict) else ''
        occupation = pb.get('education_and_career', {}).get('occupation', '') if isinstance(pb.get('education_and_career'), dict) else ''
        education = pb.get('education_and_career', {}).get('education', '') if isinstance(pb.get('education_and_career'), dict) else ''

        photo = pb.get('photo', '')
        if not photo:
            pdetails = item.get('photo_details', {})
            photos = pdetails.get('photos', [])
            if photos and isinstance(photos, list):
                photo = photos[0].get('medium') or photos[0].get('small') or ''

        # LEVEL 0: PERMANENT BLACKLIST SHIELD (Strict Never Contact)
        bl_hit, bl_reason = is_blacklisted(pid=target_pid)
        if bl_hit:
            log(f"🚫 [SHIELD] Skipping blacklisted candidate {name} ({target_pid}): {bl_reason}")
            continue

        # STRICT SC/ST EXCLUSION GATE:
        if is_sc_st(pb):
            log(f'-> [EXCLUDED_SC] Rejecting candidate {name} ({target_pid}) - Caste: {caste}/{sub_caste}. Auto-cancelling via API.')
            cancel_connection(member_id, target_pid, token, app_key)
            continue

        # 1. SHAADI CHAT AUTO-REPLY CHECK & DISPATCH
        chat_check = check_chat_replies_status(member_id, target_pid, token, app_key)
        has_replied = chat_check[0]
        inbound_msg_id = chat_check[1]
        inbound_msg_type = chat_check[2]
        msgs = chat_check[3]
        is_opted_out = chat_check[4] if len(chat_check) > 4 else False

        if is_opted_out:
            log(f"🛑 [SHIELD] Candidate {name} ({target_pid}) opted out / declined. Skipping all outreach.")
            continue

        can_contact_shaadi, shaadi_block_reason, _ = verify_can_contact(pid=target_pid, name=name, check_live_api=False)
        if not can_contact_shaadi:
            log(f"🛑 [SHIELD] Shaadi chat blocked for {name} ({target_pid}): {shaadi_block_reason}")
            has_replied = True

        if not has_replied and target_pid not in shaadi_replies:
            log(f'Found pending Shaadi reply for: {name} ({target_pid})')
            if inbound_msg_id:
                mark_message_as_read(member_id, target_pid, inbound_msg_id, inbound_msg_type, token, app_key)

            if 'Parent' in posted_by or 'Guardian' in posted_by:
                chat_msg = (
                    "Hello Uncle & Aunty,\n\n"
                    "Thank you so much for your kind and positive response.\n\n"
                    "We are truly glad you connected with my profile and would love to take this conversation forward.\n\n"
                    f"Since messages on the portal can sometimes experience notification delays, we would be delighted to connect directly on WhatsApp / Phone: {my_whatsapp}.\n\n"
                    "Please let us know if the elders would like to speak or if we can connect on WhatsApp.\n\n"
                    "Looking forward to speaking with you and your family! 😊\n\n"
                    "Warm regards,\nPradeep Thallapelly"
                )
            else:
                first_name = name.split()[0] if name else ''
                greeting = f'Hi {first_name},' if first_name else 'Hello!'
                chat_msg = (
                    f"{greeting}\n\n"
                    "Thank you for your kind and positive response.\n\n"
                    "I am really glad you connected with my profile and would love to take our conversation forward.\n\n"
                    f"Since messages here on the portal can sometimes experience delays, please feel free to connect with me directly on WhatsApp / Phone: {my_whatsapp}.\n\n"
                    "Looking forward to speaking with you! 😊\n\n"
                    "Warm regards,\nPradeep Thallapelly"
                )

            chat_msg = re.sub(r'\b(namasthe|namaste|namaskaram)\b', 'Hello', chat_msg, flags=re.IGNORECASE)
            success, msg_id = send_shaadi_chat_reply(member_id, target_pid, chat_msg, token, app_key)
            if success:
                shaadi_replies[target_pid] = {
                    'name': name,
                    'profile_id': target_pid,
                    'sent_at': datetime.now().isoformat(),
                    'message_id': msg_id,
                    'message': chat_msg
                }
                save_json(AUTO_REPLIES_FILE, shaadi_replies)
                record_outreach_sent(pid=target_pid, name=name, channel='shaadi_chat', batch='accepted_inbound')

        # 2. AUTOMATIC CONTACT UNMASKING & WHATSAPP CRM SYNCHRONIZATION
        # Unmasking accepted members costs 0 credits (100% free mutual exchange)
        existing_in_dump = accepted_dump.get(target_pid, {})
        dump_contact = existing_in_dump.get('contact', {})
        existing_phone = dump_contact.get('clean_phone') or dump_contact.get('mobile')
        existing_email = dump_contact.get('email')

        mobile = ''
        email = ''

        if not existing_phone:
            unmasked_mob, unmasked_email = unmask_contact_details(member_id, target_pid, token, app_key)
            if not unmasked_mob and brief_id and brief_id != target_pid:
                unmasked_mob, unmasked_email = unmask_contact_details(member_id, brief_id, token, app_key)

            if not unmasked_mob:
                # Fallback: Extract from inbound messages (never our own sent messages)
                my_digits = ''.join(c for c in my_whatsapp if c.isdigit())[-10:]
                for m in msgs:
                    if m.get('from') == member_id:
                        continue
                    txt = m.get('message_text') or m.get('message') or ''
                    matches = re.findall(r'[6-9]\d{9}', txt)
                    valid_cand_phones = [ph for ph in matches if ph != my_digits]
                    if valid_cand_phones:
                        unmasked_mob = valid_cand_phones[0]
                        log(f'-> Extracted phone +91 {unmasked_mob} from inbound message of {name} ({target_pid})')
                        break

            mobile = unmasked_mob or ''
            email = unmasked_email or ''
        else:
            mobile = existing_phone
            email = existing_email or ''

        clean_digits = ''.join(c for c in str(mobile) if c.isdigit())
        clean_p = clean_digits[-10:] if len(clean_digits) >= 10 else ''

        # Update accepted_dump
        item['contact'] = {
            'mobile': mobile,
            'clean_phone': clean_p,
            'email': email,
            'unmasked_at': datetime.now().isoformat()
        }
        accepted_dump[target_pid] = item

        # Ingest into shaadi_phone_directory.json
        crm_changed = False
        if clean_p and len(clean_p) == 10:
            if clean_p not in phone_dir:
                phone_dir[clean_p] = {
                    'phone': clean_p,
                    'full_phone': f'+91 {clean_p}',
                    'name': name,
                    'pid': target_pid,
                    'email': email,
                    'source': 'accepted_connection',
                    'status': 'Accepted Connection',
                    'sent_at': datetime.now().isoformat(),
                    'message_id': 'accepted_connect',
                    'profile_url': f'https://my.shaadi.com/profile?profileid={target_pid}',
                    'photo': photo,
                    'age': age,
                    'city': city,
                    'state': state,
                    'income': income,
                    'education': education,
                    'occupation': occupation,
                    'caste': caste,
                    'subcaste': sub_caste
                }
                crm_changed = True
                log(f'✓ [AUTO-CRM] Automatically added accepted member: {name} (+91 {clean_p}) to WhatsApp CRM!')
            else:
                entry = phone_dir[clean_p]
                if not entry.get('photo') and photo:
                    entry['photo'] = photo
                    crm_changed = True
                if not entry.get('email') and email:
                    entry['email'] = email
                    crm_changed = True
        else:
            key = f"PID_{target_pid}"
            if key not in phone_dir:
                phone_dir[key] = {
                    'phone': '',
                    'full_phone': 'Shaadi Portal Connect',
                    'name': name,
                    'pid': target_pid,
                    'email': email,
                    'source': 'accepted_connection_chat_only',
                    'status': 'Accepted Connection (Chat Only)',
                    'sent_at': datetime.now().isoformat(),
                    'message_id': 'accepted_connect',
                    'profile_url': f'https://my.shaadi.com/profile?profileid={target_pid}',
                    'photo': photo,
                    'age': age,
                    'city': city,
                    'state': state,
                    'income': income,
                    'education': education,
                    'occupation': occupation,
                    'caste': caste
                }
                crm_changed = True
                log(f'✓ [AUTO-CRM] Automatically added accepted chat-only member: {name} ({target_pid}) to WhatsApp CRM!')

        # Sync back to shaadi_outreach_master.json
        m_rec = master_by_pid.get(target_pid)
        new_rec = None
        if m_rec:
            if m_rec.get('Response_Status') != 'Accepted':
                m_rec['Response_Status'] = 'Accepted'
                m_rec['Delivery_Status'] = 'Accepted'
                crm_changed = True
            if clean_p and not m_rec.get('Phone'):
                m_rec['Phone'] = f'+91 {clean_p}'
                m_rec['Clean_Phone'] = clean_p
                crm_changed = True
            if email and not m_rec.get('Email'):
                m_rec['Email'] = email
                crm_changed = True
        else:
            new_rec = {
                'PID': target_pid,
                'Profile_ID': target_pid,
                'Full_Name': name,
                'Name': name,
                'age': age,
                'Age': age,
                'Height': height,
                'Annual_Salary': income,
                'Income': income,
                'City': city,
                'Location': city,
                'State': state,
                'Education': education,
                'Occupation': occupation,
                'Caste': caste,
                'Subcaste': sub_caste,
                'Response_Status': 'Accepted',
                'Delivery_Status': 'Accepted',
                'Phone': f'+91 {clean_p}' if clean_p else '',
                'Clean_Phone': clean_p,
                'Email': email,
                'email': email,
                'Photo_Thumbnail': photo,
                'Profile_URL': f'https://my.shaadi.com/profile?profileid={target_pid}',
                'Batch': 'Accepted',
                'Outreach_Timestamp': datetime.now().isoformat()
            }
            master.append(new_rec)
            master_by_pid[target_pid] = new_rec
            crm_changed = True

        if crm_changed:
            needs_portal_rebuild = True

        # 3. AUTONOMOUS WHATSAPP QUEUEING (Strict Once-Only on verified 10-digit number)
        if clean_p and len(clean_p) == 10:
            can_contact_wa, wa_block_reason, _ = verify_can_contact(pid=target_pid, phone=clean_p, name=name, check_live_api=False)
            if not can_contact_wa:
                log(f"🛑 [SHIELD] WhatsApp outreach blocked for {name} ({target_pid}, +91 {clean_p}): {wa_block_reason}")
                continue

            already_sent_phone, phone_reason = is_already_sent_history(phone=clean_p, pid=target_pid)
            if already_sent_phone:
                continue

            # Determine recipient context & sanitize name
            target_rec = m_rec if m_rec else new_rec
            cand_posted = (target_rec.get('posted_by') if target_rec else '') or item.get('account', {}).get('posted_by', '') or 'Self'
            posted_lower = cand_posted.lower()
            is_parent = any(k in posted_lower for k in ['parent', 'guardian', 'father', 'mother'])
            is_sibling = any(k in posted_lower for k in ['sibling', 'brother', 'sister'])
            
            clean_name = re.sub(r'^(Dr\.|Dr|Mr\.|Mr|Ms\.|Ms|Mrs\.|Mrs)\s+', '', name or '', flags=re.IGNORECASE).strip()
            is_code = bool(re.match(r'^(?:SH|MSH|DSH|NSH)?[a-zA-Z0-9]{7,15}$', clean_name, re.IGNORECASE))
            first_name = clean_name.split()[0].capitalize() if clean_name and not is_code and clean_name.lower() != 'unknown' else None

            if is_parent:
                cand_ref = f"{first_name}’s" if first_name else "your daughter’s"
                wa_template = (
                    f"Hello Uncle & Aunty,\n\n"
                    f"This is Pradeep Thallapelly reaching out regarding {cand_ref} profile on Shaadi.com ({target_pid}).\n\n"
                    f"You can view my complete profile here:\n"
                    f"🔗 https://my.shaadi.com/profile?profileid=MSHj5543545\n\n"
                    f"Thank you so much for your kind response and for accepting our connection! "
                    f"Reaching out directly on WhatsApp as portal messages can often experience delay.\n\n"
                    f"I am a Senior Data Architect based in Hyderabad (working 100% remote with an enterprise firm). "
                    f"Coming from a cultured Telugu family with Warangal roots, we would be delighted to share our family details, horoscope, or arrange a convenient time for an introductory call.\n\n"
                    f"Looking forward to speaking with you and your family!\n\n"
                    f"Warm regards,\nPradeep Thallapelly"
                )
            elif is_sibling:
                cand_ref = f"{first_name}’s" if first_name else "your sister’s"
                wa_template = (
                    f"Hello,\n\n"
                    f"This is Pradeep Thallapelly reaching out regarding your sister {cand_ref} profile on Shaadi.com ({target_pid}).\n\n"
                    f"You can view my complete profile here:\n"
                    f"🔗 https://my.shaadi.com/profile?profileid=MSHj5543545\n\n"
                    f"Thank you for accepting the connection! Would love to connect and introduce our families to take this forward.\n\n"
                    f"Warm regards,\nPradeep Thallapelly"
                )
            else:
                salutation = f"Hi {first_name}," if first_name else "Hello,"
                wa_template = (
                    f"{salutation}\n\n"
                    f"This is Pradeep Thallapelly reaching out regarding our connection on Shaadi.com ({target_pid}).\n\n"
                    f"You can view my complete profile here:\n"
                    f"🔗 https://my.shaadi.com/profile?profileid=MSHj5543545\n\n"
                    f"Thank you so much for accepting the connection! Reaching out directly on WhatsApp as portal messages can often experience delay.\n\n"
                    f"I am a Senior Data Architect based in Hyderabad (working 100% remote). "
                    f"Would love to connect and arrange a convenient time to speak.\n\n"
                    f"Looking forward to connecting!\n\n"
                    f"Warm regards,\nPradeep Thallapelly"
                )

            if 'namaste' in wa_template.lower() or 'namasthe' in wa_template.lower():
                wa_template = re.sub(r'\b(namaste|namasthe)\b Uncle & Aunty', 'Hello Uncle & Aunty', wa_template, flags=re.IGNORECASE)
                wa_template = re.sub(r'\b(namaste|namasthe)\b', 'Hello', wa_template, flags=re.IGNORECASE)
            assert 'namaste' not in wa_template.lower() and 'namasthe' not in wa_template.lower(), "FATAL: Namaste in WhatsApp template!"

            queued_ok = queue_whatsapp_message(clean_p, name, target_pid, wa_template)
            if queued_ok:
                wa_dispatched[target_pid] = {
                    'name': name,
                    'phone': '91' + clean_p,
                    'email': email,
                    'profile_id': target_pid,
                    'queued_at': datetime.now().isoformat(),
                    'status': 'queued',
                    'message': wa_template
                }
                save_json(WHATSAPP_DISPATCHED_FILE, wa_dispatched)
                record_outreach_sent(pid=target_pid, phone=clean_p, name=name, channel='whatsapp', batch='accepted_inbound')
                log(f'Successfully queued WhatsApp message for {name} ({target_pid}) at +91 {clean_p}.')

    # Rebuild portal if any new accepted profiles were added or updated
    if needs_portal_rebuild:
        save_json_with_mirrors(ACCEPTED_DUMP_FILE, accepted_dump)
        save_json_with_mirrors(PHONE_DIR_FILE, phone_dir)
        save_json_with_mirrors(MASTER_FILE, master)
        log('🔨 Rebuilding Central Portal & WhatsApp CRM Dashboards with newly accepted profiles...')
        trigger_portal_build()
        try:
            sync_script = os.path.join(os.path.dirname(__file__), "sync_accepted_to_crm.py")
            if os.path.exists(sync_script):
                subprocess.run([sys.executable, sync_script], timeout=15)
                log("✓ [AUTO-CRM] Matrimony CRM leads & VCF contacts auto-synced successfully!")
        except Exception as e:
            log(f"Warning: CRM sync in daemon failed: {e}")
        log('🎉 [AUTO-CRM] WhatsApp CRM & portals successfully rebuilt!')

def main():
    parser = argparse.ArgumentParser(description='Shaadi Inbound Auto-Responder Daemon')
    parser.add_argument('--once', action='store_true', help='Run single scan cycle and exit')
    parser.add_argument('--interval', type=int, default=60, help='Polling interval in seconds')
    args = parser.parse_args()

    log('=== STARTING SHAADI INBOUND AUTO-RESPONDER & WHATSAPP DAEMON ===')
    if args.once:
        run_inbound_cycle()
        log('=== INBOUND SCAN CYCLE FINISHED ===')
    else:
        while True:
            try:
                run_inbound_cycle()
            except Exception as e:
                log(f'Error in daemon cycle: {e}')
            time.sleep(args.interval)

if __name__ == '__main__':
    main()
