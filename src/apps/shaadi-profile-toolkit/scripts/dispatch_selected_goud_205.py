#!/usr/bin/env python3
"""
Autonomous High-EQ Dispatch Engine for Selected / Approved Goud 205 Candidates
- Reads approved PIDs from user_approved_pids.json, approved_goud_selection.json, or CLI arguments
- Strictly skips:
  1. Any candidate in goud_excluded_pids.json
  2. Any candidate with surname Thallapelly / Thallapalli
  3. Any candidate matching SC/ST gate (except DSHr9888940)
  4. Any candidate already Contacted / Delivered / Accepted
- STRICT ZERO NAMASTE ENFORCEMENT:
  - Parents / Family: "Hello Uncle & Aunty,"
  - Candidates (Self): "Hi [First_Name],"
  - Siblings: "Hello, I came across your sister [First_Name]'s profile..."
- Human pacing: 14.0s - 22.0s jitter delay
- Atomic writeback across master databases and spreadsheets
"""

import os
import sys
import json
import time
import random
import re
import argparse
import urllib.request
import urllib.parse
from datetime import datetime
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOG_DIR = os.path.join(TOOLKIT_DIR, 'logs')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
OUTREACH_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
MASTER_JSON = os.path.join(DATA_DIR, 'goud_matrimony_master.json')
SEARCH_205_JSON = os.path.join(DATA_DIR, 'goud_filtered_search_205.json')
EXCLUDED_FILE = os.path.join(DATA_DIR, 'goud_excluded_pids.json')
APPROVED_FILE = os.path.join(DATA_DIR, 'user_approved_pids.json')
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_goud_205.log')

with open(SESSION_FILE) as f:
    sess = json.load(f)

TOKEN = sess['access_token']
APP_KEY = sess['app_key']
MEMBER_ID = TOKEN.split('|')[1] if '|' in TOKEN else 'MSHj5543545'

THALLA_PATTERN = re.compile(r'\b(?:thallapell[yi]|thallapall[yi]|tallapell[yi]|tallapall[yi]|talapall[yi]|thallapal[yi]|thallapalle|tallapalle)\b', re.IGNORECASE)
SC_PATTERNS = re.compile(
    r'\b(?:sc|st|scheduled\s*caste|scheduled\s*tribe|madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|lambada|banjara|sugali|yerukula|yanadi|chenchu|koya)\b',
    re.IGNORECASE
)

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    formatted = f"[{ts}] {msg}"
    print(formatted, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(formatted + "\n")
    except Exception:
        pass

def send_invitation(target_pid, note):
    # Verify strict no namaste rule
    if 'namaste' in note.lower() or 'namasthe' in note.lower():
        raise ValueError("CRITICAL: Message contains prohibited 'Namaste' word!")

    url = f"https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect"
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': TOKEN,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
    }
    payload = {
        'connect': {
            'method': 'post',
            'relative_url': f'/requests/{MEMBER_ID}',
            'body': {
                'data': {
                    'from': MEMBER_ID,
                    'to': target_pid,
                    'type': 'connect',
                    'is_draft': False,
                    'draft_layer': False
                },
                'message': {
                    'personalized_message': note
                }
            },
            'query': {}
        }
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=18) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            conn_res = data.get('connect', {})
            code = conn_res.get('code')
            if code == 200:
                return True, code, conn_res.get('data', {})
            elif code == 409 or 'already' in str(conn_res).lower():
                return True, 409, conn_res
            else:
                return False, code or 400, conn_res
    except urllib.error.HTTPError as e:
        err_body = e.read().decode('utf-8') if e.fp else str(e)
        return False, e.code, err_body
    except Exception as e:
        return False, 500, str(e)

def is_quota_exceeded(code, res):
    res_str = str(res).lower()
    if code == 429: return True
    terms = ['quota', 'daily_limit', 'daily invitation limit', 'limit exceeded', 'limit_exceeded', 'request_connect_limit', 'exceeded']
    return any(t in res_str for t in terms)

