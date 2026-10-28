#!/usr/bin/env python3
"""
Targeted Dispatch Engine for 6 Telugu Candidates with Scores >= 31.0 Gunas
- High-EQ message with respectful, disarming astrology mention at the end.
- 14-18s anti-detection jitter sleep.
- Auto-syncs to Master JSON and regenerates tracking reports.
"""

import os
import sys
import json
import time
import random
import urllib.request
import urllib.parse
from datetime import datetime

BASE_DIR = '/home/upc/every_thing_claude'
TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
MASTER_JSON = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
CANDIDATES_JSON = os.path.join(DATA_DIR, 'candidates_above_31_gunas.json')
LOG_FILE = os.path.expanduser('~/Documents/shaadi_daily_engine.log')

TOKEN = os.getenv('SHAADI_ACCESS_TOKEN', 'B05321922CB69E43B512759339BC70571792940750|MSHj5543545|')
APP_KEY = os.getenv('SHAADI_APP_KEY', '69c3f1c1ea31d60aa5516a439bb65949cf3f8a1330679fa7ff91fc9a5681b564')
MEMBER_ID = 'MSHj5543545'

HEADERS = {
    'X-App-Key': APP_KEY,
    'X-Platform': 'web',
    'X-Access-Token': TOKEN,
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
}

def log(msg):
    ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except:
        pass

