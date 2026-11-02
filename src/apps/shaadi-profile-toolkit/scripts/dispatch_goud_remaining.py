#!/usr/bin/env python3
"""
Autonomous High-EQ Dispatch Engine for Remaining Goud Candidates
- Ingests goud_matrimony_master.json
- Strictly skips:
  1. Any candidate in goud_excluded_pids.json (user-excluded)
  2. Any candidate already contacted / delivered
  3. Any candidate marked Delivery_Status == 'Delivered'
- Prioritizes:
  1. Valid Photo (Has_Photo == 1 & valid URL)
  2. Recent Activity (Online now, hours ago, recent days)
  3. High Income & NRI Affluence (Foreign currencies USD/AUD/GBP/EUR/AED, INR 30L+)
  4. Astrology (Gunas >= 28)
- Intelligent Archetype Personalization:
  - NRI / Global (USA, UK, Australia, UAE, Canada)
  - Rich / High Income / Tech & Corporate Leadership
  - Medical / Doctors
  - Non-working / Homemaker / Traditional
  - Family-managed (Uncle & Aunty) vs Self-managed
- Automatic Quota Rollover:
  - On daily limit, sleeps gracefully until 12:01 AM IST midnight renewal, then resumes automatically
- Human pacing: 14.0s - 22.0s random delay
- Full writeback across all directories
"""

import os
import sys
import json
import time
import random
import re
import urllib.request
import urllib.parse
from datetime import datetime, timedelta
import pandas as pd

MEMBER_ID = 'MSHj5543545'
DEFAULT_APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')):
    TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
else:
    TOOLKIT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))

DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
LOGS_DIR = os.path.join(TOOLKIT_DIR, 'logs')
os.makedirs(LOGS_DIR, exist_ok=True)

MASTER_JSON = os.path.join(DATA_DIR, 'goud_matrimony_master.json')
EXCEL_PATH = os.path.join(DATA_DIR, 'Goud_Matrimony_Master_Tracker.xlsx')
OUTREACH_PATH = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
EXCLUDED_PATH = os.path.join(DATA_DIR, 'goud_excluded_pids.json')
SESSION_PATH = os.path.join(DATA_DIR, 'shaadi_session.json')
LOG_PATH = os.path.join(LOGS_DIR, 'dispatch_goud_remaining.log')

EVERY_THING_CLAUDE = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit'
SHAADI_WORKTREE = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit'

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_PATH, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:
        pass

def get_session_info():
    token = None
    app_key = DEFAULT_APP_KEY
    for sp in [SESSION_PATH, os.path.join(EVERY_THING_CLAUDE, 'data', 'shaadi_session.json')]:
        if os.path.exists(sp):
            try:
                with open(sp) as f:
                    data = json.load(f)
                    tok = data.get('token') or data.get('access_token')
                    if tok:
                        token = tok
                    ak = data.get('app_key')
                    if ak:
                        app_key = ak
                    if token:
                        break
            except Exception:
                pass
    if not token:
        token = os.environ.get('SHAADI_ACCESS_TOKEN', '')
    return token, app_key

def load_excluded_pids():
    excluded = set()
    for ep in [EXCLUDED_PATH, os.path.join(EVERY_THING_CLAUDE, 'data', 'goud_excluded_pids.json')]:
        if os.path.exists(ep):
            try:
                with open(ep) as f:
                    data = json.load(f)
                    for item in data:
                        if isinstance(item, str):
                            excluded.add(item)
            except Exception as e:
                pass
    return excluded

def load_contacted_pids():
    contacted = set()
    for mp in [OUTREACH_PATH, os.path.join(EVERY_THING_CLAUDE, 'data', 'shaadi_outreach_master.json')]:
        if os.path.exists(mp):
            try:
                with open(mp) as f:
                    data = json.load(f)
                    for it in data:
                        pid = it.get('Profile_ID') or it.get('profile_id')
                        if pid:
                            contacted.add(pid)
            except Exception:
                pass
    return contacted

