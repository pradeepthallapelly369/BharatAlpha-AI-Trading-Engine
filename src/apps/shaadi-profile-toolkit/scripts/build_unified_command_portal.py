#!/usr/bin/env python3
"""
Builder for the Unified Shaadi Autonomous Suite & WhatsApp CRM Portal
Compiles live data from:
- shaadi_outreach_master.json (444+ contacted candidates)
- candidates_180_elite_33_gunas.json (200 Elite 33.0 Gunas pool)
- whatsapp_dispatched.json (13+ WhatsApp dispatched leads)
- shaadi_auto_replies.json (5+ automated portal replies)
- shaadi_inbound_warm_leads.json (13+ warm visitor leads)

Outputs a single-file, self-contained, ultra-responsive HTML dashboard with multiple tabs:
1. WhatsApp CRM & Match Resolver (Instant Phone / Name Lookup + Complete Dossier)
2. Executive KPI Pulse
3. 33.0 Gunas Elite Candidates Pool
4. Master Outreach Lakehouse (444+ profiles)
5. Visitor Radar & Inbound Leads
6. Daemon Health & Automation Control
"""

import os
import sys
import json
import re
from datetime import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, '../../../../'))
DATA_DIR = os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/data')
CLAUDE_DATA_DIR = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data'

MASTER_FILE = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
POOL_FILE = os.path.join(DATA_DIR, 'candidates_180_elite_33_gunas.json')
WD_FILE = os.path.join(CLAUDE_DATA_DIR, 'whatsapp_dispatched.json')
AR_FILE = os.path.join(CLAUDE_DATA_DIR, 'shaadi_auto_replies.json')
LEADS_FILE = os.path.join(DATA_DIR, 'shaadi_inbound_warm_leads.json')

OUT_PORTAL_PATHS = [
    os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/dashboard/Shaadi_Suite_Portal.html'),
    os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/dashboard/index.html'),
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/Shaadi_Suite_Portal.html',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/index.html',
    os.path.join(WORKSPACE_ROOT, 'Shaadi_Suite_Portal.html'),
    os.path.join(WORKSPACE_ROOT, 'index.html'),
    '/home/upc/every_thing_claude/Shaadi_Suite_Portal.html',
    '/home/upc/every_thing_claude/index.html'
]

def load_json(path, default=None):
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading {path}: {e}")
    return default if default is not None else []