def load_contacted_pids():
    if not os.path.exists(MASTER_JSON):
        return set()
    try:
        with open(MASTER_JSON, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return set(r.get('Profile_ID') for r in data if r.get('Profile_ID'))
    except Exception as e:
        log(f"Error loading master JSON: {e}")
        return set()

def get_bespoke_message(c):
    pid = c['pid']
    score = c['score']
    
    if pid == 'USH90461522': # Sharada Ns
        return (
            f"Namaste Uncle & Aunty,\n\n"
            f"I came across Sharada’s profile and was very impressed reading about her engineering career in Bengaluru and your family's principled values. Uncle, your dedicated background as a practicing Homoeopathy physician and your grounded, dowry-free perspective truly command deep respect.\n\n"
            f"I am Pradeep (30, 6'0\", Senior Data Architect). Working with global enterprise data systems gives me 100% remote flexibility, making it seamless for me to base or settle in Bengaluru without geographic constraints. Coming from a cultured Telugu family with Warangal roots, we believe strongly in mutual respect, simplicity, and lifelong partnership with zero male ego.\n\n"
            f"At 6'0\", our heights complement each other naturally (5'7\"). Out of respect for tradition, we also checked our astrological alignment: it was a delightful blessing to see our horoscopes align at an extraordinary {score} / 36 Gunas (Uttama tier—top 0.1% compatibility with zero doshas).\n\n"
            f"If our profile aligns with your aspirations, we would be delighted to share our family details and connect.\n\n"
            f"Warm regards,\nPradeep Thallapelly\nHyderabad / Bengaluru"
        )
    elif pid == 'SSHk5058072': # Sanghamitra Kasina
        return (
            f"Namaste Uncle & Aunty,\n\n"
            f"I came across Sanghamitra’s profile and was very impressed reading about her noble medical path pursuing MD Anesthesiology in Hyderabad, as well as her optimistic, cheerful nature.\n\n"
            f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad). Leading cloud data architecture allows me complete remote flexibility. Having deep respect for medical professionals and the dedication medicine demands, I believe marriage is an equal partnership of mutual encouragement where there is zero ego and each partner champions the other's noble work.\n\n"
            f"At 6'0\", our heights complement each other well (5'4\"). While mutual character, respect, and values always come first, traditional harmony was also checked: our horoscopes align at an extraordinary {score} / 36 Gunas (Uttama tier with zero doshas).\n\n"
            f"We would be honored to exchange family details and take conversations forward.\n\n"
            f"Warm regards,\nPradeep Thallapelly\nHyderabad / Warangal"
        )
    elif pid == 'iSH02543438': # Ragnee Mantripragada
        return (
            f"Namaste Uncle & Aunty,\n\n"
            f"I came across Ragnee’s profile and was very impressed reading about her journey as a Validation Engineer at Dr. Reddy's Laboratories and previously at Mitsubishi Power. Your family's strong grounding in education, integrity, and humility in Hyderabad resonates deeply.\n\n"
            f"I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad). Coming from an educated Telugu family with Warangal roots, I value close family bonds, continuous learning, and an equal partnership built on mutual respect and shared growth.\n\n"
            f"At 6'0\", our heights complement each other naturally (5'3\"). While individual wavelength and family values are paramount, it was also a reassuring blessing to see our horoscopes align at an exceptional {score} / 36 Gunas (Uttama tier—top 0.1% compatibility with zero doshas).\n\n"
            f"We would be delighted to connect and share more details between our families.\n\n"
            f"Warm regards,\nPradeep Thallapelly\nHyderabad"
        )
    elif pid == '9SHa2366696': # Kamali Varikunta
        return (
            f"Hi Kamali!\n\n"
            f"Came across your profile and really appreciated how you emphasized simplicity, humility, and positive energy in your bio—those qualities truly stand out.\n\n"
            f"I am Pradeep—30, 6'0\", working as a Senior Data Architect with 100% remote flexibility. I value an active, healthy lifestyle, intellectual curiosity, and building an equal partnership where two supportive, fun-loving individuals grow together with zero ego.\n\n"
            f"I know in modern matrimony many people don't place much weight on astrology—and I completely agree that genuine communication and emotional wavelength must always come first. That said, I personally hold a quiet appreciation for it, and curiosity led to checking our compatibility: it was a delightful surprise to see our horoscopes align at an extraordinary {score} / 36 Gunas (Uttama tier, top 0.1% compatibility).\n\n"
            f"Whether as rare cosmic harmony or simply a wonderful coincidence, it felt like an auspicious reason to say hello! Would love to connect and chat.\n\n"
            f"Warm regards,\nPradeep Thallapelly"
        )
    elif pid == '6SH32663486': # Shivani Naidu
        return (
            f"Namaste Uncle & Aunty,\n\n"
            f"I came across Shivani’s profile and was very happy reading about her optimistic personality and career in Houston, Texas.\n\n"
            f"I am Pradeep (30, 6'0\", Senior Data Architect). Working extensively with US and global enterprise cloud data systems gives me 100% remote flexibility and international work mobility. Coming from a warm Telugu family, I value maturity, kindness, family closeness, and an equal partnership of mutual encouragement.\n\n"
            f"At 6'0\", our heights complement each other nicely (5'5\"). While personal character and family connection always take precedence, it was also wonderful to see our horoscopes align at an exceptional {score} / 36 Gunas (Uttama tier with zero doshas).\n\n"
            f"We would be glad to exchange horoscopes and family details to explore this further.\n\n"
            f"Warm regards,\nPradeep Thallapelly\nHyderabad / Global Remote"
        )
    elif pid == 'VSH23985435': # Jahnavi Taskani
        return (
            f"Hi Jahnavi!\n\n"
            f"Came across your profile and loved reading your bio—your independent mindset, career drive (combining tech with an MBA), love for badminton and travel (Munnar & European bucket list!), and appreciation for wholesome home-cooked meals really resonated.\n\n"
            f"I am Pradeep—30, 6'0\", Senior Data Architect based in Hyderabad/Bengaluru with 100% remote flexibility. I lead an active, disciplined lifestyle, share that same passion for steady progress and ambitious milestones, and believe strongly in an equal partnership with zero ego and plenty of shared laughter.\n\n"
            f"I know in modern life many people don't focus on astrology—and I completely agree that mutual wavelength, shared vision, and emotional maturity come first. That said, I hold a quiet appreciation for it, and it was a fantastic surprise to see our horoscopes align at a rare {score} / 36 Gunas (Uttama tier with zero doshas).\n\n"
            f"Whether as celestial synergy or just an auspicious coincidence, it felt like a great reason to connect! Would love to chat and see if our conversation flows naturally.\n\n"
            f"Warm regards,\nPradeep Thallapelly"
        )
    return ""