def append_to_master_outreach(c, sent_ts, note):
    rec = {
        'Profile_ID': c['Profile_ID'],
        'Name': c.get('Name'),
        'Age': c.get('Age'),
        'Height': c.get('Height'),
        'Location': c.get('Location'),
        'Caste': c.get('Caste', 'Goud'),
        'Education': c.get('Education'),
        'Occupation': c.get('Occupation'),
        'Annual_Salary': c.get('Annual_Salary') or c.get('Income_Tier'),
        'Income_Tier': c.get('Income_Tier'),
        'Gunas': c.get('Gunas'),
        'Dosha': c.get('Dosha'),
        'Managed_By': c.get('Managed_By'),
        'Personalized_Note_Sent': note,
        'Delivery_Status': 'Delivered',
        'Status': 'Delivered',
        'Sent_Timestamp': sent_ts,
        'Photo_URL': c.get('Photo_URL')
    }
    for op in [OUTREACH_PATH, os.path.join(EVERY_THING_CLAUDE, 'data', 'shaadi_outreach_master.json')]:
        try:
            cur = []
            if os.path.exists(op):
                with open(op, 'r', encoding='utf-8') as f:
                    cur = json.load(f)
            # Remove any existing dup
            cur = [x for x in cur if x.get('Profile_ID') != c['Profile_ID']]
            cur.append(rec)
            with open(op, 'w', encoding='utf-8') as f:
                json.dump(cur, f, indent=2)
        except Exception as e:
            log(f"Notice saving outreach entry: {e}")

def save_master_candidates(candidates):
    for base in [TOOLKIT_DIR, EVERY_THING_CLAUDE, SHAADI_WORKTREE]:
        target = os.path.join(base, 'data', 'goud_matrimony_master.json')
        try:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, 'w', encoding='utf-8') as f:
                json.dump(candidates, f, indent=2)
        except Exception:
            pass

    try:
        df = pd.DataFrame(candidates)
        df.to_excel(EXCEL_PATH, index=False)
        dest_xl = os.path.join(EVERY_THING_CLAUDE, 'data', 'Goud_Matrimony_Master_Tracker.xlsx')
        df.to_excel(dest_xl, index=False)
    except Exception as e:
        log(f"Notice exporting Excel: {e}")

def calculate_priority_score(c):
    score = 0.0
    
    # 1. PHOTO (Highest Priority Tier)
    has_photo = c.get('Has_Photo') == 1 and bool(c.get('Photo_URL')) and 'photo-request' not in str(c.get('Photo_URL'))
    if has_photo:
        score += 10000.0
        
    # 2. ACTIVITY RECENCY
    act = (str(c.get('Activity_Text', '')) + ' ' + str(c.get('Last_Online_Text', ''))).lower()
    if 'online' in act or 'active now' in act:
        score += 2000.0
    elif 'm ago' in act or 'min' in act:
        score += 1900.0
    elif 'h ago' in act:
        try:
            h = int(re.search(r'(\d+)h', act).group(1))
            score += max(1200.0, 1850.0 - h * 25.0)
        except Exception:
            score += 1500.0
    elif 'd ago' in act:
        try:
            d = int(re.search(r'(\d+)d', act).group(1))
            score += max(600.0, 1200.0 - d * 150.0)
        except Exception:
            score += 800.0
    elif '1w ago' in act:
        score += 400.0
    elif '2w ago' in act:
        score += 200.0
        
    # 3. INCOME & NRI / AFFLUENCE
    sal = str(c.get('Annual_Salary') or c.get('Income_Tier') or '')
    loc = str(c.get('Location') or '')
    
    is_nri = any(cur in sal for cur in ['AUD', 'USD', 'GBP', 'EUR', 'CAD', 'SGD', 'AED']) or any(
        cntry in loc for cntry in ['Australia', 'United States', 'USA', 'UK', 'Canada', 'United Kingdom', 'Dubai', 'UAE', 'Singapore', 'Germany']
    )
    
    if is_nri:
        score += 2500.0
    elif any(t in sal for t in ['Above 1 Crore', 'INR 75 Lakh', 'INR 50 Lakh']):
        score += 2400.0
    elif 'INR 30 Lakh to 50 Lakh' in sal:
        score += 2000.0
    elif 'INR 20 Lakh to 30 Lakh' in sal:
        score += 1600.0
    elif 'INR 15 Lakh to 20 Lakh' in sal:
        score += 1300.0
    elif 'INR 10 Lakh to 15 Lakh' in sal:
        score += 1000.0
    elif 'INR 7 Lakh to 10 Lakh' in sal:
        score += 700.0
    elif 'INR 4 Lakh to 7 Lakh' in sal:
        score += 400.0
    elif 'INR 2 Lakh to 4 Lakh' in sal:
        score += 250.0
        
    # 4. ASTROLOGY (Gunas)
    try:
        g = float(c.get('Gunas') or 0)
        if g >= 30:
            score += 300.0
        elif g >= 25:
            score += 150.0
    except Exception:
        pass
        
    # 5. EDUCATION / PROFESSION BOOST
    edu = str(c.get('Education', '')).lower()
    occ = str(c.get('Occupation', '')).lower()
    if any(k in edu or k in occ for k in ['doctor', 'software', 'm.tech', 'ms ', 'mba', 'architect', 'data', 'executive', 'lead', 'manager']):
        score += 200.0
        
    return score

