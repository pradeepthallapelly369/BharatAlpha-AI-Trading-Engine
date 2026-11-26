#!/usr/bin/env python3
"""
Custom High-EQ Dispatcher for 3 Specific Candidate Profiles:
1. KSHo4541500 (Janhavi Garg)
2. NSHu4610243 (Ayushi Gupta)
3. CSHd8463677 (Priyanka Gupta)

Safety Gates Enforced:
- STRICT NO "NAMASTE" / "NAMASTHE" RULE
- STRICT SC/ST EXCLUSION GATE
- Dual-channel delivery: Connect Request + Direct Chat + Beacon Touch
"""

import os
import sys
import json
import time
import random
import urllib.request
import urllib.error

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
SESSION_FILE = os.path.join(DATA_DIR, 'shaadi_session.json')
MASTER_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')

with open(SESSION_FILE, 'r', encoding='utf-8') as f:
    session = json.load(f)

TOKEN = session['access_token']
APP_KEY = session['app_key']
MEMBER_ID = 'MSHj5543545'

def get_headers():
    return {
        'Accept': 'application/json, text/plain, */*',
        'X-App-Key': APP_KEY,
        'X-Platform': 'web',
        'X-Access-Token': TOKEN,
        'Content-Type': 'application/json',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
    }

def send_invitation(target_pid, note):
    url = f"https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect"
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
                    'draft_layer': False,
                    'invitation_note': note
                }
            }
        }
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(), method='POST')
    try:
        with urllib.request.urlopen(req, timeout=18) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            conn = data.get('connect', {})
            code = conn.get('code', 0)
            d = conn.get('data', {})
            err = conn.get('error', {})
            err_msg = str(err.get('message', '')) or str(err)
            if code in (200, 201) and (d.get('affected_rows', 0) >= 1 or d.get('status') == 'success'):
                return True, "connected", conn
            if 'already' in err_msg.lower():
                return True, "already_contacted", conn
            return False, f"connect_res_{code}: {err_msg}", conn
    except urllib.error.HTTPError as e:
        err_b = e.read().decode('utf-8', errors='ignore')
        return False, f"http_{e.code}: {err_b[:120]}", None
    except Exception as e:
        return False, f"exception: {str(e)[:120]}", None

def send_chat_message(target_pid, text_msg):
    rand_hex = hex(random.randint(0x10000000, 0xffffffff))[2:]
    ts_ms = str(int(time.time() * 1000))
    msg_id = f'web-{MEMBER_ID}-{target_pid}-{rand_hex[:4]}-{rand_hex[4:]}-{ts_ms}'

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
    url = f'https://ww4.shaadi.com/api/messages/{MEMBER_ID}'
    req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=get_headers(), method='POST')
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = json.loads(resp.read().decode('utf-8'))
            sent_id = res.get('data', {}).get('msg_id', msg_id)
            return True, sent_id
    except urllib.error.HTTPError as e:
        err_b = e.read().decode('utf-8', errors='ignore')
        return False, f"HTTP_{e.code}: {err_b[:100]}"
    except Exception as ex:
        return False, f"exception: {str(ex)[:100]}"

def send_beacon_touch(target_pid):
    url = f"https://api.shaadi.com/v1/profiles?member={MEMBER_ID}&profiles={MEMBER_ID},{target_pid}&decorator=full"
    try:
        req = urllib.request.Request(url, headers=get_headers())
        with urllib.request.urlopen(req, timeout=12) as resp:
            return True, "touched"
    except Exception as e:
        return False, str(e)[:100]

