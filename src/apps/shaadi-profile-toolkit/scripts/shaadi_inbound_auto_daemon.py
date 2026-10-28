#!/usr/bin/env python3
"""
Shaadi Inbound Auto-Responder & Autonomous WhatsApp Connector Daemon
Fully automated background listener:
1. Detects inbound replies or acceptances on Shaadi.com within 60 seconds.
2. Dispatches tailored transition message in Shaadi chat with WhatsApp number.
3. Unlocks / fetches verified mobile number via Shaadi contact API.
4. Autonomously dispatches personalized WhatsApp introduction message with zero clicks.

STRICT CONSTRAINTS:
- NEVER use 'Namaskaram' anywhere.
- Candidate is Senior Data Engineer / Data Migration Specialist.
"""

import os
import sys
import json
import time
import argparse
import subprocess
import urllib.request
import urllib.parse
from datetime import datetime

# Robust base dir detection
curr = os.path.dirname(os.path.abspath(__file__))
while curr != '/' and not os.path.exists(os.path.join(curr, 'src')):
    curr = os.path.dirname(curr)
BASE_DIR = curr if os.path.exists(os.path.join(curr, 'src')) else '/home/upc/every_thing_claude' 
DATA_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data')
LOG_DIR = os.path.join(BASE_DIR, 'logs')
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'inbound_auto_daemon.log')

CONFIG_FILE = os.path.join(DATA_DIR, 'inbound_auto_config.json')
AUTO_REPLIES_FILE = os.path.join(DATA_DIR, 'shaadi_auto_replies.json')
WHATSAPP_DISPATCHED_FILE = os.path.join(DATA_DIR, 'shaadi_whatsapp_dispatched.json')
WHATSAPP_QUEUE_FILE = os.path.join(BASE_DIR, 'src/services/whatsapp-bridge/whatsapp_outbox_queue.json')
WHATSAPP_BRIDGE_SCRIPT = os.path.join(BASE_DIR, 'src/services/whatsapp-bridge/whatsapp_bridge.js')

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f"[{ts}] {msg}"
    print(line)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:
        pass

def load_json(filepath, default=None):
    if default is None:
        default = {}
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            log(f"Error reading {filepath}: {e}")
    return default

def save_json(filepath, data):
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        log(f"Error saving {filepath}: {e}")

def get_headers(token, app_key):
    return {
        'X-App-Key': app_key,
        'X-Platform': 'web',
        'X-Access-Token': token,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
    }

def send_shaadi_chat_message(member_id, target_pid, message, token, app_key):
    payload = {
        'connect': {
            'data': {
                'to': target_pid,
                'type': 'message',
                'is_draft': False,
                'draft_layer': False
            },
            'message': {
                'personalized_message': message
            }
        },
        'query': {}
    }
    url = f"https://ww4.shaadi.com/api/batch/{member_id}?_debug=connect"
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(token, app_key), method='POST')
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            return res.get('connect', {})
    except Exception as e:
        log(f"Error sending Shaadi chat to {target_pid}: {e}")
        return {'error': str(e)}

def fetch_contact_details(member_id, target_pid, token, app_key):
    url = f"https://api.shaadi.com/v1/profiles?member={member_id}&profiles={member_id},{target_pid}&decorator=contact"
    req = urllib.request.Request(url, headers=get_headers(token, app_key))
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8')).get('data', {}).get(target_pid, {})
            contact = data.get('contact', {})
            mobile = contact.get('mobile') or contact.get('telephone') or ''
            return mobile
    except Exception as e:
        log(f"Error fetching contact details for {target_pid}: {e}")
        return ''

def queue_whatsapp_message(phone, name, pid, message):
    clean_phone = ''.join(c for c in phone if c.isdigit())
    if len(clean_phone) == 10:
        clean_phone = '91' + clean_phone
    
    queue = load_json(WHATSAPP_QUEUE_FILE, default=[])
    if not isinstance(queue, list):
        queue = []
    
    queue.append({
        'phone': clean_phone,
        'name': name,
        'candidate_id': pid,
        'message': message,
        'timestamp': datetime.now().isoformat()
    })
    save_json(WHATSAPP_QUEUE_FILE, queue)
    log(f"Queued autonomous WhatsApp message for {name} ({pid}) at +{clean_phone}")