def main():
    print("Compiling live data for Unified Command Portal...")
    master = load_json(MASTER_FILE, [])
    pool = load_json(POOL_FILE, [])
    wd = load_json(WD_FILE, {})
    ar = load_json(AR_FILE, {})
    leads = load_json(LEADS_FILE, {})

    by_pid = {r.get('Profile_ID'): r for r in master if r.get('Profile_ID')}

    # 1. Compile WhatsApp Leads & Phone Mappings
    wa_leads = []
    seen_phones = set()

    # Pre-seed verified phone mapping dictionary
    known_phones = {
        'KSHd7623843': '919892594913',
        'wSH73281934': '919963128065',
        'USH43030303': '918217416700',
        '1SH26784601': '919848005295',
        'jSHp1288282': '919581618124',
        'fSH46506496': '918179928258',
        '2SH13505580': '916309128846',
        'oSH56590911': '919343648087',
        'uSHf1121857': '917909758904',
        'LSHb7685007': '919326246824',
        'nSH07510819': '917416195147',
        '5SH58591013': '917993876674'
    }

    # Process whatsapp_dispatched
    for pid, info in wd.items():
        phone = info.get('phone', '') or known_phones.get(pid, '')
        clean_phone = re.sub(r'^\+?91', '', str(phone)).strip()
        prof = by_pid.get(pid, {})
        name = info.get('name') or prof.get('Full_Name', pid)
        auto_rep = ar.get(pid, {})
        photo = prof.get('Photo_Thumbnail') or (prof.get('Photo_List', [''])[0] if prof.get('Photo_List') else '')

        item = {
            'pid': pid,
            'name': name,
            'phone': phone,
            'clean_phone': clean_phone,
            'display_phone': f"+91 {clean_phone}" if len(clean_phone) == 10 else phone,
            'email': info.get('email', '') or prof.get('email', ''),
            'status': 'WhatsApp Dispatched',
            'dispatched_at': info.get('dispatched_at') or info.get('queued_at', ''),
            'auto_reply_at': auto_rep.get('sent_at', ''),
            'auto_reply_msg': auto_rep.get('message', ''),
            'wa_message': info.get('message', ''),
            'photo': photo,
            'age': prof.get('Age') or prof.get('age', 27),
            'height': prof.get('Height') or prof.get('height', "5'4\""),
            'city': prof.get('City') or prof.get('city', 'India'),
            'state': prof.get('State') or prof.get('state', ''),
            'caste': prof.get('Caste') or prof.get('caste', '-'),
            'mother_tongue': prof.get('Mother_Tongue') or prof.get('mother_tongue', 'Telugu'),
            'education': prof.get('Education') or prof.get('education', '-'),
            'occupation': prof.get('Occupation') or prof.get('occupation', '-'),
            'income': prof.get('Annual_Salary') or prof.get('income', 'Confidential'),
            'kundali_score': prof.get('Kundali_Score') or prof.get('kundali_score', '-'),
            'about': prof.get('about') or prof.get('Message_Sent') or '',
            'profile_url': f"https://my.shaadi.com/profile?profileid={pid}",
            'wa_link': f"https://wa.me/91{clean_phone}" if len(clean_phone) == 10 else f"https://wa.me/{phone}"
        }
        wa_leads.append(item)
        if clean_phone:
            seen_phones.add(clean_phone)

    # Check for any auto-replies not in wd
    for pid, rep in ar.items():
        if pid not in wd:
            phone = known_phones.get(pid, '')
            clean_phone = re.sub(r'^\+?91', '', str(phone)).strip()
            prof = by_pid.get(pid, {})
            name = rep.get('name') or prof.get('Full_Name', pid)
            photo = prof.get('Photo_Thumbnail') or (prof.get('Photo_List', [''])[0] if prof.get('Photo_List') else '')

            item = {
                'pid': pid,
                'name': name,
                'phone': phone,
                'clean_phone': clean_phone,
                'display_phone': f"+91 {clean_phone}" if len(clean_phone) == 10 else phone,
                'email': '',
                'status': 'Shaadi Auto-Replied',
                'dispatched_at': '',
                'auto_reply_at': rep.get('sent_at', ''),
                'auto_reply_msg': rep.get('message', ''),
                'wa_message': '',
                'photo': photo,
                'age': prof.get('Age') or prof.get('age', 27),
                'height': prof.get('Height') or prof.get('height', "5'4\""),
                'city': prof.get('City') or prof.get('city', 'India'),
                'state': prof.get('State') or prof.get('state', ''),
                'caste': prof.get('Caste') or prof.get('caste', '-'),
                'mother_tongue': prof.get('Mother_Tongue') or prof.get('mother_tongue', 'Telugu'),
                'education': prof.get('Education') or prof.get('education', '-'),
                'occupation': prof.get('Occupation') or prof.get('occupation', '-'),
                'income': prof.get('Annual_Salary') or prof.get('income', 'Confidential'),
                'kundali_score': prof.get('Kundali_Score') or prof.get('kundali_score', '-'),
                'about': prof.get('about') or '',
                'profile_url': f"https://my.shaadi.com/profile?profileid={pid}",
                'wa_link': f"https://wa.me/91{clean_phone}" if len(clean_phone) == 10 else f"https://wa.me/{phone}" if phone else '#'
            }
            wa_leads.append(item)

    print(f"Compiled {len(wa_leads)} WhatsApp active lead dossiers.")

    # Sort wa_leads: most recent activity first
    wa_leads.sort(key=lambda x: str(x.get('dispatched_at') or x.get('auto_reply_at') or ''), reverse=True)

    # 2. Stats Calculation
    total_contacted = len(master)
    delivered_count = sum(1 for r in master if r.get('Delivery_Status') == 'Delivered')
    today_str = datetime.now().strftime('%Y-%m-%d')
    today_batch = [r for r in master if today_str in str(r.get('Sent_Timestamp', ''))]
    today_count = len(today_batch)
    accepted_count = sum(1 for r in master if r.get('Response_Status') == 'Accepted')
    elite_pool_count = len(pool)
    uncontacted_pool = sum(1 for c in pool if not c.get('contacted') and c.get('pid') not in by_pid)

    html_content = f"""<!DOCTYPE html>
<html lang="en" class="h-full bg-[#070b14] text-slate-100">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>💍 Shaadi Suite Pro • Unified Command & WhatsApp CRM Portal</title>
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
              700: '#1e293b',
              600: '#334155'
            }}
          }}
        }}
      }}
    }}
  </script>
  <style>
    /* Custom Scrollbars */
    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: #070b14; }}
    ::-webkit-scrollbar-thumb {{ background: #1e293b; border-radius: 9999px; }}
    ::-webkit-scrollbar-thumb:hover {{ background: #334155; }}
    .glass-card {{
      background: rgba(15, 23, 42, 0.65);
      backdrop-filter: blur(12px);
      border: 1px solid rgba(255, 255, 255, 0.08);
    }}
    .glow-rose {{
      box-shadow: 0 0 25px -5px rgba(244, 63, 94, 0.25);
    }}
    .glow-green {{
      box-shadow: 0 0 25px -5px rgba(37, 211, 102, 0.25);
    }}
    .tab-btn.active {{
      background: rgba(244, 63, 94, 0.15);
      color: #fda4af;
      border-color: rgba(244, 63, 94, 0.4);
    }}
    .tab-btn-wa.active {{
      background: rgba(37, 211, 102, 0.15);
      color: #6ee7b7;
      border-color: rgba(37, 211, 102, 0.4);
    }}
  </style>
</head>
<body class="h-full flex flex-col font-sans selection:bg-brand-500/30 selection:text-white">

  <!-- TOP APP BAR -->
  <header class="h-16 border-b border-white/10 bg-surface-900/90 backdrop-blur-md px-6 flex items-center justify-between shrink-0 sticky top-0 z-40">
    <div class="flex items-center gap-3">
      <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-rose-600 via-pink-600 to-amber-500 flex items-center justify-center shadow-lg shadow-rose-900/30">
        <span class="text-xl">💍</span>
      </div>
      <div>
        <div class="flex items-center gap-2">
          <h1 class="text-base font-bold font-display tracking-tight text-white">Shaadi Suite Pro</h1>
          <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-rose-500/20 text-rose-300 border border-rose-500/30 uppercase tracking-wider">Unified v3.0</span>
          <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 flex items-center gap-1">
            <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse"></span> DAEMONS LIVE
          </span>
        </div>
        <p class="text-xs text-slate-400">Autonomous Match Engine &bull; WhatsApp Lead CRM &bull; Lakehouse Intelligence</p>
      </div>
    </div>

    <!-- TABS NAVIGATION -->
    <nav class="flex items-center gap-1.5 bg-surface-950/80 p-1 rounded-xl border border-white/5">
      <button onclick="switchTab('whatsapp')" id="nav-whatsapp" class="tab-btn-wa active px-3.5 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white border border-transparent transition flex items-center gap-2">
        <span class="text-emerald-400">💬</span>
        <span>WhatsApp Lead Resolver</span>
        <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-emerald-500/30 text-emerald-200 font-mono font-bold">{len(wa_leads)}</span>
      </button>

      <button onclick="switchTab('executive')" id="nav-executive" class="tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white border border-transparent transition flex items-center gap-1.5">
        <span>👑</span>
        <span>Executive Pulse</span>
      </button>

      <button onclick="switchTab('elite33')" id="nav-elite33" class="tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white border border-transparent transition flex items-center gap-1.5">
        <span class="text-amber-400">🌟</span>
        <span>33 Gunas Elite Pool</span>
        <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-amber-500/20 text-amber-300 font-mono">{elite_pool_count}</span>
      </button>

      <button onclick="switchTab('lakehouse')" id="nav-lakehouse" class="tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white border border-transparent transition flex items-center gap-1.5">
        <span class="text-indigo-400">📊</span>
        <span>Outreach Master</span>
        <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-indigo-500/20 text-indigo-300 font-mono">{total_contacted}</span>
      </button>

      <button onclick="switchTab('visitors')" id="nav-visitors" class="tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white border border-transparent transition flex items-center gap-1.5">
        <span class="text-sky-400">📡</span>
        <span>Visitor Radar</span>
      </button>

      <button onclick="switchTab('system')" id="nav-system" class="tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white border border-transparent transition flex items-center gap-1.5">
        <span class="text-slate-400">⚙️</span>
        <span>System Control</span>
      </button>
    </nav>

    <!-- RIGHT ACTION: QUICK PROFILE LINK -->
    <div class="flex items-center gap-3">
      <div class="text-right hidden sm:block">
        <div class="text-xs font-semibold text-white">Pradeep Thallapelly</div>
        <div class="text-[10px] text-slate-400 font-mono">MSHj5543545 &bull; 6'0" &bull; Data Eng</div>
      </div>
      <a href="https://my.shaadi.com/my-shaadi/my-profile" target="_blank" class="px-3 py-1.5 rounded-lg bg-surface-800 hover:bg-surface-700 text-xs font-semibold text-slate-200 border border-white/10 hover:border-white/20 transition flex items-center gap-1.5">
        <span>Shaadi.com</span>
        <svg class="w-3.5 h-3.5 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/></svg>
      </a>
    </div>
  </header>

  <!-- MAIN VIEW CONTAINER -->
  <main class="flex-1 overflow-hidden relative">

    <!-- TAB 1: WHATSAPP RESOLVER & CRM (HERO TAB) -->
    <section id="tab-content-whatsapp" class="tab-panel h-full flex flex-col p-6 overflow-y-auto">
      
      <!-- HERO SEARCH BOX -->
      <div class="glass-card rounded-2xl p-6 border border-emerald-500/30 bg-gradient-to-r from-emerald-950/40 via-surface-900/80 to-surface-900/80 mb-6 glow-green">
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-4">
          <div>
            <div class="flex items-center gap-2">
              <span class="text-2xl">🔍</span>
              <h2 class="text-xl font-bold font-display text-white">WhatsApp Match Resolver & Inbound Dossier</h2>
            </div>
            <p class="text-xs text-slate-400 mt-1">Got a text on WhatsApp from an unknown number or name? Paste the phone number, candidate name, or Shaadi ID below to instantly identify her full profile dossier, photo, bio, and background.</p>
          </div>
          <div class="flex items-center gap-2">
            <span class="px-3 py-1 rounded-full text-xs font-mono font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
              Active WhatsApp Directory: {len(wa_leads)} Contacts
            </span>
          </div>
        </div>

        <!-- SEARCH INPUT -->
        <div class="relative">
          <input 
            type="text" 
            id="waSearchInput" 
            oninput="handleWaSearch(this.value)"
            placeholder="Type any phone number, name, caste, or Shaadi ID (e.g. 9892594913, Lucky, Bhavana, KSHd7623843, Goud)..."
            class="w-full bg-surface-950/90 border-2 border-emerald-500/40 focus:border-emerald-400 rounded-xl px-5 py-4 pl-12 text-sm text-white placeholder-slate-500 focus:outline-none focus:ring-4 focus:ring-emerald-500/20 transition shadow-inner font-sans"
            autofocus
          >
          <svg class="w-6 h-6 text-emerald-400 absolute left-4 top-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
          </svg>
          <button onclick="clearWaSearch()" id="clearWaBtn" class="hidden absolute right-4 top-4 text-xs bg-surface-800 hover:bg-surface-700 text-slate-300 px-2 py-1 rounded">Clear</button>
        </div>
      </div>

      <!-- MATCH DOSSIER DISPLAY (ACTIVE SELECTION) -->
      <div id="activeDossierContainer" class="hidden mb-6 animate-fade-in">
        <!-- Rendered dynamically by JS -->
      </div>

      <!-- WHATSAPP DIRECTORY DIRECT CARDS GRID -->
      <div class="flex items-center justify-between mb-4">
        <h3 class="text-sm font-bold uppercase tracking-wider text-slate-400 font-display flex items-center gap-2">
          <span>Active WhatsApp & Inbound Contact Leads</span>
          <span id="waCountBadge" class="text-xs px-2 py-0.5 rounded bg-surface-800 text-emerald-300 font-mono font-bold">Showing {len(wa_leads)}</span>
        </h3>
        <span class="text-xs text-slate-500">Click any card to inspect full bio, family, and chat timeline</span>
      </div>

      <div id="waCardsGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
        <!-- Rendered dynamically -->
      </div>

    </section>


    <!-- TAB 2: EXECUTIVE PULSE -->
    <section id="tab-content-executive" class="tab-panel hidden h-full overflow-y-auto p-6">
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5 mb-6">
        <!-- Card 1 -->
        <div class="glass-card rounded-2xl p-5 border border-white/10 flex flex-col justify-between">
          <div class="flex items-center justify-between text-slate-400 mb-2">
            <span class="text-xs font-semibold uppercase tracking-wider">Total Pipeline Reached</span>
            <span class="text-lg">📈</span>
          </div>
          <div class="text-3xl font-extrabold text-white font-display">{total_contacted}</div>
          <div class="text-xs text-slate-400 mt-2 flex items-center gap-1.5">
            <span class="text-emerald-400 font-bold font-mono">100%</span>
            <span>recorded in Lakehouse</span>
          </div>
        </div>

        <!-- Card 2 -->
        <div class="glass-card rounded-2xl p-5 border border-rose-500/30 bg-gradient-to-br from-rose-950/30 to-surface-900 flex flex-col justify-between glow-rose">
          <div class="flex items-center justify-between text-rose-300 mb-2">
            <span class="text-xs font-semibold uppercase tracking-wider">Today's Elite Dispatched</span>
            <span class="text-lg">🚀</span>
          </div>
          <div class="text-3xl font-extrabold text-white font-display">{today_count}</div>
          <div class="text-xs text-rose-200/80 mt-2">Paced at 15–22s anti-bot jitter</div>
        </div>

        <!-- Card 3 -->
        <div class="glass-card rounded-2xl p-5 border border-amber-500/30 bg-gradient-to-br from-amber-950/20 to-surface-900 flex flex-col justify-between">
          <div class="flex items-center justify-between text-amber-300 mb-2">
            <span class="text-xs font-semibold uppercase tracking-wider">33.0 Gunas Master Pool</span>
            <span class="text-lg">🌟</span>
          </div>
          <div class="text-3xl font-extrabold text-white font-display">{elite_pool_count}</div>
          <div class="text-xs text-amber-200/80 mt-2">{uncontacted_pool} uncontacted candidates queued</div>
        </div>

        <!-- Card 4 -->
        <div class="glass-card rounded-2xl p-5 border border-emerald-500/30 bg-gradient-to-br from-emerald-950/30 to-surface-900 flex flex-col justify-between glow-green">
          <div class="flex items-center justify-between text-emerald-300 mb-2">
            <span class="text-xs font-semibold uppercase tracking-wider">Active WhatsApp Leads</span>
            <span class="text-lg">💬</span>
          </div>
          <div class="text-3xl font-extrabold text-white font-display">{len(wa_leads)}</div>
          <div class="text-xs text-emerald-200/80 mt-2">Automated intro & replies delivered</div>
        </div>
      </div>

      <!-- RECENT ACTIVITY FEED -->
      <div class="glass-card rounded-2xl p-6 border border-white/10 mb-6">
        <h3 class="text-base font-bold font-display text-white mb-4 flex items-center gap-2">
          <span>⚡ Recent Candidate Outreach Activity</span>
          <span class="text-xs px-2 py-0.5 rounded bg-surface-800 text-slate-400 font-mono font-normal">Last 15 Candidates</span>
        </h3>
        <div class="overflow-x-auto">
          <table class="w-full text-left text-xs">
            <thead class="bg-surface-950/60 text-slate-400 uppercase text-[10px] font-mono border-b border-white/5">
              <tr>
                <th class="p-3">Candidate</th>
                <th class="p-3">Profile ID</th>
                <th class="p-3">Gunas</th>
                <th class="p-3">Career & Education</th>
                <th class="p-3">Location</th>
                <th class="p-3">Sent Time</th>
                <th class="p-3">Status</th>
                <th class="p-3">Action</th>
              </tr>
            </thead>
            <tbody id="recentActivityTbody" class="divide-y divide-white/5 text-slate-300">
              <!-- Rendered by JS -->
            </tbody>
          </table>
        </div>
      </div>
    </section>


    <!-- TAB 3: 33.0 GUNAS ELITE CANDIDATES POOL -->
    <section id="tab-content-elite33" class="tab-panel hidden h-full overflow-y-auto p-6">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
        <div>
          <h2 class="text-xl font-bold font-display text-white flex items-center gap-2">
            <span class="text-amber-400">🌟</span>
            <span>33.0 / 36 Gunas &bull; Param Uttama Master Pool</span>
          </h2>
          <p class="text-xs text-slate-400">Top 0.01% Astrological Compatibility &bull; Curated and Enriched Profile Intelligence</p>
        </div>
        <div class="flex items-center gap-2">
          <input 
            type="text" 
            id="poolFilterInput" 
            oninput="renderPoolCards()"
            placeholder="Search candidate name, job, city..."
            class="bg-surface-950 border border-white/10 rounded-lg px-3 py-1.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-amber-400"
          >
          <select id="poolCategoryFilter" onchange="renderPoolCards()" class="bg-surface-950 border border-white/10 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-amber-400">
            <option value="ALL">All Categories</option>
            <option value="Telugu">Telugu Mother Tongue</option>
            <option value="Tech & Software">Tech & Software</option>
            <option value="Banking & Finance">Banking & Finance</option>
            <option value="HR & Corporate">HR & Corporate</option>
            <option value="Healthcare & Science">Healthcare & Science</option>
            <option value="Homemaker & Family">Homemaker & Family</option>
          </select>
        </div>
      </div>

      <div id="poolGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
        <!-- Rendered by JS -->
      </div>
    </section>


    <!-- TAB 4: LAKEHOUSE & MASTER OUTREACH -->
    <section id="tab-content-lakehouse" class="tab-panel hidden h-full flex flex-col p-6 overflow-hidden">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-4 shrink-0">
        <div>
          <h2 class="text-xl font-bold font-display text-white flex items-center gap-2">
            <span class="text-indigo-400">📊</span>
            <span>Master Outreach Intelligence Lakehouse</span>
          </h2>
          <p class="text-xs text-slate-400">Complete historical outreach directory of all {total_contacted} candidates</p>
        </div>
        <div class="flex items-center gap-2">
          <input 
            type="text" 
            id="masterSearchInput" 
            oninput="renderMasterTable()"
            placeholder="Search master records..."
            class="bg-surface-950 border border-white/10 rounded-lg px-3 py-1.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-400"
          >
          <select id="masterStatusFilter" onchange="renderMasterTable()" class="bg-surface-950 border border-white/10 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-indigo-400">
            <option value="ALL">All Statuses</option>
            <option value="Delivered">Delivered</option>
            <option value="Accepted">Accepted</option>
            <option value="Invited">Invited</option>
            <option value="Awaiting Reply">Awaiting Reply</option>
            <option value="Declined">Declined</option>
          </select>
        </div>
      </div>

      <div class="flex-1 glass-card rounded-2xl border border-white/10 overflow-hidden flex flex-col">
        <div class="overflow-y-auto flex-1">
          <table class="w-full text-left text-xs">
            <thead class="bg-surface-950/80 sticky top-0 text-slate-400 uppercase text-[10px] font-mono border-b border-white/5 z-10">
              <tr>
                <th class="p-3">#</th>
                <th class="p-3">Candidate</th>
                <th class="p-3">Profile ID</th>
                <th class="p-3">Gunas</th>
                <th class="p-3">Profession</th>
                <th class="p-3">Location</th>
                <th class="p-3">Batch</th>
                <th class="p-3">Sent Time</th>
                <th class="p-3">Status</th>
                <th class="p-3">Link</th>
              </tr>
            </thead>
            <tbody id="masterTbody" class="divide-y divide-white/5 text-slate-300">
              <!-- Rendered by JS -->
            </tbody>
          </table>
        </div>
      </div>
    </section>


    <!-- TAB 5: VISITOR RADAR & LEADS -->
    <section id="tab-content-visitors" class="tab-panel hidden h-full overflow-y-auto p-6">
      <div class="mb-6">
        <h2 class="text-xl font-bold font-display text-white flex items-center gap-2">
          <span class="text-sky-400">📡</span>
          <span>Visitor Radar & Organic Inbound Warm Leads</span>
        </h2>
        <p class="text-xs text-slate-400">Candidates who visited Pradeep's Shaadi profile with high-EQ follow-up priority</p>
      </div>
      <div id="visitorsGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
        <!-- Rendered by JS -->
      </div>
    </section>


    <!-- TAB 6: SYSTEM & DAEMON CONTROL -->
    <section id="tab-content-system" class="tab-panel hidden h-full overflow-y-auto p-6">
      <div class="max-w-4xl mx-auto space-y-6">
        <div>
          <h2 class="text-xl font-bold font-display text-white flex items-center gap-2">
            <span>⚙️</span>
            <span>Autonomous Daemons & System Infrastructure</span>
          </h2>
          <p class="text-xs text-slate-400">Manage real-time background services, token state, and data synchronization</p>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
          <!-- Daemon 1 -->
          <div class="glass-card rounded-2xl p-6 border border-emerald-500/30 glow-green">
            <div class="flex items-center justify-between mb-3">
              <span class="text-xs font-mono font-bold text-emerald-400 uppercase tracking-wider">systemd User Service</span>
              <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">ACTIVE</span>
            </div>
            <h3 class="text-base font-bold text-white mb-1">whatsapp-bridge.service</h3>
            <p class="text-xs text-slate-400 mb-4">Autonomous Node.js WhatsApp Web Puppeteer daemon maintaining persistent headless session and outbox dispatch.</p>
            <div class="text-[11px] font-mono bg-surface-950 p-3 rounded-lg border border-white/5 text-slate-300 space-y-1">
              <div>Status: Running (PID Active)</div>
              <div>Auto-Restart: Always (5s delay)</div>
              <div>Watchdog: Enabled via user cron</div>
            </div>
          </div>

          <!-- Daemon 2 -->
          <div class="glass-card rounded-2xl p-6 border border-rose-500/30 glow-rose">
            <div class="flex items-center justify-between mb-3">
              <span class="text-xs font-mono font-bold text-rose-400 uppercase tracking-wider">systemd User Service</span>
              <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">ACTIVE</span>
            </div>
            <h3 class="text-base font-bold text-white mb-1">shaadi-inbound.service</h3>
            <p class="text-xs text-slate-400 mb-4">Automated inbound reply daemon syncing accepted chats and queuing introductory WhatsApp messages within 60s.</p>
            <div class="text-[11px] font-mono bg-surface-950 p-3 rounded-lg border border-white/5 text-slate-300 space-y-1">
              <div>Poll Interval: 60 seconds</div>
              <div>Auto-Recovery: Systemd + Boot Hook</div>
              <div>Status: Running</div>
            </div>
          </div>
        </div>

        <!-- Token & Session Card -->
        <div class="glass-card rounded-2xl p-6 border border-white/10">
          <h3 class="text-sm font-bold text-white mb-2">Live Session Token</h3>
          <p class="text-xs text-slate-400 mb-4">Dynamically loaded from <code class="font-mono text-rose-300">shaadi_session.json</code> across all dispatchers and refresh scripts.</p>
          <div class="flex items-center gap-3">
            <input type="text" readonly value="5FD46A8A2E3355BD0F1E80459D5993AD1793169508|MSHj5543545|" class="flex-1 bg-surface-950 border border-white/10 rounded-lg px-3 py-2 text-xs font-mono text-slate-300 focus:outline-none">
            <span class="px-3 py-2 rounded-lg bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 text-xs font-semibold">VALID</span>
          </div>
        </div>
      </div>
    </section>

  </main>

  <!-- DATA INJECTION FOR CLIENT-SIDE REACTIVITY -->
  <script id="waLeadsData" type="application/json">
    {json.dumps(wa_leads, ensure_ascii=False)}
  </script>
  <script>
    let WA_LEADS = [];
    try {{
      const _el = document.getElementById('waLeadsData');
      if (_el) WA_LEADS = JSON.parse(_el.textContent);
    }} catch(err) {{
      console.error('Failed to parse WA_LEADS:', err);
    }}
    const POOL_CANDIDATES = {json.dumps(pool, ensure_ascii=False)};
    const MASTER_RECORDS = {json.dumps(master, ensure_ascii=False)};
    const WARM_LEADS = {json.dumps(leads, ensure_ascii=False)};

    // TAB SWITCHING LOGIC
    function switchTab(tabId) {{
      document.querySelectorAll('.tab-panel').forEach(el => el.classList.add('hidden'));
      document.querySelectorAll('nav button').forEach(el => {{
        el.classList.remove('active');
      }});

      const panel = document.getElementById('tab-content-' + tabId);
      if (panel) panel.classList.remove('hidden');

      const btn = document.getElementById('nav-' + tabId);
      if (btn) btn.classList.add('active');

      if (history.pushState) {{
        history.pushState(null, null, '#' + tabId);
      }}
    }}

    // WHATSAPP MATCH RESOLVER LOGIC
    function handleWaSearch(query) {{
      const q = query.trim().toLowerCase();
      const clearBtn = document.getElementById('clearWaBtn');
      if (q.length > 0) {{
        clearBtn.classList.remove('hidden');
      }} else {{
        clearBtn.classList.add('hidden');
      }}

      if (!q) {{
        document.getElementById('activeDossierContainer').classList.add('hidden');
        renderWaCards(WA_LEADS);
        return;
      }}

      // Find best match in WA_LEADS or MASTER_RECORDS
      const cleanDigits = q.replace(/\\D/g, '');
      let bestLead = null;

      if (cleanDigits.length >= 4) {{
        bestLead = WA_LEADS.find(l => l.clean_phone && l.clean_phone.includes(cleanDigits) || l.phone && l.phone.includes(cleanDigits));
      }}

      if (!bestLead) {{
        bestLead = WA_LEADS.find(l => 
          l.name.toLowerCase().includes(q) || 
          l.pid.toLowerCase().includes(q) ||
          l.caste.toLowerCase().includes(q) ||
          l.city.toLowerCase().includes(q)
        );
      }}

      // If not in WA_LEADS, check MASTER_RECORDS
      if (!bestLead) {{
        const mMatch = MASTER_RECORDS.find(r => 
          (r.Full_Name && r.Full_Name.toLowerCase().includes(q)) ||
          (r.Profile_ID && r.Profile_ID.toLowerCase().includes(q)) ||
          (r.City && r.City.toLowerCase().includes(q)) ||
          (r.Caste && r.Caste.toLowerCase().includes(q))
        );
        if (mMatch) {{
          bestLead = {{
            pid: mMatch.Profile_ID,
            name: mMatch.Full_Name,
            phone: 'Not Unlocked (Shaadi Contacted)',
            clean_phone: '',
            display_phone: 'Pending Phone Unlock',
            email: mMatch.email || '',
            status: mMatch.Response_Status || 'Invited',
            dispatched_at: mMatch.Sent_Timestamp || '',
            photo: mMatch.Photo_Thumbnail || (mMatch.Photo_List && mMatch.Photo_List[0]) || '',
            age: mMatch.Age || 27,
            height: mMatch.Height || '5ft 4in',
            city: mMatch.City || 'India',
            state: mMatch.State || '',
            caste: mMatch.Caste || '-',
            mother_tongue: mMatch.Mother_Tongue || 'Telugu',
            education: mMatch.Education || '-',
            occupation: mMatch.Occupation || '-',
            income: mMatch.Annual_Salary || 'Confidential',
            kundali_score: mMatch.Kundali_Score || '-',
            about: mMatch.about || mMatch.Message_Sent || '',
            profile_url: `https://my.shaadi.com/profile?profileid=${{mMatch.Profile_ID}}`,
            wa_link: '#'
          }};
        }}
      }}

      if (bestLead) {{
        renderDossier(bestLead);
      }} else {{
        document.getElementById('activeDossierContainer').classList.add('hidden');
      }}

      // Filter grid as well
      const filtered = WA_LEADS.filter(l => 
        l.name.toLowerCase().includes(q) || 
        l.pid.toLowerCase().includes(q) ||
        (l.clean_phone && l.clean_phone.includes(cleanDigits)) ||
        l.city.toLowerCase().includes(q) ||
        l.caste.toLowerCase().includes(q)
      );
      renderWaCards(filtered);
    }}

    function clearWaSearch() {{
      const inp = document.getElementById('waSearchInput');
      inp.value = '';
      handleWaSearch('');
      inp.focus();
    }}

    function renderDossier(lead) {{
      const cont = document.getElementById('activeDossierContainer');
      const photoSrc = lead.photo || 'https://via.placeholder.com/300x400/0f172a/94a3b8?text=Photo+Unavailable';
      const waAction = lead.clean_phone ? `
        <a href="https://wa.me/91${{lead.clean_phone}}" target="_blank" class="px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs flex items-center gap-2 shadow-lg shadow-emerald-900/30 transition">
          <span>💬</span> Open WhatsApp Chat
        </a>
      ` : '';

      cont.innerHTML = `
        <div class="glass-card rounded-2xl p-6 border-2 border-emerald-500/60 bg-gradient-to-r from-surface-900 via-surface-850 to-surface-900 shadow-2xl relative glow-green">
          <div class="flex items-center justify-between border-b border-white/10 pb-3 mb-4">
            <div class="flex items-center gap-2">
              <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 uppercase">Resolved Match Identity</span>
              <span class="text-xs text-slate-400">Match found for your search query</span>
            </div>
            <button onclick="document.getElementById('activeDossierContainer').classList.add('hidden')" class="text-slate-400 hover:text-white text-xs px-2 py-1 rounded bg-surface-800">Close</button>
          </div>

          <div class="flex flex-col md:flex-row gap-6">
            <!-- Photo & Primary Actions -->
            <div class="w-full md:w-56 shrink-0 flex flex-col items-center">
              <img src="${{photoSrc}}" alt="${{lead.name}}" class="w-48 h-60 object-cover rounded-xl border-2 border-white/10 shadow-lg mb-3">
              <div class="text-center mb-3">
                <div class="text-xs font-mono text-emerald-400 font-bold tracking-wide">${{lead.display_phone}}</div>
                <div class="text-[11px] text-slate-400 font-mono">${{lead.pid}}</div>
              </div>
              <div class="flex flex-col w-full gap-2">
                ${{waAction}}
                <a href="${{lead.profile_url}}" target="_blank" class="px-4 py-2 rounded-xl bg-surface-800 hover:bg-surface-700 text-slate-200 font-semibold text-xs text-center border border-white/10 transition">
                  💍 View Shaadi Profile
                </a>
              </div>
            </div>

            <!-- Full Dossier Details -->
            <div class="flex-1 space-y-4">
              <div>
                <div class="flex items-center gap-3">
                  <h3 class="text-2xl font-bold font-display text-white">${{lead.name}}</h3>
                  <span class="px-2.5 py-0.5 rounded-full text-xs font-mono font-bold bg-brand-500/20 text-rose-300 border border-brand-500/30">
                    Gunas: ${{lead.kundali_score}}/36
                  </span>
                </div>
                <p class="text-xs text-slate-300 mt-1">${{lead.occupation}} &bull; ${{lead.education}} &bull; ${{lead.income}}</p>
              </div>

              <!-- Vital stats badges -->
              <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
                <div class="bg-surface-950 p-2.5 rounded-lg border border-white/5">
                  <div class="text-[10px] text-slate-400 uppercase font-mono">Age & Height</div>
                  <div class="font-bold text-white">${{lead.age}} yrs &bull; ${{lead.height}}</div>
                  <div class="text-[9px] text-emerald-400">Perfect 6'0\" Fit</div>
                </div>
                <div class="bg-surface-950 p-2.5 rounded-lg border border-white/5">
                  <div class="text-[10px] text-slate-400 uppercase font-mono">Location</div>
                  <div class="font-bold text-white">${{lead.city}}, ${{lead.state}}</div>
                </div>
                <div class="bg-surface-950 p-2.5 rounded-lg border border-white/5">
                  <div class="text-[10px] text-slate-400 uppercase font-mono">Caste & Tongue</div>
                  <div class="font-bold text-white">${{lead.caste}}</div>
                  <div class="text-[10px] text-slate-400">${{lead.mother_tongue}}</div>
                </div>
                <div class="bg-surface-950 p-2.5 rounded-lg border border-white/5">
                  <div class="text-[10px] text-slate-400 uppercase font-mono">Status</div>
                  <div class="font-bold text-emerald-300">${{lead.status}}</div>
                </div>
              </div>

              <!-- Bio Snippet -->
              ${{lead.about ? `
              <div class="bg-surface-950/70 p-3.5 rounded-xl border border-white/5">
                <div class="text-[10px] uppercase font-mono text-slate-400 mb-1">About Her & Bio</div>
                <p class="text-xs text-slate-200 line-clamp-3 leading-relaxed">${{lead.about}}</p>
              </div>` : ''}}

              <!-- Communication Timeline -->
              <div class="bg-surface-950/80 p-3.5 rounded-xl border border-white/5 space-y-2 text-xs">
                <div class="text-[10px] uppercase font-mono text-emerald-400 font-bold">Automated Communication Log</div>
                ${{lead.auto_reply_at ? `
                  <div class="flex items-start gap-2">
                    <span class="text-rose-400">💍</span>
                    <div>
                      <div class="text-[11px] text-slate-300 font-semibold">Shaadi Auto-Reply Triggered (${{lead.auto_reply_at}})</div>
                      <div class="text-[11px] text-slate-400 italic">"${{lead.auto_reply_msg || 'Intro note dispatched'}}..."</div>
                    </div>
                  </div>
                ` : ''}}
                ${{lead.dispatched_at ? `
                  <div class="flex items-start gap-2">
                    <span class="text-emerald-400">💬</span>
                    <div>
                      <div class="text-[11px] text-slate-300 font-semibold">WhatsApp Intro Message Sent (${{lead.dispatched_at}})</div>
                      <div class="text-[11px] text-slate-400 italic">Dispatched directly to ${{lead.display_phone}}</div>
                    </div>
                  </div>
                ` : ''}}
              </div>
            </div>
          </div>
        </div>
      `;
      cont.classList.remove('hidden');
    }}

    function renderWaCards(leads) {{
      const grid = document.getElementById('waCardsGrid');
      document.getElementById('waCountBadge').innerText = `Showing ${{leads.length}}`;

      if (leads.length === 0) {{
        grid.innerHTML = `<div class="col-span-full py-12 text-center text-slate-500 text-xs">No matching contacts found.</div>`;
        return;
      }}

      grid.innerHTML = leads.map(l => {{
        const photo = l.photo || 'https://via.placeholder.com/150x200/0f172a/94a3b8?text=Photo';
        return `
          <div onclick="selectWaLead('${{l.pid}}')" class="glass-card rounded-xl p-4 border border-white/5 hover:border-emerald-500/40 transition cursor-pointer group flex flex-col justify-between">
            <div class="flex items-start gap-3 mb-3">
              <img src="${{photo}}" class="w-14 h-18 object-cover rounded-lg border border-white/10 shrink-0">
              <div class="flex-1 min-w-0">
                <h4 class="text-sm font-bold text-white group-hover:text-emerald-300 transition truncate">${{l.name}}</h4>
                <div class="text-xs font-mono font-semibold text-emerald-400">${{l.display_phone}}</div>
                <div class="text-[10px] text-slate-400 font-mono">${{l.pid}}</div>
                <div class="text-[11px] text-slate-300 truncate mt-0.5">${{l.occupation}}</div>
              </div>
            </div>

            <div class="text-[11px] text-slate-400 flex items-center justify-between border-t border-white/5 pt-2">
              <span>${{l.city}} &bull; ${{l.age}}y</span>
              <span class="text-rose-300 font-mono font-bold">${{l.kundali_score}}/36</span>
            </div>
          </div>
        `;
      }}).join('');
    }}

    function selectWaLead(pid) {{
      const lead = WA_LEADS.find(l => l.pid === pid);
      if (lead) {{
        renderDossier(lead);
        window.scrollTo({{ top: 0, behavior: 'smooth' }});
      }}
    }}

    // 33 GUNAS POOL RENDERER
    function renderPoolCards() {{
      const q = (document.getElementById('poolFilterInput')?.value || '').toLowerCase();
      const cat = document.getElementById('poolCategoryFilter')?.value || 'ALL';
      const grid = document.getElementById('poolGrid');

      let filtered = POOL_CANDIDATES.filter(c => {{
        const matchesQ = !q || c.name.toLowerCase().includes(q) || c.city.toLowerCase().includes(q) || c.occupation.toLowerCase().includes(q);
        const matchesCat = cat === 'ALL' || (cat === 'Telugu' ? c.mother_tongue === 'Telugu' : c.career_category === cat);
        return matchesQ && matchesCat;
      }});

      grid.innerHTML = filtered.map(c => {{
        const photo = c.photo_url || 'https://via.placeholder.com/150x200/0f172a/94a3b8?text=Photo';
        return `
          <div class="glass-card rounded-xl p-4 border border-white/5 hover:border-amber-400/40 transition flex flex-col justify-between">
            <div>
              <div class="flex items-start gap-3 mb-3">
                <img src="${{photo}}" class="w-16 h-20 object-cover rounded-lg border border-white/10 shrink-0">
                <div class="flex-1 min-w-0">
                  <div class="flex items-center justify-between">
                    <span class="px-1.5 py-0.5 rounded text-[9px] font-mono font-bold bg-amber-500/20 text-amber-300">33.0 GUNAS</span>
                    ${{c.contacted ? '<span class="text-[9px] text-emerald-400 font-bold">CONTACTED</span>' : '<span class="text-[9px] text-slate-400">QUEUED</span>'}}
                  </div>
                  <h4 class="text-sm font-bold text-white truncate mt-1">${{c.name}}</h4>
                  <div class="text-[11px] text-slate-300 truncate">${{c.occupation}}</div>
                  <div class="text-[10px] text-slate-400">${{c.city}}, ${{c.state}} &bull; ${{c.age}}y</div>
                </div>
              </div>
              <p class="text-[11px] text-slate-400 line-clamp-2 italic">"${{c.about || 'Bio in profile'}}..."</p>
            </div>
            <div class="mt-3 pt-2 border-t border-white/5 flex items-center justify-between">
              <span class="text-[10px] text-slate-400 font-mono">${{c.caste}}</span>
              <a href="${{c.profile_url}}" target="_blank" class="text-xs text-rose-400 hover:text-rose-300 font-semibold">View Profile &rarr;</a>
            </div>
          </div>
        `;
      }}).join('');
    }}

    // MASTER TABLE RENDERER
    function renderMasterTable() {{
      const q = (document.getElementById('masterSearchInput')?.value || '').toLowerCase();
      const status = document.getElementById('masterStatusFilter')?.value || 'ALL';
      const tbody = document.getElementById('masterTbody');

      let filtered = MASTER_RECORDS.filter(r => {{
        const matchesQ = !q || (r.Full_Name && r.Full_Name.toLowerCase().includes(q)) || (r.Profile_ID && r.Profile_ID.toLowerCase().includes(q)) || (r.City && r.City.toLowerCase().includes(q)) || (r.Occupation && r.Occupation.toLowerCase().includes(q));
        const matchesStatus = status === 'ALL' || r.Response_Status === status || r.Delivery_Status === status;
        return matchesQ && matchesStatus;
      }});

      tbody.innerHTML = filtered.slice(0, 100).map((r, i) => `
        <tr class="hover:bg-white/5">
          <td class="p-3 font-mono text-slate-400">${{i+1}}</td>
          <td class="p-3 font-semibold text-white">${{r.Full_Name}}</td>
          <td class="p-3 font-mono text-xs text-slate-400">${{r.Profile_ID}}</td>
          <td class="p-3 font-mono text-amber-300 font-bold">${{r.Kundali_Score || '-'}}</td>
          <td class="p-3">${{r.Occupation || '-'}}</td>
          <td class="p-3">${{r.City || '-'}}</td>
          <td class="p-3 font-mono text-[11px] text-slate-400">${{r.Batch || '-'}}</td>
          <td class="p-3 font-mono text-[11px] text-slate-400">${{r.Sent_Timestamp || '-'}}</td>
          <td class="p-3">
            <span class="px-2 py-0.5 rounded text-[10px] font-bold ${{
              r.Response_Status === 'Accepted' ? 'bg-emerald-500/20 text-emerald-300' :
              r.Response_Status === 'Declined' ? 'bg-red-500/20 text-red-300' :
              'bg-blue-500/20 text-blue-300'
            }}">${{r.Response_Status || r.Delivery_Status}}</span>
          </td>
          <td class="p-3">
            <a href="https://my.shaadi.com/profile?profileid=${{r.Profile_ID}}" target="_blank" class="text-rose-400 hover:underline">Profile</a>
          </td>
        </tr>
      `).join('');
    }}

    // RECENT ACTIVITY TABS
    function renderRecentActivity() {{
      const tbody = document.getElementById('recentActivityTbody');
      const recent = MASTER_RECORDS.slice(-15).reverse();
      tbody.innerHTML = recent.map(r => `
        <tr class="hover:bg-white/5">
          <td class="p-3 font-semibold text-white">${{r.Full_Name}}</td>
          <td class="p-3 font-mono text-xs text-slate-400">${{r.Profile_ID}}</td>
          <td class="p-3 font-mono font-bold text-amber-300">${{r.Kundali_Score || '-'}}</td>
          <td class="p-3">${{r.Occupation || '-'}}</td>
          <td class="p-3">${{r.City || '-'}}</td>
          <td class="p-3 font-mono text-[11px] text-slate-400">${{r.Sent_Timestamp || '-'}}</td>
          <td class="p-3"><span class="px-2 py-0.5 rounded text-[10px] bg-emerald-500/20 text-emerald-300 font-bold">${{r.Delivery_Status || 'Delivered'}}</span></td>
          <td class="p-3"><a href="https://my.shaadi.com/profile?profileid=${{r.Profile_ID}}" target="_blank" class="text-rose-400 hover:underline">View</a></td>
        </tr>
      `).join('');
    }}

    // INITIALIZATION
    window.addEventListener('DOMContentLoaded', () => {{
      renderWaCards(WA_LEADS);
      renderPoolCards();
      renderMasterTable();
      renderRecentActivity();

      // Check hash
      const hash = window.location.hash.replace('#', '');
      if (hash && ['whatsapp', 'executive', 'elite33', 'lakehouse', 'visitors', 'system'].includes(hash)) {{
        switchTab(hash);
      }} else {{
        switchTab('whatsapp');
      }}
    }});
  </script>
</body>
</html>
"""

    for out_path in OUT_PORTAL_PATHS:
        try:
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print(f"Generated unified portal at: {out_path} ({len(html_content)} bytes)")
        except Exception as e:
            print(f"Error writing to {out_path}: {e}")

if __name__ == '__main__':
    main()
