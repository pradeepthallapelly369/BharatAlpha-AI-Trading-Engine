#!/usr/bin/env python3
"""
Autonomous Dispatch Engine for Elite 180 (33.0 / 36 Gunas) Candidates
======================================================================
Scheduled for 6:30 AM IST.
Pacing: 30 to 60 seconds randomized anti-bot jitter between every candidate.

Features:
- High-EQ personalized notes matching her profession, education, height, and mutual 33 Gunas harmony
- Respectful cultural alignment (Telugu matches prioritized)
- Safe human pacing: 30-60s delay per candidate (113 profiles complete in ~85 mins)
- Real-time auto-sync to Master Outreach Tracker, Lakehouse Parquet, and Excel
- Real-time dashboard update (candidates move to Contacted in Review Hub)
"""

import os
import sys
import json
import time
import random
import argparse
import urllib.request
from permanent_outreach_shield import verify_can_contact, record_outreach_sent
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.dirname(BASE_DIR)
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
MASTER_JSON = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
CANDIDATES_JSON = os.path.join(DATA_DIR, 'candidates_180_elite_33_gunas.json')
SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
LOG_FILE = os.path.expanduser('~/Documents/shaadi_daily_engine.log')
DISPATCH_RECORD = os.path.join(DATA_DIR, 'shaadi_113_dispatch_log.json')

