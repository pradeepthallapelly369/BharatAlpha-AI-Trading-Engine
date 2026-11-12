#!/usr/bin/env python3
"""
Hourly Scheduled Pipeline for Shaadi.com Outreach & Lakehouse
Refreshes:
1. Git Repo (JSON, CSV, Markdown Tracker)
2. Local Excel Tracker in ~/Documents/Shaadi_Outreach_Master_Tracker.xlsx
3. Databricks & Microsoft Fabric OneLake Lakehouse Parquet Tables
4. Interactive Web Dashboard in ~/Documents and repo
"""

import os
import sys
import json
import time
import urllib.request
from datetime import datetime

BASE_DIR = '/home/upc/every_thing_claude'
os.makedirs(os.path.expanduser('~/Documents'), exist_ok=True)
TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOG_DIR = os.path.join(BASE_DIR, 'logs')
os.makedirs(LOG_DIR, exist_ok=True)
log_file = os.path.join(LOG_DIR, 'hourly_shaadi_refresh.log')

def extract_photos(photo_details):
    status = photo_details.get('status', 'no_photo')
    raw_photos = photo_details.get('photos', [])
    real_photos = []
    thumbnails = []
    for item in raw_photos:
        domain = item.get('domain_name') or 'https://img3.shaadi.com'
        large_path = ''
        for key in ['750X1333', '750X1004', '720X1006', '450X600', 'large', 'semilarge', 'medium']:
            val = item.get(key)
            if val and not val.endswith('.gif') and 'photo-request' not in val:
                large_path = val
                break
        thumb_path = ''
        for key in ['250X310', '150X200', '120X120', 'medium', 'semilarge', 'large']:
            val = item.get(key)
            if val and not val.endswith('.gif') and 'photo-request' not in val:
                thumb_path = val
                break
        if large_path:
            full_large = large_path if large_path.startswith('http') else f"{domain.rstrip('/')}/{large_path.lstrip('/')}"
            full_thumb = thumb_path if thumb_path.startswith('http') else f"{domain.rstrip('/')}/{thumb_path.lstrip('/')}"
            real_photos.append(full_large)
            thumbnails.append(full_thumb)
    is_blurred = status == 'only_when_i_contact' or (real_photos and '_blur' in real_photos[0])
    return {
        'Photo_Thumbnail': thumbnails[0] if thumbnails else '',
        'Photo_List': real_photos,
        'Photo_Count': len(real_photos),
        'Photo_Status': 'blurred' if is_blurred else ('show_photo' if real_photos else ('photo_request' if status == 'photo_request' else 'no_photo'))
    }

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f"[{ts}] {msg}"
    print(line)
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(line + '\n')

log("=== STARTING HOURLY SHAADI OUTREACH & LAKEHOUSE REFRESH ===")

# 1. Fetch updated status from Shaadi API
token = 'C1AB213EC5577362B1D3E746CA5676051793449185|MSHj5543545|'
session_file = os.path.join(DATA_DIR, 'shaadi_session.json')
if os.path.exists(session_file):
    try:
        with open(session_file) as sf:
            sdata = json.load(sf)
            token = sdata.get('access_token', token)
    except Exception:
        pass
app_key = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'
headers = {
    'X-App-Key': app_key,
    'X-Platform': 'web',
    'X-Access-Token': token,
    'User-Agent': 'Mozilla/5.0'
}

master_json_path = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
if not os.path.exists(master_json_path):
    log("Master JSON not found, skipping sync.")
    sys.exit(0)

with open(master_json_path, 'r', encoding='utf-8') as f:
    master_records = json.load(f)

pids = [r.get('Profile_ID') or r.get('profile_id') for r in master_records if r.get('Profile_ID') or r.get('profile_id')]
log(f"Polling live connection & response status for {len(pids)} profiles...")

live_connect_data = {}
for i in range(0, len(pids), 10):
    batch = pids[i:i+10]
    p_param = 'MSHj5543545,' + ','.join(batch)
    url = f"https://api.shaadi.com/v1/profiles?member=MSHj5543545&profiles={p_param}&decorator=full"
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode()).get('data', {})
            live_connect_data.update(data)
    except Exception as e:
        log(f"Error fetching batch {i}: {e}")

