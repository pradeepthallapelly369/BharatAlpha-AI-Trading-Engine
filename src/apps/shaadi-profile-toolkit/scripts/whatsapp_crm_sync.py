#!/usr/bin/env python3
"""
📱 Autonomous WhatsApp CRM Synchronization Engine
Ensures every WhatsApp message sent (via daemon, outbox queue, CLI, or directly from phone/web)
is automatically registered, deduplicated, enriched with Shaadi dossier data,
and rendered live in the WhatsApp CRM across all dashboards.
"""

import os
import sys
import json
import re
import argparse
from datetime import datetime
import time
import subprocess

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(SCRIPT_DIR, '../../../../src/apps')):
    WORKSPACE_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, '../../../../'))
else:
    WORKSPACE_ROOT = '/home/upc/every_thing_claude'

DATA_DIRS = [
    os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/data'),
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data'
]

SERVICE_DIRS = [
    os.path.join(WORKSPACE_ROOT, 'src/services/whatsapp-bridge'),
    '/home/upc/pradeep-workspace/src/services/whatsapp-bridge',
    '/home/upc/shaadi-worktree/src/services/whatsapp-bridge'
]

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
        print(f"Error atomic saving {filepath}: {e}")
        return False

def load_json_multi(filename, default=None):
    if filename == 'whatsapp_sent_registry.json':
        best_data = {'phones': {}, 'profile_ids': {}, 'updated_at': datetime.now().isoformat()}
        max_count = 0
        all_dirs = DATA_DIRS + SERVICE_DIRS
        check_paths = [os.path.join(d, filename) for d in all_dirs]
        check_paths += [os.path.join(d, 'whatsapp_sent_registry_master_backup.json') for d in all_dirs]
        for p in list(dict.fromkeys(check_paths)):
            if os.path.exists(p):
                try:
                    with open(p, 'r', encoding='utf-8') as f:
                        d = json.load(f)
                        if isinstance(d, dict):
                            p_cnt = len(d.get('phones', {}))
                            if p_cnt > max_count:
                                max_count = p_cnt
                                best_data = d
                except Exception:
                    pass
        if max_count >= 200:
            return best_data
        if default is not None:
            return default
        return best_data

    for d in DATA_DIRS + SERVICE_DIRS:
        p = os.path.join(d, filename)
        if os.path.exists(p):
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
    return default if default is not None else {}

def save_json_multi(filename, data, is_service=False):
    target_dirs = SERVICE_DIRS if is_service else DATA_DIRS

    if filename == 'whatsapp_sent_registry.json' and isinstance(data, dict):
        current_reg = load_json_multi('whatsapp_sent_registry.json', default={})
        curr_phones = current_reg.get('phones', {})
        curr_pids = current_reg.get('profile_ids', {})

        new_phones = data.setdefault('phones', {})
        new_pids = data.setdefault('profile_ids', {})

        if len(new_phones) < len(curr_phones):
            print(f"PROTECTION: Merging {len(curr_phones)} disk phones into {len(new_phones)} incoming phones")
            for k, v in curr_phones.items():
                if k not in new_phones:
                    new_phones[k] = v
            for k, v in curr_pids.items():
                if k not in new_pids:
                    new_pids[k] = v
            data['phones'] = new_phones
            data['profile_ids'] = new_pids

        data['updated_at'] = datetime.now().isoformat()

        all_dirs = set(SERVICE_DIRS + DATA_DIRS)
        for d in all_dirs:
            p = os.path.join(d, filename)
            backup_p = os.path.join(d, 'whatsapp_sent_registry_master_backup.json')
            atomic_save_json(p, data)
            atomic_save_json(backup_p, data)
        return

    for d in set(target_dirs):
        p = os.path.join(d, filename)
        atomic_save_json(p, data)

_LID_MAP = None

def get_lid_mapping():
    global _LID_MAP
    if _LID_MAP is None:
        _LID_MAP = load_json_multi("whatsapp_lid_mapping.json", default={})
    return _LID_MAP

def clean_phone_number(raw):
    if not raw:
        return ""
    s = str(raw).replace("@c.us", "").replace("@lid", "").strip()
    digits = "".join(c for c in s if c.isdigit())
    if not digits:
        return ""
    
    mapping = get_lid_mapping()
    if s in mapping:
        return mapping[s].get("phone10", "")
    if digits in mapping:
        return mapping[digits].get("phone10", "")
    if len(digits) >= 10 and digits[-10:] in mapping:
        return mapping[digits[-10:]].get("phone10", "")
        
    if len(digits) >= 10:
        p10 = digits[-10:]
        if p10[0] in "6789":
            return p10
        return ""
    return "" 

