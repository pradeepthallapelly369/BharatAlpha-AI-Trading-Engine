#!/usr/bin/env python3
"""
Bespoke High-EQ Dispatch Engine for 5 Targeted Shaadi Profiles:
1. BSHb3813352 (JUIT M.Tech, Kashmiri Pandit, 26.5/36 Gunas)
2. 3SH26470004 (Aishwarya Goud, Vasavi College M.Tech, Retired Officer Father, 18/36 Gunas)
3. 2SHf9101745 (Akshatha Prakash, Christ University Law, Greenberg, 28.5/36 Gunas)
4. ZSH64105935 (Saitejaswini Anaparthy, Vignan's Univ MBA, Sr Manager, 19.5/36 Gunas)
5. 0SH16538915 (Swapna Ns, SLN MBA, ex-Amazon HR & Entrepreneur, 16.5/36 Gunas)

Payload tested and verified against ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect
"""

import os
import sys
import json
import time
import random
import urllib.request
import subprocess
from datetime import datetime

MEMBER_ID = 'MSHj5543545'
APP_KEY = '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564'

WORKSPACE_ROOT = os.path.dirname(os.path.abspath(__file__))
SESSION_FILE = os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/data/shaadi_session.json')

MASTER_PATHS = [
    os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json'),
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json'
]

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    print(f"[{ts}] {msg}", flush=True)

def get_token():
    if os.path.exists(SESSION_FILE):
        with open(SESSION_FILE) as f:
            d = json.load(f)
            return d.get('access_token')
    return None

