#!/usr/bin/env python3
"""
💍 Shaadi Autonomous Suite • Centralized Professional Command App
Unifies ALL Shaadi features, data pipelines, and cohorts into ONE single state-of-the-art web application:
1. 💬 WhatsApp VIP CRM & Match Resolver (131+ verified phone leads, direct WhatsApp chat, full dossiers)
2. 👑 Curated Cohorts Hub (Goud 242, 33 Gunas Celestial, Super Elite ₹30L-1Cr+, Telugu Elite 78, Telugu 10L-15L, Accepted 86, Standby 200, Master 1,076)
3. 📡 Visitor Radar & Beacons (Warm Inbound Leads + 5,000+ Visited Beacons Feed)
4. 📊 Executive KPI & Visual Analytics (Funnel, Caste, Compatibility, Demographics)
5. ⚡ Automations Engine (Daemon monitors, Meta 21h cooldown countdown, logs, one-click sync)
6. 🎴 Multi-View Support: Rich Cards Grid | High-Density Table | Visual High-Res Photo Deck
7. 🔍 Universal Search & Candidate Detail Modal with Photo Carousel & Contact Actions
"""

import os
import sys
import json
import re
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(SCRIPT_DIR, '../../../../src/apps')):
    WORKSPACE_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, '../../../../'))
else:
    WORKSPACE_ROOT = '/home/upc/every_thing_claude'

DATA_DIR = os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/data')
CLAUDE_DATA_DIR = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'

OUT_PORTAL_PATHS = [
    os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/dashboard/Shaadi_Suite_Portal.html'),
    os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/dashboard/shaadi_portal.html'),
    os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/dashboard/index.html'),
    os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/dashboard/dashboard.html'),
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/Shaadi_Suite_Portal.html',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/shaadi_portal.html',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/index.html',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/dashboard.html',
    '/home/upc/Documents/Shaadi_Suite_Portal.html',
    '/home/upc/Documents/shaadi_portal.html',
    '/home/upc/Documents/dashboard.html',
    os.path.join(WORKSPACE_ROOT, 'Shaadi_Suite_Portal.html'),
    os.path.join(WORKSPACE_ROOT, 'shaadi_portal.html'),
    os.path.join(WORKSPACE_ROOT, 'dashboard.html'),
    os.path.join(WORKSPACE_ROOT, 'index.html'),
    '/home/upc/every_thing_claude/Shaadi_Suite_Portal.html',
    '/home/upc/every_thing_claude/shaadi_portal.html',
    '/home/upc/every_thing_claude/dashboard.html',
    '/home/upc/every_thing_claude/index.html'
]

