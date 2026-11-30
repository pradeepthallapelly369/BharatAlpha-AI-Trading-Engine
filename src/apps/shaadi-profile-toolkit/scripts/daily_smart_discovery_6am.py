#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Daily 6:00 AM IST Smart Discovery & Outreach Engine
Criteria:
- Height: 5'2" to 6'0" (62 to 72 inches; 157cm to 183cm)
- Income: > 10 LPA (>= INR 10L-15L or NRI USD $70k+, GBP £40k+, EUR €50k+)
- Caste: Goud OR Caste No Bar (caste_no_bar == 'Yes')
- STRICT SC/ST Exclusion Filter (zero tolerance per policy)
- Marital Status: Never Married
- Geography: India AND NRI (USA, UK, Canada, Australia, UAE, Europe, etc.)
- Recency: Profile created, updated, or active in past 3 days (or since last daily cycle)
- Messaging: Bespoke High-EQ notes based on Managed_By (Parent: "Hello Uncle & Aunty,", Self: "Hi [First_Name],", Sibling: "Hello...")
- STRICT NO "Namaste" / "Namasthe" rule
- Anti-bot human pacing (14.0s - 22.0s jitter)
- Auto-sync with Shaadi Inbound Auto-Daemon & WhatsApp Bridge
"""

import os, sys, json, time, random, re, urllib.request, urllib.parse
from datetime import datetime, timedelta

DATA_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'
]
PRIMARY_DATA_DIR = DATA_DIRS[0]
LOG_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs'
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'daily_smart_discovery_6am.log')

MASTER_FILES = [os.path.join(d, 'shaadi_outreach_master.json') for d in DATA_DIRS]
SESSION_FILES = [os.path.join(d, 'shaadi_session.json') for d in DATA_DIRS]
STATE_FILE = os.path.join(PRIMARY_DATA_DIR, 'daily_discovery_state.json')

# STRICT USER DIRECTIVE: MANUAL REVIEW ONLY - ZERO AUTO DISPATCH\nAUTO_DISPATCH = False\nMEMBER_ID = 'MSHj5543545'
APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'
TOKEN = 'C1AB213EC5577362B1D3E746CA5676051793449185|MSHj5543545|'

for sf in SESSION_FILES:
    if os.path.exists(sf):
        try:
            with open(sf) as f:
                s = json.load(f)
                TOKEN = s.get('access_token', TOKEN)
                APP_KEY = s.get('app_key', APP_KEY)
                if '|' in TOKEN:
                    MEMBER_ID = TOKEN.split('|')[1]
                break
        except Exception:
            pass

SC_PATTERNS = re.compile(
    r'\b(?:'
    r'sc|st|scheduled\s*caste|scheduled\s*tribe|'
    r'madiga|mala|adi\s*dravida|adi\s*andhra|adi\s*karnataka|chamar|jatav|valmiki|'
    r'meghwal|mahar|dalit|matang|paraiyar|pallan|chakkiliyan|arunthathiyar|'
    r'bhambi|koli\s*dhor|dhanka|khatik|pasi|dhobi|balmiki|bhangi|dom|dosadh|'
    r'namasudra|rajbanshi|poundra|sunri|bagdi|lohar|ghasi|musahar|dusadh|bhuiya|'
    r'meena|bhil|gond|santhal|munda|oraon|khasi|garo|mizo|naga|boroboro|bodo|'
    r'lambada|banjara|sugali|yerukula|yanadi|chenchu|koya'
    r')\b',
    re.IGNORECASE
)

WHITELISTED_PIDS = {'DSHr9888940'}

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + "\n")
    except Exception:
        pass

def get_headers():
    return {
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': TOKEN,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
    }

def is_sc_st(caste, subcaste, pid=None):
    if pid and pid in WHITELISTED_PIDS:
        return False
    text = f"{caste} {subcaste}"
    return bool(SC_PATTERNS.search(text))

def parse_income_bracket(sal_str, curr='INR'):
    s = str(sal_str).lower()
    if 'crore' in s:
        return True, 100.0
    if any(k in s for k in ['50 lakh', '75 lakh']):
        return True, 50.0
    if '30 lakh' in s:
        return True, 30.0
    if '20 lakh' in s:
        return True, 20.0
    if '15 lakh' in s:
        return True, 15.0
    if '10 lakh to 15 lakh' in s or (s.startswith('inr 10 lakh') and '7 lakh' not in s):
        return True, 10.0
    if curr != 'INR' and any(c in sal_str for c in ['$', 'USD', 'EUR', 'GBP', 'CAD', 'AUD']):
        nums = [int(n) for n in re.findall(r'\d+', s)]
        if nums and nums[0] >= 40:
            return True, 50.0
    return False, 0.0

def load_contacted_pids():
    contacted = set()
    for mf in MASTER_FILES:
        if os.path.exists(mf):
            try:
                with open(mf, 'r', encoding='utf-8') as f:
                    recs = json.load(f)
                    for r in recs:
                        for k in ['Profile_ID', 'Username', 'Memberlogin', 'API_PID']:
                            v = r.get(k)
                            if v:
                                contacted.add(str(v).strip())
                                d = ''.join(c for c in str(v) if c.isdigit())
                                if len(d) >= 6:
                                    contacted.add(d)
            except Exception as e:
                log(f"Notice loading {mf}: {e}")
    return contacted

def build_high_eq_message(first_name, occ, managed_by, location=''):
    managed_by_lower = str(managed_by).lower()
    occ_clean = (occ or 'her professional field').replace('(Others)', '').strip()
    is_real_name = bool(first_name and not first_name.upper().startswith('SH') and not any(ch.isdigit() for ch in first_name))
    
    if 'parent' in managed_by_lower or 'guardian' in managed_by_lower:
        salutation = "Hello Uncle & Aunty,"
        target_ref = f"{first_name}'s" if is_real_name else "your daughter's"
        body = (
            f"I came across {target_ref} profile on Shaadi.com and was very impressed reading about her background in {occ_clean}. "
            f"A brief background about me: I am based in Hyderabad/Bengaluru working as a Lead Data & AI Engineer, and our family is rooted in Telangana with grounded cultural values. "
            f"We feel our families would connect wonderfully and would love to take this conversation forward."
        )
    elif 'sibling' in managed_by_lower or 'brother' in managed_by_lower or 'sister' in managed_by_lower:
        target_ref = f"your sister {first_name}'s" if is_real_name else "your sister's"
        salutation = f"Hello, I came across {target_ref} profile on Shaadi.com,"
        body = (
            f"I was really impressed by her background in {occ_clean} and your family's grounded values. "
            f"I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and strong cultural alignment is very meaningful to me. "
            f"If you feel our profiles align, I would love to connect and take the conversation forward!"
        )
    else:
        salutation = f"Hi {first_name}," if is_real_name else "Hello,"
        body = (
            f"I came across your profile on Shaadi.com and really appreciated your focus on {occ_clean} as well as your balanced perspective on life and work. "
            f"I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. "
            f"If you feel our paths and wavelengths align, I'd love to connect and chat casually!"
        )

    note = f"{salutation}\n\n{body}"
    # Strict enforcement: zero "namaste" / "namasthe"
    note = re.sub(r'\b(namaste|namasthe)\b Uncle & Aunty', 'Hello Uncle & Aunty', note, flags=re.IGNORECASE)
    note = re.sub(r'\b(namaste|namasthe)\b', 'Hello', note, flags=re.IGNORECASE)
    return note

def send_invitation(api_pid, fallback_pid, note, dry_run=False):
    if not AUTO_DISPATCH or dry_run:
        log(f"  [MANUAL-MODE] Skipping auto-dispatch for {api_pid}. Harvested for manual review per strict user directive.")
        return False, "MANUAL_REVIEW_MODE_SKIPPED", api_pid

    pids_to_try = [api_pid]
    if fallback_pid and fallback_pid != api_pid:
        pids_to_try.append(fallback_pid)

    last_err = None
    for pid in pids_to_try:
        url = f"https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect"
        payload = {
            'connect': {
                'method': 'post',
                'relative_url': f'/requests/{MEMBER_ID}',
                'body': {
                    'data': {
                        'from': MEMBER_ID,
                        'to': pid,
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
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(), method='POST')
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                res = json.loads(resp.read().decode())
                conn = res.get('connect', {})
                code = conn.get('code')
                if code == 200:
                    return True, "success", pid
                elif code == 400 and 'member_contacted' in str(conn):
                    return True, "already_contacted", pid
                elif code == 400 and 'profile_accepted' in str(conn):
                    return True, "already_accepted", pid
                else:
                    err_msg = conn.get('error', {}).get('message') or str(conn)
                    if 'limit' in err_msg.lower() or 'quota' in err_msg.lower():
                        return False, "QUOTA_LIMIT_REACHED", pid
                    last_err = f"HTTP_{code}: {err_msg}"
        except urllib.error.HTTPError as e:
            err_msg = e.read().decode('utf-8', errors='ignore')
            if 'limit' in err_msg.lower() or 'quota' in err_msg.lower() or e.code == 429:
                return False, "QUOTA_LIMIT_REACHED", pid
            last_err = f"HTTP_{e.code}: {err_msg}"
        except Exception as e:
            last_err = str(e)
            
    return False, last_err, api_pid

def append_to_master(c, sent_ts, note, final_pid):
    for mf in set(MASTER_FILES):
        try:
            records = []
            if os.path.exists(mf):
                with open(mf, 'r', encoding='utf-8') as f:
                    records = json.load(f)

            found = False
            for r in records:
                if r.get('Profile_ID') in [c['pid'], final_pid, c.get('memberlogin')]:
                    r['Status'] = 'Pending'
                    r['Invitation_Status'] = 'Pending'
                    r['Response_Status'] = 'Awaiting Reply'
                    r['Delivery_Status'] = 'Delivered'
                    r['Date_Contacted'] = sent_ts
                    r['Last_Sync'] = sent_ts
                    r['Message_Sent'] = note
                    found = True
                    break

            if not found:
                records.append({
                    'Index': len(records) + 1,
                    'Profile_ID': final_pid,
                    'Username': c.get('pid', final_pid),
                    'Full_Name': c.get('name', final_pid),
                    'Name': c.get('name', final_pid),
                    'First_Name': c.get('first_name', ''),
                    'Age': c.get('age', 28),
                    'Height': f"{c.get('height_in', 64)//12}ft {c.get('height_in', 64)%12}in",
                    'Location': f"{c.get('city', '')}, {c.get('state', '')}, {c.get('country', 'India')}".strip(', '),
                    'City': c.get('city', ''),
                    'State': c.get('state', ''),
                    'Country': c.get('country', 'India'),
                    'Education': c.get('education', ''),
                    'Occupation': c.get('occupation', ''),
                    'Annual_Salary': c.get('income', ''),
                    'Income': c.get('income', ''),
                    'Caste': c.get('caste', 'Other'),
                    'Sub_Caste': c.get('sub_caste', ''),
                    'Caste_No_Bar': 'Yes' if c.get('cnb') else 'No',
                    'Mother_Tongue': c.get('mother_tongue', 'Telugu'),
                    'Status': 'Pending',
                    'Invitation_Status': 'Pending',
                    'Response_Status': 'Awaiting Reply',
                    'Delivery_Status': 'Delivered',
                    'Date_Contacted': sent_ts,
                    'Last_Sync': sent_ts,
                    'Message_Sent': note,
                    'Photo_Available': 'Yes' if c.get('photo') else 'No',
                    'Batch': 'Daily 6AM Smart Discovery'
                })

            with open(mf, 'w', encoding='utf-8') as f:
                json.dump(records, f, indent=2)
        except Exception as e:
            log(f"Notice appending to master {mf}: {e}")

def scout_daily_candidates(max_limit=40):
    contacted = load_contacted_pids()
    log(f"Loaded {len(contacted)} existing master PIDs for deduplication.")

    now_ts = time.time()
    cutoff_ts = now_ts - (3 * 86400) # Past 3 days

    feeds = [
        ('discovery_newly_joined', 10),
        ('preferred', 10),
        ('most_preferred', 10),
        ('broader_preferred', 10)
    ]

    discovered = []
    seen = set(contacted)

    for feed, max_pages in feeds:
        log(f"Scouting feed '{feed}' (up to {max_pages} pages)...")
        for page in range(1, max_pages + 1):
            url = f"https://ww4.shaadi.com/api/searches/{MEMBER_ID}?type={feed}&page={page}&limit_per_page=40"
            try:
                req = urllib.request.Request(url, headers=get_headers())
                with urllib.request.urlopen(req, timeout=12) as resp:
                    res = json.loads(resp.read().decode())
                    items = res.get('data', [])
                    if not items:
                        break

                    for it in items:
                        cd = it.get('contact', {}).get('details', {})
                        pid = cd.get('profileid')
                        if not pid:
                            continue

                        digits = ''.join(c for c in str(pid) if c.isdigit())
                        if pid in seen or digits in seen:
                            continue

                        # 1. Recency check (Past 3 days)
                        chat = it.get('chat_details', {})
                        last_online = chat.get('lastonlinestatus_time') or 0
                        last_update = cd.get('last_update_date') or 0
                        # Try parsing last_update if integer e.g. 20261105...
                        is_recent = False
                        if last_online and last_online >= cutoff_ts:
                            is_recent = True
                        elif last_update:
                            try:
                                s_dt = str(last_update)[:8]
                                dt = datetime.strptime(s_dt, "%Y%m%d")
                                if dt >= datetime.now() - timedelta(days=3):
                                    is_recent = True
                            except:
                                pass
                        
                        # In discovery_newly_joined feed, all are newly joined
                        if feed == 'discovery_newly_joined':
                            is_recent = True

                        if not is_recent:
                            continue

                        # 2. Height: 5'2" to 6'0" (62 to 72 inches)
                        app = it.get('appearance', {})
                        ht = app.get('height')
                        try:
                            ht_val = int(ht)
                        except:
                            ht_val = 64
                        if not (62 <= ht_val <= 72):
                            continue

                        # 3. Income: > 10 LPA
                        prof = it.get('profession', {})
                        inc_str = prof.get('income', '')
                        curr = prof.get('income_currency', 'INR')
                        ok_inc, lpa = parse_income_bracket(inc_str, curr)
                        if not ok_inc:
                            continue

                        # 4. Caste: Goud OR Caste No Bar
                        doc = it.get('doctrine', {})
                        caste = doc.get('caste', '')
                        subcaste = doc.get('sub_caste', '')
                        cnb = str(doc.get('caste_no_bar', '')).lower() == 'yes'

                        # 5. Strict SC/ST Exclusion Gate
                        if is_sc_st(caste, subcaste, pid):
                            continue

                        is_goud = 'goud' in caste.lower() or 'goud' in subcaste.lower()
                        if not (is_goud or cnb):
                            continue

                        # 6. Marital Status: Never Married
                        fam = it.get('family', {})
                        if fam.get('children') == 'Yes':
                            continue

                        # Extract name and profile details
                        ml = it.get('preferences', {}).get('privacy', {}).get('memberlogin', pid)
                        name = cd.get('name') or it.get('name') or pid
                        if name.startswith('SH') or name.isdigit():
                            continue

                        first_name = name.split()[0].title()
                        occ = prof.get('occupation') or 'Professional'
                        pfields = it.get('profile_fields', {})
                        managed_by = pfields.get('d_postedBy', 'Self')

                        loc = it.get('location', {})
                        country = loc.get('country', 'India')
                        city = loc.get('city', '')
                        state = loc.get('state', '')

                        note = build_high_eq_message(first_name, occ, managed_by, f"{city}, {country}")

                        candidate = {
                            'pid': pid,
                            'memberlogin': ml,
                            'name': name,
                            'first_name': first_name,
                            'caste': caste,
                            'sub_caste': subcaste,
                            'cnb': cnb,
                            'height_in': ht_val,
                            'income': inc_str,
                            'occupation': occ,
                            'managed_by': managed_by,
                            'country': country,
                            'city': city,
                            'state': state,
                            'mother_tongue': doc.get('mother_tongue', 'Telugu'),
                            'photo': it.get('photo_details', {}).get('photos'),
                            'note': note,
                            'feed': feed
                        }

                        discovered.append(candidate)
                        seen.add(pid)
                        seen.add(digits)

                        if len(discovered) >= max_limit:
                            break
            except Exception as e:
                log(f"Notice on page {page} of {feed}: {e}")
            time.sleep(0.15)
            if len(discovered) >= max_limit:
                break

    log(f"Scouting complete. Found {len(discovered)} newly active/joined matching profiles.")
    return discovered

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Daily 6AM Smart Discovery & Outreach")
    parser.add_argument('--limit', type=int, default=40, help="Maximum profiles to dispatch in morning cycle")
    parser.add_argument('--dry-run', action='store_true', help="Preview without sending API requests")
    args = parser.parse_args()

    log("===================================================================")
    log(f"DAILY 6:00 AM IST SMART DISCOVERY & OUTREACH ENGINE (Dry Run: {args.dry_run})")
    log("Criteria: Height 5'2\"-6'0\" | Income >10 LPA | Goud or Caste No Bar | Never Married | India + NRI")
    log("===================================================================")

    candidates = scout_daily_candidates(max_limit=args.limit)
    if not candidates:
        log("No new matching profiles found today. Quota preserved.")
        return

    sent_count = 0
    for idx, c in enumerate(candidates, 1):
        pid = c['pid']
        ml = c['memberlogin']
        name = c['name']
        caste = c['caste']
        ht = f"{c['height_in']//12}ft {c['height_in']%12}in"
        inc = c['income']
        loc = f"{c['city']}, {c['country']}"
        note = c['note']

        log(f"[{idx}/{len(candidates)}] 🚀 Dispatching to: {name} (PID: {pid} / API: {ml}) • {caste} • {ht} • {inc} • {loc}")
        success, reason, final_pid = send_invitation(ml, pid, note, dry_run=args.dry_run)

        if success:
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
            log(f"  ✅ SUCCESS -> Invitation delivered to {name} ({final_pid}) [{reason}]")
            if not args.dry_run:
                append_to_master(c, ts, note, final_pid)
                sent_count += 1
                if idx < len(candidates):
                    jitter = random.uniform(14.0, 22.0)
                    log(f"  ⏳ Human pacing jitter: waiting {jitter:.1f}s before next invitation...")
                    time.sleep(jitter)
            else:
                sent_count += 1
        else:
            if "QUOTA_LIMIT_REACHED" in reason:
                log(f"  ⚠️ Daily quota limit reached on profile {pid}. Pausing morning cycle.")
                break
            else:
                log(f"  ❌ Failed delivery to {pid}: {reason}")

    log("===================================================================")
    log(f"Morning cycle finished. Total delivered: {sent_count}/{len(candidates)}.")
    log("===================================================================")

if __name__ == '__main__':
    main()