APP_KEY = os.getenv('SHAADI_APP_KEY', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
MEMBER_ID = 'MSHj5543545'

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except: pass

def get_access_token():
    token = os.getenv('SHAADI_ACCESS_TOKEN')
    if not token and os.path.exists(SESSION_FILE):
        try:
            with open(SESSION_FILE) as f:
                token = json.load(f).get('access_token')
        except: pass
    if not token:
        # Fallback to pradeep-workspace session file
        alt_sess = '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_session.json'
        if os.path.exists(alt_sess):
            try:
                with open(alt_sess) as f:
                    token = json.load(f).get('access_token')
            except: pass
    return token

def load_contacted_pids():
    pids = set()
    if os.path.exists(MASTER_JSON):
        try:
            with open(MASTER_JSON) as f:
                for r in json.load(f):
                    pid = r.get('Profile_ID') or r.get('profile_id')
                    if pid: pids.add(pid)
        except Exception as e:
            log(f"Error loading master JSON: {e}")
    return pids

def clean_occ(occ):
    if not occ: return 'professional field'
    parts = [p.strip() for p in occ.split('/') if p.strip()]
    if parts:
        clean = parts[0]
        clow = clean.lower()
        if clow == 'software developer': return 'software development'
        if clow == 'software professional (others)': return 'the software industry'
        if clow == 'non it engineer (others)': return 'engineering'
        if clow == 'accounting professional (others)': return 'finance & accounting'
        return clean
    return occ

def build_bespoke_message(p):
    raw_name = p.get('name', '').strip()
    name = raw_name if not raw_name.startswith('SH') else ''
    first_name = name.split()[0] if name else 'there'
    managed_by = p.get('managed_by', 'Self').lower()
    score = float(p.get('score', 33.0))
    occ = p.get('occupation', '')
    edu = p.get('education', '')
    mother_tongue = p.get('mother_tongue', '')

    is_parent = 'parent' in managed_by or 'guardian' in managed_by
    occ_clean = clean_occ(occ)
    occ_lower = occ.lower()

    if is_parent:
        if any(k in occ_lower for k in ['software', 'engineer', 'developer', 'tech', 'data', 'analyst', 'qa', 'architect']):
            career_snippet = f"As a fellow tech professional working remotely, I truly appreciated reading about her work in {occ_clean}."
        elif any(k in occ_lower for k in ['bank', 'finance', 'account', 'ca', 'audit', 'tax']):
            career_snippet = f"Her background in {occ_clean} reflects great discipline and analytical acumen, which I deeply respect."
        elif any(k in occ_lower for k in ['doctor', 'dentist', 'physician', 'healthcare', 'pharma', 'nurse', 'medical']):
            career_snippet = f"Her dedication to {occ_clean} is truly inspiring and commands high respect."
        elif any(k in occ_lower for k in ['professor', 'teacher', 'lecturer', 'educator']):
            career_snippet = f"Her noble calling in {occ_clean} reflects wonderful patience and values."
        elif any(k in occ_lower for k in ['hr', 'human resources', 'talent', 'recruiter']):
            career_snippet = f"Her career in {occ_clean} reflects great emotional intelligence."
        elif any(k in occ_lower for k in ['homemaker', 'family']):
            career_snippet = "Her family-oriented values resonate strongly with the kind of warm, harmonious home I value."
        else:
            career_snippet = f"Her accomplishments in {occ_clean} and education in {edu or 'her field'} stood out to me."

        lang_part = " Being Telugu myself, shared cultural roots are a wonderful blessing." if mother_tongue == 'Telugu' else ""
        greeting = "Hello Uncle/Aunty,"
        body = (
            f"{greeting} I came across {first_name}'s profile and was very impressed by her background. "
            f"I am Pradeep, a Senior Data Engineer (6'0\") working for a global firm. {career_snippet}{lang_part} "
            f"Our horoscopes also reflect an extraordinary celestial alignment ({score:.1f} / 36 Gunas - Param Uttama). "
            f"I would be honored to take this forward with your blessings. Looking forward to connecting."
        )
    else:
        if any(k in occ_lower for k in ['software', 'engineer', 'developer', 'tech', 'data', 'analyst', 'qa', 'architect']):
            career_snippet = f"As a fellow tech professional working remotely, I truly appreciated reading about your work in {occ_clean}."
        elif any(k in occ_lower for k in ['bank', 'finance', 'account', 'ca', 'audit', 'tax']):
            career_snippet = f"Your background in {occ_clean} reflects great discipline and analytical acumen, which I deeply respect."
        elif any(k in occ_lower for k in ['doctor', 'dentist', 'physician', 'healthcare', 'pharma', 'nurse', 'medical']):
            career_snippet = f"Your dedication to {occ_clean} is truly inspiring and commands high respect."
        elif any(k in occ_lower for k in ['professor', 'teacher', 'lecturer', 'educator']):
            career_snippet = f"Your noble calling in {occ_clean} reflects wonderful patience and values."
        elif any(k in occ_lower for k in ['hr', 'human resources', 'talent', 'recruiter']):
            career_snippet = f"Your career in {occ_clean} reflects great emotional intelligence."
        elif any(k in occ_lower for k in ['homemaker', 'family']):
            career_snippet = "Your family-oriented values resonate strongly with the kind of warm, harmonious home I value."
        else:
            career_snippet = f"Your accomplishments in {occ_clean} and education in {edu or 'your field'} stood out to me."

        lang_part = " Being Telugu myself, shared cultural roots are a wonderful blessing." if mother_tongue == 'Telugu' else ""
        greeting = f"Hi {first_name},"
        body = (
            f"{greeting} I came across your profile and felt compelled to reach out. "
            f"I'm Pradeep, a Senior Data Engineer (6'0\") working remotely. {career_snippet}{lang_part} "
            f"On a serendipitous note, our horoscopes share a rare {score:.1f} / 36 Gunas harmony (Param Uttama tier). "
            f"I'd love to connect and get to know each other if you find alignment as well. Best wishes!"
        )
    return body

def main():
    parser = argparse.ArgumentParser(description="Dispatch connect requests to 33 Gunas candidates.")
    parser.add_argument('--limit', type=int, default=113, help="Max candidates to send in this run (default: 113)")
    parser.add_argument('--offset', type=int, default=0, help="Offset to start from")
    parser.add_argument('--min-delay', type=float, default=30.0, help="Minimum anti-bot delay in seconds (default: 30.0)")
    parser.add_argument('--max-delay', type=float, default=55.0, help="Maximum anti-bot delay in seconds (default: 60.0)")
    parser.add_argument('--dry-run', action='store_true', help="Preview notes and targets without sending")
    parser.add_argument('--telugu-first', action='store_true', default=True, help="Sort Telugu cultural matches to the top")
    args = parser.parse_args()

    log("==========================================================================")
    log("🚀 COMMENCING ELITE 180 (33.0 / 36 GUNAS) MORNING DISPATCH RUN (6:30 AM)")
    log(f"Config: Pacing {args.min_delay}-{args.max_delay}s per candidate | Telugu-First: {args.telugu_first}")
    log("==========================================================================")
    
    token = get_access_token()
    if not token and not args.dry_run:
        log("CRITICAL ERROR: No valid Shaadi access token found!")
        sys.exit(1)

    headers = {
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': token or '',
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
    }

    with open(CANDIDATES_JSON, 'r', encoding='utf-8') as f:
        all_candidates = json.load(f)

    contacted_pids = load_contacted_pids()
    log(f"Loaded {len(contacted_pids)} already-contacted PIDs from master tracker.")

    # Filter uncontacted
    fresh = [c for c in all_candidates if c['pid'] not in contacted_pids and not c.get('contacted')]
    log(f"Found {len(fresh)} fresh, uncontacted candidates in 33.0 Gunas pool.")

    # Priority sorting: Telugu first, then High Salary
    if args.telugu_first:
        fresh.sort(key=lambda c: (
            0 if c.get('mother_tongue') == 'Telugu' else 1,
            0 if any(k in str(c.get('income', '')).lower() for k in ['10 lakh', '15 lakh', '20 lakh', 'crore', '$']) else 1
        ))

    target_batch = fresh[args.offset : args.offset + args.limit]
    log(f"Target batch size for this run: {len(target_batch)} (Limit: {args.limit}, Offset: {args.offset})")

    if args.dry_run:
        log("--- DRY RUN MODE (No API calls will be made) ---")
        for i, c in enumerate(target_batch, 1):
            msg = build_bespoke_message(c)
            print(f"\n[{i}/{len(target_batch)}] {c['name']} ({c['pid']}) • {c['age']}y, {c['height']} • {c['occupation']} • {c['city']} • {c['mother_tongue']}")
            print(f"Personalized Note ({len(msg)} chars):\n{msg}\n" + "-"*60)
        log(f"Dry run complete for {len(target_batch)} candidates.")
        return

    # Live sending
    delivered_count = 0
    quota_reached = False
    dispatched_records = []

    for i, c in enumerate(target_batch, 1):
        pid = c['pid']
        name = c['name']

        # LEVEL 0: STRICT PERMANENT OUTREACH SHIELD
        can_contact, block_reason, _ = verify_can_contact(pid=pid, name=name, check_live_api=True)
        if not can_contact:
            log(f"[{i}/{len(target_batch)}] 🛑 [SHIELD BLOCKED] Skipping {name} ({pid}): {block_reason}")
            continue
        note = build_bespoke_message(c)

        payload = {
            'requests': {
                'connect': {
                    'endpoint': f'/connects?member={MEMBER_ID}&profile={pid}',
                    'body': {
                        'message': note,
                        'type': 'connect'
                    }
                }
            }
        }

        url = f'https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect'
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=headers, method='POST')

        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                res = json.loads(resp.read().decode('utf-8'))
                conn_res = res.get('connect', {})
                code = conn_res.get('code')

                if code == 200:
                    delivered_count += 1
                    sent_ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
                    log(f"[{i}/{len(target_batch)}] ✅ 200 OK: Invite delivered to {name} ({pid}) [{c.get('occupation')}, {c.get('city')}]")
                    record_outreach_sent(pid=pid, name=name, channel="shaadi_connect", batch="elite_33_gunas")
                    
                    new_rec = {
                        'Index': len(contacted_pids) + delivered_count,
                        'Profile_ID': pid,
                        'Full_Name': name,
                        'Kundali_Score': 33.0,
                        'Age': c.get('age', 28),
                        'Height': c.get('height', "5'4\""),
                        'City': c.get('city', 'India'),
                        'State': c.get('state', ''),
                        'Education': c.get('education', 'Graduate'),
                        'Occupation': c.get('occupation', 'Professional'),
                        'Annual_Salary': c.get('income', 'Confidential'),
                        'Caste': c.get('caste', 'Open'),
                        'Mother_Tongue': c.get('mother_tongue', 'Telugu'),
                        'Managed_By': c.get('managed_by', 'Self'),
                        'Batch': '33_Gunas_Elite_180_Morning',
                        'Response_Status': 'Pending Send',
                        'Delivery_Status': 'Delivered',
                        'Sent_Timestamp': sent_ts,
                        'Profile_URL': f"https://my.shaadi.com/profile?profileid={pid}",
                        'Last_Sync': sent_ts
                    }
                    if os.path.exists(MASTER_JSON):
                        with open(MASTER_JSON, 'r', encoding='utf-8') as mf:
                            mdata = json.load(mf)
                        mdata.append(new_rec)
                        with open(MASTER_JSON, 'w', encoding='utf-8') as mf:
                            json.dump(mdata, mf, indent=2, ensure_ascii=False)
                    contacted_pids.add(pid)
                    c['contacted'] = True
                    dispatched_records.append({'pid': pid, 'name': name, 'sent_at': sent_ts})
                else:
                    err_msg = str(conn_res.get('message') or conn_res)
                    log(f"[{i}/{len(target_batch)}] ⚠️ Response {code}: {err_msg} for {name} ({pid})")
                    if any(k in err_msg.lower() for k in ['quota', 'limit', 'daily']):
                        log("🚨 Daily Connect Quota reached on Shaadi. Stopping batch safely.")
                        quota_reached = True
                        break
        except Exception as e:
            log(f"[{i}/{len(target_batch)}] ❌ Connection error for {pid}: {e}")

        # Save dispatch progress
        with open(DISPATCH_RECORD, 'w', encoding='utf-8') as drf:
            json.dump({
                'last_run': datetime.now().strftime('%Y-%m-%d %H:%M:%S IST'),
                'total_delivered': delivered_count,
                'target_total': len(target_batch),
                'dispatched': dispatched_records
            }, drf, indent=2)

        # Human anti-bot pacing delay (30 to 60 seconds)
        if i < len(target_batch) and not quota_reached:
            delay = random.uniform(args.min_delay, args.max_delay)
            log(f"⏳ Pacing delay: waiting {delay:.1f}s before next candidate ({i}/{len(target_batch)} done)...")
            time.sleep(delay)

    log(f"🎉 MORNING DISPATCH COMPLETE: Successfully delivered {delivered_count} / {len(target_batch)} invites.")

    # Refresh review hub & Excel
    log("Synchronizing Review Hub and Excel sheets...")
    update_script = os.path.join(BASE_DIR, 'update_180_artifacts.py')
    os.system(f"python3 {update_script} >> {LOG_FILE} 2>&1")
    # Trigger pipeline refresh
    refresh_script = os.path.join(BASE_DIR, 'refresh_shaadi_pipeline.py')
    if os.path.exists(refresh_script):
        os.system(f"python3 {refresh_script} >> {LOG_FILE} 2>&1")

if __name__ == '__main__':
    main()