def sync_contact_to_crm(phone, pid=None, name=None, email=None, status='WhatsApp Dispatched', sent_at=None, message_id='sent_ok', rebuild=True):
    phone10 = clean_phone_number(phone)
    if not phone10:
        return False, "Invalid phone number"

    now_iso = sent_at or datetime.now().isoformat()
    phone12 = '91' + phone10

    # Load master for candidate enrichment
    master = load_json_multi('shaadi_outreach_master.json', default=[])
    by_pid = {r.get('Profile_ID'): r for r in master if r.get('Profile_ID')}
    by_phone = {clean_phone_number(r.get('Phone') or r.get('Clean_Phone')): r for r in master if clean_phone_number(r.get('Phone') or r.get('Clean_Phone'))}

    prof = by_pid.get(pid, {}) or by_phone.get(phone10, {})
    resolved_pid = pid or prof.get('Profile_ID', '')
    
    clean_name = name or prof.get('Full_Name') or ''
    if not clean_name or clean_name.startswith(('Lead', 'SH', '0SH', '1SH', '2SH', '3SH', '4SH', '5SH', '6SH', '7SH', '8SH', '9SH', 'PSH', 'VSH', 'GSH', 'nSH')):
        if prof.get('Full_Name'):
            clean_name = prof.get('Full_Name')
        elif not clean_name:
            clean_name = f'Lead {phone10}'

    clean_email = email or prof.get('email', '')

    # 1. Update shaadi_phone_directory.json
    phone_dir = load_json_multi('shaadi_phone_directory.json', default={})
    existing = phone_dir.get(phone10, {})

    phone_dir[phone10] = {
        'phone': phone10,
        'full_phone': f'+91 {phone10}',
        'name': clean_name if (clean_name and not clean_name.startswith(('Lead', 'SH', '0SH', '1SH', '2SH', '3SH', '4SH', '5SH', '6SH', '7SH', '8SH', '9SH', 'PSH', 'VSH', 'GSH', 'nSH'))) else (existing.get('name') or clean_name),
        'pid': resolved_pid or existing.get('pid', ''),
        'email': clean_email or existing.get('email', ''),
        'source': 'whatsapp_crm_sync',
        'status': status or existing.get('status', 'WhatsApp Dispatched'),
        'sent_at': existing.get('sent_at') or now_iso,
        'last_activity': now_iso,
        'message_id': message_id or existing.get('message_id', 'sent_ok'),
        'profile_url': f'https://my.shaadi.com/profile?profileid={resolved_pid}' if (resolved_pid and not str(resolved_pid).startswith('inbound_')) else (existing.get('profile_url') or 'https://my.shaadi.com')
    }
    save_json_multi('shaadi_phone_directory.json', phone_dir)

    # 2. Update whatsapp_dispatched.json
    wd = load_json_multi('whatsapp_dispatched.json', default={})
    d_key = resolved_pid or phone10
    if d_key not in wd:
        wd[d_key] = {
            'name': clean_name,
            'phone': phone12,
            'email': clean_email,
            'profile_id': resolved_pid,
            'queued_at': now_iso,
            'sent_at': now_iso,
            'status': status,
            'message_id': message_id
        }
    else:
        wd[d_key]['status'] = status
        wd[d_key]['sent_at'] = now_iso
        if resolved_pid:
            wd[d_key]['profile_id'] = resolved_pid
    save_json_multi('whatsapp_dispatched.json', wd)

    # 3. Update sent_registry.json ONLY if actually Dispatched or Sent or Replied
    if status in ['WhatsApp Dispatched', 'Sent', 'Replied']:
        sr = load_json_multi('whatsapp_sent_registry.json', default={'phones': {}, 'profile_ids': {}, 'updated_at': now_iso})
        if 'phones' not in sr: sr['phones'] = {}
        if 'profile_ids' not in sr: sr['profile_ids'] = {}

        sr_entry = sr['phones'].get(phone10, {})
        sr_entry.update({
            'phone10': phone10,
            'full_phone': phone12,
            'profile_id': resolved_pid or sr_entry.get('profile_id', 'unknown'),
            'name': clean_name or sr_entry.get('name', 'Unknown'),
            'first_sent_at': sr_entry.get('first_sent_at', now_iso),
            'last_sent_at': now_iso,
            'send_count': (sr_entry.get('send_count', 0) + 1),
            'message_id': message_id
        })
        sr['phones'][phone10] = sr_entry
        sr['phones'][phone12] = sr_entry
        if resolved_pid:
            sr['profile_ids'][str(resolved_pid)] = phone10

        save_json_multi('whatsapp_sent_registry.json', sr, is_service=True)
        save_json_multi('whatsapp_sent_registry.json', sr, is_service=False)

    # 4. Update shaadi_outreach_master.json if match
    if prof:
        master_updated = False
        for item in master:
            if item.get('Profile_ID') == resolved_pid or clean_phone_number(item.get('Phone') or item.get('Clean_Phone')) == phone10:
                item['Phone'] = f'+91 {phone10}'
                item['Clean_Phone'] = phone10
                item['WhatsApp_Sent'] = True
                if status == 'Replied':
                    item['Response_Status'] = 'Replied'
                elif not item.get('Response_Status') or item.get('Response_Status') in ['Pending', 'Auto-Dispatched']:
                    item['Response_Status'] = 'WhatsApp Contacted'
                # NEW: Auto-sync Accepted status to WhatsApp CRM
                elif status == 'Accepted' or item.get('Response_Status') == 'Accepted':
                    item['Response_Status'] = 'Accepted'
                master_updated = True
                break
        if master_updated:
            save_json_multi('shaadi_outreach_master.json', master)

    # 5. Auto-sync Accepted status to WhatsApp CRM files
    if prof and resolved_pid:
        # Sync to whatsapp_dispatched.json
        wd = load_json_multi('whatsapp_dispatched.json', default={})
        d_key = resolved_pid
        if d_key not in wd:
            wd[d_key] = {
                'name': clean_name,
                'phone': f'+91 {phone10}',
                'email': clean_email,
                'profile_id': resolved_pid,
                'queued_at': now_iso,
                'sent_at': now_iso,
                'status': 'Accepted' if (status == 'Accepted' or item.get('Response_Status') == 'Accepted') else 'WhatsApp Dispatched',
                'message_id': message_id
            }
        else:
            wd[d_key]['status'] = 'Accepted' if (status == 'Accepted' or item.get('Response_Status') == 'Accepted') else wd[d_key].get('status', 'WhatsApp Dispatched')
            wd[d_key]['sent_at'] = now_iso
        save_json_multi('whatsapp_dispatched.json', wd)

        # Sync to whatsapp_sent_registry.json
        sr = load_json_multi('whatsapp_sent_registry.json', default={'phones': {}, 'profile_ids': {}, 'updated_at': now_iso})
        if 'phones' not in sr: sr['phones'] = {}
        if 'profile_ids' not in sr: sr['profile_ids'] = {}
        sr_entry = sr['phones'].get(phone10, {})
        if status == 'Accepted' or (sr_entry.get('status') != 'Accepted' and item.get('Response_Status') == 'Accepted'):
            sr_entry.update({
                'phone10': phone10,
                'full_phone': phone12,
                'profile_id': resolved_pid or sr_entry.get('profile_id', 'unknown'),
                'name': clean_name or sr_entry.get('name', 'Unknown'),
                'first_sent_at': sr_entry.get('first_sent_at', now_iso),
                'last_sent_at': now_iso,
                'send_count': sr_entry.get('send_count', 0) + 1,
                'message_id': message_id,
                'status': 'Accepted'
            })
        sr['phones'][phone10] = sr_entry
        if resolved_pid:
            sr['profile_ids'][str(resolved_pid)] = phone10
        save_json_multi('whatsapp_sent_registry.json', sr, is_service=True)
        save_json_multi('whatsapp_sent_registry.json', sr, is_service=False)

    if rebuild:
        trigger_portal_build()

    return True, f"Successfully synced +91 {phone10} ({clean_name}) into WhatsApp CRM"

