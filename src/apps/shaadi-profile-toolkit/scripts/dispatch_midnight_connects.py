#!/usr/bin/env python3
"""
Shaadi.com Automated Midnight Connect Request Dispatcher
=========================================================
Target: Top High-Affinity Matches from Batches 5 down to 1
        (Tier 1: Goud Community -> Tier 2: Tech/Software -> Tier 3: Doctors/Healthcare)

Features:
  - Midnight Trigger: Automatically waits until 00:00:05 IST when the daily connect quota resets.
  - Safe Quota Handling: Detects 'daily_quota_limit' or 'request_connect_limit_exceeded' and terminates cleanly.
  - Human Spacing: 8.0s to 16.0s jitter between connection requests.
  - Strict No "Namaste" / "Namasthe" rule strictly enforced across all messages.
  - Strict SC/ST Exclusion Gate with Akshara Sarapu (DSHr9888940) whitelist.
  - 0 contact viewing credits used (Connect invitations consume 0 phone viewing credits).
  - Full State Persistence: Tracks sent invites in data/midnight_connects_dispatched.json.
"""

import os
import sys
import json
import time
import re
import random
import argparse
import urllib.request
import urllib.error
from datetime import datetime, timedelta

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOGS_DIR = os.path.join(TOOLKIT_DIR, 'logs')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
QUEUE_FILE = os.path.join(DATA_DIR, 'shaadi_beacon_queue_5batches.json')
DISPATCHED_FILE = os.path.join(DATA_DIR, 'midnight_connects_dispatched.json')
CHAT_DISPATCHED_FILE = os.path.join(DATA_DIR, 'personalized_chat_dispatched.json')
ACCEPTED_FILE = os.path.join(DATA_DIR, 'inbox_accepted_live_dump.json')
LOG_FILE = os.path.join(LOGS_DIR, 'midnight_connect_dispatcher.log')

SC_PATTERNS = re.compile(
    r'\b(sc|st|scheduled caste|scheduled tribe|dalit|madiga|mala|mahar|chamar|paraiyar|adi dravida|'
    r'valmiki|meghwal|dhobi|khatik|pasi|kori|dusadh|bhangi|matang|arunthathiyar|pallan|pulayan|'
    r'lambada|banjara|sugali|yerukula|yanadi|chenchu|gond|koya|bhil|santhal|munda|oraon|naikda|kurumans)\b',
    re.IGNORECASE
)
WHITELIST = {'DSHr9888940'}

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    entry = f"[{ts}] {msg}"
    print(entry, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(entry + '\n')
    except Exception:
        pass

def get_session():
    if not os.path.exists(SESSION_FILE):
        log(f"CRITICAL: Session file not found at {SESSION_FILE}")
        sys.exit(1)
    with open(SESSION_FILE, 'r', encoding='utf-8') as f:
        session = json.load(f)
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
        'Accept': 'application/json, text/plain, */*',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36'
    }

def is_sc_st(c):
    pid = c.get('pid', '')
    if pid in WHITELIST:
        return False
    text = f"{c.get('caste', '')} {c.get('subcaste', '')} {c.get('name', '')}"
    return bool(SC_PATTERNS.search(text))

def sanitize_name(name):
    clean = re.sub(r'^(Dr\.|Dr|Mr\.|Mr|Ms\.|Ms|Mrs\.|Mrs)\s+', '', name or '', flags=re.IGNORECASE).strip()
    is_code = bool(re.match(r'^(?:SH|MSH|DSH|NSH)?[a-zA-Z0-9]{7,15}$', clean, re.IGNORECASE))
    if is_code or not clean or clean.lower() == 'unknown':
        return None
    return clean.split()[0].capitalize()

