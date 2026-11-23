#!/usr/bin/env python3
"""
Deliver High-EQ Personalized Chat Messages to Warm View-Back Visitors
====================================================================
Targets candidates who recently viewed Pradeep's profile after receiving beacon notifications.
Directly delivers customized messages via Shaadi Chat API (https://ww4.shaadi.com/api/messages/{MEMBER_ID}).

Safety & Rules:
  - STRICT NO "NAMASTE" / "NAMASTHE" RULE enforced.
    * Parents: "Hello Uncle & Aunty,"
    * Candidate (Self): "Hi [First_Name],"
    * Sibling: "Hello, I came across your sister [First_Name]'s profile..."
  - STRICT SC/ST Exclusion Gate (except whitelisted IDs like Akshara Sarapu DSHr9888940).
  - ZERO Contact viewing credits consumed (chat messaging costs 0 credits).
  - Human spacing: 6.0s to 12.0s jitter between messages.
  - Deduplication: Never sends duplicate messages to the same candidate.
"""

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

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOGS_DIR = os.path.join(TOOLKIT_DIR, 'logs')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
TRACKER_FILE = os.path.join(DATA_DIR, 'personalized_chat_dispatched.json')
WARM_LEADS_FILE = os.path.join(DATA_DIR, 'shaadi_inbound_warm_leads.json')
LOG_FILE = os.path.join(LOGS_DIR, 'dispatch_warm_viewback_chat.log')

MIRROR_DATA_DIRS = [
    DATA_DIR,
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data'
]

SC_KEYWORDS = [
    'scheduled', 'sc', 'dalit', 'mala', 'madiga', 'adi dravida',
    'adi karnataka', 'chamar', 'jatav', 'valmiki', 'pasi', 'dhobi', 'mahar'
]
WHITELIST_PIDS = {'DSHr9888940'}

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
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
        log(f"Warning loading {filepath}: {e}")
        return default if default is not None else {}

def save_json(filepath, data):
    try:
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        tmp = f"{filepath}.tmp.{os.getpid()}"
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, filepath)
    except Exception as e:
        log(f"Error saving {filepath}: {e}")

def save_json_with_mirrors(filepath, data):
    save_json(filepath, data)
    fname = os.path.basename(filepath)
    for mdir in MIRROR_DATA_DIRS:
        if os.path.exists(mdir):
            try:
                save_json(os.path.join(mdir, fname), data)
            except Exception:
                pass

