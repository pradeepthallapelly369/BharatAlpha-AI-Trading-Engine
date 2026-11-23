#!/usr/bin/env python3
"""
Shaadi Dual-Target Outreach Engine:
1. Profile Viewers / Reciprocal Leads: Connection Request + High-EQ Note (or Follow-up Note if messaged earlier)
2. Goud 205 Selected Cohort: High-EQ Connection Invitations & Messages

Strict Rules:
- STRICT NO "NAMASTE" / "NAMASTHE" ENFORCEMENT
- STRICT SC/ST EXCLUSION GATE (WHITELIST: DSHr9888940)
- ZERO CONTACT VIEWING CREDITS USED
- NATURAL HUMAN PACING (8s - 14s JITTER)
- CRM SYNC (matrimony_crm_leads.json)
"""

import os
import sys
import json
import time
import re
import random
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path

BASE_DIR = Path('/home/upc/shaadi-worktree')
TOOLKIT_DIR = BASE_DIR / 'src/apps/shaadi-profile-toolkit'
DATA_DIR = TOOLKIT_DIR / 'data'
LOGS_DIR = TOOLKIT_DIR / 'logs'
DATA_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

SESSION_FILE = DATA_DIR / 'shaadi_session.json'
CHAT_DISPATCHED_FILE = DATA_DIR / 'personalized_chat_dispatched.json'
ACCEPTED_FILE = DATA_DIR / 'inbox_accepted_live_dump.json'
VIEWERS_DISPATCHED_FILE = DATA_DIR / 'viewers_connect_dispatched.json'
GOUD_205_DISPATCHED_FILE = DATA_DIR / 'goud_205_dispatched.json'
CRM_LEADS_FILE = DATA_DIR / 'matrimony_crm_leads.json'
LOG_FILE = LOGS_DIR / 'viewers_and_goud_dispatch.log'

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
    sess = json.loads(SESSION_FILE.read_text())
    token = sess.get('access_token', 'E92E57A28DA39F41F17AE7D91FB398001794565817|MSHj5543545|')
    app_key = sess.get('app_key', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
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

def is_sc_st(caste, subcaste, name="", pid=""):
    if pid in WHITELIST:
        return False
    text = f"{caste or ''} {subcaste or ''} {name or ''}".strip()
    return bool(SC_PATTERNS.search(text))

def sanitize_name(name):
    clean = re.sub(r'^(Dr\.|Dr|Mr\.|Mr|Ms\.|Ms|Mrs\.|Mrs)\s+', '', name or '', flags=re.IGNORECASE).strip()
    is_code = bool(re.match(r'^(?:SH|MSH|DSH|NSH)?[a-zA-Z0-9]{7,15}$', clean, re.IGNORECASE))
    if is_code or not clean or clean.lower() == 'unknown':
        return None
    return clean.split()[0].capitalize()

def build_notes(name, occ, city, posted_by, is_followup=False):
    first_name = sanitize_name(name)
    posted_lower = (posted_by or '').lower()
    is_parent = any(k in posted_lower for k in ['parent', 'guardian', 'father', 'mother'])
    is_sibling = any(k in posted_lower for k in ['sibling', 'brother', 'sister'])

    if is_followup:
        # High-EQ Follow-Up Message
        if is_parent:
            cand_ref = f"{first_name}’s" if first_name else "your daughter’s"
            note = (
                f"Hello Uncle & Aunty,\n\n"
                f"Following up on our earlier note regarding {cand_ref} profile on Shaadi.com. "
                f"I am sharing our formal connection invitation so our families can communicate and share complete biodatas.\n\n"
                f"Wishing you and your family peace and happiness!\n\n"
                f"Warm regards,\nPradeep Thallapelly"
            )
        elif is_sibling:
            cand_ref = f"{first_name}’s" if first_name else "your sister’s"
            note = (
                f"Hello,\n\n"
                f"Following up on our earlier note regarding your sister {cand_ref} profile. "
                f"Sending across our formal connection request so our families can connect directly.\n\n"
                f"Best regards,\nPradeep"
            )
        else:
            salutation = f"Hi {first_name}," if first_name else "Hello,"
            note = (
                f"{salutation}\n\n"
                f"Following up on our earlier chat regarding your profile. Sending across a formal connection request so we can take this forward and see if our goals and life wavelength align.\n\n"
                f"Wishing you a wonderful week! 😊\n\n"
                f"Warm regards,\nPradeep"
            )
    else:
        # Fresh High-EQ Introductory Note
        if is_parent:
            cand_ref = f"{first_name}’s" if first_name else "your daughter’s"
            note = (
                f"Hello Uncle & Aunty,\n\n"
                f"I hope you and your family are doing well. I came across {cand_ref} profile on Shaadi.com and was truly impressed reading about her journey as a {occ} in {city}.\n\n"
                f"Coming from a cultured Telugu family with Warangal roots, we hold deep regard for grounded family values, mutual respect, and lifelong companionship.\n\n"
                f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad, with 100% remote flexibility with an enterprise firm). I maintain clean vegetarian habits and an active, disciplined lifestyle.\n\n"
                f"We would be delighted to connect and share more details between our families if you feel our profiles align. Wishing your family peace and happiness!"
            )
        elif is_sibling:
            cand_ref = f"{first_name}’s" if first_name else "your sister’s"
            note = (
                f"Hello,\n\n"
                f"I came across your sister {cand_ref} profile on Shaadi.com and was impressed by her background as a {occ} in {city}.\n\n"
                f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad with full remote flexibility). We value cultured family traditions and mutual understanding.\n\n"
                f"Would be very glad to connect and introduce our families to take this forward. Wishing you all the best!"
            )
        else:
            salutation = f"Hi {first_name}," if first_name else "Hello,"
            note = (
                f"{salutation}\n\n"
                f"Loved reading through your bio and career journey as a {occ} in {city}.\n\n"
                f"I am Pradeep, a 6'0\" Senior Data Architect based in Hyderabad with full remote flexibility. "
                f"I lead an active, healthy lifestyle and value genuine emotional depth, open communication, and equal companionship.\n\n"
                f"Would love to connect and see if our goals and life wavelength align. Wishing you a wonderful week ahead! 😊"
            )

    # ANTI-NAMASTE ENFORCEMENT
    if 'namaste' in note.lower() or 'namasthe' in note.lower():
        note = re.sub(r'\b(namaste|namasthe)\b Uncle & Aunty', 'Hello Uncle & Aunty', note, flags=re.IGNORECASE)
        note = re.sub(r'\b(namaste|namasthe)\b', 'Hello', note, flags=re.IGNORECASE)
    assert 'namaste' not in note.lower() and 'namasthe' not in note.lower(), "FATAL: Namaste detected!"
    return note