def sync_all_whatsapp_sources(rebuild=True):
    print("Beginning Universal WhatsApp CRM Reconciliation...")
    phone_dir = load_json_multi('shaadi_phone_directory.json', default={})
    wd = load_json_multi('whatsapp_dispatched.json', default={})
    sr = load_json_multi('whatsapp_sent_registry.json', default={})
    master = load_json_multi('shaadi_outreach_master.json', default=[])
    queue = load_json_multi('whatsapp_outbox_queue.json', default=[])

    master_by_pid = {r.get('Profile_ID'): r for r in master if r.get('Profile_ID')}
    master_by_phone = {clean_phone_number(r.get('Phone') or r.get('Clean_Phone')): r for r in master if clean_phone_number(r.get('Phone') or r.get('Clean_Phone'))}

    normalized = {}

    def ingest_entry(raw_phone, pid, name, email, status, sent_at, source):
        phone10 = clean_phone_number(raw_phone)
        if not phone10:
            return
        
        prof = master_by_pid.get(pid, {}) or master_by_phone.get(phone10, {})
        resolved_pid = pid or prof.get('Profile_ID', '')

        clean_name = name or prof.get('Full_Name') or ''
        lid_map = get_lid_mapping()
        lid_info = lid_map.get(str(raw_phone)) or lid_map.get(phone10)
        if lid_info and lid_info.get('name') and (not clean_name or clean_name.startswith('Lead')):
            clean_name = f"{lid_info['name']} ({phone10})"
        elif not clean_name or clean_name.startswith(('Lead', 'SH', '0SH', '1SH', '2SH', '3SH', '4SH', '5SH', '6SH', '7SH', '8SH', '9SH', 'PSH', 'VSH', 'GSH', 'nSH')):
            if prof.get('Full_Name'):
                clean_name = prof.get('Full_Name')
            elif not clean_name:
                clean_name = f'Lead {phone10}'

        clean_email = email or prof.get('email', '')
        clean_status = status or 'WhatsApp Dispatched'
        if clean_status in ['queued', 'dispatched', 'dispatched_ok', 'sent']:
            clean_status = 'WhatsApp Dispatched'

        entry = normalized.setdefault(phone10, {
            'phone': phone10,
            'full_phone': f'+91 {phone10}',
            'name': clean_name,
            'pid': resolved_pid,
            'email': clean_email,
            'source': source,
            'status': clean_status,
            'sent_at': sent_at or '',
            'message_id': 'sent_ok',
            'profile_url': f'https://my.shaadi.com/profile?profileid={resolved_pid}' if resolved_pid else 'https://my.shaadi.com'
        })

        if not entry.get('pid') and resolved_pid:
            entry['pid'] = resolved_pid
            entry['profile_url'] = f'https://my.shaadi.com/profile?profileid={resolved_pid}'
        if entry.get('name', '').startswith(('Lead', 'SH', '0SH', '1SH', '2SH', '3SH', '4SH', '5SH', '6SH', '7SH', '8SH', '9SH', 'PSH', 'VSH', 'GSH', 'nSH')) and clean_name and not clean_name.startswith(('Lead', 'SH', '0SH', '1SH', '2SH', '3SH', '4SH', '5SH', '6SH', '7SH', '8SH', '9SH', 'PSH', 'VSH', 'GSH', 'nSH')):
            entry['name'] = clean_name
        if not entry.get('email') and clean_email:
            entry['email'] = clean_email
        if not entry.get('sent_at') and sent_at:
            entry['sent_at'] = sent_at

    # 1. Ingest existing phone_dir
    for k, v in phone_dir.items():
        p = v.get('phone') or v.get('full_phone') or k
        ingest_entry(p, v.get('pid'), v.get('name'), v.get('email'), v.get('status'), v.get('sent_at'), v.get('source', 'shaadi_phone_directory'))

    # 2. Ingest whatsapp_dispatched
    for pid, v in wd.items():
        ingest_entry(v.get('phone'), pid, v.get('name'), v.get('email'), v.get('status'), v.get('sent_at') or v.get('queued_at'), 'whatsapp_dispatched')

    # 3. Ingest whatsapp_sent_registry
    sr_phones = sr.get('phones', {}) if isinstance(sr, dict) else {}
    for ph, v in sr_phones.items():
        ingest_entry(ph, v.get('profile_id'), v.get('name'), '', 'WhatsApp Dispatched', v.get('last_sent_at'), 'whatsapp_sent_registry')

    # 3.5. Ingest whatsapp_bridge.log
    for sd in SERVICE_DIRS:
        blog = os.path.join(sd, 'whatsapp_bridge.log')
        if os.path.exists(blog):
            try:
                with open(blog, 'r', encoding='utf-8', errors='ignore') as f:
                    txt = f.read()
                matches = re.findall(r'\[(.*?)\]\s+\[Daemon\]\s+Resolving recipient ID for ([^(]+)\s*\(\+?(\d+)\)', txt)
                for ts, name, raw_p in matches:
                    name = name.strip()
                    if name and name not in ['Lead', 'Contact']:
                        ingest_entry(raw_p, None, name, '', 'WhatsApp Dispatched', ts, 'whatsapp_bridge_log')
            except Exception:
                pass

    # 4. Ingest active queue
    if isinstance(queue, list):
        for q in queue:
            ingest_entry(q.get('phone'), q.get('candidate_id'), q.get('name'), '', 'WhatsApp Dispatched', q.get('timestamp'), 'outbox_queue')

    # 5. Ingest master - propagate Accepted status
    for m in master:
        ph = m.get('Phone') or m.get('Clean_Phone') or ''
        st = str(m.get('Response_Status') or '')
        wa = m.get('WhatsApp_Sent')
        if wa or any(k in st for k in ['Contacted', 'Replied', 'Accepted', 'Sent']):
            # Propagate Accepted status to CRM files
            if st == 'Accepted':
                ingest_entry(ph, m.get('Profile_ID'), m.get('Full_Name'), m.get('email'), 'Accepted', '', 'shaadi_outreach_master_master')
            else:
                ingest_entry(ph, m.get('Profile_ID'), m.get('Full_Name'), m.get('email'), st, '', 'shaadi_outreach_master')

    # Save synchronized phone_dir across all locations
    save_json_multi('shaadi_phone_directory.json', normalized)
    print(f"✓ Saved {len(normalized)} normalized, fully-enriched contacts to shaadi_phone_directory.json")

    # Sync back to master - ensure Accepted is preserved
    master_updated = False
    for item in master:
        pid = item.get('Profile_ID')
        item_ph = clean_phone_number(item.get('Phone') or item.get('Clean_Phone'))
        contact = normalized.get(item_ph)
        if not contact and pid:
            for p10, c in normalized.items():
                if c.get('pid') == pid:
                    contact = c
                    item_ph = p10
                    break
        if contact and item_ph:
            if item.get('Phone') != f'+91 {item_ph}':
                item['Phone'] = f'+91 {item_ph}'
                item['Clean_Phone'] = item_ph
                item['WhatsApp_Sent'] = True
                master_updated = True
        # Preserve Accepted status from master if CRM doesn't have it
        if item.get('Response_Status') != 'Accepted' and st == 'Accepted':
            item['Response_Status'] = 'Accepted'
            master_updated = True
    if master_updated:
        save_json_multi('shaadi_outreach_master.json', master)
        print("✓ Synchronized phone numbers & WhatsApp status into shaadi_outreach_master.json")

    if rebuild:
        trigger_portal_build()

    return normalized

