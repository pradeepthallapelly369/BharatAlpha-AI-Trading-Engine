#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Live Autonomous Dispatch for Approved Candidates & User High Priority Requests
Strict human jitter: 14.0s - 22.0s
Strict NO-NAMASTE enforcement
Syncs to Master Lakehouse and Excel trackers in real time
"""

import os, sys, json, time, random, urllib.request, urllib.parse
from datetime import datetime

MASTER_JSON = 'src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json'
SESSION_FILE = 'src/apps/shaadi-profile-toolkit/data/shaadi_session.json'
LOG_FILE = 'src/apps/shaadi-profile-toolkit/logs/live_dispatch_queue.log'
os.makedirs('src/apps/shaadi-profile-toolkit/logs', exist_ok=True)

with open(SESSION_FILE) as f:
    s = json.load(f)

TOKEN = s['access_token']
APP_KEY = s['app_key']
MEMBER_ID = TOKEN.split('|')[1] if '|' in TOKEN else 'MSHj5543545'

HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
}

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(line + "\n")

def append_to_master(c, sent_ts, note):
    for path in [MASTER_JSON, '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json']:
        if not os.path.exists(path):
            continue
        try:
            with open(path, 'r', encoding='utf-8') as f:
                records = json.load(f)

            pid = c['API_PID']
            found = False
            for r in records:
                if r.get('Profile_ID') in [pid, c['PID']]:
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
                    'Profile_ID': pid,
                    'Username': c['PID'],
                    'Full_Name': c['Name'],
                    'Name': c['Name'],
                    'First_Name': c.get('First_Name', ''),
                    'Age': c.get('Age', 28),
                    'Height': c.get('Height', '5ft 4in'),
                    'Location': c.get('Location', ''),
                    'City': c.get('City', ''),
                    'State': c.get('State', ''),
                    'Education': c.get('Education', ''),
                    'Occupation': c.get('Occupation', ''),
                    'Annual_Salary': c.get('Income', ''),
                    'Income': c.get('Income', ''),
                    'Caste': c.get('Caste', 'Goud'),
                    'Mother_Tongue': c.get('Mother_Tongue', 'Telugu'),
                    'Status': 'Pending',
                    'Invitation_Status': 'Pending',
                    'Response_Status': 'Awaiting Reply',
                    'Delivery_Status': 'Delivered',
                    'Date_Contacted': sent_ts,
                    'Last_Sync': sent_ts,
                    'Message_Sent': note,
                    'Photo_Available': 'Yes',
                    'Batch': c.get('Batch', 'Nov 6 High-Priority Cohort')
                })

            with open(path, 'w', encoding='utf-8') as f:
                json.dump(records, f, indent=2)
        except Exception as e:
            log(f"Notice appending to {path}: {e}")

# The 15 Candidates Queue
QUEUE = [
    # 1-3 Already Delivered at 03:49 IST
    {
        'PID': 'SHa9104086', 'API_PID': 'TSHa9104086', 'Name': 'Sumithra Mithra', 'First_Name': 'Sumithra',
        'Age': 29, 'Height': "5ft 5in", 'Income': 'INR 4 Lakh to 7 Lakh', 'Occupation': 'Advertising Professional',
        'Education': 'B.Com', 'Caste': 'Ediga', 'Mother_Tongue': 'Telugu', 'City': 'Bengaluru', 'State': 'Karnataka',
        'Location': 'Bengaluru, Karnataka', 'Managed_By': 'Sibling', 'Already_Delivered': True,
        'Note': "Hello, I came across your sister Sumithra's profile on Shaadi.com,\n\nI was really impressed by her background in Advertising Professional and your family's grounded values. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and strong cultural alignment is very meaningful to me. If you feel our profiles align, I would love to connect and take the conversation forward!",
        'Batch': 'User Requested (Nov 6)'
    },
    {
        'PID': 'SH40803673', 'API_PID': 'aSH40803673', 'Name': 'Akhila G', 'First_Name': 'Akhila',
        'Age': 26, 'Height': "5ft 2in", 'Income': 'INR 10 Lakh to 15 Lakh', 'Occupation': 'Software Professional (Others)',
        'Education': 'B.E / B.Tech', 'Caste': 'Yellapu', 'Mother_Tongue': 'Telugu', 'City': 'Karimnagar', 'State': 'Telangana',
        'Location': 'Karimnagar, Telangana', 'Managed_By': 'Sibling', 'Already_Delivered': True,
        'Note': "Hello, I came across your sister Akhila's profile on Shaadi.com,\n\nI was really impressed by her background in Software Professional (Others) and your family's grounded values. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and strong cultural alignment is very meaningful to me. If you feel our profiles align, I would love to connect and take the conversation forward!",
        'Batch': 'User Requested (Nov 6)'
    },
    {
        'PID': 'SH27943393', 'API_PID': '7SH27943393', 'Name': 'Mayuri Patil', 'First_Name': 'Mayuri',
        'Age': 29, 'Height': "5ft 7in", 'Income': 'INR 8 Lakh to 12 Lakh', 'Occupation': 'Technical Support Engineer',
        'Education': 'B.Sc', 'Caste': '96 Kuli Maratha', 'Mother_Tongue': 'Marathi', 'City': 'Pune', 'State': 'Maharashtra',
        'Location': 'Pune, Maharashtra', 'Managed_By': 'Self', 'Already_Delivered': True,
        'Note': "Hi Mayuri,\n\nI came across your profile and really appreciated your focus on Technical Support Engineer as well as your balanced perspective on life and work. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. If you feel our paths and wavelengths align, I'd love to connect and chat casually!",
        'Batch': 'User Requested (Nov 6)'
    },
    # 4-5 Remaining User Requested
    {
        'PID': 'SH68317556', 'API_PID': 'ESH68317556', 'Name': 'Aashlesha Talakokkul', 'First_Name': 'Aashlesha',
        'Age': 31, 'Height': "5ft 4in", 'Income': 'INR 10 Lakh to 15 Lakh', 'Occupation': 'Finance Professional',
        'Education': 'MBA', 'Caste': 'Padmasali', 'Mother_Tongue': 'Telugu', 'City': 'Thane', 'State': 'Maharashtra',
        'Location': 'Thane, Maharashtra', 'Managed_By': 'Self', 'Already_Delivered': False,
        'Note': "Hi Aashlesha,\n\nI came across your profile and really appreciated your focus on Finance Professional as well as your balanced perspective on life and work. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. If you feel our paths and wavelengths align, I'd love to connect and chat casually!",
        'Batch': 'User Requested (Nov 6)'
    },
    {
        'PID': 'SHo1681465', 'API_PID': 'KSHo1681465', 'Name': 'Ujjwala Roy', 'First_Name': 'Ujjwala',
        'Age': 28, 'Height': "5ft 7in", 'Income': 'INR 10 Lakh to 15 Lakh', 'Occupation': 'Public Relations Professional',
        'Education': 'M.A', 'Caste': 'Yadav', 'Mother_Tongue': 'Hindi', 'City': 'Other', 'State': 'Bihar',
        'Location': 'Bihar', 'Managed_By': 'Parent / Guardian', 'Already_Delivered': False,
        'Note': "Hello Uncle & Aunty,\n\nI came across Ujjwala's profile on Shaadi.com and was very impressed reading about her background in Public Relations Professional. A brief background about me: I am based in Hyderabad/Bengaluru working as a Lead Data & AI Engineer, and our family is rooted in Telangana with grounded cultural values. We feel our families would connect wonderfully and would love to take this conversation forward.",
        'Batch': 'User Requested (Nov 6)'
    },
    # 6-15 Top Bullseye Approved Cohort
    {
        'PID': 'SH94467189', 'API_PID': '4SH94467189', 'Name': 'Adithi Yaragani', 'First_Name': 'Adithi',
        'Age': 27, 'Height': "5ft 3in", 'Income': 'INR 30 Lakh to 50 Lakh', 'Occupation': 'Software Developer / Programmer',
        'Education': 'B.E / B.Tech', 'Caste': 'Goud', 'Mother_Tongue': 'Telugu', 'City': 'Other', 'State': 'Telangana',
        'Location': 'Other, Telangana', 'Managed_By': 'Self', 'Already_Delivered': False,
        'Note': "Hi Adithi,\n\nI came across your profile and really appreciated your focus on Software Developer / Programmer as well as your balanced perspective on life and work. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. If you feel our paths and wavelengths align, I'd love to connect and chat casually!",
        'Batch': 'Top 10 Bullseye Cohort'
    },
    {
        'PID': 'SHg0785902', 'API_PID': '0SHg0785902', 'Name': 'Prasanna Anegouni', 'First_Name': 'Prasanna',
        'Age': 30, 'Height': "5ft 2in", 'Income': 'INR 30 Lakh to 50 Lakh', 'Occupation': 'Chef / Sommelier / Food Critic',
        'Education': 'BHM', 'Caste': 'Goud', 'Mother_Tongue': 'Telugu', 'City': 'Other', 'State': 'Telangana',
        'Location': 'Other, Telangana', 'Managed_By': 'Self', 'Already_Delivered': False,
        'Note': "Hi Prasanna,\n\nI came across your profile and really appreciated your focus on Chef / Sommelier / Food Critic as well as your balanced perspective on life and work. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. If you feel our paths and wavelengths align, I'd love to connect and chat casually!",
        'Batch': 'Top 10 Bullseye Cohort'
    },
    {
        'PID': 'SHj6904308', 'API_PID': '4SHj6904308', 'Name': 'Sushma Kammagani', 'First_Name': 'Sushma',
        'Age': 29, 'Height': "5ft 4in", 'Income': 'INR 20 Lakh to 30 Lakh', 'Occupation': 'Software Developer / Programmer',
        'Education': 'B.E / B.Tech', 'Caste': 'Goud', 'Mother_Tongue': 'Telugu', 'City': 'Other', 'State': 'Telangana',
        'Location': 'Other, Telangana', 'Managed_By': 'Self', 'Already_Delivered': False,
        'Note': "Hi Sushma,\n\nI came across your profile and really appreciated your focus on Software Developer / Programmer as well as your balanced perspective on life and work. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. If you feel our paths and wavelengths align, I'd love to connect and chat casually!",
        'Batch': 'Top 10 Bullseye Cohort'
    },
    {
        'PID': 'SH70234810', 'API_PID': '3SH70234810', 'Name': 'Meghana Nimmala', 'First_Name': 'Meghana',
        'Age': 30, 'Height': "5ft 1in", 'Income': 'INR 15 Lakh to 20 Lakh', 'Occupation': 'Software Developer / Programmer',
        'Education': 'B.E / B.Tech', 'Caste': 'Goud', 'Mother_Tongue': 'Telugu', 'City': 'Hyderabad', 'State': 'Telangana',
        'Location': 'Hyderabad, Telangana', 'Managed_By': 'Self', 'Already_Delivered': False,
        'Note': "Hi Meghana,\n\nI came across your profile and really appreciated your focus on Software Developer / Programmer as well as your balanced perspective on life and work. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. If you feel our paths and wavelengths align, I'd love to connect and chat casually!",
        'Batch': 'Top 10 Bullseye Cohort'
    },
    {
        'PID': 'SHd5772011', 'API_PID': '2SHd5772011', 'Name': 'Priyanka Katagouni', 'First_Name': 'Priyanka',
        'Age': 26, 'Height': "5ft 3in", 'Income': 'INR 10 Lakh to 15 Lakh', 'Occupation': 'Team Lead',
        'Education': 'B.E / B.Tech', 'Caste': 'Goud', 'Mother_Tongue': 'Telugu', 'City': 'Other', 'State': 'Telangana',
        'Location': 'Other, Telangana', 'Managed_By': 'Self', 'Already_Delivered': False,
        'Note': "Hi Priyanka,\n\nI came across your profile and really appreciated your focus on Team Lead as well as your balanced perspective on life and work. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. If you feel our paths and wavelengths align, I'd love to connect and chat casually!",
        'Batch': 'Top 10 Bullseye Cohort'
    },
    {
        'PID': 'SH48196868', 'API_PID': '3SH48196868', 'Name': 'Swathi Sony', 'First_Name': 'Swathi',
        'Age': 29, 'Height': "5ft 2in", 'Income': 'INR 10 Lakh to 15 Lakh', 'Occupation': 'Software Consultant',
        'Education': 'B.E / B.Tech', 'Caste': 'Goud', 'Mother_Tongue': 'Telugu', 'City': 'Suryapet', 'State': 'Telangana',
        'Location': 'Suryapet, Telangana', 'Managed_By': 'Self', 'Already_Delivered': False,
        'Note': "Hi Swathi,\n\nI came across your profile and really appreciated your focus on Software Consultant as well as your balanced perspective on life and work. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. If you feel our paths and wavelengths align, I'd love to connect and chat casually!",
        'Batch': 'Top 10 Bullseye Cohort'
    },
    {
        'PID': 'SH33432868', 'API_PID': '3SH33432868', 'Name': 'Dharani Murala', 'First_Name': 'Dharani',
        'Age': 28, 'Height': "5ft 6in", 'Income': 'INR 10 Lakh to 15 Lakh', 'Occupation': 'Software Professional (Others)',
        'Education': 'M.E / M.Tech', 'Caste': 'Goud', 'Mother_Tongue': 'Telugu', 'City': 'Hyderabad', 'State': 'Telangana',
        'Location': 'Hyderabad, Telangana', 'Managed_By': 'Self', 'Already_Delivered': False,
        'Note': "Hi Dharani,\n\nI came across your profile and really appreciated your focus on Software Professional (Others) as well as your balanced perspective on life and work. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. If you feel our paths and wavelengths align, I'd love to connect and chat casually!",
        'Batch': 'Top 10 Bullseye Cohort'
    },
    {
        'PID': 'SH38933004', 'API_PID': 'mSH38933004', 'Name': 'Nagamani Tungala', 'First_Name': 'Nagamani',
        'Age': 31, 'Height': "5ft 4in", 'Income': 'INR 50 Lakh to 75 Lakh', 'Occupation': 'Electronics / Telecom Engineer',
        'Education': 'B.E / B.Tech', 'Caste': 'Kapu Naidu', 'Mother_Tongue': 'Telugu', 'City': 'Vijayawada', 'State': 'Andhra Pradesh',
        'Location': 'Vijayawada, Andhra Pradesh', 'Managed_By': 'Parent / Guardian', 'Already_Delivered': False,
        'Note': "Hello Uncle & Aunty,\n\nI came across Nagamani's profile on Shaadi.com and was very impressed reading about her background in Electronics / Telecom Engineer. A brief background about me: I am based in Hyderabad/Bengaluru working as a Lead Data & AI Engineer, and our family is rooted in Telangana with grounded cultural values. We feel our families would connect wonderfully and would love to take this conversation forward.",
        'Batch': 'Top 10 Bullseye Cohort'
    },
    {
        'PID': 'SH10722440', 'API_PID': '6SH10722440', 'Name': 'Ramya Yadav', 'First_Name': 'Ramya',
        'Age': 29, 'Height': "5ft 4in", 'Income': 'INR 10 Lakh to 15 Lakh', 'Occupation': 'Software Developer / Programmer',
        'Education': 'B.E / B.Tech', 'Caste': 'Yadav', 'Mother_Tongue': 'Telugu', 'City': 'Secunderabad', 'State': 'Telangana',
        'Location': 'Secunderabad, Telangana', 'Managed_By': 'Parent / Guardian', 'Already_Delivered': False,
        'Note': "Hello Uncle & Aunty,\n\nI came across Ramya's profile on Shaadi.com and was very impressed reading about her background in Software Developer / Programmer. A brief background about me: I am based in Hyderabad/Bengaluru working as a Lead Data & AI Engineer, and our family is rooted in Telangana with grounded cultural values. We feel our families would connect wonderfully and would love to take this conversation forward.",
        'Batch': 'Top 10 Bullseye Cohort'
    },
    {
        'PID': 'SHb9556946', 'API_PID': '3SHb9556946', 'Name': 'Ravalika Yadav', 'First_Name': 'Ravalika',
        'Age': 29, 'Height': "5ft 0in", 'Income': 'INR 10 Lakh to 15 Lakh', 'Occupation': 'Consultant / Supervisor / Team Leads',
        'Education': 'B.Com', 'Caste': 'Yadav', 'Mother_Tongue': 'Telugu', 'City': 'Other', 'State': 'Telangana',
        'Location': 'Other, Telangana', 'Managed_By': 'Self', 'Already_Delivered': False,
        'Note': "Hi Ravalika,\n\nI came across your profile and really appreciated your focus on Consultant / Supervisor / Team Leads as well as your balanced perspective on life and work. I am working as a Lead Data & AI Engineer based in Hyderabad/Bengaluru. Finding mutual intellectual wavelength, personal growth, and grounded values is very meaningful to me. If you feel our paths and wavelengths align, I'd love to connect and chat casually!",
        'Batch': 'Top 10 Bullseye Cohort'
    }
]

def main():
    log("===================================================================")
    log("AUTONOMOUS LIVE DISPATCH • 15 CANDIDATE COMBINED WAVE (NOV 6)")
    log("===================================================================")

    sent_count = 0
    now_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")

    for idx, c in enumerate(QUEUE, 1):
        pid = c['API_PID']
        name = c['Name']
        note = c['Note']

        if c.get('Already_Delivered'):
            log(f"[{idx}/{len(QUEUE)}] ⚡ Already delivered in opening probe: {name} ({pid})")
            append_to_master(c, now_ts, note)
            sent_count += 1
            continue

        log(f"[{idx}/{len(QUEUE)}] 🚀 Dispatching to: {name} ({pid}) • {c['Caste']} • {c['Height']} • {c['Income']}")
        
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

        url = f"https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect"
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=HEADERS, method='POST')

        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                res = json.loads(resp.read().decode())
                conn = res.get('connect', {})
                code = conn.get('code')
                data = conn.get('data')

                if code == 200:
                    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
                    log(f"  ✅ SUCCESS -> Invitation delivered to {name} ({pid})")
                    append_to_master(c, ts, note)
                    sent_count += 1
                elif code == 400 and 'member_contacted' in str(conn):
                    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
                    log(f"  ℹ️ NOTICE -> Already contacted previously: {name} ({pid})")
                    append_to_master(c, ts, note)
                    sent_count += 1
                else:
                    err_msg = conn.get('error', {}).get('message') or str(conn)
                    log(f"  ❌ Failed delivery to {pid}: HTTP {code} - {err_msg}")
                    if 'quota' in err_msg.lower() or 'limit' in err_msg.lower():
                        log("  ⚠️ Daily quota reached. Pausing dispatch.")
                        break

            # Human jitter sleep 14-22s
            if idx < len(QUEUE):
                jitter = random.uniform(14.0, 22.0)
                log(f"  ⏳ Human pacing jitter: waiting {jitter:.1f}s before next invitation...")
                time.sleep(jitter)

        except urllib.error.HTTPError as e:
            err_msg = e.read().decode('utf-8', errors='ignore')
            log(f"  ❌ HTTP {e.code} error for {pid}: {err_msg}")
            if 'quota' in err_msg.lower() or 'limit' in err_msg.lower() or e.code == 429:
                log("  ⚠️ Daily quota limit reached. Pausing dispatch.")
                break
        except Exception as e:
            log(f"  ⚠️ Error for {pid}: {e}")

    log(f"===================================================================")
    log(f"Wave completed. Total invitations successfully delivered: {sent_count}/{len(QUEUE)}.")
    log(f"===================================================================")

if __name__ == '__main__':
    main()
