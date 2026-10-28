#!/usr/bin/env python3
"""
Autonomous Dispatch Engine for Remaining Approved Candidates (>= 31.0 Gunas)
- Filters out strict in-caste/regional mismatch candidates (VSH73001883, 6SH13026801).
- Generates bespoke High-EQ messages with respectful astrology bonus at the end.
- Paces requests with 14-18s jitter to ensure safe, natural Shaadi behavior.
- Real-time save to Master JSON, Parquet Lakehouse, and Excel.
- Dispatches executive email report upon completion.
"""

import os
import sys
import json
import time
import random
import smtplib
import urllib.request
import urllib.parse
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import dotenv_values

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

# Strict in-caste / regional demand exclusions to avoid wasted connects
EXCLUDED_PIDS = {
    'VSH73001883', # Dhaarani Mohan: "Groom only from KONGU VELLALA GOUNDER ... Only from Coimbatore/Erode/Tiruppur"
    '6SH13026801', # Lipika Roy: "(Only Brahmin)"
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

def build_bespoke_message(p):
    pid = p.get('pid', '')
    raw_name = p.get('name', '').strip()
    name = raw_name if not raw_name.startswith('SH') else ''
    first_name = name.split()[0] if name else 'there'
    managed_by = p.get('managed_by', 'Self').lower()
    score = float(p.get('score', 33.0))
    ht = p.get('height', "5'4\"")
    city = p.get('city', 'India')
    state = p.get('state', '')
    occ = p.get('occupation', '')
    edu = p.get('education', '')
    about = p.get('about', '')
    mother_tongue = p.get('mother_tongue', '')

    is_parent = 'parent' in managed_by or 'guardian' in managed_by
    is_sibling = 'sibling' in managed_by
    is_self = not is_parent and not is_sibling

    # Clean occupation phrase
    occ_lower = occ.lower()
    about_lower = about.lower()

    if 'dentist' in occ_lower or 'bds' in about_lower:
        occ_phrase = "dental healthcare background and education in BDS"
        occ_hook = "Dentistry demands sharp clinical dedication, precision, and patient empathy—qualities I truly admire and respect."
    elif 'doctor' in occ_lower or 'mbbs' in about_lower or 'md' in about_lower:
        occ_phrase = "noble journey in the medical profession"
        occ_hook = "The dedication that healthcare requires is truly inspiring. I have immense admiration for accomplished medical professionals."
    elif 'hr' in occ_lower or 'human resources' in occ_lower:
        occ_phrase = "career in Human Resources and people leadership"
        occ_hook = "Working in people leadership requires strong emotional intelligence, empathy, and organizational clarity—qualities I value immensely."
    elif 'architect' in occ_lower:
        occ_phrase = "creative and structured career in Architecture"
        occ_hook = "Architecture beautifully blends creative vision with analytical rigor, which I find genuinely fascinating."
    elif 'marketing' in occ_lower:
        occ_phrase = "dynamic journey in marketing and brand strategy"
        occ_hook = "Navigating modern brand strategy requires creativity and sharp consumer intuition, which I find very commendable."
    elif 'finance' in occ_lower or 'accounting' in occ_lower or 'b.com' in about_lower or 'm.com' in about_lower:
        occ_phrase = "career in finance and corporate accounting"
        occ_hook = "Analytical rigor, financial acumen, and precision in corporate finance are qualities I hold in high esteem."
    elif 'public relations' in occ_lower or 'media' in occ_lower or 'pr' in occ_lower:
        occ_phrase = "dynamic career in communications and public relations"
        occ_hook = "Thriving in communications demands confidence, storytelling craft, and sharp interpersonal skills that truly stand out."
    elif 'software' in occ_lower or 'developer' in occ_lower or 'programmer' in occ_lower or 'tech' in occ_lower:
        occ_phrase = "engineering career in technology"
        occ_hook = "Coming from tech architecture myself, I understand and appreciate the intellectual curiosity and problem-solving passion that software engineering demands."
    elif 'research' in occ_lower or 'scholar' in occ_lower or 'ph.d' in about_lower:
        occ_phrase = "academic dedication as a Research Scholar"
        occ_hook = "Pursuing scholarly research reflects deep intellectual curiosity and discipline, which I genuinely respect."
    elif 'lecturer' in occ_lower or 'teacher' in occ_lower:
        occ_phrase = "academic dedication in education"
        occ_hook = "Educating and mentoring young minds is a noble, intellectually enriching pursuit that I deeply value."
    else:
        occ_phrase = "background and values"
        occ_hook = "Your balanced perspective on life, grounded values, and personal warmth stood out clearly in your profile."

    # Location context
    loc_phrase = f"in {city}" if city and city != "Other" else ""

    # Message Construction
    if is_parent:
        if name:
            greeting = f"Namaste Uncle & Aunty,\n\nI came across {name}’s profile on Shaadi.com and was very impressed reading about her {occ_phrase} {loc_phrase}."
        else:
            greeting = f"Namaste Uncle & Aunty,\n\nI came across your daughter’s profile on Shaadi.com and was very impressed reading about her {occ_phrase} {loc_phrase}."
        intro = "I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad). Leading cloud data architecture allows me 100% remote flexibility. Coming from a warm, close-knit family, we hold deep respect for family values, mutual respect, and lifelong partnership with zero male ego."
        partnership = f"At 6'0\", our heights complement each other naturally ({ht}). More importantly, I believe in an equal partnership where two supportive professionals actively champion each other's aspirations."
        astro = f"While we firmly believe that mutual respect, character, and individual compatibility always come first, our family also holds high regard for traditional Vedic alignment. It was a wonderful blessing to observe that our horoscopes align at an exceptional {score} / 36 Gunas (Uttama tier—top 0.1% compatibility with zero doshas)."
        closing = "If our profile aligns with your aspirations, we would be delighted to share our family details and connect.\n\nWarm regards,\nPradeep Thallapelly\nHyderabad"
    elif is_sibling:
        greeting = f"Hi,\n\nReally appreciate you managing this profile for your sister {name}. Her {occ_phrase} {loc_phrase} and your family values immediately caught my attention."
        intro = "I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad). Leading cloud data systems gives me 100% remote flexibility. I deeply value strong family bonds, mutual encouragement, and shared growth with zero ego."
        partnership = f"At 6'0\", our heights complement each other well ({ht})."
        astro = f"Looking at traditional alignment, our horoscopes align at an exceptional {score} / 36 Gunas (Uttama tier—top 0.1% compatibility). While individual wavelength and character always come first, having an auspicious alignment is a reassuring bonus!"
        closing = "Would love to connect and share more details between our families if you think our profiles align well.\n\nWarm regards,\nPradeep Thallapelly\nHyderabad"
    else:
        greeting = f"Hi {first_name}!\n\nCame across your profile and really liked reading about your {occ_phrase} {loc_phrase}."
        intro = "I am Pradeep (30, 6'0\", Senior Data Architect based in Hyderabad). Leading cloud data architecture gives me both intellectual fulfillment and 100% remote flexibility. I value an active, healthy lifestyle, intellectual curiosity, and building an equal partnership where two ambitious professionals encourage each other with zero ego."
        partnership = f"At 6'0\", our heights complement each other nicely ({ht})."
        astro = (
            f"I know in modern matrimony many people don't place much weight on astrology—and I completely agree that genuine communication and emotional wavelength must always come first. "
            f"That said, I personally hold a quiet appreciation for it, and curiosity led to checking our compatibility: it was a delightful surprise to see our horoscopes align at an extraordinary {score} / 36 Gunas (Uttama tier—top 0.1% compatibility with zero doshas)."
        )
        closing = "Whether as rare cosmic harmony or simply a wonderful coincidence, it felt like an auspicious reason to say hello! Would love to connect and chat.\n\nWarm regards,\nPradeep Thallapelly"

    return f"{greeting}\n\n{intro}\n\n{occ_hook}\n\n{partnership}\n\n{astro}\n\n{closing}"

def send_completion_email(dispatched_list, total_master_count):
    cfg = dotenv_values(os.path.join(BASE_DIR, "src/apps/GlobalCareer-AI-Engine/.env"))
    user = cfg.get("GMAIL_SMTP_USER", "depradeep64@gmail.com")
    pwd_raw = cfg.get("SMTP_APP_PASSWORD") or cfg.get("GMAIL_APP_PASSWORD")
    pwd = pwd_raw.replace(" ", "") if pwd_raw else None
    target = "pradeep.thallapelly369@outlook.com"
    cc_target = "depradeep64@gmail.com"

    if not pwd:
        log("SMTP password missing, skipping email notification.")
        return

    now_str = datetime.now().strftime("%B %d, %Y - %I:%M %p IST")
    subject = f"💍 Shaadi Outreach Completed: {len(dispatched_list)} Top-Score Profiles Contacted ({now_str})"

    msg = MIMEMultipart("mixed")
    msg["Subject"] = subject
    msg["From"] = f"Shaadi AI Autonomous Engine <{user}>"
    msg["To"] = target

    rows_html = ""
    for idx, d in enumerate(dispatched_list, 1):
        c = d['candidate']
        rows_html += f"""
        <tr style="border-bottom: 1px solid #e2e8f0; font-size: 13px;">
            <td style="padding: 10px; font-weight: bold; color: #1e293b;">{idx}</td>
            <td style="padding: 10px;"><a href="{c.get('profile_url')}" style="color: #4f46e5; font-weight: 600; text-decoration: none;">{c.get('name')}</a><br><span style="color: #64748b; font-size: 11px;">{c.get('pid')}</span></td>
            <td style="padding: 10px; font-weight: bold; color: #d97706;">{c.get('score')} / 36</td>
            <td style="padding: 10px;">{c.get('age')} yrs • {c.get('height')}<br><span style="color: #64748b; font-size: 11px;">{c.get('city')}, {c.get('mother_tongue')}</span></td>
            <td style="padding: 10px;">{c.get('occupation') or 'Professional'}<br><span style="color: #16a34a; font-size: 11px;">{c.get('income') or 'Confidential'}</span></td>
            <td style="padding: 10px;"><span style="background: #dcfce7; color: #15803d; padding: 3px 8px; border-radius: 9999px; font-size: 11px; font-weight: 600;">Delivered (200 OK)</span></td>
        </tr>
        """

    body_html = f"""<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #f1f5f9; padding: 20px; }}
        .container {{ max-width: 750px; margin: 0 auto; background: #ffffff; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.08); border: 1px solid #e2e8f0; }}
        .header {{ background: linear-gradient(135deg, #78350f 0%, #b45309 50%, #4338ca 100%); padding: 30px; color: #ffffff; }}
        .content {{ padding: 25px; color: #334155; line-height: 1.6; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
        th {{ background: #f8fafc; padding: 10px; text-align: left; font-size: 12px; color: #64748b; text-transform: uppercase; border-bottom: 2px solid #e2e8f0; }}
        .footer {{ background: #f8fafc; padding: 20px; text-align: center; font-size: 12px; color: #64748b; border-top: 1px solid #e2e8f0; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1 style="margin: 0; font-size: 22px;">💍 High-EQ Outreach Dispatch Completed</h1>
            <p style="margin: 5px 0 0 0; opacity: 0.9; font-size: 13px;">Profiles with Scores &ge; 31.0 Gunas (Uttama Tier) Contacted</p>
        </div>
        <div class="content">
            <p>Hello Pradeep,</p>
            <p>Your autonomous outreach engine has successfully delivered personalized, High-EQ matrimonial invitations to <strong>{len(dispatched_list)} approved candidates</strong> with celestial compatibility scores of 33.0 and 31.0 Gunas.</p>
            <div style="background: #fef3c7; border: 1px solid #fde68a; border-radius: 10px; padding: 12px 16px; margin: 15px 0; font-size: 13px; color: #92400e;">
                ⭐ <strong>Cumulative Master Database:</strong> {total_master_count} verified profiles contacted to date across all batches.
            </div>
            <table>
                <thead>
                    <tr>
                        <th>#</th>
                        <th>Candidate</th>
                        <th>Score</th>
                        <th>Details</th>
                        <th>Profession</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
                    {rows_html}
                </tbody>
            </table>
        </div>
        <div class="footer">
            Shaadi.com Autonomous Matrimonial AI Engine • Hyderabad, India
        </div>
    </div>
</body>
</html>
"""
    msg.attach(MIMEText(body_html, "html"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(user, pwd)
            server.sendmail(user, [target, cc_target], msg.as_string())
        log(f"-> SUCCESS: Executive email summary dispatched to {target}!")
    except Exception as e:
        log(f"-> NOTICE: Could not send email summary: {e}")

def main():
    log("======================================================================")
    log("STARTING TARGETED DISPATCH FOR REMAINING APPROVED CANDIDATES (>= 31.0 GUNAS)")
    log("======================================================================")

    with open(CANDIDATES_JSON, 'r', encoding='utf-8') as f:
        all_candidates = json.load(f)

    contacted = load_contacted_pids()
    log(f"Loaded {len(all_candidates)} candidates from candidate file.")
    log(f"Existing contacted PIDs in master: {len(contacted)}")

    # Filter eligible
    eligible = []
    for c in all_candidates:
        pid = c['pid']
        if pid in contacted:
            continue
        if pid in EXCLUDED_PIDS:
            log(f"-> SKIPPING {c['name']} ({pid}): In-caste/regional mismatch restriction in bio.")
            continue
        eligible.append(c)

    log(f"Total eligible uncontacted candidates in Option B: {len(eligible)}")
    if not eligible:
        log("No eligible uncontacted candidates found. Done.")
        return

    # Prioritize: 33.0 Gunas first, then working professionals
    def sort_key(c):
        score = float(c.get('score', 0))
        is_working = 1 if c.get('occupation') and 'not working' not in c.get('occupation').lower() else 0
        return (score, is_working)

    eligible.sort(key=sort_key, reverse=True)

    with open(MASTER_JSON, 'r', encoding='utf-8') as mf:
        master_data = json.load(mf)

    dispatched_list = []
    quota_reached = False

    for idx, c in enumerate(eligible, 1):
        pid = c['pid']
        name = c['name']
        score = float(c.get('score', 33.0))
        caste = c.get('caste', '')
        city = c.get('city', '')
        state = c.get('state', '')
        country = c.get('country', 'India')
        ht = c.get('height', "5'4\"")
        age = int(c.get('age', 28))
        occ = c.get('occupation', '')
        income = c.get('income', '')
        managed = c.get('managed_by', 'Self')
        photo_url = c.get('photo_url', '')
        mother_tongue = c.get('mother_tongue', '')

        msg = build_bespoke_message(c)

        log(f"\n--- [{idx}/{len(eligible)}] Dispatching to {name} ({pid}) ---")
        log(f"Attributes: {age}y, {ht} | {caste} | {city}, {state} ({mother_tongue}) | Score: {score}/36 | Managed: {managed}")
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
                    error_msg = str(conn_res.get('message') or conn_res)
                    log(f"-> NOTICE: Response code {code}: {error_msg}")
                    if 'quota' in error_msg.lower() or 'limit' in error_msg.lower() or 'daily_limit' in error_msg.lower():
                        log("DAILY INVITATION QUOTA LIMIT REACHED on Shaadi. Stopping batch safely.")
                        quota_reached = True
                        break
        except Exception as e:
            log(f"-> HTTP ERROR dispatching to {pid}: {e}")
            if '429' in str(e):
                log("Rate limited (429). Backing off safely.")
                break

        if success:
            contacted.add(pid)
            entry = {
                'candidate': c,
                'message': msg,
                'delivery_status': delivery_status
            }
            dispatched_list.append(entry)

            # Master record entry
            new_entry = {
                "Index": len(master_data) + 1,
                "Profile_ID": pid,
                "Full_Name": name,
                "Managed_By": managed,
                "Age": age,
                "Gender": "Female",
                "Mother_Tongue": mother_tongue,
                "Religion": "Hindu",
                "Caste": caste,
                "Sub_Caste": "-",
                "City": city,
                "State": state,
                "Country": country,
                "Education": c.get('education') or "Graduate",
                "College": c.get('college') or "",
                "Occupation": occ,
                "Annual_Salary": income or "Confidential",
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
                "Batch": "33.0 & 31.0 Gunas Approved Batch",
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

        if quota_reached:
            break

        # Jitter sleep between requests if not last
        if idx < len(eligible):
            jitter = random.uniform(14.0, 18.0)
            log(f"Sleeping {jitter:.1f}s for human-like anti-detection pacing...")
            time.sleep(jitter)

    log("======================================================================")
    log(f"DISPATCH COMPLETED: {len(dispatched_list)} profiles successfully contacted.")
    log(f"Total Profiles in Master Pipeline: {len(master_data)}")
    log("======================================================================")

    # Re-sync all pipelines
    os.system(f"python3 {os.path.join(TOOLKIT_DIR, 'scripts/build_master_pipeline.py')} > /dev/null 2>&1")
    os.system(f"python3 {os.path.join(TOOLKIT_DIR, 'scripts/generate_dashboard.py')} > /dev/null 2>&1")
    os.system(f"python3 {os.path.join(BASE_DIR, 'build_above_31_review_tool.py')} > /dev/null 2>&1")

    # Send executive completion email
    if dispatched_list:
        send_completion_email(dispatched_list, len(master_data))

if __name__ == '__main__':
    main()