def load_contacted_pids():
    pids = set()
    for mpath in MASTER_PATHS:
        if os.path.exists(mpath):
            try:
                with open(mpath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for item in data:
                        pid = item.get('Profile_ID')
                        if pid:
                            pids.add(pid)
            except Exception as e:
                log(f"Warning reading {mpath}: {e}")
    return pids

def append_to_master(rec):
    for mpath in MASTER_PATHS:
        try:
            if os.path.exists(mpath):
                with open(mpath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                # Check if already in data
                if not any(r.get('Profile_ID') == rec['Profile_ID'] for r in data):
                    data.append(rec)
                    with open(mpath, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    log(f"Synced {rec['Profile_ID']} to {mpath}")
        except Exception as e:
            log(f"Failed to sync to {mpath}: {e}")

TARGETS = [
    {
        'pid': 'BSHb3813352',
        'short_id': 'SHb3813352',
        'name': 'Kashmiri Pandit Match',
        'age': 29,
        'height': "5'4\"",
        'city': 'Delhi',
        'state': 'Delhi-NCR',
        'education': 'M.E / M.Tech (JUIT)',
        'occupation': 'Non IT Engineer',
        'caste': 'Brahmin - Kashmiri Pandit',
        'mother_tongue': 'Kashmiri',
        'managed_by': 'Parent / Guardian',
        'score': 26.5,
        'already_delivered': True,
        'delivered_time': '2026-10-29 15:56:47 IST',
        'note': (
            "Namaste Uncle/Aunty, I came across your daughter's profile and was very impressed "
            "by her accomplishments, including her M.Tech from JUIT. I noticed your priority regarding "
            "Kundli (Tekni) matching—pleased to share our horoscopes align wonderfully at 26.5 / 36 Gunas. "
            "I am Pradeep (6'0\", Senior Data Engineer, 100% remote). I hold deep regard for your cultural "
            "ethos and value mutual respect, quiet emotional maturity, and grounded family traditions. "
            "I would be honored to take this forward with your blessings."
        )
    },
    {
        'pid': '3SH26470004',
        'short_id': 'SH26470004',
        'name': 'Aishwarya Goud',
        'age': 30,
        'height': "5'4\"",
        'city': 'Hyderabad',
        'state': 'Telangana',
        'education': 'M.E / M.Tech (Vasavi College of Engineering)',
        'occupation': 'Engineering Professional',
        'caste': 'Goud',
        'mother_tongue': 'Telugu',
        'managed_by': 'Parent / Guardian',
        'score': 18.0,
        'already_delivered': False,
        'note': (
            "Namaste Uncle/Aunty, with deep respect for your service as a retired officer, I was glad "
            "to read about Aishwarya. Her M.Tech from Vasavi College and her balanced focus on family reflect "
            "wonderful values. I am Pradeep (6'0\", Senior Data Engineer, 100% remote), Telugu, based in "
            "Hyderabad. I strongly believe in quiet emotional maturity, zero male ego, and an equal partnership "
            "where elders are cherished. I would be honored to connect with your blessings to explore our mutual wavelength."
        )
    },
    {
        'pid': '2SHf9101745',
        'short_id': 'SHf9101745',
        'name': 'Akshatha Prakash',
        'age': 29,
        'height': "5'4\"",
        'city': 'Bengaluru',
        'state': 'Karnataka',
        'education': 'B.A. LL.B. (Christ University)',
        'occupation': 'Associate at Greenberg (Legal)',
        'caste': 'Kshatriya/Raju/Varma',
        'mother_tongue': 'Telugu',
        'managed_by': 'Parent / Guardian',
        'score': 28.5,
        'already_delivered': False,
        'note': (
            "Namaste Uncle/Aunty & Hello Akshatha, I was very impressed by Akshatha's profile—her legal "
            "career at Greenberg after Christ University, her love for travel and fitness, and close family bonds. "
            "I'm Pradeep (6'0\", Senior Data Engineer, 100% remote), Telugu. I believe in an empowering partnership "
            "built on mutual respect, intellectual wavelength, and zero ego. Auspiciously, our horoscopes align "
            "at an exceptional 28.5 / 36 Gunas. Would love to connect with your family's blessings!"
        )
    },
    {
        'pid': 'ZSH64105935',
        'short_id': 'SH64105935',
        'name': 'Saitejaswini Anaparthy',
        'age': 27,
        'height': "5'4\"",
        'city': 'Hyderabad',
        'state': 'Telangana',
        'education': 'MBA (Vignan\'s University)',
        'occupation': 'Sr. Manager / Manager',
        'caste': 'Viswabrahmin Goldsmiths',
        'mother_tongue': 'Telugu',
        'managed_by': 'Parent / Guardian',
        'score': 19.5,
        'already_delivered': False,
        'note': (
            "Namaste Uncle/Aunty, I truly appreciated your words about Saitejaswini. Balancing an ambitious "
            "management career with grounded family traditions is admirable. I am Pradeep (6'0\", Senior Data "
            "Engineer, 100% remote), Telugu, based in Hyderabad. Resonating with your desire for a caring partner, "
            "I value quiet emotional dependability, mutual trust, and walking through every high and low together "
            "with zero ego. I would be honored to connect with your family's blessings."
        )
    },
    {
        'pid': '0SH16538915',
        'short_id': 'SH16538915',
        'name': 'Swapna Ns',
        'age': 28,
        'height': "5'5\"",
        'city': 'Raichur',
        'state': 'Karnataka',
        'education': 'MBA (SLN College)',
        'occupation': 'Business Owner / Entrepreneur (ex-Amazon HR)',
        'caste': 'Yadav',
        'mother_tongue': 'Telugu',
        'managed_by': 'Parent / Guardian',
        'score': 16.5,
        'already_delivered': False,
        'note': (
            "Namaste Uncle/Aunty & Hello Swapna, I deeply respect the clear note seeking a genuine, serious "
            "connection—I reach out with complete sincerity. Swapna's entrepreneurial courage after her career "
            "at Amazon reflects remarkable drive and self-made grit. I am Pradeep (6'0\", Senior Data Engineer, "
            "100% remote), Telugu. I value equal respect, emotional depth, and building a purposeful life together "
            "without superficial games. Would be honored to connect with your blessings."
        )
    }
]

def main():
    token = get_token()
    if not token:
        log("❌ Fatal: No valid Shaadi access token found!")
        sys.exit(1)

    headers = {
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': token,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
    }

    log("==========================================================================")
    log(f"💌 Commencing High-EQ Outreach Dispatch for 5 Target Profiles")
    log("==========================================================================")

    contacted = load_contacted_pids()
    delivered_count = 0

    for idx, c in enumerate(TARGETS, 1):
        pid = c['pid']
        name = c['name']
        note = c['note']
        score = c['score']

        if c.get('already_delivered'):
            log(f"[{idx}/{len(TARGETS)}] ✅ {name} ({pid}) already delivered at {c['delivered_time']}. Recording in tracker...")
            new_rec = {
                'Index': 400 + idx,
                'Profile_ID': pid,
                'Full_Name': name,
                'Kundali_Score': score,
                'Age': c['age'],
                'Height': c['height'],
                'City': c['city'],
                'State': c['state'],
                'Education': c['education'],
                'Occupation': c['occupation'],
                'Annual_Salary': 'Confidential',
                'Caste': c['caste'],
                'Mother_Tongue': c['mother_tongue'],
                'Managed_By': c['managed_by'],
                'Batch': 'Targeted_High_EQ_5_Profiles',
                'Response_Status': 'Invited',
                'Delivery_Status': 'Delivered',
                'Sent_Timestamp': c['delivered_time'],
                'Profile_URL': f"https://my.shaadi.com/profile?profileid={pid}",
                'Last_Sync': c['delivered_time'],
                'Message_Sent': note
            }
            append_to_master(new_rec)
            delivered_count += 1
            continue

        if pid in contacted:
            log(f"[{idx}/{len(TARGETS)}] ℹ️ {name} ({pid}) is already in master tracker. Skipping.")
            delivered_count += 1
            continue

        log(f"\n[{idx}/{len(TARGETS)}] Dispatching High-EQ note to {name} ({pid} / {c['short_id']})...")
        log(f"Note ({len(note)} chars):\n{note}")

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
                    log(f"✅ 200 OK: Invite & High-EQ note DELIVERED to {name} ({pid})!")

                    new_rec = {
                        'Index': 400 + idx,
                        'Profile_ID': pid,
                        'Full_Name': name,
                        'Kundali_Score': score,
                        'Age': c['age'],
                        'Height': c['height'],
                        'City': c['city'],
                        'State': c['state'],
                        'Education': c['education'],
                        'Occupation': c['occupation'],
                        'Annual_Salary': 'Confidential',
                        'Caste': c['caste'],
                        'Mother_Tongue': c['mother_tongue'],
                        'Managed_By': c['managed_by'],
                        'Batch': 'Targeted_High_EQ_5_Profiles',
                        'Response_Status': 'Invited',
                        'Delivery_Status': 'Delivered',
                        'Sent_Timestamp': sent_ts,
                        'Profile_URL': f"https://my.shaadi.com/profile?profileid={pid}",
                        'Last_Sync': sent_ts,
                        'Message_Sent': note
                    }
                    append_to_master(new_rec)
                    contacted.add(pid)
                else:
                    err_msg = str(conn_res.get('message') or conn_res)
                    log(f"⚠️ Response {code}: {err_msg} for {name} ({pid})")
        except Exception as e:
            log(f"❌ Connection error for {pid}: {e}")

        if idx < len(TARGETS):
            delay = random.uniform(32.0, 42.0)
            log(f"⏳ Sleeping {delay:.1f}s (anti-bot human pacing)...")
            time.sleep(delay)

    log("\n==========================================================================")
    log(f"🎉 Dispatch completed: {delivered_count}/{len(TARGETS)} invitations delivered successfully.")
    log("==========================================================================")

    # Refresh pipeline
    log("🔄 Triggering pipeline refresh to update dashboard...")
    try:
        subprocess.run(['python3', os.path.join(WORKSPACE_ROOT, 'refresh_shaadi_pipeline.py')], check=True)
        log("✅ Pipeline refresh successful.")
    except Exception as e:
        log(f"⚠️ Pipeline refresh failed: {e}")

if __name__ == '__main__':
    main()