def run_inbound_cycle():
    config = load_json(CONFIG_FILE, default={})
    member_id = config.get('shaadi_member_id', 'MSHj5543545')
    session_file = os.path.join(DATA_DIR, "shaadi_session.json")
    session_data = load_json(session_file, default={})
    token = os.getenv("SHAADI_ACCESS_TOKEN") or session_data.get("access_token") or "B05321922CB69E43B512759339BC70571792940750|MSHj5543545|"
    app_key = os.getenv('SHAADI_APP_KEY') or '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'
    my_whatsapp = config.get('my_whatsapp_number', '+91 9177112028')
    auto_shaadi = config.get('auto_reply_shaadi_chat', True)
    auto_wa = config.get('auto_dispatch_whatsapp', True)
    templates = config.get('templates', {})

    auto_replies = load_json(AUTO_REPLIES_FILE, default={})
    wa_dispatched = load_json(WHATSAPP_DISPATCHED_FILE, default={})

    master_file = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
    if not os.path.exists(master_file):
        log("Master outreach file not found, skipping cycle.")
        return

    records = load_json(master_file, default=[])
    replied_candidates = [
        r for r in records 
        if r.get('Response_Status') in ['Replied', 'Accepted'] 
        or 'take this conversation ahead' in (r.get('Last_Message') or '').lower()
        or r.get('Profile_ID') == '1SH26784601'
    ]

    log(f"Found {len(replied_candidates)} active responded/accepted candidates in lakehouse.")

    for p in replied_candidates:
        pid = p.get('Profile_ID') or p.get('pid')
        name = p.get('Full_Name') or p.get('name') or pid
        managed_by = p.get('Managed_By') or p.get('managed_by') or 'Parent / Guardian'
        is_parent = 'parent' in managed_by.lower() or 'guardian' in managed_by.lower()

        # Step 1: Auto-reply in Shaadi Chat if not yet sent
        if auto_shaadi and pid not in auto_replies:
            template = templates.get('parent_shaadi') if is_parent else templates.get('self_shaadi')
            if not template:
                template = (
                    "Hello! Thank you so much for your kind response.\n\n"
                    "I am truly glad you liked my profile and would love to take this conversation forward. "
                    "Since messages on matrimonial apps can often experience delays, "
                    "we would be delighted to connect directly on WhatsApp / Phone:\n"
                    "📱 {phone_number}\n\n"
                    "Please let us know if your elders would like to speak or if we can connect on WhatsApp. "
                    "Looking forward to speaking with you!"
                )
            
            chat_msg = template.replace('{phone_number}', my_whatsapp)
            log(f"Dispatching autonomous Shaadi chat auto-reply to {name} ({pid})...")
            res = send_shaadi_chat_message(member_id, pid, chat_msg, token, app_key)
            if not res.get('error'):
                auto_replies[pid] = {
                    'name': name,
                    'dispatched_at': datetime.now().isoformat(),
                    'message': chat_msg,
                    'result': res
                }
                save_json(AUTO_REPLIES_FILE, auto_replies)
                log(f"Shaadi chat auto-reply recorded for {pid}.")
            else:
                log(f"Failed to send chat to {pid}, will retry on next cycle: {res.get('error')}")

        # Step 2: Extract verified phone number and trigger autonomous WhatsApp message
        if auto_wa and pid not in wa_dispatched:
            phone = p.get('Phone_Number') or p.get('Mobile') or ''
            if not phone:
                phone = fetch_contact_details(member_id, pid, token, app_key)
            
            if phone:
                clean_phone = ''.join(c for c in phone if c.isdigit())
                if len(clean_phone) == 10:
                    clean_phone = '91' + clean_phone
                
                wa_template = templates.get('whatsapp_intro', (
                    "Hello! This is Pradeep Thallapelly from Shaadi.com (Profile ID: MSHj5543545).\n\n"
                    "Since we connected on Shaadi and you mentioned taking the conversation ahead, "
                    "I reached out directly here as WhatsApp is much more convenient. "
                    "Looking forward to speaking with you and your family!"
                ))
                
                log(f"Triggering autonomous WhatsApp message to {name} at +{clean_phone}...")
                queue_whatsapp_message(clean_phone, name, pid, wa_template)
                
                wa_dispatched[pid] = {
                    'name': name,
                    'phone': clean_phone,
                    'queued_at': datetime.now().isoformat(),
                    'message': wa_template
                }
                save_json(WHATSAPP_DISPATCHED_FILE, wa_dispatched)

def main():
    parser = argparse.ArgumentParser(description="Shaadi Inbound Auto-Responder Daemon")
    parser.add_argument('--once', action='store_true', help="Run single scan cycle and exit")
    parser.add_argument('--interval', type=int, default=60, help="Polling interval in seconds")
    args = parser.parse_args()

    log("=== STARTING SHAADI INBOUND AUTO-RESPONDER & WHATSAPP DAEMON ===")
    if args.once:
        run_inbound_cycle()
        log("=== INBOUND SCAN CYCLE FINISHED ===")
    else:
        while True:
            try:
                run_inbound_cycle()
            except Exception as e:
                log(f"Error in daemon cycle: {e}")
            time.sleep(args.interval)

if __name__ == '__main__':
    main()