# 1.5 Fetch live accepted inbox directly to ensure 100% accuracy
log("Fetching live accepted connections from Shaadi inbox...")
live_accepted_map = {}
for page in range(1, 25):
    body = {'req': {'method': 'get', 'relative_url': f'/inbox/MSHj5543545?type=connect&action=accepted&page={page}'}}
    url = 'https://ww4.shaadi.com/api/batch/MSHj5543545'
    post_headers = {**headers, 'Content-Type': 'application/json'}
    req = urllib.request.Request(url, data=json.dumps(body).encode('utf-8'), headers=post_headers, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode())
            data = res.get('req', {}).get('data', [])
            if not data:
                break
            for d in data:
                conn = d.get('connect', {})
                pb = d.get('profileBrief', {})
                pid = conn.get('to') or conn.get('from') or pb.get('id')
                if pid and pid != 'MSHj5543545':
                    live_accepted_map[pid] = d
            if len(data) < 10:
                break
    except Exception as e:
        log(f"Error fetching accepted inbox page {page}: {e}")
        break
    time.sleep(0.04)

log(f"Live accepted inbox retrieved: {len(live_accepted_map)} verified accepted connections.")

# 2. Update response statuses
updated_count = 0
for r in master_records:
    pid = r.get('Profile_ID') or r.get('profile_id')
    live = live_connect_data.get(pid, {})
    conn = live.get('connect', {})
    chat = live.get('chat_details', {})
    
    if chat:
        r['Last_Online'] = chat.get('activity_text') or chat.get('lastonlinetext') or r['Last_Online']

    ph = live.get('photo_details')
    if ph:
        ph_info = extract_photos(ph)
        r['Photo_Thumbnail'] = ph_info['Photo_Thumbnail']
        r['Photo_List'] = ph_info['Photo_List']
        r['Photo_Count'] = ph_info['Photo_Count']
        r['Photo_Status'] = ph_info['Photo_Status']
        
    if pid in live_accepted_map:
        old_resp = r.get('Response_Status', 'Delivered')
        r['Response_Status'] = 'Accepted'
        r['Delivery_Status'] = 'Accepted'
        r['Viewed_Status'] = 'Viewed'
        if old_resp != 'Accepted':
            log(f"Status changed for {r.get('Full_Name', pid)} ({pid}): {old_resp} -> Accepted (Live Inbox)")
            updated_count += 1
    elif conn:
        old_resp = r.get('Response_Status', 'Delivered')
        if conn.get('accepted_date'):
            r['Response_Status'] = 'Accepted'
            r['Delivery_Status'] = 'Accepted'
        elif conn.get('status') == 'Declined' or conn.get('connect_status') == 'profile_declined' or conn.get('deleted_by_to') == 1:
            r['Response_Status'] = 'Declined'
            r['Delivery_Status'] = 'Declined'
        elif conn.get('status') == 'Contacted':
            r['Delivery_Status'] = 'Delivered'
            if r.get('Response_Status') == 'Pending Send' or not r.get('Response_Status'):
                r['Response_Status'] = 'Awaiting Reply'
        is_viewed = conn.get('viewed') == 'Y' or bool(conn.get('viewed_date'))
        r['Viewed_Status'] = 'Viewed' if is_viewed else 'Unopened'
        if conn.get('viewed_date'):
            r['Viewed_Date'] = str(conn.get('viewed_date'))
            
        if old_resp != r.get('Response_Status'):
            log(f"Status changed for {r.get('Full_Name', pid)} ({pid}): {old_resp} -> {r.get('Response_Status')}")
            updated_count += 1
            
    r['Last_Sync'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')

# 2.5 Save updated statuses back to master JSON
with open(master_json_path, 'w', encoding='utf-8') as f:
    json.dump(master_records, f, indent=2)
log(f"Persisted {len(master_records)} profiles to {master_json_path}")

# 3. Trigger rebuild
script_build = os.path.join(TOOLKIT_DIR, 'scripts/build_master_pipeline.py')
script_dash = os.path.join(TOOLKIT_DIR, 'scripts/generate_dashboard.py')
os.system(f"python3 {script_build} >> {log_file} 2>&1")
os.system(f"python3 {script_dash} >> {log_file} 2>&1")
script_before = os.path.join(BASE_DIR, 'build_before_batch_pipeline.py')
if os.path.exists(script_before):
    os.system(f"python3 {script_before} >> {log_file} 2>&1")

log(f"Refresh completed! {updated_count} statuses updated. Excel, Repo, Parquet, and Dashboard refreshed.")
log("=== FINISHED HOURLY RUN ===\n")