def trigger_portal_build():
    build_script = os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/scripts/build_unified_command_portal.py')
    if not os.path.exists(build_script):
        build_script = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/scripts/build_unified_command_portal.py'
    
    if os.path.exists(build_script):
        print(f"Triggering unified command portal rebuild: {build_script}")
        try:
            subprocess.run([sys.executable, build_script], check=True)
            print("✓ Portals and WhatsApp CRM regenerated successfully!")
        except Exception as e:
            print(f"Error rebuilding portal: {e}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="WhatsApp CRM Sync Engine")
    parser.add_argument('--phone', type=str, help="10-digit phone number to sync")
    parser.add_argument('--pid', type=str, help="Candidate Profile ID")
    parser.add_argument('--name', type=str, help="Candidate Full Name")
    parser.add_argument('--email', type=str, help="Candidate Email")
    parser.add_argument('--status', type=str, default="WhatsApp Dispatched", help="Status tag")
    parser.add_argument('--no-rebuild', action='store_true', help="Skip portal build")

    args = parser.parse_args()

    if args.phone:
        ok, msg = sync_contact_to_crm(
            phone=args.phone,
            pid=args.pid,
            name=args.name,
            email=args.email,
            status=args.status,
            rebuild=not args.no_rebuild
        )
        print(msg)
    else:
        sync_all_whatsapp_sources(rebuild=not args.no_rebuild)