def clean_greeting(c):
    first = str(c.get('First_Name') or c.get('Name') or '').strip()
    pid = str(c.get('Profile_ID') or '').strip()
    managed_by = str(c.get('Managed_By') or '').lower()
    
    is_id_fragment = (
        first.lower() in pid.lower() or 
        len(first) <= 4 or 
        bool(re.match(r'^[A-Z][a-z0-9]{1,3}$', first)) or 
        any(char.isdigit() for char in first)
    )
    
    if 'parent' in managed_by or 'guardian' in managed_by:
        return 'Namaste Uncle & Aunty,'
    elif 'sibling' in managed_by or 'brother' in managed_by or 'sister' in managed_by:
        return 'Namaste,'
        
    if not is_id_fragment and len(first) > 2:
        return f'Namaste {first},'
    return 'Namaste,'

def generate_high_eq_note(c):
    managed_by = str(c.get('Managed_By') or '').lower()
    is_family = 'parent' in managed_by or 'guardian' in managed_by
    is_sibling = 'sibling' in managed_by or 'brother' in managed_by or 'sister' in managed_by
    
    sal = str(c.get('Annual_Salary') or c.get('Income_Tier') or '')
    loc = str(c.get('Location') or '')
    occ = str(c.get('Occupation') or '')
    edu = str(c.get('Education') or '')
    gunas = c.get('Gunas')
    
    is_nri = any(cur in sal for cur in ['AUD', 'USD', 'GBP', 'EUR', 'CAD', 'SGD', 'AED']) or any(
        cntry in loc for cntry in ['Australia', 'United States', 'USA', 'UK', 'Canada', 'United Kingdom', 'Dubai', 'UAE', 'Singapore', 'Germany']
    )
    is_high_income = any(t in sal for t in ['Above 1 Crore', 'INR 75 Lakh', 'INR 50 Lakh', 'INR 30 Lakh to 50 Lakh', 'INR 20 Lakh to 30 Lakh', 'INR 15 Lakh to 20 Lakh'])
    is_not_working = 'not working' in occ.lower() or 'homemaker' in occ.lower() or 'not applicable' in sal.lower()
    is_medical = any(m in occ.lower() or m in edu.lower() for m in ['doctor', 'medical', 'mbbs', 'bds', 'md', 'healthcare', 'surgeon'])
    is_tech_leadership = any(t in occ.lower() or t in edu.lower() for t in ['software', 'developer', 'engineer', 'architect', 'data', 'analyst', 'manager', 'lead', 'tech'])
    
    greeting = clean_greeting(c)
    
    astro_clause = ''
    try:
        g_val = float(gunas)
        if g_val >= 28:
            astro_clause = f' Our horoscopes also reflect an auspicious {g_val:.1f}/36 Gunas alignment.'
    except Exception:
        pass
        
    # NRI ARCHETYPE
    if is_nri:
        if is_family:
            return (
                f"{greeting}\n\n"
                f"I came across your daughter's profile and hold deep admiration for her accomplishments and global journey in {loc}. "
                f"I am Pradeep (30, 6'0\", Senior Data Engineer based in Hyderabad, working remotely for a US-based enterprise technology firm).\n\n"
                f"Coming from a cultured Telugu Goud family, we hold high regard for traditional values, mutual respect, and family warmth. "
                f"We genuinely appreciate how she has built a wonderful international path while remaining deeply anchored in our roots.{astro_clause}\n\n"
                f"Our family would be truly honored to connect with yours and exchange complete biodata and horoscope details to take the conversation forward."
            )
        else:
            return (
                f"{greeting}\n\n"
                f"I came across your profile and was genuinely impressed by your journey and perspective in {loc}. "
                f"I am Pradeep, working as a Senior Data Engineer & Analytics Lead based in Hyderabad (100% remote for a US-based enterprise technology company).\n\n"
                f"Collaborating extensively with US organizations while staying anchored in our Telugu Goud roots, I truly appreciate the balance of an open global perspective and grounded family values. "
                f"In a life partner, I deeply value mutual respect, intellectual companionship, and shared life goals. I am very open to discussing location preferences and future plans together.{astro_clause}\n\n"
                f"Would be glad to connect and see if our thoughts align well!"
            )
            
    # MEDICAL ARCHETYPE
    elif is_medical:
        if is_family:
            return (
                f"{greeting}\n\n"
                f"I came across your daughter's profile and have deep respect for her noble profession and dedication in healthcare. "
                f"I am Pradeep (30, 6'0\", Senior Data Engineer based in Hyderabad, working remotely for a US-based enterprise technology firm).\n\n"
                f"Hailing from a cultured Telugu Goud family, we hold great admiration for the empathy and service that healthcare demands. "
                f"We value humility, traditional principles, and family harmony above all.{astro_clause}\n\n"
                f"Our family would consider it a privilege to connect with yours and share our complete family biodata and horoscope details."
            )
        else:
            return (
                f"{greeting}\n\n"
                f"I came across your profile and hold immense respect for your commitment and noble work in healthcare. "
                f"I am Pradeep, working as a Senior Data Engineer & Analytics Lead in Hyderabad (100% remote).\n\n"
                f"I understand the dedication and heart your profession requires. In a partner, I deeply value empathy, mutual understanding, and creating a supportive, joyful home life alongside our professional callings.{astro_clause}\n\n"
                f"Would be truly glad to connect and take the conversation forward."
            )
            
    # RICH / HIGH INCOME / CORPORATE LEADERSHIP ARCHETYPE
    elif is_high_income or is_tech_leadership:
        occ_display = occ if occ and 'others' not in occ.lower() else 'her professional career'
        if is_family:
            return (
                f"{greeting}\n\n"
                f"I came across your daughter's profile and was genuinely impressed learning about her admirable career achievements and educational background. "
                f"I am Pradeep (30, 6'0\", Senior Data Engineer based in Hyderabad, working remotely for a US-based enterprise technology firm).\n\n"
                f"Hailing from a cultured Telugu Goud family, we value both professional excellence and traditional principles of humility, mutual respect, and family harmony.{astro_clause}\n\n"
                f"Our family would be truly glad to connect with yours and exchange complete family biodata and horoscope details if you feel our profiles could be a harmonious match."
            )
        else:
            return (
                f"{greeting}\n\n"
                f"I came across your profile and genuinely admire the drive and dedication you bring to your career as a {occ_display}. "
                f"I am Pradeep, working as a Senior Data Engineer & Analytics Lead in Hyderabad (100% remote for a US-based enterprise technology firm).\n\n"
                f"I hold deep respect for ambitious, self-driven professionals who balance career aspirations with grounded values and family warmth. In a partner, I value intellectual synergy, open communication, and mutual encouragement where both partners thrive together.{astro_clause}\n\n"
                f"Would love to connect and see if our outlooks resonate!"
            )
            
    # NON-WORKING / HOMEMAKER / TRADITIONAL ARCHETYPE
    elif is_not_working:
        if is_family:
            return (
                f"{greeting}\n\n"
                f"I came across your daughter's profile and hold deep regard for the gentle values, warmth, and cultural upbringing reflected in her profile. "
                f"I am Pradeep (30, 6'0\", Senior Data Engineer based in Hyderabad, working remotely for a US-based enterprise technology firm).\n\n"
                f"Coming from a traditional, close-knit Telugu Goud family, we cherish mutual respect, simplicity, and harmonious relationships above all else.{astro_clause}\n\n"
                f"Our family would be honored and delighted to connect with yours and share our complete biodata and horoscope details with your blessings."
            )
        else:
            return (
                f"{greeting}\n\n"
                f"I came across your profile and found your simplicity, warmth, and family-oriented perspective truly refreshing. "
                f"I am Pradeep, working as a Senior Data Engineer based in Hyderabad (100% remote).\n\n"
                f"For me, marriage is about mutual care, peaceful companionship, emotional understanding, and building a loving, supportive home together. I deeply value kindness, cultural grounding, and someone with whom everyday life feels genuine and joyful.{astro_clause}\n\n"
                f"I would be delighted to connect and get to know each other if you feel our thoughts align!"
            )
            
    # STANDARD WORKING PROFESSIONAL (Balanced)
    else:
        if is_family:
            return (
                f"{greeting}\n\n"
                f"I came across your daughter's profile and was very pleased to learn about her background in {edu or loc}. "
                f"I am Pradeep (30, 6'0\", Senior Data Engineer based in Hyderabad, working remotely for a US-based enterprise technology firm).\n\n"
                f"Hailing from a cultured Telugu Goud family, we hold deep regard for family harmony, traditional values, and mutual respect.{astro_clause}\n\n"
                f"Our family would be truly glad to connect with yours to share complete biodata and horoscope details if you feel our profiles could be a good match."
            )
        else:
            return (
                f"{greeting}\n\n"
                f"I came across your profile and was genuinely drawn to your balanced personality and background. "
                f"I am Pradeep, working as a Senior Data Engineer & Analytics Lead in Hyderabad (100% remote).\n\n"
                f"I hold deep regard for someone who values both professional stability and meaningful family time. I believe a strong partnership is built on mutual respect, open communication, and shared laughter.{astro_clause}\n\n"
                f"Would be glad to connect and see if our thoughts and values align well!"
            )

