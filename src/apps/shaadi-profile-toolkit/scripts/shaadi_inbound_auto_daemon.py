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
SENT_REGISTRY_FILE = os.path.join(DATA_DIR, 'whatsapp_sent_registry.json')
BRIDGE_SENT_REGISTRY_FILE = os.path.join(SERVICE_DIR, 'whatsapp_sent_registry.json')

def load_sent_registry():
    candidates = [
        SENT_REGISTRY_FILE,
        BRIDGE_SENT_REGISTRY_FILE,
        '/home/upc/pradeep-workspace/src/services/whatsapp-bridge/whatsapp_sent_registry.json',
        '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json',
        '/home/upc/shaadi-worktree/src/services/whatsapp-bridge/whatsapp_sent_registry.json',
        '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json'
    ]
    for fpath in candidates:
        if os.path.exists(fpath):
            try:
                with open(fpath, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
    return {'phones': {}, 'profile_ids': {}, 'updated_at': datetime.now().isoformat()}

def save_sent_registry(reg):
    reg['updated_at'] = datetime.now().isoformat()
    all_paths = [
        SENT_REGISTRY_FILE,
        BRIDGE_SENT_REGISTRY_FILE,
        '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json',
        '/home/upc/pradeep-workspace/src/services/whatsapp-bridge/whatsapp_sent_registry.json',
        '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/whatsapp_sent_registry.json',
        '/home/upc/shaadi-worktree/src/services/whatsapp-bridge/whatsapp_sent_registry.json'
    ]
    for fpath in set(all_paths):
        try:
            os.makedirs(os.path.dirname(fpath), exist_ok=True)
            with open(fpath, 'w', encoding='utf-8') as f:
                json.dump(reg, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

def is_already_sent_history(phone=None, pid=None):
    reg = load_sent_registry()
    wa_dispatched = load_json(WHATSAPP_DISPATCHED_FILE, default={})
    queue = load_json(WHATSAPP_QUEUE_FILE, default=[])
    if not isinstance(queue, list):
        queue = []

    # Check PID
    if pid:
        pid_clean = str(pid).strip()
        pid_digits = ''.join(c for c in pid_clean if c.isdigit())
        if pid_clean in wa_dispatched and wa_dispatched[pid_clean].get('status') in ['WhatsApp Dispatched', 'Replied']:
            return True, f"PID {pid_clean} dispatched in whatsapp_dispatched.json"
        if pid_clean in reg.get('profile_ids', {}):
            return True, f"PID {pid_clean} in sent_registry"
        if pid_digits and len(pid_digits) >= 6:
            if any(pid_digits in k and wa_dispatched[k].get('status') in ['WhatsApp Dispatched', 'Replied'] for k in wa_dispatched.keys()):
                return True, f"PID digits {pid_digits} dispatched in whatsapp_dispatched.json"
            if pid_digits in reg.get('profile_ids', {}):
                return True, f"PID digits {pid_digits} in sent_registry"
        for q_item in queue:
            if str(q_item.get('candidate_id', '')).strip() == pid_clean:
                return True, f"PID {pid_clean} currently in outbox queue"

    # Check Phone
    if phone:
        digits = ''.join(c for c in str(phone) if c.isdigit())
        phone10 = digits[-10:] if len(digits) >= 10 else digits
        phone12 = '91' + phone10
        if phone10 in reg.get('phones', {}) or phone12 in reg.get('phones', {}):
            return True, f"Phone +{phone12} in sent_registry"
        for dpid, dinfo in wa_dispatched.items():
            if dinfo.get('status') in ['WhatsApp Dispatched', 'Replied']:
                dp = str(dinfo.get('phone', ''))
                dp_digits = ''.join(c for c in dp if c.isdigit())
                if dp_digits[-10:] == phone10:
                    return True, f"Phone +{phone12} in whatsapp_dispatched under {dpid}"
        for q_item in queue:
            qp = str(q_item.get('phone', ''))
            qp_digits = ''.join(c for c in qp if c.isdigit())
            if qp_digits[-10:] == phone10:
                return True, f"Phone +{phone12} currently in outbox queue"

    return False, ""

LOG_FILE = os.path.join(LOG_DIR, 'inbound_auto_daemon.log')

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f'[{ts}] {msg}'
    print(line)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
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

def save_json(filepath, data):
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        log(f'Error saving {filepath}: {e}')


SC_PATTERNS = re.compile(
    r'\b(?:'
    r'sc|st|scheduled\s*caste|scheduled\s*tribe|'
    r'madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|'
    r'meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|'
    r'bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|'
    r'namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|'
    r'meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|'
    r'lambada|banjara|sugali|yerukula|yanadi|chenchu|koya'
    r')\b',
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

def fetch_live_accepted(member_id, token, app_key, max_pages=12):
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
    url = f'https://ww4.shaadi.com/api/messages/{member_id}?recipient_ids={target_pid}&type=unified'
    req = urllib.request.Request(url, headers=get_headers(token, app_key), method='GET')
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode('utf-8')).get('data', {}).get(target_pid, {})
            msgs = data.get('messages', [])
            sent_replies = [m for m in msgs if m.get('from') == member_id and m.get('type') == 'chat']
            her_msgs = [m for m in msgs if m.get('from') == target_pid]
            latest_inbound_id = her_msgs[0].get('message_id') if her_msgs else ''
            latest_inbound_type = her_msgs[0].get('type', 'chat') if her_msgs else 'chat'
            return len(sent_replies) > 0, latest_inbound_id, latest_inbound_type, msgs
    except Exception as e:
        log(f'Error checking chat status for {target_pid}: {e}')
        return False, '', 'chat', []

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
    clean_phone = ''.join(c for c in phone if c.isdigit())
    if len(clean_phone) < 10:
        log(f"Notice: Invalid or incomplete phone number '{phone}' for {name} ({pid}), skipping queue.")
        return False
    if len(clean_phone) == 10:
        clean_phone = '91' + clean_phone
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
        item_phone = ''.join(c for c in str(item.get('phone', '')) if c.isdigit())
        if item_phone[-10:] == phone10 or item.get('candidate_id') == pid:
            log(f"Message already in active WhatsApp queue for {name} (+{clean_phone}), skipping.")
            return False

    queue.append({
        'phone': clean_phone,
        'name': name,
        'candidate_id': pid,
        'message': message,
        'timestamp': datetime.now().isoformat()
    })
    save_json(WHATSAPP_QUEUE_FILE, queue)
    log(f"-> QUEUED AUTONOMOUS WHATSAPP MESSAGE for {name} ({pid}) at +{clean_phone}")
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

    accepted_items = fetch_live_accepted(member_id, token, app_key)
    log(f'Scanned live inbox: found {len(accepted_items)} accepted connections.')

    for item in accepted_items:
        pb = item.get('profileBrief', {})
        brief_id = pb.get('id')
        conn = item.get('connect', {})
        
        target_pid = conn.get('to') or conn.get('from') or brief_id
        if target_pid == member_id:
            target_pid = conn.get('from') or brief_id

        name = pb.get('Name', {}).get('displayName') or target_pid
        posted_by = item.get('account', {}).get('posted_by', '')
        caste = pb.get('caste', '')
        sub_caste = pb.get('sub_caste', '')

        # STRICT SC/ST EXCLUSION GATE:
        if is_sc_st(pb):
            log(f'-> [EXCLUDED_SC] Rejecting candidate {name} ({target_pid}) - Caste: {caste}/{sub_caste}. Auto-cancelling via API.')
            cancel_connection(member_id, target_pid, token, app_key)
            continue

        # 1. SHAADI CHAT AUTO-REPLY CHECK & DISPATCH
        has_replied, inbound_msg_id, inbound_msg_type, msgs = check_chat_replies_status(member_id, target_pid, token, app_key)
        
        if not has_replied and target_pid not in shaadi_replies:
            log(f'Found pending Shaadi reply for: {name} ({target_pid})')
            if inbound_msg_id:
                mark_message_as_read(member_id, target_pid, inbound_msg_id, inbound_msg_type, token, app_key)

            if 'Parent' in posted_by or 'Guardian' in posted_by:
                chat_msg = (
                    "Hello!\n\n"
                    "Thank you so much for your kind and positive response.\n\n"
                    "We are truly glad you connected with my profile and would love to take this conversation forward.\n\n"
                    f"Since messages on the portal can sometimes experience notification delays, we would be delighted to connect directly on WhatsApp / Phone: {my_whatsapp}.\n\n"
                    "Please let us know if the elders would like to speak or if we can connect on WhatsApp.\n\n"
                    "Looking forward to speaking with you and your family! 😊\n\n"
                    "Warm regards,\nPradeep Thallapelly"
                )
            else:
                first_name = name.split()[0] if name else ''
                greeting = f'Hello {first_name}!' if first_name else 'Hello!'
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

        # 2. WHATSAPP AUTO-DISPATCH
        # Check PID against full sent history
        already_sent_pid, pid_reason = is_already_sent_history(pid=target_pid)
        if already_sent_pid:
            continue

        log(f'Processing WhatsApp dispatch for: {name} ({target_pid})')
        mobile, email = unmask_contact_details(member_id, target_pid, token, app_key)
        if not mobile and brief_id and brief_id != target_pid:
            mobile, email = unmask_contact_details(member_id, brief_id, token, app_key)

        if not mobile:
            # Fallback: Extract 10-digit Indian mobile from chat / connect messages
            for m in msgs:
                txt = m.get('message_text') or m.get('message') or ''
                matches = re.findall(r'[6-9]\d{9}', txt)
                if matches:
                    mobile = matches[0]
                    log(f'-> Extracted phone +91 {mobile} from message text of {name} ({target_pid})')
                    break

        if not mobile:
            log(f'Notice: No mobile number available for {name} ({target_pid}).')
            continue

        log(f'-> Unmasked verified phone for {name}: +91 {mobile} (Email: {email})')

        # STRICT ONCE-ONLY CHECK ON UNMASKED MOBILE
        already_sent_phone, phone_reason = is_already_sent_history(phone=mobile, pid=target_pid)
        if already_sent_phone:
            log(f'🛑 [STRICT DEDUPLICATION] Contact +91 {mobile} for {name} ({target_pid}) was ALREADY sent in history ({phone_reason}). Never sending again.')
            clean_digits = ''.join(c for c in mobile if c.isdigit())
            p10 = clean_digits[-10:]
            wa_dispatched[target_pid] = {
                'name': name,
                'phone': '91' + p10,
                'email': email,
                'profile_id': target_pid,
                'queued_at': datetime.now().isoformat(),
                'status': 'already_sent_in_history'
            }
            save_json(WHATSAPP_DISPATCHED_FILE, wa_dispatched)
            continue

        wa_template = templates.get('whatsapp_intro')
        if not wa_template:
            wa_template = (
                'Hello!\n\n'
                'This is Pradeep Thallapelly from Shaadi.com.\n\n'
                'You can view my complete profile here:\n'
                '🔗 https://my.shaadi.com/profile?profileid=MSHj5543545\n\n'
                'Thank you so much for your kind response and for suggesting we take the conversation forward. '
                'Reaching out directly here on WhatsApp as messages on the portal can often experience delays.\n\n'
                'I am a Senior Data Engineer based in Hyderabad (working remotely). '
                'Would be delighted to share any additional details you or your family might need, '
                'or arrange a convenient time for an introductory call.\n\n'
                'Looking forward to speaking with you and your family!\n\n'
                'Warm regards,\nPradeep Thallapelly'
            )

        wa_template = re.sub(r'\b(namasthe|namaste|namaskaram)\b', 'Hello', wa_template, flags=re.IGNORECASE)

        queued_ok = queue_whatsapp_message(mobile, name, target_pid, wa_template)
        if queued_ok:
            clean_phone = ''.join(c for c in mobile if c.isdigit())
            if len(clean_phone) == 10:
                clean_phone = '91' + clean_phone
            p10 = clean_phone[-10:]

            wa_dispatched[target_pid] = {
                'name': name,
                'phone': clean_phone,
                'email': email,
                'profile_id': target_pid,
                'queued_at': datetime.now().isoformat(),
                'status': 'queued',
                'message': wa_template
            }
            save_json(WHATSAPP_DISPATCHED_FILE, wa_dispatched)
            log(f'Successfully queued WhatsApp message for {name} ({target_pid}) at +{clean_phone}.')
            if sync_contact_to_crm:
                try:
                    sync_contact_to_crm(mobile, pid=target_pid, name=name, email=email, status='Queued', rebuild=True)
                    log(f'✓ Auto-synced {name} (+{clean_phone}) into WhatsApp CRM & rebuilt dashboards!')
                except Exception as e_sync:
                    log(f'Notice: Error syncing to WhatsApp CRM: {e_sync}')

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