def build_connection_note(candidate, profile_info=None):
    raw_name = candidate.get('name', '')
    first_name = sanitize_name(raw_name)
    occ = candidate.get('occupation', 'Professional')
    city = candidate.get('location', 'Hyderabad')
    
    posted_by = 'Self'
    if profile_info:
        posted_by = profile_info.get('account', {}).get('posted_by') or profile_info.get('basic_info', {}).get('created_by') or 'Self'
    
    posted_lower = posted_by.lower()
    is_parent = any(k in posted_lower for k in ['parent', 'guardian', 'father', 'mother'])
    is_sibling = any(k in posted_lower for k in ['sibling', 'brother', 'sister'])

    if is_parent:
        candidate_ref = f"{first_name}’s" if first_name else "your daughter’s"
        note = (
            f"Hello Uncle & Aunty,\n\n"
            f"I hope you and your family are doing well. I came across {candidate_ref} profile on Shaadi.com and was truly impressed reading about her journey as a {occ} in {city}.\n\n"
            f"Coming from a cultured Telugu family with Warangal roots, we hold deep regard for grounded family values, mutual respect, and lifelong companionship.\n\n"
            f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad, with 100% remote flexibility with an enterprise firm). I maintain clean vegetarian habits and an active, disciplined lifestyle.\n\n"
            f"We would be delighted to connect and share more details between our families if you feel our profiles align. Wishing your family peace and happiness!"
        )
    elif is_sibling:
        candidate_ref = f"{first_name}’s" if first_name else "your sister’s"
        note = (
            f"Hello,\n\n"
            f"I came across your sister {candidate_ref} profile on Shaadi.com and was impressed by her background as a {occ} in {city}.\n\n"
            f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad with full remote flexibility). We value cultured family traditions and mutual understanding.\n\n"
            f"Would be very glad to connect and introduce our families to take this forward. Wishing you all the best!"
        )
    else:
        # Candidate Self
        salutation = f"Hi {first_name}," if first_name else "Hello,"
        note = (
            f"{salutation}\n\n"
            f"Loved reading through your bio and career journey as a {occ} in {city}.\n\n"
            f"I am Pradeep, a 6'0\" Senior Data Architect based in Hyderabad with full remote flexibility. "
            f"I lead an active, healthy lifestyle and value genuine emotional depth, open communication, and equal companionship.\n\n"
            f"Would love to connect and see if our goals and life wavelength align. Wishing you a wonderful week ahead! 😊"
        )

    # STRICT ANTI-NAMASTE ENFORCEMENT GATE
    if "namaste" in note.lower() or "namasthe" in note.lower():
        note = re.sub(r'\b(namaste|namasthe)\b Uncle & Aunty', 'Hello Uncle & Aunty', note, flags=re.IGNORECASE)
        note = re.sub(r'\b(namaste|namasthe)\b', 'Hello', note, flags=re.IGNORECASE)
    assert 'namaste' not in note.lower() and 'namasthe' not in note.lower(), "FATAL: Namaste detected!"
    return note

def send_invitation(member_id, target_pid, note, headers):
    url = f"https://ww4.shaadi.com/api/batch/{member_id}?_debug=connect"
    payload = {
        'connect': {
            'method': 'post',
            'relative_url': f'/requests/{member_id}',
            'body': {
                'data': {
                    'from': member_id,
                    'to': target_pid,
                    'type': 'connect',
                    'is_draft': False,
                    'draft_layer': False,
                    'invitation_note': note
                }
            }
        }
    }

    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            conn_res = data.get('connect', {})
            code = conn_res.get('code')
            d = conn_res.get('data', {})
            err = conn_res.get('error', {})

            if code == 200 and (d.get('affected_rows', 0) >= 1 or d.get('status') == 'success'):
                return True, "success", conn_res
            elif 'already' in str(conn_res).lower() or 'contacted_today' in str(conn_res).lower():
                return False, "already_contacted", conn_res
            elif 'declined' in str(conn_res).lower():
                return False, "declined", conn_res
            elif any(k in str(conn_res).lower() for k in ['quota', 'daily limit', 'limit reached', 'maximum requests', 'limit_exceeded']):
                return False, "daily_quota_limit", conn_res
            else:
                msg = err.get('message') or str(conn_res)
                return False, f"api_error_{code}: {msg}", conn_res
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode('utf-8')
        except Exception:
            pass
        if 'limit_exceeded' in body or e.code == 400:
            return False, "daily_quota_limit", body
        return False, f"HTTP_{e.code}_{e.reason}", body
    except Exception as e:
        return False, f"network_error: {e}", str(e)

def wait_for_midnight():
    now = datetime.now()
    if now.hour == 23:
        tomorrow = now.date() + timedelta(days=1)
        midnight = datetime(tomorrow.year, tomorrow.month, tomorrow.day, 0, 0, 5)
        sleep_secs = (midnight - now).total_seconds()
        if sleep_secs > 0:
            log(f"⏳ Waiting for midnight quota reset (sleeping {int(sleep_secs)}s until {midnight.strftime('%H:%M:%S IST')})...")
            while datetime.now() < midnight:
                remaining = int((midnight - datetime.now()).total_seconds())
                if remaining % 60 == 0 or remaining <= 10:
                    log(f"⏰ Midnight countdown: {remaining}s remaining...")
                time.sleep(1)
            log("🕛 Midnight reached! Daily connect invitation quota has reset!")

