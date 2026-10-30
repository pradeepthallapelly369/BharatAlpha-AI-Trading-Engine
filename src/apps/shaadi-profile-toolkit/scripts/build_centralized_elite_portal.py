#!/usr/bin/env python3
"""
Shaadi Elite AI • Unified Centralized Matrimonial Intelligence & CRM Suite Builder
Compiles all distributed dashboards, trackers, and data sources into a single,
self-contained, ultra-responsive, professional elite web application.
"""

import os
import sys
import json
import re
from datetime import datetime

# Path resolution
BASE_DIR = '/home/upc/shaadi-worktree'
DATA_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data')
CLAUDE_DATA_DIR = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'

def load_json(filepath, default=None):
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Warning: error loading {filepath}: {e}")
    return default if default is not None else []

def main():
    print("🚀 Initializing Shaadi Centralized Elite Suite Compiler...")
    
    # 1. Load Data
    master = load_json(os.path.join(DATA_DIR, 'shaadi_outreach_master.json'), [])
    elite33 = load_json(os.path.join(DATA_DIR, 'candidates_180_elite_33_gunas.json'), [])
    above31 = load_json(os.path.join(DATA_DIR, 'candidates_above_31_gunas.json'), [])
    before_batch = load_json(os.path.join(DATA_DIR, 'shaadi_before_batch_manual.json'), [])
    wd = load_json(os.path.join(DATA_DIR, 'whatsapp_dispatched.json'), {})
    ar = load_json(os.path.join(DATA_DIR, 'shaadi_auto_replies.json'), {})
    leads = load_json(os.path.join(DATA_DIR, 'shaadi_inbound_warm_leads.json'), {})
    phone_dir = load_json(os.path.join(DATA_DIR, 'shaadi_phone_directory.json'), {})
    beacons = load_json(os.path.join(DATA_DIR, 'shaadi_visited_beacons.json'), {})
    config = load_json(os.path.join(DATA_DIR, 'inbound_auto_config.json'), {})
    session = load_json(os.path.join(DATA_DIR, 'shaadi_session.json'), {})

    # Read WhatsApp bridge log to capture exact real-time dispatch delivery statuses
    wa_log_text = ""
    wa_log_path = '/home/upc/every_thing_claude/src/services/whatsapp-bridge/whatsapp_bridge.log'
    if os.path.exists(wa_log_path):
        try:
            with open(wa_log_path, 'r', encoding='utf-8', errors='ignore') as f:
                wa_log_text = f.read()
        except Exception as e:
            print(f"Log read warning: {e}")

    # Build Master Quick-Lookup Index by Profile ID
    by_pid = {}
    for r in master:
        pid = r.get('Profile_ID')
        if pid:
            by_pid[pid] = r
            # also index normalized
            by_pid[re.sub(r'^[a-zA-Z]+', '', pid)] = r

    for r in before_batch:
        pid = r.get('Profile_ID')
        if pid and pid not in by_pid:
            by_pid[pid] = r

    # 2. Enrich WhatsApp Leads
    wa_leads = []
    seen_lead_keys = set()

    # Pre-seed verified phone directory
    for raw_phone, info in phone_dir.items():
        pid = info.get('pid', '')
        name = info.get('name', 'Contact')
        email = info.get('email', '')
        ph = info.get('phone', raw_phone)
        clean_ph = re.sub(r'\D', '', ph)
        if not clean_ph.startswith('91') and len(clean_ph) == 10:
            clean_ph = '91' + clean_ph
            
        m_rec = by_pid.get(pid, {})
        status = 'Verified In Directory'
        if f'Dispatched to +{clean_ph} successfully' in wa_log_text or f'Dispatched to +{raw_phone} successfully' in wa_log_text:
            status = '✅ Delivered on WhatsApp'
        elif f'Error sending to +{clean_ph}' in wa_log_text or f'Error sending to +{raw_phone}' in wa_log_text:
            status = '⚠️ Failed (Invalid / No LID)'

        wa_leads.append({
            'pid': pid,
            'name': name,
            'phone': ph,
            'clean_phone': clean_ph,
            'email': email,
            'status': status,
            'source': 'Verified Directory',
            'caste': m_rec.get('Caste', ''),
            'occupation': m_rec.get('Occupation', ''),
            'city': m_rec.get('City', ''),
            'gunas': m_rec.get('Kundali_Score', 33.0),
            'photo': m_rec.get('Photo_Thumbnail') or m_rec.get('Photo_URL', ''),
            'profile_url': m_rec.get('Profile_URL') or f"https://my.shaadi.com/profile?profileid={pid}"
        })
        seen_lead_keys.add(clean_ph)
        if pid: seen_lead_keys.add(pid)

    # Dispatched Leads
    for pid, d in wd.items():
        name = d.get('name', 'Contact')
        ph = str(d.get('phone', ''))
        clean_ph = re.sub(r'\D', '', ph)
        if not clean_ph.startswith('91') and len(clean_ph) == 10:
            clean_ph = '91' + clean_ph

        if clean_ph in seen_lead_keys or pid in seen_lead_keys:
            continue

        m_rec = by_pid.get(pid, {})
        status = 'Dispatched'
        if f'Dispatched to +{clean_ph} successfully' in wa_log_text or f'Dispatched to +{ph} successfully' in wa_log_text:
            status = '✅ Delivered on WhatsApp'
        elif f'Error sending to +{clean_ph}' in wa_log_text or f'Error sending to +{ph}' in wa_log_text:
            status = '⚠️ Failed (Invalid / No LID)'

        wa_leads.append({
            'pid': pid,
            'name': name,
            'phone': ph,
            'clean_phone': clean_ph,
            'email': d.get('email', ''),
            'status': status,
            'source': 'Daemon Outreach',
            'queued_at': d.get('queued_at', ''),
            'caste': m_rec.get('Caste', ''),
            'occupation': m_rec.get('Occupation', ''),
            'city': m_rec.get('City', ''),
            'gunas': m_rec.get('Kundali_Score', 33.0),
            'photo': m_rec.get('Photo_Thumbnail') or m_rec.get('Photo_URL', ''),
            'profile_url': m_rec.get('Profile_URL') or f"https://my.shaadi.com/profile?profileid={pid}"
        })
        seen_lead_keys.add(clean_ph)
        seen_lead_keys.add(pid)

    # Auto Replies
    for pid, r in ar.items():
        if pid in seen_lead_keys:
            continue
        m_rec = by_pid.get(pid, {})
        wa_leads.append({
            'pid': pid,
            'name': r.get('name', 'Accepted Connection'),
            'phone': 'Pending Extraction',
            'clean_phone': '',
            'email': '',
            'status': '💬 Shaadi Chat Replied',
            'source': 'Live Portal Chat',
            'queued_at': r.get('sent_at', ''),
            'caste': m_rec.get('Caste', ''),
            'occupation': m_rec.get('Occupation', ''),
            'city': m_rec.get('City', ''),
            'gunas': m_rec.get('Kundali_Score', 33.0),
            'photo': m_rec.get('Photo_Thumbnail') or m_rec.get('Photo_URL', ''),
            'profile_url': m_rec.get('Profile_URL') or f"https://my.shaadi.com/profile?profileid={pid}"
        })
        seen_lead_keys.add(pid)

    # Enrich 180 Elite Pool with photos and links
    for c in elite33:
        pid = c.get('pid')
        if pid in by_pid:
            mr = by_pid[pid]
            if not c.get('photo_url') and mr.get('Photo_Thumbnail'):
                c['photo_url'] = mr['Photo_Thumbnail']
            if not c.get('profile_url') and mr.get('Profile_URL'):
                c['profile_url'] = mr['Profile_URL']
            if mr.get('Delivery_Status'):
                c['delivery_status'] = mr['Delivery_Status']
            if mr.get('Response_Status'):
                c['response_status'] = mr['Response_Status']

    # Enrich Above 31 Pool
    for c in above31:
        pid = c.get('pid')
        if pid in by_pid:
            mr = by_pid[pid]
            if not c.get('photo_url') and mr.get('Photo_Thumbnail'):
                c['photo_url'] = mr['Photo_Thumbnail']
            if not c.get('profile_url') and mr.get('Profile_URL'):
                c['profile_url'] = mr['Profile_URL']
            c['contacted'] = mr.get('Delivery_Status') == 'Delivered' or mr.get('Response_Status') in ['Invited', 'Accepted', 'Awaiting Reply']

    # Filter top 150 recent beacons for performance
    beacon_list = []
    if isinstance(beacons, dict):
        for b_pid, b_data in list(beacons.items())[-150:]:
            beacon_list.append(b_data)
    elif isinstance(beacons, list):
        beacon_list = beacons[-150:]

    # Prepare JSON serializations
    js_master = json.dumps(master, ensure_ascii=False)
    js_elite33 = json.dumps(elite33, ensure_ascii=False)
    js_above31 = json.dumps(above31, ensure_ascii=False)
    js_before_batch = json.dumps(before_batch, ensure_ascii=False)
    js_wa_leads = json.dumps(wa_leads, ensure_ascii=False)
    js_inbound_leads = json.dumps(leads if isinstance(leads, list) else list(leads.values()), ensure_ascii=False)
    js_beacons = json.dumps(beacon_list, ensure_ascii=False)
    js_config = json.dumps(config, ensure_ascii=False)
    js_session = json.dumps(session, ensure_ascii=False)

    print(f"Data compiled: {len(master)} Master, {len(elite33)} Elite 33, {len(above31)} Above 31, {len(before_batch)} Before-Batch, {len(wa_leads)} WhatsApp Leads.")

    # Now write the master HTML template
    # (continued in next block)

if __name__ == '__main__':
    main()