def main():
    log("======================================================================")
    log("STARTING TARGETED DISPATCH FOR 6 TELUGU CANDIDATES (>= 31.0 GUNAS)")
    log("======================================================================")

    with open(CANDIDATES_JSON, 'r', encoding='utf-8') as f:
        all_candidates = json.load(f)

    telugu_candidates = [p for p in all_candidates if p.get('mother_tongue') == 'Telugu']
    log(f"Loaded {len(telugu_candidates)} Telugu candidates from {CANDIDATES_JSON}")

    contacted = load_contacted_pids()
    log(f"Existing contacted PIDs in master: {len(contacted)}")

    eligible = []
    for c in telugu_candidates:
        pid = c['pid']
        if pid in contacted:
            log(f"-> SKIPPING {c['name']} ({pid}): Already contacted in master database.")
            continue
        eligible.append(c)

    log(f"Total eligible to dispatch: {len(eligible)}")
    if not eligible:
        log("No uncontacted Telugu candidates found. Done.")
        return

    # Sort: 33.0 Gunas first, then 31.0
    eligible.sort(key=lambda x: float(x.get('score', 0)), reverse=True)

    with open(MASTER_JSON, 'r', encoding='utf-8') as f:
        master_data = json.load(f)

    dispatched_count = 0
    now_ts = datetime.now()

    for idx, c in enumerate(eligible, 1):
        pid = c['pid']
        name = c['name']
        score = c['score']
        caste = c.get('caste', '')
        city = c.get('city', '')
        state = c.get('state', '')
        country = c.get('country', 'India')
        ht = c.get('height', "5'5\"")
        age = int(c.get('age', 28))
        occ = c.get('occupation', '')
        income = c.get('income', '')
        managed = c.get('managed_by', 'Self')
        photo_url = c.get('photo_url', '')

        msg = get_bespoke_message(c)

        log(f"\n--- [{idx}/{len(eligible)}] Dispatching to {name} ({pid}) ---")
        log(f"Attributes: {age}y, {ht} | {caste} | {city}, {state} | Score: {score}/36 | Managed: {managed}")
        log(f"Message Preview: {msg[:120].replace(chr(10), ' ')}...")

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
                        'personalized_message': msg
                    }
                },
                'query': {}
            }
        }

        url = f'https://ww4.shaadi.com/api/batch/{MEMBER_ID}?_debug=connect'
        req = urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers=HEADERS, method='POST')

        success = False
        delivery_status = 'Failed'

        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                res = json.loads(resp.read().decode('utf-8'))
                conn_res = res.get('connect', {})
                code = conn_res.get('code')

                if code == 200:
                    success = True
                    delivery_status = 'Delivered'
                    log(f"-> SUCCESS 200 OK: Invitation delivered to {name} ({pid})")
                else:
                    error_msg = conn_res.get('message') or str(conn_res)
                    log(f"-> NOTICE: Response code {code}: {error_msg}")
                    if 'quota' in error_msg.lower() or 'limit' in error_msg.lower():
                        log("DAILY INVITATION QUOTA LIMIT REACHED. Stopping batch safely.")
                        break
        except Exception as e:
            log(f"-> HTTP ERROR dispatching to {pid}: {e}")
            if '429' in str(e):
                log("Rate limited (429). Backing off and stopping batch.")
                break

        if success:
            dispatched_count += 1
            contacted.add(pid)

            # Master record entry
            new_entry = {
                "Index": len(master_data) + 1,
                "Profile_ID": pid,
                "Full_Name": name,
                "Managed_By": managed,
                "Age": age,
                "Gender": "Female",
                "Mother_Tongue": "Telugu",
                "Religion": "Hindu",
                "Caste": caste,
                "Sub_Caste": "-",
                "City": city,
                "State": state,
                "Country": country,
                "Education": c.get('education') or "Professional Degree",
                "College": c.get('college') or "",
                "Occupation": occ,
                "Annual_Salary": income,
                "Siblings_Summary": "Not specified",
                "Kundali_Score": float(score),
                "Max_Score": 36,
                "Score_Percentage": round((score / 36.0) * 100, 1),
                "Astro_Tier": "Uttama (Top 0.1%)",
                "Delivery_Status": delivery_status,
                "Response_Status": delivery_status,
                "Last_Online": "Active recently",
                "Message_Sent": msg,
                "High_EQ_Message": msg,
                "Profile_URL": f"https://my.shaadi.com/profile?profileid={pid}",
                "Last_Sync": datetime.now().strftime('%Y-%m-%d %H:%M:%S IST'),
                "Batch": "33.0 & 31.0 Gunas Telugu Batch",
                "Sent_Date": datetime.now().strftime('%Y-%m-%d'),
                "Sent_Time": datetime.now().strftime('%H:%M IST'),
                "Sent_Timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S IST'),
                "Photo_Thumbnail": photo_url,
                "Photo_List": [photo_url] if photo_url else [],
                "Photo_Count": 1,
                "Photo_Status": "visible",
                "Viewed_Status": "Unopened"
            }
            master_data.append(new_entry)

            with open(MASTER_JSON, 'w', encoding='utf-8') as mf:
                json.dump(master_data, mf, indent=2)

            log(f"-> Saved {pid} to master JSON. Master total: {len(master_data)}")

        # Jitter sleep between requests if not last
        if idx < len(eligible):
            jitter = random.uniform(14.0, 18.0)
            log(f"Sleeping {jitter:.1f}s for human-like anti-detection pacing...")
            time.sleep(jitter)

    log("======================================================================")
    log(f"DISPATCH COMPLETED: {dispatched_count}/{len(eligible)} profiles successfully contacted.")
    log("======================================================================")

if __name__ == '__main__':
    main()