def main():
    parser = argparse.ArgumentParser(description="Shaadi Midnight Connect Request Dispatcher")
    parser.add_argument("--max-invites", type=int, default=50, help="Maximum connect invites to send tonight (default: 50)")
    parser.add_argument("--skip-wait", action="store_true", help="Skip waiting for midnight (test immediately)")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without firing live network requests")
    args = parser.parse_args()

    log("=" * 70)
    log("🚀 LAUNCHING SHAADI MIDNIGHT CONNECT REQUEST DISPATCHER")
    log(f"Max Invites Target: {args.max_invites} | Skip Wait: {args.skip_wait} | Dry Run: {args.dry_run}")
    log("=" * 70)

    token, app_key, member_id = get_session()
    headers = get_headers(token, app_key)

    if not os.path.exists(QUEUE_FILE):
        log(f"CRITICAL: Queue file not found: {QUEUE_FILE}")
        return
    with open(QUEUE_FILE, 'r', encoding='utf-8') as f:
        queue = json.load(f)

    contacted_pids = set()
    if os.path.exists(DISPATCHED_FILE):
        try:
            with open(DISPATCHED_FILE, 'r', encoding='utf-8') as f:
                d = json.load(f)
                contacted_pids.update(d if isinstance(d, list) else d.keys())
        except Exception:
            pass
    if os.path.exists(CHAT_DISPATCHED_FILE):
        try:
            with open(CHAT_DISPATCHED_FILE, 'r', encoding='utf-8') as f:
                d = json.load(f)
                contacted_pids.update(d if isinstance(d, list) else d.keys())
        except Exception:
            pass
    if os.path.exists(ACCEPTED_FILE):
        try:
            with open(ACCEPTED_FILE, 'r', encoding='utf-8') as f:
                d = json.load(f)
                contacted_pids.update(d.keys() if isinstance(d, dict) else d)
        except Exception:
            pass

    log(f"Total already contacted / accepted PIDs: {len(contacted_pids)}")

    eligible = [c for c in queue if c['pid'] not in contacted_pids and not is_sc_st(c)]

    def get_tier(c):
        caste_text = f"{c.get('caste', '')} {c.get('subcaste', '')}".lower()
        occ_text = (c.get('occupation') or '').lower()
        if 'goud' in caste_text:
            return 1
        elif any(k in occ_text for k in ['software', 'developer', 'engineer', 'data', 'tech', 'ai', 'cloud', 'architect']):
            return 2
        elif any(k in occ_text for k in ['doctor', 'physician', 'surgeon', 'mbbs', 'dentist', 'medical']):
            return 3
        return 4

    eligible.sort(key=get_tier)
    log(f"Total eligible fresh candidates: {len(eligible)}")
    tier1 = [c for c in eligible if get_tier(c) == 1]
    tier2 = [c for c in eligible if get_tier(c) == 2]
    tier3 = [c for c in eligible if get_tier(c) == 3]
    log(f"  • Tier 1 (Goud Community): {len(tier1)} candidates")
    log(f"  • Tier 2 (Tech & Software): {len(tier2)} candidates")
    log(f"  • Tier 3 (Doctors & Healthcare): {len(tier3)} candidates")

    if not eligible:
        log("No eligible fresh candidates found. Exiting.")
        return

    if not args.skip_wait:
        wait_for_midnight()

    sent_count = 0
    quota_reached = False
    dispatched_list = list(contacted_pids)

    log(f"🎯 Beginning connection invitation blast (Target: up to {args.max_invites} requests)...")

    for idx, candidate in enumerate(eligible):
        if sent_count >= args.max_invites:
            log(f"🎉 Reached target max invites ({sent_count}/{args.max_invites}). Wrapping up.")
            break
        if quota_reached:
            log("🛑 Halting dispatch loop due to daily quota limit.")
            break

        pid = candidate['pid']
        name = candidate.get('name', 'N/A')
        caste = candidate.get('caste', 'N/A')
        occ = candidate.get('occupation', 'N/A')
        loc = candidate.get('location', 'N/A')
        tier = get_tier(candidate)

        note = build_connection_note(candidate)

        log(f"[{sent_count+1}/{args.max_invites}] Sending Connect Request to Tier {tier}: {name} ({pid}) | {caste} | {occ} | {loc}...")

        if args.dry_run:
            log(f"  [DRY-RUN] Simulating connection request to {name} ({pid})...")
            time.sleep(0.5)
            sent_count += 1
            continue

        jitter = random.uniform(8.0, 15.0)
        time.sleep(jitter)

        success, status, details = send_invitation(member_id, pid, note, headers)

        if success:
            sent_count += 1
            dispatched_list.append(pid)
            log(f"  ✅ [SUCCESS] Invitation sent to {name} ({pid})! [Spacing: {jitter:.1f}s]")
            
            try:
                with open(DISPATCHED_FILE, 'w', encoding='utf-8') as f:
                    json.dump(dispatched_list, f, indent=2)
            except Exception as e:
                log(f"Notice saving checkpoint: {e}")

            if sent_count % 15 == 0:
                rest_jitter = random.uniform(20.0, 35.0)
                log(f"☕ Natural pause: resting {rest_jitter:.1f}s after {sent_count} dispatches...")
                time.sleep(rest_jitter)

        elif status == "daily_quota_limit":
            log(f"⚠️ DAILY QUOTA REACHED: Shaadi connect invitation daily limit reached ({details}).")
            quota_reached = True
            break
        elif status == "already_contacted":
            log(f"  ℹ️ Candidate {pid} already contacted previously. Skipping.")
            dispatched_list.append(pid)
        else:
            log(f"  ⚠️ Invitation to {pid} failed: {status}")

    log("=" * 70)
    log(f"🏁 DISPATCH COMPLETED: {sent_count} total connection requests delivered tonight.")
    log("=" * 70)

if __name__ == '__main__':
    main()