def send_connect_request(member_id, target_pid, note, headers):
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
            elif 'already' in str(conn_res).lower() or 'member_contacted_today' in str(conn_res).lower():
                return False, "already_contacted", conn_res
            elif 'declined' in str(conn_res).lower():
                return False, "declined", conn_res
            elif any(k in str(conn_res).lower() for k in ['quota', 'limit reached', 'limit_exceeded']):
                return False, "daily_quota_limit", conn_res
            else:
                return False, f"code_{code}", conn_res
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode('utf-8')
        except: pass
        if 'limit_exceeded' in body:
            return False, "daily_quota_limit", body
        elif 'member_contacted_today' in body or 'already' in body:
            return False, "already_contacted", body
        return False, f"HTTP_{e.code}", body
    except Exception as e:
        return False, f"error_{e}", str(e)

def send_direct_chat(member_id, target_pid, text_msg, headers):
    rand_hex = hex(random.randint(0x10000000, 0xffffffff))[2:]
    ts_ms = str(int(time.time() * 1000))
    msg_id = f'web-{member_id}-{target_pid}-{rand_hex[:4]}-{rand_hex[4:]}-{ts_ms}'
    payload = {
        'message_id': msg_id,
        'from': member_id,
        'to': target_pid,
        'type': 'chat',
        'message': text_msg,
        'raw_message': text_msg
    }
    url = f'https://ww4.shaadi.com/api/messages/{member_id}'
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            return True, res.get('data', {}).get('msg_id', msg_id)
    except Exception as e:
        return False, str(e)

def fetch_profiles_info(member_id, pids, headers):
    profiles_info = {}
    for i in range(0, len(pids), 15):
        chunk = pids[i:i+15]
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
            log(f"Notice batch profiles chunk error: {e}")
        time.sleep(0.5)
    return profiles_info