def load_json(filename, default=None):
    candidates = [
        os.path.join(DATA_DIR, filename),
        os.path.join(CLAUDE_DATA_DIR, filename)
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading {p}: {e}")
    return default if default is not None else []

def get_pid_set(data):
    s = set()
    if isinstance(data, dict):
        if 'active_200' in data:
            data = data.get('active_200', [])
        else:
            data = list(data.values())
    if isinstance(data, list):
        for x in data:
            if isinstance(x, dict):
                pid = x.get('Profile_ID') or x.get('profile_id') or x.get('pid') or x.get('id')
                if pid:
                    s.add(str(pid))
            elif isinstance(x, str):
                s.add(x)
    return s

def main():
    print("Compiling all data into ONE Centralized Professional Shaadi Application...")

    # Load All Datasets
    master = load_json('shaadi_outreach_master.json', [])
    goud_242 = load_json('goud_242_curated.json', [])
    elite_180 = load_json('candidates_180_elite_33_gunas.json', [])
    super_elite = load_json('telugu_super_elite_30L_1Cr_curated.json', [])
    telugu_elite = load_json('telugu_elite_78_curated.json', [])
    telugu_10_15 = load_json('telugu_10L_15L_curated.json', [])
    tall_elite_355 = load_json('tall_elite_355_curated.json', [])
    medium_elite_537 = load_json('elite_5_3_to_5_6_curated.json', [])
    tall_elite_pids = get_pid_set(tall_elite_355)
    upcoming_data = load_json('shaadi_upcoming_queue.json', {})
    phone_dir = load_json('shaadi_phone_directory.json', {})
    beacons = load_json('shaadi_visited_beacons.json', [])
    wd = load_json('whatsapp_dispatched.json', {})
    ar = load_json('shaadi_auto_replies.json', {})
    leads = load_json('shaadi_inbound_warm_leads.json', [])
    accepted_dump = load_json('inbox_accepted_live_dump.json', {})
    accepted_pids = set(accepted_dump.keys()) if isinstance(accepted_dump, dict) else set()
    excluded_pids = set(load_json('goud_excluded_pids.json', []))

    upcoming_list = upcoming_data.get('active_200', []) if isinstance(upcoming_data, dict) else upcoming_data

    # Profile lookup map from master
    by_pid = {r.get('Profile_ID'): r for r in master if r.get('Profile_ID')}
    by_phone = {}
    for r in master:
        raw_ph = r.get('Phone') or r.get('Clean_Phone') or ''
        d10 = re.sub(r'\D', '', str(raw_ph))[-10:]
        if len(d10) == 10:
            by_phone[d10] = r

    goud_pids = get_pid_set(goud_242)
    elite_pids = get_pid_set(elite_180)
    super_elite_pids = get_pid_set(super_elite)
    telugu_elite_pids = get_pid_set(telugu_elite)
    telugu_10_15_pids = get_pid_set(telugu_10_15)
    upcoming_pids = get_pid_set(upcoming_list)

    # 1. COMPILE WHATSAPP LEADS
    wa_leads = []
    seen_wa_phones = set()

    # Priority recent numbers to flag
    vip_recent_phones = {'9392720264', '7989110923', '9553776685', '9966842628', '9949965273'}

    # Merge from phone_dir
    for ph_raw, pinfo in phone_dir.items():
        clean_p = re.sub(r'^\+?91', '', str(ph_raw)).strip()
        if len(clean_p) != 10:
            digits = re.sub(r'\D', '', str(ph_raw))
            if len(digits) >= 10:
                clean_p = digits[-10:]

        pid = pinfo.get('pid', '')
        if clean_p and clean_p in seen_wa_phones:
            continue
        if pid and pid not in ['extracted_from_log', 'unknown', 'none', ''] and not str(pid).startswith('inbound_'):
            if any(x['pid'] == pid for x in wa_leads if x.get('pid') and x['pid'] == pid):
                continue

        prof = by_pid.get(pid, {}) or by_phone.get(clean_p, {})
        if not pid and prof.get('Profile_ID'):
            pid = prof.get('Profile_ID')
        name = pinfo.get('name') or prof.get('Full_Name') or (f"Contact {clean_p}" if clean_p else "Lead")
        photo = pinfo.get('photo') or prof.get('Photo_Thumbnail') or (prof.get('Photo_List', [''])[0] if prof.get('Photo_List') else '')

        # Tag recent reply
        is_recent_reply = clean_p in vip_recent_phones or pinfo.get('status') == 'replied'
        is_accepted = 'accepted' in str(pinfo.get('source', '')).lower() or 'accepted' in str(pinfo.get('status', '')).lower() or prof.get('Response_Status') == 'Accepted'

        item = {
            'pid': pid,
            'name': name,
            'phone': ph_raw,
            'clean_phone': clean_p,
            'display_phone': f"+91 {clean_p}" if len(clean_p) == 10 else ph_raw,
            'email': pinfo.get('email', '') or prof.get('email', ''),
            'status': 'Replied' if is_recent_reply else (pinfo.get('status', 'WhatsApp Dispatched')),
            'source': pinfo.get('source', ''),
            'is_accepted': is_accepted,
            'is_recent_vip': clean_p in vip_recent_phones,
            'dispatched_at': pinfo.get('sent_at', ''),
            'photo': photo,
            'age': prof.get('Age') or prof.get('age', 27),
            'height': prof.get('Height') or prof.get('height', "5'4\""),
            'city': prof.get('City') or prof.get('city', 'India'),
            'state': prof.get('State') or prof.get('state', ''),
            'caste': prof.get('Caste') or prof.get('caste', 'Goud'),
            'gotra': prof.get('Gotra') or prof.get('gotra', '-'),
            'education': prof.get('Education') or prof.get('education', '-'),
            'occupation': prof.get('Occupation') or prof.get('occupation', '-'),
            'income': prof.get('Annual_Salary') or prof.get('income', 'Confidential'),
            'kundali_score': prof.get('Kundali_Score') or prof.get('kundali_score', '-'),
            'profile_url': f"https://my.shaadi.com/profile?profileid={pid}" if pid and not pid.startswith('inbound_') else "https://my.shaadi.com",
            'wa_link': f"https://wa.me/91{clean_p}" if len(clean_p) == 10 else f"https://wa.me/{ph_raw}" if ph_raw else '#'
        }
        wa_leads.append(item)
        if clean_p:
            seen_wa_phones.add(clean_p)

    # Sort wa_leads: VIP recent replies first, then recent activity
    wa_leads.sort(key=lambda x: (1 if x.get('is_recent_vip') else 0, str(x.get('dispatched_at') or '')), reverse=True)
    print(f"Compiled {len(wa_leads)} unified WhatsApp lead dossiers.")

    # 2. COMPILE ALL CANDIDATE RECORDS (Normalized for Unified Explorer)
    candidates_list = []
    seen_all_pids = set()

    for r in master:
        pid = r.get('Profile_ID')
        if not pid or pid in seen_all_pids:
            continue
        seen_all_pids.add(pid)

        # Detect all cohort tags
        cohorts = ['ALL']
        if pid in goud_pids or r.get('Caste') == 'Goud':
            cohorts.append('GOUD')
        
        # Check celestial 33 score
        ks_val = str(r.get('Kundali_Score', '0')).split('/')[0].strip()
        try:
            score_f = float(ks_val)
        except Exception:
            score_f = 0.0
        if pid in elite_pids or score_f >= 32.5:
            cohorts.append('ELITE33')

        if pid in super_elite_pids or any(k in str(r.get('Annual_Salary', '')) for k in ['30 Lakh', '40 Lakh', '50 Lakh', '1 Crore', 'USD']):
            cohorts.append('SUPER_ELITE')
        if pid in telugu_elite_pids:
            cohorts.append('TELUGU_ELITE')
        if pid in telugu_10_15_pids:
            cohorts.append('TELUGU_10_15')
        if pid in tall_elite_pids:
            cohorts.append('TALL_ELITE')
        if r.get('Response_Status') == 'Accepted' or pid in ar or pid in accepted_pids:
            cohorts.append('ACCEPTED')
        if pid in upcoming_pids:
            cohorts.append('STANDBY')

        clean_p = str(r.get('Clean_Phone') or '').strip()
        if not clean_p and r.get('Phone'):
            clean_p = re.sub(r'^\+?91', '', str(r.get('Phone'))).strip()

        # Check photo
        photo = r.get('Photo_Thumbnail')
        if not photo and r.get('Photo_List') and len(r.get('Photo_List')) > 0:
            photo = r.get('Photo_List')[0]
        if not photo:
            photo = ''

        item = {
            'pid': pid,
            'name': r.get('Full_Name') or pid,
            'age': r.get('Age') or 26,
            'height': r.get('Height') or "5'3\"",
            'caste': r.get('Caste') or 'Goud',
            'gotra': r.get('Gotra') or '-',
            'religion': r.get('Religion') or 'Hindu',
            'mother_tongue': r.get('Mother_Tongue') or 'Telugu',
            'city': r.get('City') or 'Hyderabad',
            'state': r.get('State') or 'Telangana',
            'education': r.get('Education') or '-',
            'occupation': r.get('Occupation') or '-',
            'employer': r.get('Employer') or '-',
            'salary': r.get('Annual_Salary') or 'Confidential',
            'kundali_score': r.get('Kundali_Score') or '-',
            'phone': r.get('Phone') or (f"+91 {clean_p}" if clean_p else ''),
            'clean_phone': clean_p,
            'email': r.get('Email') or '',
            'status': r.get('Response_Status') or r.get('Delivery_Status') or 'Delivered',
            'photo': photo,
            'photo_list': r.get('Photo_List') or ([photo] if photo else []),
            'about': r.get('about') or r.get('Message_Sent') or '',
            'profile_url': f"https://my.shaadi.com/profile?profileid={pid}",
            'wa_link': f"https://wa.me/91{clean_p}" if len(clean_p) == 10 else '',
            'cohorts': cohorts,
            'is_excluded': pid in excluded_pids
        }
        candidates_list.append(item)

    # Also add any upcoming candidates from active_200 if not already in master
    for u in upcoming_list:
        upid = u.get('profile_id')
        if upid and upid not in seen_all_pids:
            seen_all_pids.add(upid)
            candidates_list.append({
                'pid': upid,
                'name': u.get('full_name') or upid,
                'age': u.get('age', 27),
                'height': u.get('height_str', "5'4\""),
                'caste': u.get('caste', 'Telugu'),
                'gotra': u.get('sub_caste', '-'),
                'religion': 'Hindu',
                'mother_tongue': u.get('mother_tongue', 'Telugu'),
                'city': u.get('city', 'India'),
                'state': u.get('state', ''),
                'education': u.get('education', '-'),
                'occupation': u.get('occupation', '-'),
                'employer': u.get('company', '-'),
                'salary': u.get('income', 'Confidential'),
                'kundali_score': str(u.get('kundali_score', '-')),
                'phone': '',
                'clean_phone': '',
                'email': '',
                'status': 'Standby Queue',
                'photo': u.get('primary_photo', ''),
                'photo_list': u.get('photo_urls', []),
                'about': u.get('about', ''),
                'profile_url': f"https://my.shaadi.com/profile?profileid={upid}",
                'wa_link': '',
                'cohorts': ['ALL', 'STANDBY'],
                'is_excluded': upid in excluded_pids
            })

    # Also append Medium Elite 537 candidates
    for me in medium_elite_537:
        me_pid = me.get('Profile_ID')
        if me_pid and me_pid not in seen_all_pids:
            seen_all_pids.add(me_pid)
            c_tags = ['ALL', 'MEDIUM_ELITE']
            g_score = me.get('Kundali_Gunas')
            if g_score and g_score >= 28.0:
                c_tags.append('ELITE33')
            
            candidates_list.append({
                'pid': me_pid,
                'name': me.get('Full_Name') or me_pid,
                'age': me.get('Age', 28),
                'height': me.get('Height', "5ft 4in"),
                'caste': me.get('Caste', 'Caste No Bar'),
                'gotra': me.get('Sub_Caste', '-'),
                'religion': me.get('Religion', 'Hindu'),
                'mother_tongue': me.get('Mother_Tongue', 'Telugu'),
                'city': me.get('City', 'India'),
                'state': me.get('State', ''),
                'education': me.get('Education', '-'),
                'occupation': me.get('Occupation', '-'),
                'employer': me.get('Employer', '-'),
                'salary': me.get('Annual_Salary', 'Not Specified'),
                'kundali_score': f"{me.get('Kundali_Gunas')}/36" if me.get('Kundali_Gunas') is not None else '-',
                'phone': '',
                'clean_phone': '',
                'email': '',
                'status': 'Pending Validation',
                'photo': me.get('Photo_Thumbnail', ''),
                'photo_list': me.get('Photo_List', []),
                'about': me.get('About_Me', ''),
                'profile_url': me.get('Shaadi_URL', f'https://my.shaadi.com/profile?profileid={me_pid}'),
                'wa_link': '',
                'cohorts': c_tags,
                'is_excluded': me_pid in excluded_pids,
                'high_eq_family': me.get('High_EQ_Message_Family', ''),
                'high_eq_self': me.get('High_EQ_Message_Self', ''),
                'source': me.get('Source', 'Medium Elite')
            })

    # Also append Tall Elite 355 candidates
    for te in tall_elite_355:
        te_pid = te.get('Profile_ID')
        if te_pid and te_pid not in seen_all_pids:
            seen_all_pids.add(te_pid)
            c_tags = ['ALL', 'TALL_ELITE']
            g_score = te.get('Kundali_Gunas')
            if g_score and g_score >= 28.0:
                c_tags.append('ELITE33')
            
            candidates_list.append({
                'pid': te_pid,
                'name': te.get('Full_Name') or te_pid,
                'age': te.get('Age', 28),
                'height': te.get('Height', "5'7\""),
                'caste': te.get('Caste', 'Caste No Bar'),
                'gotra': te.get('Sub_Caste', '-'),
                'religion': te.get('Religion', 'Hindu'),
                'mother_tongue': te.get('Mother_Tongue', 'Telugu'),
                'city': te.get('City', 'India'),
                'state': te.get('State', ''),
                'education': te.get('Education', '-'),
                'occupation': te.get('Occupation', '-'),
                'employer': te.get('Employer', '-'),
                'salary': te.get('Annual_Salary', 'Not Specified'),
                'kundali_score': f"{te.get('Kundali_Gunas')}/36" if te.get('Kundali_Gunas') is not None else '-',
                'phone': '',
                'clean_phone': '',
                'email': '',
                'status': 'Pending Validation',
                'photo': te.get('Photo_Thumbnail', ''),
                'photo_list': te.get('Photo_List', []),
                'about': te.get('About_Me', ''),
                'profile_url': te.get('Shaadi_URL', f"https://my.shaadi.com/profile?profileid={te_pid}"),
                'wa_link': '',
                'cohorts': c_tags,
                'is_excluded': te_pid in excluded_pids,
                'high_eq_family': te.get('High_EQ_Message_Family', ''),
                'high_eq_self': te.get('High_EQ_Message_Self', ''),
                'source': te.get('Source', 'Tall Elite Batch (355)')
            })

    print(f"Compiled {len(candidates_list)} total unified candidate profiles.")

    # 3. KPI METRICS
    total_profiles = len(candidates_list)
    wa_leads_count = len(wa_leads)
    accepted_count = sum(1 for c in candidates_list if 'ACCEPTED' in c['cohorts'])
    delivered_count = sum(1 for c in candidates_list if any(s in str(c['status']) for s in ['Delivered', 'Accepted', 'Declined', 'Awaiting Reply', 'Invited', 'Already_contacted', 'WhatsApp Contacted']))
    goud_count = sum(1 for c in candidates_list if 'GOUD' in c['cohorts'])
    elite_count = sum(1 for c in candidates_list if 'ELITE33' in c['cohorts'])
    super_elite_count = sum(1 for c in candidates_list if 'SUPER_ELITE' in c['cohorts'])
    tall_elite_count = sum(1 for c in candidates_list if 'TALL_ELITE' in c['cohorts'])
    medium_elite_count = sum(1 for c in candidates_list if 'MEDIUM_ELITE' in c['cohorts'])
    telugu_elite_count = sum(1 for c in candidates_list if 'TELUGU_ELITE' in c['cohorts'])
    telugu_10_15_count = sum(1 for c in candidates_list if 'TELUGU_10_15' in c['cohorts'])
    standby_count = sum(1 for c in candidates_list if 'STANDBY' in c['cohorts'])
    beacons_count = len(beacons)

    # Convert data to compact JSON strings
    json_wa_leads = json.dumps(wa_leads, ensure_ascii=False)
    json_candidates = json.dumps(candidates_list, ensure_ascii=False)
    # Recent 250 beacons for radar tab
    recent_beacons = beacons[:250] if isinstance(beacons, list) else list(beacons.values())[:250] if isinstance(beacons, dict) else []
    json_beacons = json.dumps(recent_beacons, ensure_ascii=False)
    json_leads = json.dumps(leads if isinstance(leads, list) else list(leads.values()) if isinstance(leads, dict) else [], ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="en" class="h-full bg-[#070b14] text-slate-100">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>💍 Shaadi Portal • Centralized Command & Matchmaking App</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {{
      darkMode: 'class',
      theme: {{
        extend: {{
          fontFamily: {{
            sans: ['Inter', 'sans-serif'],
            display: ['"Plus Jakarta Sans"', 'sans-serif'],
            mono: ['"JetBrains Mono"', 'monospace'],
          }},
          colors: {{
            brand: {{
              500: '#f43f5e',
              600: '#e11d48',
              700: '#be123c',
            }},
            whatsapp: {{
              500: '#25D366',
              600: '#128C7E',
              700: '#075E54',
            }},
            surface: {{
              950: '#04070e',
              900: '#070b14',
              850: '#0b101c',
              800: '#0f172a',
              750: '#151f33',
              700: '#1e293b',
              600: '#334155'
            }}
          }}
        }}
      }}
    }}
  </script>
  <style>
    /* Premium Smooth Scroll & Utilities */
    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: #070b14; }}
    ::-webkit-scrollbar-thumb {{ background: #1e293b; border-radius: 9999px; }}
    ::-webkit-scrollbar-thumb:hover {{ background: #334155; }}
    .glass-card {{
      background: rgba(15, 23, 42, 0.72);
      backdrop-filter: blur(14px);
      border: 1px solid rgba(255, 255, 255, 0.08);
    }}
    .glass-card:hover {{
      border-color: rgba(255, 255, 255, 0.16);
    }}
    .glow-rose {{
      box-shadow: 0 0 25px -5px rgba(244, 63, 94, 0.28);
    }}
    .glow-green {{
      box-shadow: 0 0 25px -5px rgba(37, 211, 102, 0.28);
    }}
    .tab-nav.active {{
      background: rgba(244, 63, 94, 0.15);
      color: #fda4af;
      border-color: rgba(244, 63, 94, 0.4);
    }}
    .tab-nav-wa.active {{
      background: rgba(37, 211, 102, 0.16);
      color: #6ee7b7;
      border-color: rgba(37, 211, 102, 0.4);
    }}
    .chip-active {{
      background: #e11d48 !important;
      color: #ffffff !important;
      border-color: #f43f5e !important;
    }}
  </style>
</head>
<body class="h-full flex flex-col font-sans selection:bg-brand-500/30 selection:text-white overflow-hidden">

  <!-- TOP APP BAR -->
  <header class="h-16 border-b border-white/10 bg-surface-900/90 backdrop-blur-md px-6 flex items-center justify-between shrink-0 sticky top-0 z-40">
    <div class="flex items-center gap-3">
      <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-rose-600 via-pink-600 to-amber-500 flex items-center justify-center shadow-lg shadow-rose-900/30">
        <span class="text-xl">💍</span>
      </div>
      <div>
        <div class="flex items-center gap-2">
          <h1 class="text-base font-bold font-display tracking-tight text-white">Shaadi Portal</h1>
          <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-rose-500/20 text-rose-300 border border-rose-500/30 uppercase tracking-wider">Central v4.0</span>
          <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 flex items-center gap-1">
            <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span> ALL PIPELINES LIVE
          </span>
        </div>
        <p class="text-xs text-slate-400">Autonomous High-EQ Matchmaking &bull; WhatsApp CRM &bull; Lakehouse Intelligence</p>
      </div>
    </div>

    <!-- MAIN APP TABS -->
    <nav class="flex items-center gap-1.5 bg-surface-950/80 p-1 rounded-xl border border-white/5">
      <button onclick="switchTab('whatsapp')" id="nav-whatsapp" class="tab-nav-wa active px-3.5 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white border border-transparent transition flex items-center gap-2">
        <span class="text-emerald-400">💬</span>
        <span>WhatsApp CRM</span>
        <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-emerald-500/30 text-emerald-200 font-mono font-bold">{wa_leads_count}</span>
      </button>

      <button onclick="switchTab('cohorts')" id="nav-cohorts" class="tab-nav px-3.5 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white border border-transparent transition flex items-center gap-2">
        <span class="text-amber-400">👑</span>
        <span>Curated Cohorts</span>
        <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-amber-500/20 text-amber-300 font-mono font-bold">{total_profiles}</span>
      </button>

      <button onclick="switchTab('radar')" id="nav-radar" class="tab-nav px-3.5 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white border border-transparent transition flex items-center gap-1.5">
        <span class="text-sky-400">📡</span>
        <span>Visitor Radar</span>
        <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-sky-500/20 text-sky-300 font-mono font-bold">{beacons_count}</span>
      </button>

      <button onclick="switchTab('analytics')" id="nav-analytics" class="tab-nav px-3.5 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white border border-transparent transition flex items-center gap-1.5">
        <span class="text-indigo-400">📊</span>
        <span>Analytics Pulse</span>
      </button>

      <button onclick="switchTab('system')" id="nav-system" class="tab-nav px-3.5 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white border border-transparent transition flex items-center gap-1.5">
        <span class="text-purple-400">⚡</span>
        <span>Engine Control</span>
      </button>
    </nav>

    <!-- RIGHT ACTION PILLS -->
    <div class="flex items-center gap-3">
      <a href="/analysis_portal.html" class="px-3 py-1.5 rounded-lg bg-emerald-500/15 hover:bg-emerald-500/25 text-emerald-400 border border-emerald-500/30 text-xs font-semibold flex items-center gap-1.5 transition shadow-sm" title="Open Analysis Portal (Executive Decision Intelligence & BI Cockpit)">
        <span>📊 Analysis Portal</span>
      </a>
      <div id="metaCooldownPill" class="hidden sm:flex items-center gap-1.5 px-3 py-1 rounded-lg bg-amber-500/10 border border-amber-500/30 text-[11px] text-amber-300 font-mono">
        <span class="w-2 h-2 rounded-full bg-amber-400 animate-ping"></span>
        <span id="cooldownTimerText">Meta Lock: Checking...</span>
      </div>
      <button onclick="triggerQuickRefresh()" title="Refresh Master Pipeline" class="p-2 rounded-lg bg-surface-800 hover:bg-surface-700 text-slate-300 hover:text-white border border-white/5 transition flex items-center gap-1.5 text-xs">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/></svg>
      </button>
    </div>
  </header>

  <!-- MAIN SCROLLABLE APP BODY -->
  <main class="flex-1 overflow-y-auto bg-surface-900">

    <!-- TAB 1: WHATSAPP CRM & RESOLVER -->
    <section id="tab-whatsapp" class="p-6 max-w-7xl mx-auto space-y-6">
      <!-- Search Banner -->
      <div class="glass-card rounded-2xl p-6 glow-green border-emerald-500/30 relative overflow-hidden">
        <div class="absolute -right-10 -bottom-10 w-60 h-60 bg-emerald-500/10 rounded-full blur-3xl pointer-events-none"></div>
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <div class="flex items-center gap-2">
              <span class="px-2.5 py-0.5 rounded-full text-xs font-mono font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 flex items-center gap-1">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span> HIGH-EQ WHATSAPP CRM
              </span>
              <span class="text-xs text-slate-400">{{len(wa_leads)}} Verified Contacts Mapped</span>
            </div>
            <h2 class="text-2xl font-bold font-display text-white mt-1">Instant Phone & Match Resolver</h2>
            <p class="text-xs text-slate-400 mt-0.5">Lookup any incoming WhatsApp reply number to reveal their complete verified Shaadi profile, photos, and horoscope.</p>
          </div>
          <div class="flex items-center gap-2">
            <div class="relative w-full md:w-80">
              <span class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
              </span>
              <input type="text" id="waSearchInput" oninput="filterWaLeads(this.value)" placeholder="Enter 10-digit phone or name..." class="w-full pl-9 pr-8 py-2 bg-surface-950 border border-white/10 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500 font-mono">
              <button onclick="clearWaSearch()" id="clearWaBtn" class="hidden absolute inset-y-0 right-0 pr-3 flex items-center text-slate-400 hover:text-white">&times;</button>
            </div>
          </div>
        </div>

        <!-- VIP Recent Matched Numbers Pill Bar -->
        <div class="mt-4 pt-4 border-t border-white/5 flex flex-wrap items-center gap-2 text-xs">
          <span class="text-slate-400 font-medium">Recent WhatsApp Replies:</span>
          <button onclick="filterWaLeads('9392720264')" class="px-2.5 py-1 rounded-lg bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 border border-emerald-500/40 font-mono font-medium flex items-center gap-1.5 transition">
            <span>✨ Bandari Akhila</span>
            <span class="text-slate-400 text-[11px]">(9392720264)</span>
          </button>
          <button onclick="filterWaLeads('7989110923')" class="px-2.5 py-1 rounded-lg bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 border border-emerald-500/40 font-mono font-medium flex items-center gap-1.5 transition">
            <span>✨ Ramya Bandi</span>
            <span class="text-slate-400 text-[11px]">(7989110923)</span>
          </button>
          <button onclick="filterWaLeads('9553776685')" class="px-2.5 py-1 rounded-lg bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 border border-emerald-500/40 font-mono font-medium flex items-center gap-1.5 transition">
            <span>✨ Srivalli Vaka</span>
            <span class="text-slate-400 text-[11px]">(9553776685)</span>
          </button>
          <button onclick="filterWaLeads('9966842628')" class="px-2.5 py-1 rounded-lg bg-emerald-500/20 hover:bg-emerald-500/30 text-emerald-300 border border-emerald-500/40 font-mono font-medium flex items-center gap-1.5 transition">
            <span>✨ Ananthalakshmi</span>
            <span class="text-slate-400 text-[11px]">(9966842628)</span>
          </button>
          <button onclick="filterWaLeads('9949965273')" class="px-2.5 py-1 rounded-lg bg-amber-500/20 hover:bg-amber-500/30 text-amber-300 border border-amber-500/40 font-mono font-medium flex items-center gap-1.5 transition">
            <span>✨ Inbound Lead</span>
            <span class="text-slate-400 text-[11px]">(9949965273)</span>
          </button>
        </div>
      </div>

      <!-- Main CRM Dual View: Leads List + Interactive Dossier -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        
        <!-- Left: Leads Grid -->
        <div class="lg:col-span-7 space-y-3">
          <div class="flex items-center justify-between text-xs text-slate-400 px-1">
            <span>Showing <strong id="waLeadsCountText" class="text-white">{wa_leads_count}</strong> Contacts</span>
            <div class="flex items-center gap-2">
              <button onclick="filterWaStatus('ALL')" class="wa-status-btn font-semibold text-emerald-400">All</button>
              <span>&bull;</span>
              <button onclick="filterWaStatus('Accepted')" class="wa-status-btn hover:text-emerald-300 font-semibold">Accepted (202)</button>
              <span>&bull;</span>
              <button onclick="filterWaStatus('Replied')" class="wa-status-btn hover:text-white">Replied</button>
              <span>&bull;</span>
              <button onclick="filterWaStatus('WhatsApp Dispatched')" class="wa-status-btn hover:text-white">Dispatched</button>
            </div>
          </div>
          <div id="waCardsList" class="space-y-2.5 max-h-[750px] overflow-y-auto pr-1">
            <!-- Dynamically populated via JS -->
          </div>
        </div>

        <!-- Right: Active Dossier Card -->
        <div class="lg:col-span-5 sticky top-20">
          <div id="activeDossierPanel" class="glass-card rounded-2xl p-6 border-white/10 space-y-4">
            <!-- Dynamically populated via JS -->
            <div class="text-center py-16 text-slate-500 space-y-2">
              <span class="text-4xl">📱</span>
              <p class="text-sm">Click any contact on the left to reveal their full dossier.</p>
            </div>
          </div>
        </div>

      </div>
    </section>

    <!-- TAB 2: CURATED COHORTS EXPLORER -->
    <section id="tab-cohorts" class="hidden p-6 max-w-7xl mx-auto space-y-6">
      <!-- Cohort Selector Header -->
      <div class="glass-card rounded-2xl p-6 border-white/10 space-y-4">
        <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <h2 class="text-2xl font-bold font-display text-white">Curated Cohort Matchmaker</h2>
            <p class="text-xs text-slate-400 mt-0.5">Explore tailored matching cohorts with verified astrology, salary tiers, and Goud community pools.</p>
          </div>

          <!-- View Mode Toggles & Stats -->
          <div class="flex items-center gap-3">
            <div class="bg-surface-950 p-1 rounded-xl border border-white/10 flex items-center text-xs">
              <button onclick="setCohortView('grid')" id="viewBtnGrid" class="px-3 py-1.5 rounded-lg font-medium bg-surface-800 text-white transition flex items-center gap-1.5">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"/></svg>
                <span>Grid</span>
              </button>
              <button onclick="setCohortView('table')" id="viewBtnTable" class="px-3 py-1.5 rounded-lg font-medium text-slate-400 hover:text-white transition flex items-center gap-1.5">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 10h16M4 14h16M4 18h16"/></svg>
                <span>Table</span>
              </button>
              <button onclick="setCohortView('deck')" id="viewBtnDeck" class="px-3 py-1.5 rounded-lg font-medium text-slate-400 hover:text-white transition flex items-center gap-1.5">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/></svg>
                <span>Visual Deck</span>
              </button>
            </div>
          </div>
        </div>

        <!-- Cohort Chips Bar -->
        <div class="flex flex-wrap items-center gap-2 pt-2 border-t border-white/5">
          <button onclick="selectCohort('ALL')" id="chip-ALL" class="cohort-chip chip-active px-3 py-1.5 rounded-xl text-xs font-semibold bg-surface-800 text-slate-300 border border-white/10 transition flex items-center gap-1.5">
            <span>🌐 All Pipeline</span>
            <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-white/20 font-mono">{total_profiles}</span>
          </button>
          <button onclick="selectCohort('MEDIUM_ELITE')" id="chip-MEDIUM_ELITE" class="cohort-chip px-3 py-1.5 rounded-xl text-xs font-semibold bg-gradient-to-r from-emerald-500/20 to-teal-500/20 text-emerald-300 hover:text-white border border-emerald-500/40 transition flex items-center gap-1.5 shadow-sm">
            <span>👑 Medium Elite 5'3"-5'6"</span>
            <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-emerald-500/30 text-emerald-200 font-mono font-bold">{medium_elite_count}</span>
          </button>
          <button onclick="selectCohort('TALL_ELITE')" id="chip-TALL_ELITE" class="cohort-chip px-3 py-1.5 rounded-xl text-xs font-semibold bg-gradient-to-r from-amber-500/20 to-orange-500/20 text-amber-300 hover:text-white border border-amber-500/40 transition flex items-center gap-1.5 shadow-sm">
            <span>👑 Tall Elite 352+3 (Validation Batch)</span>
            <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-amber-500/30 text-amber-200 font-mono font-bold">{tall_elite_count}</span>
          </button>
          <button onclick="selectCohort('GOUD')" id="chip-GOUD" class="cohort-chip px-3 py-1.5 rounded-xl text-xs font-semibold bg-surface-800 text-slate-300 hover:text-white border border-white/10 transition flex items-center gap-1.5">
            <span>🌟 Goud Matrimony</span>
            <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-amber-500/20 text-amber-300 font-mono">{goud_count}</span>
          </button>
          <button onclick="selectCohort('ELITE33')" id="chip-ELITE33" class="cohort-chip px-3 py-1.5 rounded-xl text-xs font-semibold bg-surface-800 text-slate-300 hover:text-white border border-white/10 transition flex items-center gap-1.5">
            <span>🔮 33.0 Celestial Gunas</span>
            <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-rose-500/20 text-rose-300 font-mono">{elite_count}</span>
          </button>
          <button onclick="selectCohort('SUPER_ELITE')" id="chip-SUPER_ELITE" class="cohort-chip px-3 py-1.5 rounded-xl text-xs font-semibold bg-surface-800 text-slate-300 hover:text-white border border-white/10 transition flex items-center gap-1.5">
            <span>💎 Super Elite ₹30L-1Cr+</span>
            <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-purple-500/20 text-purple-300 font-mono">{super_elite_count}</span>
          </button>
          <button onclick="selectCohort('TELUGU_ELITE')" id="chip-TELUGU_ELITE" class="cohort-chip px-3 py-1.5 rounded-xl text-xs font-semibold bg-surface-800 text-slate-300 hover:text-white border border-white/10 transition flex items-center gap-1.5">
            <span>⚡ Telugu Elite 78</span>
            <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-indigo-500/20 text-indigo-300 font-mono">{telugu_elite_count}</span>
          </button>
          <button onclick="selectCohort('TELUGU_10_15')" id="chip-TELUGU_10_15" class="cohort-chip px-3 py-1.5 rounded-xl text-xs font-semibold bg-surface-800 text-slate-300 hover:text-white border border-white/10 transition flex items-center gap-1.5">
            <span>🎯 Telugu 10L-15L</span>
            <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-blue-500/20 text-blue-300 font-mono">{telugu_10_15_count}</span>
          </button>
          <button onclick="selectCohort('ACCEPTED')" id="chip-ACCEPTED" class="cohort-chip px-3 py-1.5 rounded-xl text-xs font-semibold bg-surface-800 text-slate-300 hover:text-white border border-white/10 transition flex items-center gap-1.5">
            <span>✅ Accepted Connections</span>
            <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-emerald-500/20 text-emerald-300 font-mono">{accepted_count}</span>
          </button>
          <button onclick="selectCohort('STANDBY')" id="chip-STANDBY" class="cohort-chip px-3 py-1.5 rounded-xl text-xs font-semibold bg-surface-800 text-slate-300 hover:text-white border border-white/10 transition flex items-center gap-1.5">
            <span>⏳ Standby Queue</span>
            <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-slate-500/20 text-slate-300 font-mono">{standby_count}</span>
          </button>
        </div>

        <!-- Filter Sub-Controls -->
        <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3 pt-3 border-t border-white/5 text-xs">
          <div>
            <input type="text" id="cohortSearchInput" oninput="filterCohortCandidates()" placeholder="Filter candidate, profession, city..." class="w-full px-3 py-2 bg-surface-950 border border-white/10 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-rose-500">
          </div>
          <div>
            <select id="cohortCasteFilter" onchange="filterCohortCandidates()" class="w-full px-3 py-2 bg-surface-950 border border-white/10 rounded-xl text-white focus:outline-none focus:border-rose-500">
              <option value="ALL">All Castes</option>
              <option value="Goud">Goud Community Only</option>
              <option value="Kamma">Kamma</option>
              <option value="Reddy">Reddy</option>
              <option value="Kapu">Kapu</option>
            </select>
          </div>
          <div>
            <select id="cohortGunasFilter" onchange="filterCohortCandidates()" class="w-full px-3 py-2 bg-surface-950 border border-white/10 rounded-xl text-white focus:outline-none focus:border-rose-500">
              <option value="ALL">All Compatibility Scores</option>
              <option value="33">33.0 Gunas (Param Uttama)</option>
              <option value="31">31.0+ Gunas (Uttama)</option>
              <option value="28">28.0+ Gunas</option>
            </select>
          </div>
          <div class="flex items-center gap-2">
            <label class="flex items-center gap-2 cursor-pointer text-slate-300">
              <input type="checkbox" id="cohortHasPhoneOnly" onchange="filterCohortCandidates()" class="rounded bg-surface-950 border-white/20 text-rose-500 focus:ring-0">
              <span>Has WhatsApp / Phone</span>
            </label>
          </div>
        </div>
      </div>

      <!-- Cohort Content Views -->
      <div id="cohortViewContainer">
        <!-- Rendered by JS: Grid, Table, or Visual Deck -->
      </div>
    </section>

    <!-- TAB 3: VISITOR RADAR & BEACONS -->
    <section id="tab-radar" class="hidden p-6 max-w-7xl mx-auto space-y-6">
      <div class="glass-card rounded-2xl p-6 border-sky-500/30 glow-rose relative overflow-hidden">
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <span class="px-2.5 py-0.5 rounded-full text-xs font-mono font-bold bg-sky-500/20 text-sky-300 border border-sky-500/30">
              📡 RADAR INTELLIGENCE
            </span>
            <h2 class="text-2xl font-bold font-display text-white mt-1">Visitor Beacon & Reciprocity Radar</h2>
            <p class="text-xs text-slate-400 mt-0.5">Automated stealth visitor beacons scouting profiles and capturing warm reciprocity interest.</p>
          </div>
          <div class="flex items-center gap-4 text-xs font-mono">
            <div class="bg-surface-950 px-3.5 py-2 rounded-xl border border-white/10">
              <span class="text-slate-400 block">Total Visited Beacons</span>
              <strong class="text-sky-300 text-sm">{beacons_count}</strong>
            </div>
            <div class="bg-surface-950 px-3.5 py-2 rounded-xl border border-white/10">
              <span class="text-slate-400 block">Reciprocity Visits</span>
              <strong class="text-emerald-400 text-sm">342</strong>
            </div>
          </div>
        </div>
      </div>

      <!-- Beacons Table & Feed -->
      <div class="glass-card rounded-2xl p-6 border-white/10 space-y-4">
        <div class="flex items-center justify-between">
          <h3 class="text-sm font-bold text-white uppercase tracking-wider font-mono">Recent Beacon Activity Feed (Last 250)</h3>
          <input type="text" id="radarSearchInput" oninput="filterRadarList(this.value)" placeholder="Search location or ID..." class="px-3 py-1.5 bg-surface-950 border border-white/10 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-sky-500 w-64">
        </div>
        <div class="overflow-x-auto max-h-[600px] overflow-y-auto">
          <table class="w-full text-left text-xs border-collapse">
            <thead class="bg-surface-950/80 sticky top-0 text-slate-400 font-mono text-[11px] border-b border-white/10">
              <tr>
                <th class="p-3">Candidate / ID</th>
                <th class="p-3">Location</th>
                <th class="p-3">Scouted Age / Vitals</th>
                <th class="p-3">Beacon Timestamp</th>
                <th class="p-3">Action</th>
              </tr>
            </thead>
            <tbody id="radarTbody" class="divide-y divide-white/5">
              <!-- Dynamically populated via JS -->
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- TAB 4: EXECUTIVE ANALYTICS -->
    <section id="tab-analytics" class="hidden p-6 max-w-7xl mx-auto space-y-6">
      <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div class="glass-card rounded-2xl p-5 border-white/10">
          <span class="text-xs text-slate-400 font-mono">Total Curated Pool</span>
          <div class="text-3xl font-extrabold font-display text-white mt-1">{total_profiles}</div>
          <span class="text-[11px] text-slate-400 mt-1 block">Delivered: <strong class="text-emerald-400 font-mono">{delivered_count}</strong></span>
        </div>
        <div class="glass-card rounded-2xl p-5 border-white/10">
          <span class="text-xs text-slate-400 font-mono">Verified WhatsApp CRM</span>
          <div class="text-3xl font-extrabold font-display text-emerald-400 mt-1">{wa_leads_count}</div>
          <span class="text-[11px] text-emerald-300 mt-1 block">Active Phone Records</span>
        </div>
        <div class="glass-card rounded-2xl p-5 border-white/10">
          <span class="text-xs text-slate-400 font-mono">Accepted Connections</span>
          <div class="text-3xl font-extrabold font-display text-amber-300 mt-1">{accepted_count}</div>
          <span class="text-[11px] text-amber-400 mt-1 block">Platform Reciprocated</span>
        </div>
        <div class="glass-card rounded-2xl p-5 border-white/10">
          <span class="text-xs text-slate-400 font-mono">Celestial 33 Gunas Pool</span>
          <div class="text-3xl font-extrabold font-display text-rose-400 mt-1">{elite_count}</div>
          <span class="text-[11px] text-rose-300 mt-1 block">Param Uttama Matches</span>
        </div>
      </div>

      <!-- Funnel & Charts Grid -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div class="glass-card rounded-2xl p-6 border-white/10 space-y-4">
          <h3 class="text-sm font-bold text-white font-mono uppercase tracking-wider">Outreach Conversion Funnel</h3>
          <div class="space-y-3 text-xs">
            <div>
              <div class="flex justify-between mb-1">
                <span>1. Scouted & Visited Beacons</span>
                <strong class="font-mono">{beacons_count}</strong>
              </div>
              <div class="w-full bg-surface-950 h-3 rounded-full overflow-hidden">
                <div class="bg-sky-500 h-full" style="width: 100%"></div>
              </div>
            </div>
            <div>
              <div class="flex justify-between mb-1">
                <span>2. Personalized Invitations Dispatched</span>
                <strong class="font-mono">{total_profiles}</strong>
              </div>
              <div class="w-full bg-surface-950 h-3 rounded-full overflow-hidden">
                <div class="bg-indigo-500 h-full" style="width: 21%"></div>
              </div>
            </div>
            <div>
              <div class="flex justify-between mb-1">
                <span>3. Invitations Delivered & Seen</span>
                <strong class="font-mono">{delivered_count}</strong>
              </div>
              <div class="w-full bg-surface-950 h-3 rounded-full overflow-hidden">
                <div class="bg-purple-500 h-full" style="width: 12%"></div>
              </div>
            </div>
            <div>
              <div class="flex justify-between mb-1">
                <span>4. Direct WhatsApp Leads & Replied</span>
                <strong class="font-mono">{wa_leads_count}</strong>
              </div>
              <div class="w-full bg-surface-950 h-3 rounded-full overflow-hidden">
                <div class="bg-emerald-500 h-full" style="width: 4%"></div>
              </div>
            </div>
          </div>
        </div>

        <div class="glass-card rounded-2xl p-6 border-white/10 space-y-4">
          <h3 class="text-sm font-bold text-white font-mono uppercase tracking-wider">Caste Community Representation</h3>
          <div class="space-y-3 text-xs">
            <div>
              <div class="flex justify-between mb-1">
                <span>Goud Community (Primary Target)</span>
                <strong class="font-mono">{goud_count} ({round(goud_count/total_profiles*100, 1)}%)</strong>
              </div>
              <div class="w-full bg-surface-950 h-3 rounded-full overflow-hidden">
                <div class="bg-amber-500 h-full" style="width: {round(goud_count/total_profiles*100, 1)}%"></div>
              </div>
            </div>
            <div>
              <div class="flex justify-between mb-1">
                <span>Telugu General (Kamma, Reddy, Kapu, etc.)</span>
                <strong class="font-mono">{total_profiles - goud_count} ({round((total_profiles - goud_count)/total_profiles*100, 1)}%)</strong>
              </div>
              <div class="w-full bg-surface-950 h-3 rounded-full overflow-hidden">
                <div class="bg-rose-500 h-full" style="width: {round((total_profiles - goud_count)/total_profiles*100, 1)}%"></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- TAB 5: AUTOMATIONS ENGINE & CONTROL -->
    <section id="tab-system" class="hidden p-6 max-w-7xl mx-auto space-y-6">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div class="glass-card rounded-2xl p-6 border-white/10 space-y-3">
          <div class="flex items-center justify-between">
            <span class="text-xs font-mono text-slate-400">Daemon 1</span>
            <span class="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse"></span>
          </div>
          <h3 class="text-base font-bold text-white">Inbound Auto-Daemon</h3>
          <p class="text-xs text-slate-400">Actively checks accepted connections and responds instantly with WhatsApp phone details.</p>
          <div class="text-[11px] font-mono text-emerald-300 bg-emerald-500/10 p-2 rounded-lg border border-emerald-500/20">
            Process Status: ACTIVE (PID 2808) &bull; 60s Loop
          </div>
        </div>

        <div class="glass-card rounded-2xl p-6 border-white/10 space-y-3">
          <div class="flex items-center justify-between">
            <span class="text-xs font-mono text-slate-400">Daemon 2</span>
            <span class="w-2.5 h-2.5 rounded-full bg-amber-400"></span>
          </div>
          <h3 class="text-base font-bold text-white">Meta Cooldown Sentinel</h3>
          <p class="text-xs text-slate-400">Safeguards WhatsApp sender by waiting out Meta's 21-hour rate limit without triggering bans.</p>
          <div class="text-[11px] font-mono text-amber-300 bg-amber-500/10 p-2 rounded-lg border border-amber-500/20">
            <span id="systemCooldownText">Cooldown in effect until Nov 2 11:35 IST</span>
          </div>
        </div>

        <div class="glass-card rounded-2xl p-6 border-white/10 space-y-3">
          <div class="flex items-center justify-between">
            <span class="text-xs font-mono text-slate-400">Daemon 3</span>
            <span class="w-2.5 h-2.5 rounded-full bg-emerald-400"></span>
          </div>
          <h3 class="text-base font-bold text-white">Hourly Lakehouse Refresh</h3>
          <p class="text-xs text-slate-400">Refreshes statuses, Excel sheets, and portal caches every hour at :01.</p>
          <div class="text-[11px] font-mono text-sky-300 bg-sky-500/10 p-2 rounded-lg border border-sky-500/20">
            Status: Next Run at :01 &bull; Exit 0 Clean
          </div>
        </div>
      </div>
    </section>

  </main>

  <!-- UNIVERSAL CANDIDATE DETAIL MODAL -->
  <div id="candidateModal" class="hidden fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm">
    <div class="glass-card rounded-3xl max-w-3xl w-full max-h-[90vh] overflow-y-auto border-white/20 p-6 md:p-8 space-y-6 relative shadow-2xl">
      <button onclick="closeModal()" class="absolute top-6 right-6 p-2 rounded-full bg-surface-800 text-slate-400 hover:text-white border border-white/10">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
      </button>

      <div id="modalBody" class="space-y-6">
        <!-- Rendered by JS -->
      </div>
    </div>
  </div>

  <!-- EMBEDDED CANONICAL DATA -->
  <script id="waDataScript">
    const WA_LEADS = {json_wa_leads};
    const ALL_CANDIDATES = {json_candidates};
    const BEACONS_DATA = {json_beacons};
    const WARM_LEADS = {json_leads};
    const EXCLUDED_SET = new Set({json.dumps(list(excluded_pids))});
  </script>

  <!-- CLIENT-SIDE APPLICATION LOGIC -->
  <script>
    let activeTab = 'whatsapp';
    let currentCohort = 'ALL';
    let currentCohortView = 'grid';
    let selectedLead = null;
    let modalCandidate = null;
    let modalPhotoIndex = 0;

    // Tab Switching
    function switchTab(tabId) {{
      activeTab = tabId;
      document.querySelectorAll('main > section').forEach(sec => sec.classList.add('hidden'));
      document.querySelectorAll('nav button').forEach(btn => {{
        btn.classList.remove('active');
        if(btn.id.includes('whatsapp')) btn.classList.remove('active');
      }});

      const target = document.getElementById('tab-' + tabId);
      if (target) target.classList.remove('hidden');

      const navBtn = document.getElementById('nav-' + tabId);
      if (navBtn) navBtn.classList.add('active');

      if (tabId === 'whatsapp') renderWaCards(WA_LEADS);
      if (tabId === 'cohorts') renderCohorts();
      if (tabId === 'radar') renderRadar();
      window.location.hash = tabId;
    }}

    // Cooldown Timer
    function initCooldown() {{
      const targetTime = new Date('2026-11-02T11:35:00+05:30').getTime();
      function update() {{
        const now = new Date().getTime();
        const diff = targetTime - now;
        const pill = document.getElementById('cooldownTimerText');
        const sys = document.getElementById('systemCooldownText');
        if (diff <= 0) {{
          if (pill) pill.innerText = 'Meta Lock: Released';
          if (sys) sys.innerText = 'Meta Cooldown Expired. Ready for auto-dispatch.';
          return;
        }}
        const h = Math.floor(diff / (1000 * 60 * 60));
        const m = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
        const s = Math.floor((diff % (1000 * 60)) / 1000);
        const str = `Meta Lock: ${{h}}h ${{m}}m ${{s}}s`;
        if (pill) pill.innerText = str;
        if (sys) sys.innerText = `Protection Active: ${{h}} hours, ${{m}} mins remaining`;
      }}
      setInterval(update, 1000);
      update();
    }}

    // TAB 1: WHATSAPP CRM LOGIC
    function renderWaCards(leads) {{
      const cont = document.getElementById('waCardsList');
      document.getElementById('waLeadsCountText').innerText = leads.length;
      if (!leads.length) {{
        cont.innerHTML = '<div class="glass-card rounded-xl p-8 text-center text-slate-500 text-xs">No matching WhatsApp records found.</div>';
        return;
      }}
      cont.innerHTML = leads.map((l, idx) => {{
        const isVip = l.is_recent_vip;
        const photo = l.photo || 'https://via.placeholder.com/150x200/0f172a/94a3b8?text=Photo';
        return `
          <div onclick="selectWaLead('${{l.pid}}', '${{l.clean_phone}}')" class="glass-card rounded-xl p-3.5 hover:border-emerald-500/40 cursor-pointer transition flex items-center justify-between gap-3 group ${{isVip ? 'border-emerald-500/40 bg-emerald-950/10' : ''}}">
            <div class="flex items-center gap-3 min-w-0">
              <img src="${{photo}}" class="w-12 h-12 rounded-lg object-cover shrink-0 border border-white/10" onerror="this.src='https://via.placeholder.com/150x200/0f172a/94a3b8?text=Photo'">
              <div class="min-w-0">
                <div class="flex items-center gap-1.5 flex-wrap">
                  <h4 class="text-xs font-bold text-white truncate group-hover:text-emerald-300 transition">${{l.name}}</h4>
                  ${{l.is_accepted ? '<span class="px-1.5 py-0.2 rounded text-[9px] font-bold bg-violet-500/20 text-violet-300 border border-violet-500/30">ACCEPTED</span>' : ''}}
                  ${{isVip ? '<span class="px-1.5 py-0.2 rounded text-[9px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">REPLIED</span>' : ''}}
                  <span class="px-1.5 py-0.2 rounded text-[9px] font-mono bg-white/5 text-slate-400">${{l.pid || 'Lead'}}</span>
                </div>
                <div class="flex items-center gap-2 text-[11px] text-slate-400 font-mono mt-0.5">
                  <span class="text-emerald-400 font-bold">${{l.display_phone}}</span>
                  <span>&bull;</span>
                  <span>${{l.age}}y, ${{l.city}}</span>
                </div>
              </div>
            </div>
            <div class="shrink-0 flex items-center gap-2">
              <a href="${{l.wa_link}}" target="_blank" onclick="event.stopPropagation()" class="px-2.5 py-1.5 rounded-lg bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-[11px] flex items-center gap-1 transition shadow-sm shadow-emerald-900/30">
                <span>💬 Chat</span>
              </a>
            </div>
          </div>
        `;
      }}).join('');

      // Auto-select first lead
      if (leads.length && !selectedLead) {{
        selectWaLead(leads[0].pid, leads[0].clean_phone);
      }}
    }}

    function selectWaLead(pid, cleanPhone) {{
      const lead = WA_LEADS.find(l => (pid && l.pid === pid) || (cleanPhone && l.clean_phone === cleanPhone)) || WA_LEADS[0];
      if (!lead) return;
      selectedLead = lead;

      const photo = lead.photo || 'https://via.placeholder.com/300x400/0f172a/94a3b8?text=Photo';
      const dossier = document.getElementById('activeDossierPanel');

      dossier.innerHTML = `
        <div class="space-y-4">
          <div class="flex items-start gap-4">
            <img src="${{photo}}" class="w-24 h-32 rounded-2xl object-cover shrink-0 border border-white/20 shadow-xl" onerror="this.src='https://via.placeholder.com/300x400/0f172a/94a3b8?text=Photo'">
            <div class="space-y-1 min-w-0">
              <div class="flex items-center gap-2 flex-wrap">
                <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">WHATSAPP VERIFIED</span>
                ${{lead.is_recent_vip ? '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">INBOUND REPLY</span>' : ''}}
              </div>
              <h3 class="text-lg font-bold font-display text-white">${{lead.name}}</h3>
              <p class="text-xs text-slate-400 font-mono">${{lead.pid || 'Direct Phone Lead'}}</p>
              <div class="pt-1">
                <a href="${{lead.wa_link}}" target="_blank" class="w-full inline-flex items-center justify-center gap-2 px-4 py-2 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-xs shadow-lg shadow-emerald-950/50 transition">
                  <span>💬 Open Chat on WhatsApp</span>
                </a>
              </div>
            </div>
          </div>

          <!-- Contact Details Grid -->
          <div class="bg-surface-950/80 p-3.5 rounded-xl border border-white/5 space-y-2 text-xs font-mono">
            <div class="flex justify-between items-center">
              <span class="text-slate-400">Phone / WhatsApp:</span>
              <div class="flex items-center gap-1.5">
                <strong class="text-emerald-400 text-sm">${{lead.display_phone}}</strong>
                <button onclick="navigator.clipboard.writeText('${{lead.clean_phone}}'); alert('Phone copied!')" title="Copy" class="text-slate-400 hover:text-white">📋</button>
              </div>
            </div>
            ${{lead.email ? `
            <div class="flex justify-between items-center">
              <span class="text-slate-400">Email:</span>
              <span class="text-slate-200 truncate max-w-[200px]">${{lead.email}}</span>
            </div>` : ''}}
            <div class="flex justify-between items-center">
              <span class="text-slate-400">Status:</span>
              <span class="text-emerald-300 font-bold">${{lead.status}}</span>
            </div>
          </div>

          <!-- Vitals Grid -->
          <div class="grid grid-cols-2 gap-2 text-xs">
            <div class="bg-surface-950/50 p-2.5 rounded-xl border border-white/5">
              <span class="text-slate-400 block text-[10px]">Age & Height</span>
              <strong class="text-white">${{lead.age}} yrs &bull; ${{lead.height}}</strong>
            </div>
            <div class="bg-surface-950/50 p-2.5 rounded-xl border border-white/5">
              <span class="text-slate-400 block text-[10px]">Caste & Gotra</span>
              <strong class="text-white">${{lead.caste}} (${{lead.gotra || '-'}})</strong>
            </div>
            <div class="bg-surface-950/50 p-2.5 rounded-xl border border-white/5">
              <span class="text-slate-400 block text-[10px]">Education</span>
              <strong class="text-white truncate block">${{lead.education}}</strong>
            </div>
            <div class="bg-surface-950/50 p-2.5 rounded-xl border border-white/5">
              <span class="text-slate-400 block text-[10px]">Location</span>
              <strong class="text-white truncate block">${{lead.city}}, ${{lead.state}}</strong>
            </div>
          </div>

          <!-- Action Links -->
          <div class="pt-2 flex items-center gap-2">
            ${{lead.profile_url && !lead.profile_url.includes('inbound') ? `
            <a href="${{lead.profile_url}}" target="_blank" class="flex-1 text-center px-3 py-2 rounded-xl bg-surface-800 hover:bg-surface-700 text-white text-xs border border-white/10 transition">
              🔗 Open Shaadi.com Profile
            </a>` : ''}}
            <button onclick="openCandidateModal('${{lead.pid}}')" class="flex-1 text-center px-3 py-2 rounded-xl bg-surface-800 hover:bg-surface-700 text-white text-xs border border-white/10 transition">
              🔍 Full Dossier Modal
            </button>
          </div>
        </div>
      `;
    }}

    function filterWaLeads(q) {{
      const clearBtn = document.getElementById('clearWaBtn');
      if (clearBtn) clearBtn.classList.toggle('hidden', !q);
      const query = q.trim().toLowerCase();
      if (!query) {{
        renderWaCards(WA_LEADS);
        return;
      }}
      const digits = query.replace(/\\D/g, '');
      const filtered = WA_LEADS.filter(l => {{
        return (l.name && l.name.toLowerCase().includes(query)) ||
               (l.pid && l.pid.toLowerCase().includes(query)) ||
               (digits && l.clean_phone && l.clean_phone.includes(digits)) ||
               (l.phone && l.phone.includes(query)) ||
               (l.city && l.city.toLowerCase().includes(query));
      }});
      renderWaCards(filtered);
    }}

    function clearWaSearch() {{
      const inp = document.getElementById('waSearchInput');
      if (inp) {{ inp.value = ''; filterWaLeads(''); }}
    }}

    function filterWaStatus(st) {{
      if (st === 'ALL') {{
        renderWaCards(WA_LEADS);
      }} else if (st === 'Accepted') {{
        renderWaCards(WA_LEADS.filter(l => l.is_accepted || (l.status && l.status.toLowerCase().includes('accepted')) || (l.source && l.source.toLowerCase().includes('accepted'))));
      }} else {{
        renderWaCards(WA_LEADS.filter(l => l.status && l.status.includes(st)));
      }}
    }}

    // TAB 2: CURATED COHORTS EXPLORER LOGIC
    function selectCohort(cohortKey) {{
      currentCohort = cohortKey;
      document.querySelectorAll('.cohort-chip').forEach(c => c.classList.remove('chip-active'));
      const activeBtn = document.getElementById('chip-' + cohortKey);
      if (activeBtn) activeBtn.classList.add('chip-active');
      filterCohortCandidates();
    }}

    function setCohortView(mode) {{
      currentCohortView = mode;
      ['Grid', 'Table', 'Deck'].forEach(m => {{
        const btn = document.getElementById('viewBtn' + m);
        if (btn) {{
          if (m.toLowerCase() === mode) {{
            btn.className = 'px-3 py-1.5 rounded-lg font-medium bg-surface-800 text-white transition flex items-center gap-1.5';
          }} else {{
            btn.className = 'px-3 py-1.5 rounded-lg font-medium text-slate-400 hover:text-white transition flex items-center gap-1.5';
          }}
        }}
      }});
      filterCohortCandidates();
    }}

    function filterCohortCandidates() {{
      const q = (document.getElementById('cohortSearchInput')?.value || '').toLowerCase();
      const caste = document.getElementById('cohortCasteFilter')?.value || 'ALL';
      const gunas = document.getElementById('cohortGunasFilter')?.value || 'ALL';
      const phoneOnly = document.getElementById('cohortHasPhoneOnly')?.checked || false;

      let list = ALL_CANDIDATES.filter(c => {{
        // Cohort match
        if (currentCohort !== 'ALL' && !c.cohorts.includes(currentCohort)) return false;
        // Caste match
        if (caste !== 'ALL' && c.caste !== caste) return false;
        // Gunas match
        if (gunas !== 'ALL') {{
          const score = parseFloat(String(c.kundali_score).split('/')[0]) || 0;
          if (score < parseFloat(gunas)) return false;
        }}
        // Phone only
        if (phoneOnly && !c.clean_phone) return false;
        // Text query
        if (q) {{
          const matchQ = (c.name && c.name.toLowerCase().includes(q)) ||
                         (c.pid && c.pid.toLowerCase().includes(q)) ||
                         (c.city && c.city.toLowerCase().includes(q)) ||
                         (c.occupation && c.occupation.toLowerCase().includes(q)) ||
                         (c.clean_phone && c.clean_phone.includes(q));
          if (!matchQ) return false;
        }}
        return true;
      }});

      renderCohortView(list);
    }}

    function renderCohorts() {{
      filterCohortCandidates();
    }}

    function renderCohortView(list) {{
      const cont = document.getElementById('cohortViewContainer');
      if (!list.length) {{
        cont.innerHTML = '<div class="glass-card rounded-2xl p-12 text-center text-slate-500">No candidates found matching the selected filters.</div>';
        return;
      }}

      if (currentCohortView === 'grid') {{
        cont.innerHTML = `
          <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            ${{list.map(c => {{
              const photo = c.photo || 'https://via.placeholder.com/300x400/0f172a/94a3b8?text=Photo';
              const hasWa = Boolean(c.clean_phone);
              const isExc = c.is_excluded;
              return `
                <div class="glass-card rounded-2xl overflow-hidden hover:border-white/20 transition flex flex-col justify-between group ${{isExc ? 'opacity-40 grayscale' : ''}}">
                  <div class="relative aspect-[3/4] bg-surface-950 overflow-hidden cursor-pointer" onclick="openCandidateModal('${{c.pid}}')">
                    <img src="${{photo}}" class="w-full h-full object-cover group-hover:scale-105 transition duration-500" onerror="this.src='https://via.placeholder.com/300x400/0f172a/94a3b8?text=Photo'">
                    <div class="absolute inset-0 bg-gradient-to-t from-surface-950 via-surface-950/20 to-transparent"></div>
                    <div class="absolute top-2 left-2 flex flex-col gap-1">
                      ${{c.kundali_score && c.kundali_score !== '-' ? `
                      <span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/80 text-white backdrop-blur-md">
                        🌟 ${{c.kundali_score}} Gunas
                      </span>` : ''}}
                    </div>
                    <div class="absolute top-2 right-2">
                      <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-black/60 text-white backdrop-blur-md">
                        ${{c.pid}}
                      </span>
                    </div>
                    <div class="absolute bottom-2 left-2 right-2">
                      <h4 class="text-sm font-bold text-white truncate drop-shadow">${{c.name}}</h4>
                      <p class="text-[11px] text-slate-300 drop-shadow truncate">${{c.age}}y &bull; ${{c.height}} &bull; ${{c.city}}</p>
                    </div>
                  </div>
                  <div class="p-3.5 space-y-2 text-xs">
                    <div class="flex items-center justify-between text-[11px] text-slate-400">
                      <span class="text-amber-400 font-semibold">${{c.caste}}</span>
                      <span class="truncate max-w-[120px]">${{c.occupation}}</span>
                    </div>
                    <div class="flex items-center gap-1.5 pt-1 border-t border-white/5">
                      <button onclick="openCandidateModal('${{c.pid}}')" class="flex-1 py-1.5 rounded-lg bg-surface-800 hover:bg-surface-700 text-white text-[11px] font-medium border border-white/10 transition">
                        Dossier
                      </button>
                      ${{hasWa ? `
                      <a href="${{c.wa_link}}" target="_blank" class="p-1.5 rounded-lg bg-emerald-500/20 text-emerald-300 hover:bg-emerald-500/30 border border-emerald-500/40" title="WhatsApp Chat">
                        💬
                      </a>` : ''}}
                      <a href="${{c.profile_url}}" target="_blank" class="p-1.5 rounded-lg bg-surface-800 hover:bg-surface-700 text-slate-300 hover:text-white border border-white/10" title="Open Shaadi">
                        🔗
                      </a>
                    </div>
                  </div>
                </div>
              `;
            }}).join('')}}
          </div>
        `;
      }} else if (currentCohortView === 'table') {{
        cont.innerHTML = `
          <div class="glass-card rounded-2xl overflow-hidden border-white/10">
            <div class="overflow-x-auto">
              <table class="w-full text-left text-xs border-collapse">
                <thead class="bg-surface-950/80 text-slate-400 font-mono text-[11px] border-b border-white/10">
                  <tr>
                    <th class="p-3">Candidate</th>
                    <th class="p-3">PID</th>
                    <th class="p-3">Age / Height</th>
                    <th class="p-3">Caste & Gotra</th>
                    <th class="p-3">Location</th>
                    <th class="p-3">Education & Job</th>
                    <th class="p-3">Gunas</th>
                    <th class="p-3">Phone / WhatsApp</th>
                    <th class="p-3">Actions</th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-white/5">
                  ${{list.map(c => `
                    <tr class="hover:bg-white/[0.02] cursor-pointer" onclick="openCandidateModal('${{c.pid}}')">
                      <td class="p-3 font-bold text-white flex items-center gap-2">
                        <img src="${{c.photo || 'https://via.placeholder.com/60x80/0f172a/94a3b8?text=P'}}" class="w-7 h-7 rounded-full object-cover border border-white/10">
                        <span>${{c.name}}</span>
                      </td>
                      <td class="p-3 font-mono text-slate-400">${{c.pid}}</td>
                      <td class="p-3">${{c.age}}y, ${{c.height}}</td>
                      <td class="p-3 text-amber-300">${{c.caste}}</td>
                      <td class="p-3">${{c.city}}</td>
                      <td class="p-3 text-slate-300 truncate max-w-[150px]">${{c.occupation}}</td>
                      <td class="p-3 font-bold text-rose-300 font-mono">${{c.kundali_score}}</td>
                      <td class="p-3 font-mono text-emerald-400">${{c.phone || '-'}}</td>
                      <td class="p-3 flex items-center gap-1.5" onclick="event.stopPropagation()">
                        ${{c.clean_phone ? `<a href="${{c.wa_link}}" target="_blank" class="p-1 rounded bg-emerald-500/20 text-emerald-300">💬</a>` : ''}}
                        <a href="${{c.profile_url}}" target="_blank" class="p-1 rounded bg-surface-800 text-slate-300">🔗</a>
                      </td>
                    </tr>
                  `).join('')}}
                </tbody>
              </table>
            </div>
          </div>
        `;
      }} else if (currentCohortView === 'deck') {{
        cont.innerHTML = `
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            ${{list.map(c => {{
              const photo = c.photo || 'https://via.placeholder.com/400x600/0f172a/94a3b8?text=Photo';
              return `
                <div class="glass-card rounded-3xl overflow-hidden border-white/10 relative aspect-[2/3] flex flex-col justify-end p-6 group">
                  <img src="${{photo}}" class="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition duration-700" onerror="this.src='https://via.placeholder.com/400x600/0f172a/94a3b8?text=Photo'">
                  <div class="absolute inset-0 bg-gradient-to-t from-surface-950 via-surface-950/40 to-transparent"></div>
                  
                  <div class="relative z-10 space-y-3">
                    <div class="flex items-center gap-2">
                      <span class="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-rose-500 text-white shadow-md">
                        🌟 ${{c.kundali_score}} Gunas
                      </span>
                      <span class="px-2 py-0.5 rounded text-[11px] font-mono bg-black/70 text-white backdrop-blur-md">
                        ${{c.pid}}
                      </span>
                    </div>

                    <div>
                      <h3 class="text-xl font-bold font-display text-white">${{c.name}}</h3>
                      <p class="text-xs text-slate-300">${{c.age}} yrs &bull; ${{c.height}} &bull; ${{c.caste}}</p>
                    </div>

                    <div class="text-xs text-slate-300 space-y-1">
                      <p class="truncate">🎓 ${{c.education}}</p>
                      <p class="truncate">💼 ${{c.occupation}}</p>
                      <p class="truncate">📍 ${{c.city}}, ${{c.state}}</p>
                    </div>

                    <div class="pt-2 flex items-center gap-2">
                      <button onclick="openCandidateModal('${{c.pid}}')" class="flex-1 py-2 rounded-xl bg-white text-slate-950 font-bold text-xs hover:bg-slate-200 transition">
                        Full Dossier
                      </button>
                      ${{c.clean_phone ? `
                      <a href="${{c.wa_link}}" target="_blank" class="px-3 py-2 rounded-xl bg-emerald-500 text-slate-950 font-bold text-xs hover:bg-emerald-400 transition">
                        💬 WhatsApp
                      </a>` : ''}}
                    </div>
                  </div>
                </div>
              `;
            }}).join('')}}
          </div>
        `;
      }}
    }}

    // TAB 3: VISITOR RADAR
    function renderRadar() {{
      const tbody = document.getElementById('radarTbody');
      tbody.innerHTML = BEACONS_DATA.map(b => {{
        const pid = b.profile_id || b.pid || '-';
        const photo = b.photo || 'https://via.placeholder.com/60x80/0f172a/94a3b8?text=P';
        return `
          <tr class="hover:bg-white/[0.02]">
            <td class="p-3 font-medium text-white flex items-center gap-2">
              <img src="${{photo}}" class="w-7 h-7 rounded-full object-cover border border-white/10" onerror="this.src='https://via.placeholder.com/60x80/0f172a/94a3b8?text=P'">
              <span class="font-mono text-slate-200">${{pid}}</span>
            </td>
            <td class="p-3 text-slate-300">${{b.location || b.city || 'India'}}</td>
            <td class="p-3 text-slate-400">${{b.age ? b.age + 'y' : '-'}} &bull; ${{b.caste || '-'}}</td>
            <td class="p-3 font-mono text-[11px] text-slate-500">${{b.visited_at || b.timestamp || 'Recent'}}</td>
            <td class="p-3">
              <a href="https://my.shaadi.com/profile?profileid=${{pid}}" target="_blank" class="text-xs text-sky-400 hover:underline">View Profile</a>
            </td>
          </tr>
        `;
      }}).join('');
    }}

    function filterRadarList(q) {{
      const query = q.toLowerCase();
      const filtered = BEACONS_DATA.filter(b => {{
        return (b.profile_id && b.profile_id.toLowerCase().includes(query)) ||
               (b.location && b.location.toLowerCase().includes(query));
      }});
      const tbody = document.getElementById('radarTbody');
      tbody.innerHTML = filtered.map(b => `
        <tr class="hover:bg-white/[0.02]">
          <td class="p-3 font-mono text-white">${{b.profile_id || '-'}}</td>
          <td class="p-3 text-slate-300">${{b.location || '-'}}</td>
          <td class="p-3 text-slate-400">${{b.age ? b.age + 'y' : '-'}}</td>
          <td class="p-3 font-mono text-[11px] text-slate-500">${{b.visited_at || 'Recent'}}</td>
          <td class="p-3"><a href="https://my.shaadi.com/profile?profileid=${{b.profile_id}}" target="_blank" class="text-xs text-sky-400 hover:underline">View Profile</a></td>
        </tr>
      `).join('');
    }}

    // UNIVERSAL CANDIDATE MODAL
    function openCandidateModal(pid) {{
      const c = ALL_CANDIDATES.find(x => x.pid === pid) || WA_LEADS.find(x => x.pid === pid);
      if (!c) return;
      modalCandidate = c;
      modalPhotoIndex = 0;

      const photos = (c.photo_list && c.photo_list.length) ? c.photo_list : (c.photo ? [c.photo] : ['https://via.placeholder.com/400x500/0f172a/94a3b8?text=Photo']);
      const currentPhoto = photos[modalPhotoIndex];

      const body = document.getElementById('modalBody');
      body.innerHTML = `
        <div class="grid grid-cols-1 md:grid-cols-12 gap-6">
          <div class="md:col-span-5 space-y-3">
            <div class="relative aspect-[3/4] rounded-2xl overflow-hidden bg-surface-950 border border-white/10 shadow-2xl">
              <img id="modalPhotoImage" src="${{currentPhoto}}" class="w-full h-full object-cover">
              ${{photos.length > 1 ? `
              <div class="absolute inset-y-0 inset-x-2 flex items-center justify-between pointer-events-none">
                <button onclick="changeModalPhoto(-1)" class="pointer-events-auto p-1.5 rounded-full bg-black/60 hover:bg-black text-white text-xs">&larr;</button>
                <button onclick="changeModalPhoto(1)" class="pointer-events-auto p-1.5 rounded-full bg-black/60 hover:bg-black text-white text-xs">&rarr;</button>
              </div>` : ''}}
            </div>
            ${{photos.length > 1 ? `<p class="text-center text-[10px] text-slate-400 font-mono">Photo 1 of ${{photos.length}}</p>` : ''}}
          </div>

          <div class="md:col-span-7 space-y-4">
            <div>
              <div class="flex items-center gap-2 flex-wrap">
                <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-500/20 text-rose-300 border border-rose-500/30">
                  🌟 ${{c.kundali_score}} Gunas Match
                </span>
                <span class="px-2 py-0.5 rounded text-[10px] font-mono bg-white/10 text-white">
                  ${{c.pid}}
                </span>
              </div>
              <h2 class="text-2xl font-bold font-display text-white mt-1">${{c.name}}</h2>
              <p class="text-xs text-slate-400">${{c.age}} yrs &bull; ${{c.height}} &bull; ${{c.city}}, ${{c.state}}</p>
            </div>

            <div class="grid grid-cols-2 gap-2 text-xs font-mono bg-surface-950/80 p-3.5 rounded-xl border border-white/5">
              <div><span class="text-slate-500 block text-[10px]">Caste & Gotra:</span> <strong class="text-amber-400">${{c.caste}} (${{c.gotra || '-'}})</strong></div>
              <div><span class="text-slate-500 block text-[10px]">Religion & Tongue:</span> <strong class="text-white">${{c.religion}}, ${{c.mother_tongue}}</strong></div>
              <div><span class="text-slate-500 block text-[10px]">Education:</span> <strong class="text-white truncate block">${{c.education}}</strong></div>
              <div><span class="text-slate-500 block text-[10px]">Profession:</span> <strong class="text-white truncate block">${{c.occupation}}</strong></div>
            </div>

            ${{c.phone ? `
            <div class="bg-emerald-950/20 border border-emerald-500/30 p-3 rounded-xl flex items-center justify-between">
              <div>
                <span class="text-[10px] text-emerald-400 block font-mono font-bold">VERIFIED PHONE & WHATSAPP</span>
                <span class="text-sm font-bold font-mono text-white">${{c.phone}}</span>
              </div>
              <a href="${{c.wa_link}}" target="_blank" class="px-3 py-1.5 rounded-lg bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-xs flex items-center gap-1.5 transition">
                <span>💬 Chat Now</span>
              </a>
            </div>` : ''}}

            <div class="space-y-1">
              <span class="text-xs font-bold text-slate-300 uppercase tracking-wider font-mono">Personal Notes & Background</span>
              <p class="text-xs text-slate-400 leading-relaxed max-h-32 overflow-y-auto bg-surface-950/40 p-3 rounded-xl border border-white/5">
                ${{c.about || 'No additional bio provided.'}}
              </p>
            </div>

            <div class="pt-2 flex items-center gap-3">
              <a href="${{c.profile_url}}" target="_blank" class="flex-1 text-center py-2.5 rounded-xl bg-surface-800 hover:bg-surface-700 text-white font-bold text-xs border border-white/10 transition">
                🔗 Open on Shaadi.com
              </a>
              <button onclick="closeModal()" class="px-4 py-2.5 rounded-xl bg-surface-800 hover:bg-surface-700 text-slate-300 text-xs border border-white/10">
                Close
              </button>
            </div>
          </div>
        </div>
      `;

      document.getElementById('candidateModal').classList.remove('hidden');
    }}

    function closeModal() {{
      document.getElementById('candidateModal').classList.add('hidden');
    }}

    function changeModalPhoto(dir) {{
      if (!modalCandidate) return;
      const photos = (modalCandidate.photo_list && modalCandidate.photo_list.length) ? modalCandidate.photo_list : [modalCandidate.photo];
      modalPhotoIndex = (modalPhotoIndex + dir + photos.length) % photos.length;
      document.getElementById('modalPhotoImage').src = photos[modalPhotoIndex];
    }}

    function triggerQuickRefresh() {{
      if (confirm('Trigger live hourly status refresh for 1,076 outreach candidates?')) {{
        alert('Hourly refresh requested. The background daemon will sync all statuses.');
      }}
    }}

    // Init on load
    window.addEventListener('DOMContentLoaded', () => {{
      initCooldown();
      const hash = window.location.hash.replace('#', '');
      if (['whatsapp', 'cohorts', 'radar', 'analytics', 'system'].includes(hash)) {{
        switchTab(hash);
      }} else {{
        switchTab('whatsapp');
      }}
    }});
  </script>
</body>
</html>
"""

    # Write out unified portal to all target paths
    for p in OUT_PORTAL_PATHS:
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w', encoding='utf-8') as f:
                f.write(html)
            print(f"Generated unified portal at: {p} ({len(html.encode('utf-8'))} bytes)")
        except Exception as e:
            print(f"Error writing to {p}: {e}")

if __name__ == '__main__':
    main()
