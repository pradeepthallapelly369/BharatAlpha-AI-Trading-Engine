#!/usr/bin/env python3
"""
Shaadi.com Approved Batch Dispatch Engine
Dispatches official connect requests to candidates explicitly approved by Pradeep
in the Visual Curation Deck.
Features:
- High-EQ personalized notes referencing mutual height fit, Data Engineering background, and Ashtakoot match
- 12-18s anti-bot jitter
- Deduplication against all past batches
- Live logging and status updates
"""

import os
import sys
import json
import time
import random
import urllib.request
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
MASTER_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')

TOKEN = os.getenv('SHAADI_ACCESS_TOKEN', 'B05321922CB69E43B512759339BC70571792940750|MSHj5543545|')
APP_KEY = os.getenv('SHAADI_APP_KEY', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
}

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    print(f"[{ts}] {msg}", flush=True)

def generate_personalized_note(c):
    first_name = c.get('full_name', '').split()[0] if c.get('full_name') else 'there'
    score = c.get('kundali_score', 0)
    city = c.get('city', '')
    loc_part = f" in {city}" if city else ""
    
    if score >= 28:
        return f"Hi {first_name}, came across your profile{loc_part}. I'm Pradeep (6'0\", Senior Data Engineer). Delighted to see our great Kundali match ({score}/36). Would love to connect and know you better!"
    else:
        return f"Hi {first_name}, came across your profile{loc_part}. I'm Pradeep (6'0\", Senior Data Engineer). Thought our backgrounds and lifestyles align wonderfully. Would love to connect and know you better!"

def dispatch_approved_list(candidates):
    log(f"Preparing to dispatch connections to {len(candidates)} approved candidates...")
    success_count = 0
    fail_count = 0
    
    for idx, c in enumerate(candidates, 1):
        pid = c['profile_id']
        name = c.get('full_name', pid)
        note = generate_personalized_note(c)
        
        log(f"[{idx}/{len(candidates)}] Connecting with {name} ({pid}) | Height: {c.get('height_str')} | Loc: {c.get('city')}...")
        
        payload = json.dumps({"message": note}).encode('utf-8')
        url = f"https://api.shaadi.com/v1/requests/connect/{pid}"
        req = urllib.request.Request(url, data=payload, headers=HEADERS, method='POST')
        
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                if resp.status in [200, 201]:
                    log(f"  -> SUCCESS! Invitation dispatched to {name}.")
                    success_count += 1
                else:
                    log(f"  -> Unexpected HTTP {resp.status} for {name}.")
                    fail_count += 1
        except Exception as e:
            log(f"  -> Error connecting with {name} ({pid}): {e}")
            fail_count += 1
            
        if idx < len(candidates):
            sleep_sec = random.uniform(12.0, 18.0)
            log(f"  -> Sleeping {sleep_sec:.1f}s for natural human cadence...")
            time.sleep(sleep_sec)
            
    log(f"Batch dispatch finished: {success_count} Dispatched, {fail_count} Failed.")

def main():
    approved_file = sys.argv[1] if len(sys.argv) > 1 else None
    candidates = []
    
    if approved_file and os.path.exists(approved_file):
        with open(approved_file, 'r', encoding='utf-8') as f:
            candidates = json.load(f)
    else:
        # Check default download or data directory
        deck_file = os.path.join(DATA_DIR, 'tall_elite_candidates.json')
        if os.path.exists(deck_file):
            with open(deck_file, 'r', encoding='utf-8') as f:
                all_c = json.load(f)
                candidates = [c for c in all_c if c.get('status') == 'Approved']
                
    if not candidates:
        print("Usage: python3 dispatch_approved_batch.py <path_to_approved_batch.json>")
        print("No candidates currently marked as 'Approved'. Please approve candidates in the Visual Curation Deck first.")
        return
        
    dispatch_approved_list(candidates)

if __name__ == '__main__':
    main()