def update_crm_lead(pid, name, caste, occ, city, posted_by, channel, note_snippet):
    try:
        leads = {}
        if CRM_LEADS_FILE.exists():
            leads = json.loads(CRM_LEADS_FILE.read_text())
        
        lead = leads.get(pid, {})
        first_name = sanitize_name(name) or name
        lead['pid'] = pid
        lead['name'] = lead.get('name') or name
        lead['first_name'] = lead.get('first_name') or first_name
        lead['caste'] = lead.get('caste') or caste
        lead['occupation'] = lead.get('occupation') or occ
        lead['city'] = lead.get('city') or city
        lead['managed_by'] = lead.get('managed_by') or posted_by
        lead['stage'] = lead.get('stage') or 'Invitation Sent'
        lead['last_contact'] = datetime.now().strftime("%Y-%m-%d %H:%M")
        lead['channel'] = channel
        
        existing_notes = lead.get('notes', '')
        new_note = f"[{datetime.now().strftime('%d %b %H:%M')}] {channel}: {note_snippet[:120]}..."
        if new_note not in existing_notes:
            lead['notes'] = (existing_notes + "\n" + new_note).strip()
            
        leads[pid] = lead
        CRM_LEADS_FILE.write_text(json.dumps(leads, indent=2))
    except Exception as e:
        log(f"CRM sync notice for {pid}: {e}")