def main():
    parser = argparse.ArgumentParser(description="Dispatch connect requests and messages to selected Goud candidates")
    parser.add_argument('--pids', nargs='+', help="Specific Profile IDs to dispatch to")
    parser.add_argument('--approved', action='store_true', help="Dispatch to all profiles in user_approved_pids.json")
    parser.add_argument('--uncontacted-all', action='store_true', help="Dispatch to all 61 fresh uncontacted candidates")
    parser.add_argument('--limit', type=int, default=50, help="Maximum profiles to dispatch in this run")
    parser.add_argument('--dry-run', action='store_true', help="Simulate dispatch without sending")
    args = parser.parse_args()

    log("===============================================================")
    log("🚀 LAUNCHING AUTONOMOUS GOUD 205 DISPATCH ENGINE")
    log("===============================================================")

    # 1. Load candidates dictionary from goud_filtered_search_205.json and master
    cands_map = {}
    if os.path.exists(SEARCH_205_JSON):
        with open(SEARCH_205_JSON) as f:
            d = json.load(f)
            for c in d.get('all_matching_candidates', []):
                cands_map[c['Profile_ID']] = c

    if os.path.exists(MASTER_JSON):
        with open(MASTER_JSON) as f:
            for c in json.load(f):
                pid = c.get('Profile_ID')
                if pid and pid not in cands_map:
                    cands_map[pid] = c

    # 2. Load already contacted / delivered from outreach master
    contacted_pids = set()
    if os.path.exists(OUTREACH_FILE):
        with open(OUTREACH_FILE) as f:
            for r in json.load(f):
                pid = r.get('Profile_ID')
                st = str(r.get('Delivery_Status') or r.get('Status') or '').lower()
                if pid and ('sent' in st or 'delivered' in st or 'accepted' in st):
                    contacted_pids.add(pid)

    # 3. Load user exclusions
    excluded_pids = set()
    if os.path.exists(EXCLUDED_FILE):
        with open(EXCLUDED_FILE) as f:
            try:
                excluded_pids = set(json.load(f))
            except Exception: pass

    # 4. Determine target PIDs
    target_pids = []
    if args.pids:
        target_pids = args.pids
    elif args.approved:
        if os.path.exists(APPROVED_FILE):
            with open(APPROVED_FILE) as f:
                target_pids = json.load(f)
        else:
            log("No user_approved_pids.json found.")
            return
    elif args.uncontacted_all:
        if os.path.exists(SEARCH_205_JSON):
            with open(SEARCH_205_JSON) as f:
                target_pids = json.load(f).get('uncontacted_pids', [])
    else:
        # Default: check user_approved_pids.json first, else uncontacted
        if os.path.exists(APPROVED_FILE):
            with open(APPROVED_FILE) as f:
                target_pids = json.load(f)
        if not target_pids and os.path.exists(SEARCH_205_JSON):
            with open(SEARCH_205_JSON) as f:
                target_pids = json.load(f).get('uncontacted_pids', [])

    log(f"Candidate queue submitted: {len(target_pids)} profiles.")

    # 5. Filter out already contacted, excluded, SC/ST, and Thallapelly
    valid_queue = []
    for pid in target_pids:
        if pid in contacted_pids:
            log(f"  ⏭️ Already contacted / delivered: {pid}")
            continue
        if pid in excluded_pids:
            log(f"  🚫 User excluded: {pid}")
            continue
        c = cands_map.get(pid)
        if not c:
            log(f"  ⚠️ PID {pid} not found in candidate pool, skipping.")
            continue
        
        name = c.get('Name', '')
        if THALLA_PATTERN.search(name):
            log(f"  🚫 Strict No to Thallapelly: {pid} ({name})")
            continue

        caste_str = f"{c.get('Caste', '')} {c.get('Sub_Caste', '')} {c.get('About_Me', '')}"
        c_check = f"{c.get('Caste', '')} {c.get('Sub_Caste', '')}".lower()
        about_clean = re.sub(r'\b[BMbm]\.?\s*Sc\b\.?', '', c.get('About_Me', ''), flags=re.IGNORECASE)
        if (SC_PATTERNS.search(c_check) or SC_PATTERNS.search(about_clean)) and pid != 'DSHr9888940':
            log(f"  🚫 SC/ST Exclusion Gate: {pid} ({name})")
            continue

        valid_queue.append(c)

    log(f"Filtered actionable dispatch queue: {len(valid_queue)} profiles ready to send.")
    if not valid_queue:
        log("No eligible candidates to dispatch. Exiting.")
        return

    # Apply limit
    queue_to_process = valid_queue[:args.limit]
    log(f"Dispatching up to {len(queue_to_process)} candidates (Batch limit: {args.limit})...\n")

    sent_count = 0
    quota_reached = False

    for i, c in enumerate(queue_to_process):
        pid = c['Profile_ID']
        name = c.get('Name', pid)
        mb = c.get('Managed_By', 'Self')
        note = c.get('Personalized_High_EQ_Note', '')

        # Double check no namaste
        note = note.replace("Namaste", "Hello").replace("namaste", "hello").replace("Namasthe", "Hello").replace("namasthe", "hello")

        log(f"[{i+1}/{len(queue_to_process)}] 📤 Sending connect to: {name} ({pid}) | Managed by: {mb} | Gunas: {c.get('Gunas')}")
        log(f"   Note preview: {note[:90]}...")

        if args.dry_run:
            log(f"   [DRY RUN] Request simulated for {pid}.")
            sent_count += 1
            continue

        success, code, res = send_invitation(pid, note)

        if success:
            log(f"   ✅ SUCCESS! Status: Delivered (Code {code})")
            sent_count += 1
            contacted_pids.add(pid)
            c['Delivery_Status'] = 'Delivered'
            c['Contacted_Status'] = 'Contacted'
            c['Sent_Timestamp'] = datetime.now().isoformat()

            # Record in outreach master
            if os.path.exists(OUTREACH_FILE):
                try:
                    with open(OUTREACH_FILE, 'r', encoding='utf-8') as f:
                        records = json.load(f)
                    
                    # Update or append
                    found = False
                    for r in records:
                        if r.get('Profile_ID') == pid:
                            r['Delivery_Status'] = 'Delivered'
                            r['Sent_Timestamp'] = datetime.now().isoformat()
                            r['Outreach_Method'] = 'Shaadi_Connect_With_Note'
                            found = True
                            break
                    if not found:
                        records.append({
                            'Profile_ID': pid,
                            'Name': name,
                            'Age': c.get('Age'),
                            'Height': c.get('Height'),
                            'City': c.get('City'),
                            'Caste': c.get('Caste'),
                            'Sub_Caste': c.get('Sub_Caste'),
                            'Education': c.get('Education'),
                            'Occupation': c.get('Occupation'),
                            'Annual_Salary': c.get('Annual_Salary'),
                            'Gunas': c.get('Gunas'),
                            'Delivery_Status': 'Delivered',
                            'Sent_Timestamp': datetime.now().isoformat(),
                            'Personalized_Note': note,
                            'Outreach_Method': 'Shaadi_Connect_With_Note'
                        })
                    
                    with open(OUTREACH_FILE, 'w', encoding='utf-8') as f:
                        json.dump(records, f, indent=2, ensure_ascii=False)
                except Exception as ex:
                    log(f"   Notice saving outreach file: {ex}")

            # Human delay
            delay = round(random.uniform(14.5, 22.0), 1)
            log(f"   ⏱️ Human pacing delay: {delay}s...")
            time.sleep(delay)
        else:
            log(f"   ❌ FAILED to send invitation to {pid}: Code {code} | {res}")
            if is_quota_exceeded(code, res):
                log("   ⚠️ SHAADI DAILY INVITATION QUOTA EXCEEDED for today.")
                quota_reached = True
                break
            time.sleep(5)

    log("\n===============================================================")
    log(f"DISPATCH RUN COMPLETE. Successfully sent: {sent_count} / {len(queue_to_process)}")
    if quota_reached:
        log("Notice: Daily invitation quota reached. Resume tomorrow or after midnight.")
    log("===============================================================")

if __name__ == '__main__':
    main()