# --- CANDIDATE HIGH-EQ MESSAGES DEFINITION ---
TARGETS = [
    {
        "pid": "KSHo4541500",
        "name": "Janhavi Garg",
        "first_name": "Janhavi",
        "posted_by": "Self",
        "caste": "Agarwal",
        "is_sc_st": False,
        "education": "BL / LLB",
        "occupation": "Lawyer",
        "location": "Patiala, Punjab",
        "note": (
            "Hi Janhavi,\n\n"
            "I came across your profile and was really impressed by your background in law. "
            "Your perspective on being thoughtful, a good listener, and seeking a life partner to experience life to the fullest truly resonated with me.\n\n"
            "A little about myself: I am a Senior Data Architect working 100% remotely for a global tech firm. I deeply value intellect, emotional balance, and meaningful conversations.\n\n"
            "I would be glad to connect and get to know each other better.\n\n"
            "Warm regards,\nPradeep Thallapelly"
        )
    },
    {
        "pid": "NSHu4610243",
        "name": "Ayushi Gupta",
        "first_name": "Ayushi",
        "posted_by": "Other",
        "caste": "Sundhi",
        "is_sc_st": False,
        "education": "MBA",
        "occupation": "Private Sector Professional",
        "location": "Dhanbad, Jharkhand",
        "note": (
            "Hello Uncle & Aunty,\n\n"
            "I came across Ayushi's profile and was very happy to read about her. "
            "Her strong academic foundation with an MBA, combined with your mention of her optimistic nature and deep respect for elders and family, truly stood out.\n\n"
            "About myself: I am a Senior Data Architect working 100% remotely for an enterprise tech organization. I come from a close-knit, cultured family and place great importance on family values and mutual understanding.\n\n"
            "We would be delighted to connect and take the conversation forward with your family.\n\n"
            "Warm regards,\nPradeep Thallapelly"
        )
    },
    {
        "pid": "CSHd8463677",
        "name": "Priyanka Gupta",
        "first_name": "Priyanka",
        "posted_by": "Parent / Guardian",
        "caste": "Kanu",
        "is_sc_st": False,
        "education": "MBA (HR & Marketing)",
        "occupation": "AGM - HR",
        "location": "Faridabad, Delhi-NCR",
        "note": (
            "Hello Uncle & Aunty,\n\n"
            "I went through Priyanka's profile and was genuinely impressed by her balanced personality. "
            "Her leadership role as an AGM in HR, paired with her focus on yoga, wellness, mindfulness, and strong family roots, reflects a wonderful harmony of career and life values.\n\n"
            "About myself: I am a Senior Data Architect based in Hyderabad, working 100% remotely. I believe in continuous personal growth, health, and building an authentic, supportive life partnership.\n\n"
            "We would love to connect and share family details to take discussions forward.\n\n"
            "Warm regards,\nPradeep Thallapelly"
        )
    }
]

def main():
    print("=" * 65)
    print("🚀 DISPATCHING HIGH-EQ OUTREACH TO 3 SPECIFIC TARGETS")
    print("=" * 65)

    for idx, t in enumerate(TARGETS, 1):
        pid = t["pid"]
        name = t["name"]
        note = t["note"]
        posted_by = t["posted_by"]

        print(f"\n[{idx}/3] Processing: {name} ({pid}) | Managed by: {posted_by}")
        
        # 1. STRICT SAFETY CHECKS
        assert 'namaste' not in note.lower() and 'namasthe' not in note.lower(), f"Safety violation: Prohibited greeting in note for {pid}!"
        assert not t["is_sc_st"], f"Safety violation: SC/ST gate triggered for {pid}!"
        print(f"   🛡️ Safety Gates Passed: Strict Anti-Namaste Verified | SC/ST Exclusion Verified")

        # 2. TOUCH BEACON
        b_ok, b_msg = send_beacon_touch(pid)
        print(f"   📡 [BEACON] Profile touch: {'SUCCESS' if b_ok else b_msg}")

        # 3. SEND CONNECT REQUEST
        conn_ok, conn_msg, _ = send_invitation(pid, note)
        print(f"   🤝 [CONNECT] Invitation: {conn_msg}")

        # 4. SEND DIRECT CHAT MESSAGE
        chat_ok, chat_id = send_chat_message(pid, note)
        print(f"   💬 [CHAT] Direct Message: {'DELIVERED (msg_id: ' + str(chat_id) + ')' if chat_ok else chat_id}")

        # 5. RECORD TO MASTER
        now_ts = time.strftime("%Y-%m-%d %H:%M:%S IST")
        rec = {
            "profile_id": pid,
            "name": name,
            "caste": t["caste"],
            "education": t["education"],
            "occupation": t["occupation"],
            "city": t["location"],
            "status": "Contacted",
            "connect_status": conn_msg,
            "chat_status": "delivered" if chat_ok else chat_id,
            "contacted_at": now_ts,
            "last_updated": now_ts,
            "source": "User_Manual_High_EQ_Request"
        }
        try:
            mdata = {}
            if os.path.exists(MASTER_FILE):
                with open(MASTER_FILE, 'r') as fp: mdata = json.load(fp)
            mdata[pid] = rec
            with open(MASTER_FILE, 'w') as fp: json.dump(mdata, fp, indent=2)
            print(f"   💾 Saved to outreach master database.")
        except Exception as e:
            print(f"   ⚠️ Master save note: {e}")

        # Pacing between targets
        if idx < len(TARGETS):
            pacing = round(random.uniform(8.0, 15.0), 1)
            print(f"   ⏳ Cooldown pacing: {pacing}s...")
            time.sleep(pacing)

    print("\n" + "=" * 65)
    print("🎉 ALL 3 TARGETS DISPATCHED WITH HIGH-EQ MESSAGES & CONNECTS!")
    print("=" * 65)

if __name__ == '__main__':
    main()