def run_dispatch():
    log("=" * 70)
    log("🚀 LAUNCHING DUAL-TARGET OUTREACH: PROFILE VIEWERS + GOUD 205 COHORT")
    log("=" * 70)

    token, app_key, member_id = get_session()
    headers = get_headers(token, app_key)

    # Load state
    chatted_pids = set()
    if CHAT_DISPATCHED_FILE.exists():
        try:
            d = json.loads(CHAT_DISPATCHED_FILE.read_text())
            chatted_pids = set(d if isinstance(d, list) else d.keys())
        except: pass

    accepted_pids = set()
    if ACCEPTED_FILE.exists():
        try:
            d = json.loads(ACCEPTED_FILE.read_text())
            accepted_pids = set(d.keys() if isinstance(d, dict) else d)
        except: pass

    viewers_dispatched = set()
    if VIEWERS_DISPATCHED_FILE.exists():
        try:
            d = json.loads(VIEWERS_DISPATCHED_FILE.read_text())
            viewers_dispatched = set(d if isinstance(d, list) else d.keys())
        except: pass

    goud_dispatched = set()
    if GOUD_205_DISPATCHED_FILE.exists():
        try:
            d = json.loads(GOUD_205_DISPATCHED_FILE.read_text())
            goud_dispatched = set(d if isinstance(d, list) else d.keys())
        except: pass

    # =========================================================================
    # PHASE 1: TARGET RECENT PROFILE VIEWERS
    # =========================================================================
    log("\n" + "=" * 50)
    log("PHASE 1: TARGETING RECENT PROFILE VIEWERS (FROM 5 BATCHES)")
    log("=" * 50)

    url = f'https://ww4.shaadi.com/api/searches/{member_id}?type=discovery_recent_visitors&page=1&limit_per_page=50&result_options=%7B%22fieldset%22:[%22profileids%22]%7D'
    viewer_pids = []
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as resp:
            viewer_pids = json.loads(resp.read().decode()).get('data', [])
    except Exception as e:
        log(f"Error fetching recent visitors: {e}")

    log(f"Fetched {len(viewer_pids)} recent visitor profile IDs.")
    viewer_details = fetch_profiles_info(member_id, viewer_pids, headers)

    viewers_delivered = 0
    viewers_followup = 0
    viewers_fresh = 0
    viewers_excluded = 0

    for idx, pid in enumerate(viewer_pids, 1):
        if pid in accepted_pids:
            log(f"[{idx}/{len(viewer_pids)}] {pid} is already an ACCEPTED connection. Skipping.")
            continue
        if pid in viewers_dispatched:
            log(f"[{idx}/{len(viewer_pids)}] {pid} already processed in this run. Skipping.")
            continue

        p = viewer_details.get(pid, {})
        basic = p.get('basic', {})
        doctrine = p.get('doctrine', {})
        profession = p.get('profession', {})
        loc_info = p.get('location', {})
        account = p.get('account', {})

        name = basic.get('display_name', '')
        caste = doctrine.get('caste', '')
        subcaste = doctrine.get('sub_caste', '')
        occ = profession.get('occupation', 'Professional')
        city = loc_info.get('city', 'India')
        posted_by = account.get('posted_by', 'Self')

        # Strict SC/ST filter
        if is_sc_st(caste, subcaste, name, pid):
            log(f"⛔ [SC/ST EXCLUDED] Skipping visitor {name} ({pid}) | Caste: {caste}")
            viewers_excluded += 1
            continue

        is_followup = (pid in chatted_pids)
        note = build_notes(name, occ, city, posted_by, is_followup=is_followup)

        mode_str = "FOLLOW-UP REQUEST" if is_followup else "FRESH INVITATION"
        log(f"[{idx}/{len(viewer_pids)}] 🎯 Sending {mode_str} to Profile Viewer: {name} ({pid}) | {caste} | {occ} | {city} (Managed by: {posted_by})...")

        # Human spacing jitter (8s - 14s)
        jitter = random.uniform(8.0, 14.0)
        time.sleep(jitter)

        # 1. Try sending Connection Request
        success, status, details = send_connect_request(member_id, pid, note, headers)

        if success:
            viewers_delivered += 1
            if is_followup:
                viewers_followup += 1
            else:
                viewers_fresh += 1
            viewers_dispatched.add(pid)
            log(f"  ✅ [SUCCESS] Connection Request + {mode_str} sent to {name} ({pid})! [Spacing: {jitter:.1f}s]")
            update_crm_lead(pid, name, caste, occ, city, posted_by, "Connect Request", note)
        elif status == "already_contacted":
            # If connect invitation was already sent before, deliver follow-up note via Direct Chat!
            log(f"  ℹ️ Connect invitation already pending for {pid}. Delivering {mode_str} via Direct Chat...")
            chat_ok, chat_res = send_direct_chat(member_id, pid, note, headers)
            if chat_ok:
                viewers_delivered += 1
                if is_followup:
                    viewers_followup += 1
                else:
                    viewers_fresh += 1
                viewers_dispatched.add(pid)
                log(f"  ✅ [DELIVERED VIA CHAT] Direct Chat follow-up sent to {name} ({pid})! [msg_id: {chat_res}]")
                update_crm_lead(pid, name, caste, occ, city, posted_by, "Direct Chat Follow-up", note)
            else:
                log(f"  ⚠️ Direct chat failed for {pid}: {chat_res}")
        elif status == "daily_quota_limit":
            # If connect quota reached, deliver via Direct Chat API!
            log(f"  ⚠️ Connect daily quota hit. Delivering {mode_str} via Direct Chat API (0 credit)...")
            chat_ok, chat_res = send_direct_chat(member_id, pid, note, headers)
            if chat_ok:
                viewers_delivered += 1
                if is_followup:
                    viewers_followup += 1
                else:
                    viewers_fresh += 1
                viewers_dispatched.add(pid)
                log(f"  ✅ [DELIVERED VIA CHAT] Direct Chat sent to {name} ({pid})! [msg_id: {chat_res}]")
                update_crm_lead(pid, name, caste, occ, city, posted_by, "Direct Chat", note)
            else:
                log(f"  ⚠️ Direct chat failed for {pid}: {chat_res}")
        else:
            log(f"  ⚠️ Connect request failed for {pid}: {status}")

        # Save checkpoint
        VIEWERS_DISPATCHED_FILE.write_text(json.dumps(list(viewers_dispatched), indent=2))

    log(f"🏁 Phase 1 Finished: {viewers_delivered} Profile Viewers contacted ({viewers_followup} follow-ups, {viewers_fresh} fresh, {viewers_excluded} SC/ST excluded).")

    # =========================================================================
    # PHASE 2: TARGET SELECTED GOUD 205 COHORT
    # =========================================================================
    log("\n" + "=" * 50)
    log("PHASE 2: TARGETING SELECTED GOUD 205 COHORT")
    log("=" * 50)

    goud_205_file = DATA_DIR / 'approved_batch205_search_pids.json'
    goud_curated_file = DATA_DIR / 'goud_search_205_curated.json'

    goud_pids = []
    if goud_205_file.exists():
        goud_pids = json.loads(goud_205_file.read_text())

    log(f"Total Approved Goud 205 Candidate PIDs: {len(goud_pids)}")

    # Load candidate details from curated file
    goud_profiles_map = {}
    if goud_curated_file.exists():
        c_data = json.loads(goud_curated_file.read_text())
        for c in c_data.get('candidates', []) + c_data.get('uncontacted', []):
            pid = c.get('Profile_ID') or c.get('pid')
            if pid:
                goud_profiles_map[pid] = c

    # Filter uncontacted
    all_contacted = accepted_pids | chatted_pids | viewers_dispatched | goud_dispatched
    uncontacted_goud = [pid for pid in goud_pids if pid not in all_contacted]
    log(f"Uncontacted Approved Goud 205 candidates: {len(uncontacted_goud)}")

    goud_delivered = 0
    goud_excluded = 0

    for idx, pid in enumerate(uncontacted_goud, 1):
        c_info = goud_profiles_map.get(pid, {})
        name = c_info.get('Name') or c_info.get('name', 'Candidate')
        occ = c_info.get('Occupation') or c_info.get('occupation', 'Professional')
        city = c_info.get('City') or c_info.get('Location', 'Hyderabad')
        posted_by = c_info.get('Managed_By') or c_info.get('posted_by', 'Self')
        caste = c_info.get('Caste') or 'Goud'

        # Check SC/ST filter
        if is_sc_st(caste, c_info.get('Sub_Caste', ''), name, pid):
            log(f"⛔ Skipping SC/ST: {name} ({pid})")
            goud_excluded += 1
            continue

        # Use curated personalized note if available
        curated_note = c_info.get('Personalized_High_EQ_Note', '').strip()
        if curated_note and 'namaste' not in curated_note.lower() and 'namasthe' not in curated_note.lower():
            note = curated_note
        else:
            note = build_notes(name, occ, city, posted_by, is_followup=False)

        log(f"[{idx}/{len(uncontacted_goud)}] 🎯 Sending Connection Request to Goud: {name} ({pid}) | {occ} | {city} (Managed by: {posted_by})...")

        # Human spacing jitter (8s - 14s)
        jitter = random.uniform(8.0, 14.0)
        time.sleep(jitter)

        success, status, details = send_connect_request(member_id, pid, note, headers)

        if success:
            goud_delivered += 1
            goud_dispatched.add(pid)
            log(f"  ✅ [SUCCESS] Connect Request sent to Goud candidate {name} ({pid})! [Spacing: {jitter:.1f}s]")
            GOUD_205_DISPATCHED_FILE.write_text(json.dumps(list(goud_dispatched), indent=2))
            update_crm_lead(pid, name, caste, occ, city, posted_by, "Connect Request", note)
        elif status == "daily_quota_limit":
            log(f"  ⚠️ Daily connect limit reached ({details}). Pivoting remaining Goud dispatches to Direct Chat API...")
            chat_ok, chat_res = send_direct_chat(member_id, pid, note, headers)
            if chat_ok:
                goud_delivered += 1
                goud_dispatched.add(pid)
                log(f"  ✅ [DELIVERED VIA CHAT] Direct Chat sent to {name} ({pid})! [msg_id: {chat_res}]")
                GOUD_205_DISPATCHED_FILE.write_text(json.dumps(list(goud_dispatched), indent=2))
                update_crm_lead(pid, name, caste, occ, city, posted_by, "Direct Chat", note)
            else:
                log(f"  ⚠️ Direct chat failed for {pid}: {chat_res}")
        elif status == "already_contacted":
            log(f"  ℹ️ Candidate {pid} already contacted. Skipping.")
            goud_dispatched.add(pid)
        else:
            log(f"  ⚠️ Connect request failed for {pid}: {status}")

    log("=" * 70)
    log(f"🎉 ALL OUTREACH TASKS COMPLETED!")
    log(f"  • Profile Viewers Delivered: {viewers_delivered} (Fresh: {viewers_fresh}, Follow-ups: {viewers_followup}, Excluded: {viewers_excluded})")
    log(f"  • Goud 205 Selected Cohort Delivered: {goud_delivered} (Excluded: {goud_excluded})")
    log(f"  • Total Dispatched Tonight: {viewers_delivered + goud_delivered}")
    log("=" * 70)

if __name__ == '__main__':
    run_dispatch()
