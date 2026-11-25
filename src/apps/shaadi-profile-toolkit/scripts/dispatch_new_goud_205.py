#!/usr/bin/env python3
"""
High-EQ Connect Dispatcher for New Goud 205 Candidates
- Targets 60 Fresh Uncontacted Candidates
- Mentions smartly the Goud community / same caste connection
- Strictly follows Zero Namaste Rule:
    * Parents: "Hello Uncle & Aunty,"
    * Self: "Hi,"
    * Sibling: "Hello, I came across your sister's profile..."
- Sends Connect Request via Shaadi API with personalized message
- Human pacing: 14.0s - 22.0s jitter delay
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

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOG_DIR = os.path.join(TOOLKIT_DIR, 'logs')
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
SEARCH_205_JSON = os.path.join(DATA_DIR, 'goud_filtered_search_205.json')
EXCLUDED_FILE = os.path.join(DATA_DIR, 'goud_excluded_pids.json')
OUTREACH_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
MASTER_JSON = os.path.join(DATA_DIR, 'goud_matrimony_master.json')
LOG_FILE = os.path.join(LOG_DIR, 'dispatch_new_goud_205.log')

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
    print(formatted)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(formatted + "\n")

def compose_new_note(cand):
    managed = str(cand.get('Managed_By', 'Self')).lower()
    occ = cand.get('Occupation', '')
    edu = cand.get('Education', '')
    city = cand.get('City') or 'Hyderabad'
    gunas = cand.get('Gunas')

    astro_phrase = ""
    if gunas and gunas >= 28.0:
        astro_phrase = f"Our horoscopes reflect a promising {gunas} / 36 Gunas alignment (Uttama tier), indicating wonderful mutual harmony.\n\n"
    elif gunas and gunas >= 22.0:
        astro_phrase = f"Our horoscopes align at a favorable {gunas} / 36 Gunas harmony.\n\n"

    hook = ""
    occ_lower = occ.lower()
    if any(k in occ_lower for k in ['doctor', 'mbbs', 'surgeon', 'physician', 'md', 'dentist']):
        hook = "The devotion, resilience, and compassion required in medicine is something I hold in the highest regard.\n\n"
    elif any(k in occ_lower for k in ['advocate', 'lawyer', 'legal', 'llb', 'llm']):
        hook = "A foundation in law demands keen analytical clarity, intellectual depth, and integrity—qualities I deeply respect.\n\n"
    elif any(k in occ_lower for k in ['chartered accountant', 'ca', 'finance', 'banking', 'investment']):
        hook = "Navigating corporate finance and financial strategy requires exceptional discipline and sharpness, which genuinely stood out.\n\n"
    elif any(k in occ_lower for k in ['software', 'architect', 'data', 'cloud', 'engineer', 'developer', 'tech']):
        hook = "Coming from an enterprise technology architecture background myself, I truly appreciate the dedication that goes into engineering and problem-solving.\n\n"

    if 'parent' in managed or 'guardian' in managed:
        note = (
            "Hello Uncle & Aunty,\n\n"
            "I came across your daughter's profile and was genuinely filled with respect learning about her background and accomplishments. "
            "I am Pradeep (30, 6'0\", Senior Data Architect & AI Systems Lead in Hyderabad, working remotely for an enterprise technology firm).\n\n"
            "Hailing from the same cultured Telugu Goud community, our families share deep mutual regard for traditional values, humility, and family harmony.\n\n"
            f"{astro_phrase}"
            "Our family would consider it a true honor to connect with yours and share our complete family biodata and horoscope details if you feel our profiles could be a harmonious match."
        )
    elif 'sibling' in managed:
        note = (
            "Hello,\n\n"
            "I came across your sister's profile and was truly impressed by her journey and accomplishments. "
            "I am Pradeep (30, 6'0\", Senior Data Architect & AI Systems Lead in Hyderabad, working remotely for an enterprise technology firm).\n\n"
            "Belonging to the same cultured Telugu Goud community, our families share very similar cultural traditions, values, and roots.\n\n"
            f"{astro_phrase}"
            "Our family would love to connect and share more about our background if you feel our profiles could be a wonderful match."
        )
    else:
        note = (
            "Hi,\n\n"
            "I came across your profile and genuinely found your journey and perspective very inspiring. "
            "I am Pradeep (30, 6'0\"), working as a Senior Data Architect & AI Systems Lead based in Hyderabad (100% remote).\n\n"
            f"{hook}"
            "Belonging to the same Goud community, our cultural roots, perspectives, and grounded family values naturally align. "
            "I deeply appreciate meaningful conversations, mutual respect, and shared personal growth.\n\n"
            f"{astro_phrase}"
            "If you feel our life values and wavelengths align, I would be delighted to connect and get to know each other better!"
        )

    # STRICT ZERO NAMASTE ASSERTION
    if 'namaste' in note.lower() or 'namasthe' in note.lower():
        raise ValueError("CRITICAL: Prohibited greeting detected in note!")

    return note

def send_invitation(target_pid, note):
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
                return True, "Success (200 OK)", conn_res
            else:
                msg = conn_res.get('message', str(conn_res))
                return False, f"Code {code}: {msg}", conn_res
    except Exception as e:
        return False, f"HTTP Error: {e}", {}

def main():
    parser = argparse.ArgumentParser(description="Dispatch connect requests and smart High-EQ notes to fresh Goud 205 candidates.")
    parser.add_argument('--limit', type=int, default=60, help="Maximum profiles to dispatch in this run")
    parser.add_argument('--dry-run', action='store_true', help="Simulate dispatch without sending")
    args = parser.parse_args()

    log("=" * 65)
    log("🚀 LAUNCHING NEW GOUD 205 HIGH-EQ DISPATCH ENGINE (SMART CASTE MENTION)")
    log("=" * 65)

    if not os.path.exists(SEARCH_205_JSON):
        log("Error: goud_filtered_search_205.json not found.")
        return

    with open(SEARCH_205_JSON) as f:
        d205 = json.load(f)

    # Exclusions
    excluded_set = set()
    if os.path.exists(EXCLUDED_FILE):
        try:
            with open(EXCLUDED_FILE) as f:
                excluded_set = set(json.load(f))
        except Exception:
            pass

    candidates = d205.get('all_matching_candidates', [])
    fresh_candidates = [c for c in candidates if c.get('Contacted_Status') == 'Uncontacted']

    log(f"Found {len(fresh_candidates)} fresh uncontacted candidates in 205 search pool.")

    # Safety Filtering
    valid_queue = []
    for c in fresh_candidates:
        pid = c['Profile_ID']
        name = c.get('Name', '')

        if pid in excluded_set:
            log(f"  🚫 In excluded set: {pid}")
            continue

        if THALLA_PATTERN.search(name):
            log(f"  🚫 SISTER SURNAME GATE: {pid} ({name})")
            continue

        searchable = f"{c.get('Caste','')} {c.get('Sub_Caste','')} {c.get('About_Me','')} {name}".lower()
        searchable_clean = re.sub(r'\b[BMbm]\.?\s*Lib\.?\s*Sc\b\.?', ' ', searchable, flags=re.IGNORECASE)
        searchable_clean = re.sub(r'\b[BMbm]\.?\s*Sc\b\.?', ' ', searchable_clean, flags=re.IGNORECASE)

        if pid != 'DSHr9888940' and SC_PATTERNS.search(searchable_clean):
            log(f"  🚫 SC/ST Exclusion Gate: {pid} ({name})")
            continue

        valid_queue.append(c)

    log(f"Actionable fresh candidates ready to send: {len(valid_queue)}.")
    queue_to_process = valid_queue[:args.limit]
    log(f"Dispatching up to {len(queue_to_process)} candidates (Batch limit: {args.limit})...\n")

    sent_count = 0
    for idx, cand in enumerate(queue_to_process, 1):
        pid = cand['Profile_ID']
        managed = cand.get('Managed_By', 'Self')
        gunas = cand.get('Gunas')
        note = compose_new_note(cand)

        log(f"[{idx}/{len(queue_to_process)}] 📤 Sending connect to: {pid} | Managed: {managed} | Gunas: {gunas}")
        log(f"   Note preview:\n{note}\n")

        if args.dry_run:
            log(f"   [DRY RUN] Connect request simulated successfully for {pid}.")
            sent_count += 1
        else:
            ok, status_msg, res_data = send_invitation(pid, note)
            if ok:
                log(f"   ✅ [SENT] Connect request & High-EQ note delivered: {pid} ({status_msg})")
                sent_count += 1
                cand['Contacted_Status'] = 'Contacted'
                cand['Delivery_Status'] = 'Delivered'
                cand['Sent_At'] = datetime.now().isoformat()
            else:
                log(f"   ❌ [FAILED] Could not send to {pid}: {status_msg}")
                if 'limit' in status_msg.lower() or 'quota' in status_msg.lower():
                    log("   ⚠️ Daily limit detected, halting batch safely.")
                    break

            # Pacing delay
            if idx < len(queue_to_process):
                jitter = random.uniform(14.0, 22.0)
                log(f"   ⏳ Pacing delay: waiting {jitter:.1f}s before next request...")
                time.sleep(jitter)

    log("=" * 65)
    log(f"DISPATCH COMPLETE. Successfully processed: {sent_count} / {len(queue_to_process)}")
    log("=" * 65)

    if not args.dry_run and sent_count > 0:
        with open(SEARCH_205_JSON, 'w', encoding='utf-8') as f:
            json.dump(d205, f, indent=2, ensure_ascii=False)
        log("Updated goud_filtered_search_205.json with new contact statuses.")

if __name__ == '__main__':
    main()