def send_invitation(token, app_key, target_pid, note):
    url = f"https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect"
    headers = {
        'Accept': 'application/json, text/plain, */*',
        'X-App-Key': app_key,
        'X-Platform': 'web',
        'X-Access-Token': token,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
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
    if code == 429:
        return True
    terms = ['quota', 'daily_limit', 'daily invitation limit', 'limit exceeded', 'limit_exceeded', 'request_connect_limit', 'exceeded']
    return any(t in res_str for t in terms)

def sleep_until_midnight_renewal():
    now = datetime.now()
    if now.hour == 0 and now.minute < 20:
        log('⏳ Quota limit reported near midnight (remote clock rollover lag ~10m). Retrying in 5 minutes...')
        time.sleep(300)
        return

    target = datetime(now.year, now.month, now.day, 0, 1, 0)
    if now >= target:
        tomorrow = now.date() + timedelta(days=1)
        target = datetime(tomorrow.year, tomorrow.month, tomorrow.day, 0, 1, 0)
    sec = max((target - now).total_seconds(), 0.0)
    log(f'🌙 [DAILY QUOTA REACHED] Sleeping until 12:01 AM IST midnight renewal ({sec/3600:.2f} hours)...')
    while True:
        now = datetime.now()
        rem = max((target - now).total_seconds(), 0.0)
        if rem <= 15:
            time.sleep(rem)
            break
        step = min(rem - 10, 600)
        log(f'⏳ Standby countdown: {rem/3600:.2f}h remaining until 12:01 AM IST midnight renewal...')
        time.sleep(step)
    log('🌅 [MIDNIGHT RENEWAL ACTIVE] Daily quota renewed! Resuming autonomous dispatch now...')

def dispatch_remaining_gouds():
    token, app_key = get_session_info()
    if not token:
        log('❌ Fatal: No valid Shaadi access token found.')
        return

    with open(MASTER_JSON, 'r', encoding='utf-8') as f:
        master_candidates = json.load(f)

    excluded_pids = load_excluded_pids()
    contacted_pids = load_contacted_pids()

    # Identify eligible candidates
    eligible = []
    for c in master_candidates:
        pid = c['Profile_ID']
        if pid in excluded_pids:
            continue
        if pid in contacted_pids or pid[1:] in contacted_pids or c.get('Delivery_Status') == 'Delivered':
            continue
        eligible.append(c)

    # Sort strictly by user prioritization criteria:
    # 1. Valid Photo (Top tier)
    # 2. Activity Recency (Online, hours ago, recent days)
    # 3. High Income & NRI (USD/AUD/GBP/EUR/AED, INR 30L+)
    # 4. Astrology (Gunas >= 28)
    eligible.sort(key=calculate_priority_score, reverse=True)

    log('===========================================================================')
    log('💌 AUTONOMOUS HIGH-EQ DISPATCH: PRIORITIZED REMAINING GOUD POOL')
    log('===========================================================================')
    log(f'Total candidates in master: {len(master_candidates)}')
    log(f'Already contacted / delivered: {len(contacted_pids)}')
    log(f'User-excluded candidates (STRICTLY SKIPPED): {len(excluded_pids)}')
    log(f'Eligible candidates to contact: {len(eligible)}')
    log('Prioritization: Photos ➜ Recent Activity ➜ NRI / High-Income ➜ Astrology')
    log('Archetypes Tailored: NRI | High-Income/Tech | Doctors | Non-Working | Family vs Self')
    log('Anti-bot human jitter: 14.0s - 22.0s random delay')
    log('Designation enforced: Senior Data Engineer & Analytics Lead')

    if not eligible:
        log('🎉 All non-excluded Goud candidates have already been contacted! 100% complete.')
        return

    idx = 0
    delivered_count = 0

    while idx < len(eligible):
        c = eligible[idx]
        pid = c['Profile_ID']
        name = c['Name']

        # Re-check exclusion dynamically before sending each message
        excluded_pids = load_excluded_pids()
        if pid in excluded_pids:
            log(f"🚫 Profile {name} ({pid}) was excluded by user. Skipping.")
            c['Status'] = 'Excluded by User'
            idx += 1
            continue

        # Generate intelligent High-EQ note tailored to candidate's exact archetype
        note = generate_high_eq_note(c)
        score = calculate_priority_score(c)
        has_photo_str = '📷 Photo' if (c.get('Has_Photo') == 1 and 'photo-request' not in str(c.get('Photo_URL'))) else '⚪ No Photo'
        act_str = c.get('Activity_Text') or c.get('Last_Online_Text') or 'N/A'
        sal_str = c.get('Annual_Salary') or 'N/A'
        loc_str = c.get('Location') or 'N/A'

        log('')
        log(f"[{idx + 1}/{len(eligible)}] Candidate #{idx + 1}: {name} ({pid}) [Priority Score: {score:.0f}]")
        log(f"Attributes: {has_photo_str} | Activity: {act_str} | Income: {sal_str} | Loc: {loc_str} | Mgd: {c.get('Managed_By')}")
        log(f"High-EQ Note Preview:\n{note}")

        success, code, res = send_invitation(token, app_key, pid, note)
        sent_ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')

        if success:
            log(f"✅ {code} SUCCESS: Invitation & High-EQ note DELIVERED to {name} ({pid})!")
            c['Status'] = 'Delivered'
            c['Delivery_Status'] = 'Delivered'
            c['Sent_Timestamp'] = sent_ts
            c['Personalized_Note_Sent'] = note
            save_master_candidates(master_candidates)
            append_to_master_outreach(c, sent_ts, note)
            contacted_pids.add(pid)
            delivered_count += 1
            idx += 1
        elif is_quota_exceeded(code, res):
            log(f"🛑 [DAILY QUOTA REACHED] Shaadi daily quota reached on profile {name} ({pid}). Code: {code}")
            sleep_until_midnight_renewal()
            token, app_key = get_session_info()
            continue
        else:
            log(f"⚠️ Warning: Non-success code {code} for {name} ({pid}): {res}")
            c['Status'] = f'Error ({code})'
            save_master_candidates(master_candidates)
            idx += 1

        if idx < len(eligible):
            delay = round(random.uniform(14.0, 22.0), 1)
            log(f"⏳ Anti-bot human pacing: sleeping {delay}s before next send...")
            time.sleep(delay)

    log('===========================================================================')
    log(f'🎉 DISPATCH CYCLE COMPLETE: {delivered_count} newly delivered invitations.')
    log('===========================================================================')

if __name__ == '__main__':
    dispatch_remaining_gouds()