def get_session():
    session = load_json(SESSION_FILE, default={})
    token = session.get('access_token', 'E92E57A28DA39F41F17AE7D91FB398001794565817|MSHj5543545|')
    app_key = session.get('app_key', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
    member_id = token.split('|')[1] if '|' in token else 'MSHj5543545'
    return token, app_key, member_id

def get_headers(token, app_key):
    return {
        'X-App-Key': app_key,
        'X-Platform': 'web',
        'X-Access-Token': token,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
    }

def compose_message(cand):
    posted_by = str(cand.get('posted_by', 'Self')).strip().lower()
    first_name = cand.get('first_name') or ''
    full_name = cand.get('full_name') or first_name
    occ = cand.get('occupation') or 'your profession'

    is_code = bool(re.match(r'^(SH|[0-9a-zA-Z]{2,4}[0-9]{4,})', first_name, re.IGNORECASE) or any(c.isdigit() for c in first_name) or not first_name or first_name.lower() == 'candidate')

    if 'parent' in posted_by or 'guardian' in posted_by:
        salutation = "Hello Uncle & Aunty,"
        target_ref = "your daughter" if is_code else first_name
        body = f"""I noticed you recently viewed my profile on Shaadi and wanted to express my sincere interest in connecting with {target_ref}.

A brief introduction about me: I am Pradeep, working as a Senior Data Architect & AI Systems Lead in Hyderabad (100% remote for an enterprise tech firm). I hold deep respect for family values, open communication, and mutual respect. Since my work is completely remote, location is very flexible if our wavelengths align.

I would be delighted to connect with your family and take our conversation forward."""
    elif 'sibling' in posted_by or 'brother' in posted_by or 'sister' in posted_by:
        salutation = "Hello,"
        target_ref = "your sister" if is_code else f"your sister {first_name}"
        body = f"""I noticed you recently came across my profile on Shaadi and wanted to connect regarding {target_ref}.

A brief introduction about me: I am Pradeep, working as a Senior Data Architect & AI Systems Lead in Hyderabad (100% remote for an enterprise tech firm). I value family values, open communication, and mutual respect. Since my work is 100% remote, location is very flexible for the right match.

Looking forward to connecting with your family and taking the conversation forward."""
    else:
        salutation = "Hi," if is_code else f"Hi {first_name},"
        body = f"""I noticed you recently viewed my profile on Shaadi and was genuinely drawn to your profile and background in {occ}.

A brief introduction about me: I am Pradeep, working as a Senior Data Architect & AI Systems Lead in Hyderabad (100% remote for an enterprise tech firm). I value open communication, mutual respect, and shared intellectual and personal growth. Because my work is completely location-independent, location is flexible for the right partner.

If our life values and wavelengths align, I'd love to connect and get to know each other better!"""

    msg = f"""{salutation}

{body}"""
    if "namaste" in msg.lower() or "namasthe" in msg.lower():
        msg = msg.replace("Namaste", "Hello").replace("Namasthe", "Hello").replace("namaste", "hello").replace("namasthe", "hello")
    return msg

def send_chat_message(member_id, target_pid, text_msg, headers):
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
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            return True, res.get('data', {}).get('msg_id', msg_id)
    except urllib.error.HTTPError as e:
        err_b = e.read().decode('utf-8', errors='ignore')
        return False, f"HTTP_{e.code}: {err_b[:120]}"
    except Exception as ex:
        return False, f"Exception: {str(ex)[:120]}"

def run_dispatch(dry_run=False, limit=0):
    log("=" * 70)
    log("🚀 LAUNCHING WARM VIEW-BACK CHAT DISPATCH ENGINE")
    log("=" * 70)

    token, app_key, member_id = get_session()
    headers = get_headers(token, app_key)

    # 1. Fetch recent visitors
    url = f'https://ww4.shaadi.com/api/searches/{member_id}?type=discovery_recent_visitors&page=1&limit_per_page=40&result_options=%7B%22fieldset%22:[%22profileids%22]%7D'
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            pids = json.loads(resp.read().decode('utf-8')).get('data', [])
    except Exception as e:
        log(f"Error fetching recent visitors: {e}")
        return

    log(f"Found {len(pids)} recent visitors on Shaadi profile.")

    # 2. Batch fetch profiles
    profiles_info = {}
    for i in range(0, len(pids), 15):
        chunk = pids[i:i+15]
        chunk_ids = ",".join(chunk)
        chunk_ids = ",".join(chunk)
        payload = {"profiles": {"method": "get", "relative_url": f"/profiles/{member_id}?profileids={chunk_ids}&source=search"}}
        b_url = f'https://ww4.shaadi.com/api/batch/{member_id}'
        try:
            b_req = urllib.request.Request(b_url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')
            with urllib.request.urlopen(b_req, timeout=15) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                for pid, p in data.get('profiles', {}).get('data', {}).items():
                    profiles_info[pid] = p
        except Exception as e:
            log(f"Error fetching chunk: {e}")

    tracker = load_json(TRACKER_FILE, default={})
    warm_leads = load_json(WARM_LEADS_FILE, default={})

    targets = []
    sc_count = 0
    for pid in pids:
        p = profiles_info.get(pid, {})
        if not p: continue

        mp = p.get('mini_profile') or {}
        basic = p.get('basic') or {}
        doctrine = p.get('doctrine') or {}
        loc_info = p.get('location') or {}
        prof = p.get('profession') or {}
        account = p.get('account') or {}

        caste = doctrine.get('caste') or mp.get('caste', '')
        comm = doctrine.get('community') or mp.get('community', '')
        sub = doctrine.get('sub_caste') or mp.get('sub_caste', '')
        full_caste = f'{caste} {comm} {sub}'.lower()

        # Strict SC Exclusion Gate
        if pid not in WHITELIST_PIDS and any(kw in full_caste for kw in SC_KEYWORDS):
            sc_count += 1
            continue

        # Skip already messaged in tracker
        if (isinstance(tracker, list) and pid in tracker) or (isinstance(tracker, dict) and pid in tracker):
            continue

        full_name = mp.get('display_name') or basic.get('display_name') or 'Candidate'
        first_name = mp.get('first_name') or basic.get('first_name') or full_name.split()[0]
        posted_by = account.get('posted_by') or mp.get('posted_by') or 'Self'
        city = loc_info.get('city') or mp.get('city') or 'India'
        occ = prof.get('occupation') or mp.get('occupation') or 'Professional'
        age = basic.get('age') or mp.get('age') or ''

        targets.append({
            'pid': pid,
            'full_name': full_name,
            'first_name': first_name,
            'posted_by': posted_by,
            'city': city,
            'occupation': occ,
            'age': age,
            'caste': caste
        })

    log(f"Candidate Evaluation: {len(targets)} unmessaged eligible targets ({sc_count} SC/ST excluded, {len(tracker)} previously contacted).")

    if limit > 0:
        targets = targets[:limit]
        log(f"Applied execution limit: {len(targets)} targets.")

    sent_count = 0
    for idx, cand in enumerate(targets, 1):
        pid = cand['pid']
        name = cand['full_name']
        first_name = cand['first_name']
        posted_by = cand['posted_by']
        loc = cand['city']
        occ = cand['occupation']

        msg_text = compose_message(cand)

        log(f"\n[{idx}/{len(targets)}] Dispatching to {name} ({pid}) | {occ} in {loc} | Posted by: {posted_by}")

        if dry_run:
            log(f"[DRY-RUN] Message Preview:\n{msg_text}")
            sent_count += 1
            continue

        # Human-spacing delay 6.0s to 12.0s
        jitter = random.uniform(6.0, 12.0)
        time.sleep(jitter)

        success, msg_result = send_chat_message(member_id, pid, msg_text, headers)
        if success:
            sent_count += 1
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
            log(f"✅ [DELIVERED] Chat successfully sent to {name} ({pid})! [msg_id: {msg_result}] ({jitter:.1f}s)")
            if isinstance(tracker, list):
                if pid not in tracker: tracker.append(pid)
            elif isinstance(tracker, dict):
                tracker[pid] = {'pid': pid, 'name': name, 'sent_at': now_str, 'msg_id': msg_result}
            save_json_with_mirrors(TRACKER_FILE, tracker)

            if pid in warm_leads:
                warm_leads[pid]['chat_sent_at'] = now_str
                warm_leads[pid]['status'] = 'CHAT_OUTREACH_SENT'
                save_json_with_mirrors(WARM_LEADS_FILE, warm_leads)
        else:
            log(f"❌ [FAILED] Delivery to {name} ({pid}) failed: {msg_result}")

    log("\n" + "=" * 70)
    log(f"🎉 DISPATCH COMPLETE: {sent_count}/{len(targets)} messages delivered successfully.")
    log("=" * 70)

    # Rebuild portal
    build_script = os.path.join(SCRIPT_DIR, 'build_unified_command_portal.py')
    if os.path.exists(build_script):
        try:
            import subprocess
            subprocess.run([sys.executable, build_script], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            log("✓ Portal & WhatsApp CRM regenerated with new chat records.")
        except Exception as e:
            log(f"Portal rebuild notice: {e}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Deliver Personalized Chat to Warm Visitors")
    parser.add_argument('--dry-run', action='store_true', help="Simulate without calling Shaadi API")
    parser.add_argument('--limit', type=int, default=0, help="Max candidates to message")
    args = parser.parse_args()

    run_dispatch(dry_run=args.dry_run, limit=args.limit)
