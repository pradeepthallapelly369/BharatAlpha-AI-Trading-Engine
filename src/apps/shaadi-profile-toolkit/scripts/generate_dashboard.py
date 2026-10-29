#!/usr/bin/env python3
import json
import os
from datetime import datetime

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../'))
DATA_FILE = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data/shaadi_outreach_master.json')

with open(DATA_FILE, 'r', encoding='utf-8') as f:
    records = json.load(f)
BEACONS_FILE = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data/shaadi_visited_beacons.json')
INBOUND_FILE = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data/shaadi_inbound_warm_leads.json')

beacons_data = {}
if os.path.exists(BEACONS_FILE):
    try:
        with open(BEACONS_FILE, 'r', encoding='utf-8') as f:
            beacons_data = json.load(f)
    except:
        pass

inbound_leads = {}
if os.path.exists(INBOUND_FILE):
    try:
        with open(INBOUND_FILE, 'r', encoding='utf-8') as f:
            inbound_leads = json.load(f)
    except:
        pass

beacons_count = len(beacons_data)
inbound_count = len(inbound_leads)


json_data_str = json.dumps(records)

total_eval = len(records)
delivered_count = len([r for r in records if r.get('Delivery_Status') in ['Delivered', 'Declined', 'Accepted']])
viewed_count = len([r for r in records if r.get('Viewed_Status') == 'Viewed' and r.get('Delivery_Status') != 'Declined'])
unopened_count = len([r for r in records if r.get('Delivery_Status') == 'Delivered' and r.get('Viewed_Status') != 'Viewed'])
declined_count = len([r for r in records if r.get('Delivery_Status') == 'Declined'])
accepted_count = len([r for r in records if r.get('Delivery_Status') == 'Accepted'])
in_queue_count = len([r for r in records if r.get('Delivery_Status') == 'In Queue'])

# Compute dynamic date counts
date_counts = {}
for r in records:
    d = r.get('Sent_Date') or 'Unscheduled'
    date_counts[d] = date_counts.get(d, 0) + 1

import re
valid_dates = sorted([d for d in date_counts.keys() if d and re.match(r'^\d{4}-\d{2}-\d{2}$', d)])
latest_date = valid_dates[-1] if valid_dates else '2026-10-28'
today_count = date_counts.get(latest_date, 0)
yesterday_date = valid_dates[-2] if len(valid_dates) >= 2 else '2026-10-27'
yesterday_count = date_counts.get(yesterday_date, 0)

# Dynamic batch counts
batch_counts = {}
for r in records:
    b = r.get('Batch') or 'Unassigned'
    batch_counts[b] = batch_counts.get(b, 0) + 1

date_options_list = [f'<option value="">All Dates ({total_eval} Profiles)</option>']
for d in valid_dates[::-1]:
    cnt = date_counts[d]
    if d == latest_date:
        date_options_list.append(f'<option value="{d}">{d} (Latest • {cnt} Profiles)</option>')
    else:
        date_options_list.append(f'<option value="{d}">{d} ({cnt} Profiles)</option>')
for d, cnt in date_counts.items():
    if d not in valid_dates:
        date_options_list.append(f'<option value="{d}">{d} ({cnt} Profiles)</option>')
date_options_str = '\n          '.join(date_options_list)

batch_options_list = ['<option value="">All Batches</option>']
for b, cnt in sorted(batch_counts.items(), key=lambda x: -x[1]):
    batch_options_list.append(f'<option value="{b}">{b} ({cnt})</option>')
batch_options_str = '\n          '.join(batch_options_list)

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0">
  <title>💍 Shaadi.com Master Outreach & Astro Lakehouse Dashboard</title>
  
  <!-- Mobile Web App & PWA App Icons -->
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="apple-mobile-web-app-title" content="Shaadi Live">
  <meta name="application-name" content="Shaadi Live">
  <meta name="theme-color" content="#0b0f19">
  <meta name="msapplication-TileColor" content="#0b0f19">
  
  <!-- Favicons & Touch Icons -->
  <link rel="icon" type="image/png" sizes="32x32" href="favicon.png">
  <link rel="icon" type="image/png" sizes="192x192" href="shaadi_app_icon_192.png">
  <link rel="icon" type="image/png" sizes="512x512" href="shaadi_app_icon.png">
  <link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
  <link rel="apple-touch-icon" href="shaadi_app_icon.png">
  <link rel="manifest" href="manifest.json">
  <!-- Tailwind CSS & Lucide Icons -->
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');
    body {{ font-family: 'Outfit', sans-serif; background: #0b0f19; color: #f1f5f9; }}
    .glass-card {{ background: rgba(17, 24, 39, 0.85); backdrop-filter: blur(12px); border: 1px solid rgba(255, 255, 255, 0.08); }}
    .custom-scrollbar::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    .custom-scrollbar::-webkit-scrollbar-thumb {{ background: #334155; border-radius: 4px; }}
    .preset-pill {{ transition: all 0.2s ease; cursor: pointer; }}
    .preset-pill:hover {{ transform: translateY(-1px); }}
    .preset-pill.active {{ background-color: #4f46e5 !important; color: white !important; border-color: #6366f1 !important; }}
  </style>
</head>
<body class="min-h-screen p-4 md:p-8 flex flex-col justify-between">
  <!-- Top Header -->
  <!-- Dual Engine Dashboard Navigation -->
  <div class="flex flex-wrap items-center gap-3 mb-6 bg-slate-900/60 p-2 rounded-xl border border-slate-800 w-fit">
    <a href="Shaadi_Suite_Portal.html" class="px-4 py-2 rounded-lg text-xs font-bold bg-gradient-to-r from-purple-600 to-indigo-600 text-white shadow-md shadow-purple-500/25 transition flex items-center gap-1.5 ring-1 ring-white/20">
      👑 Unified Suite Portal
    </a>
    <a href="Shaadi_Live_Dashboard.html" class="px-4 py-2 rounded-lg text-xs font-bold bg-indigo-600 text-white shadow-md shadow-indigo-500/25 transition flex items-center gap-2">
      <img src="shaadi_app_icon.png" class="w-4 h-4 rounded-md object-cover inline" /> Automated Batches ({total_eval} Profiles)
    </a>
    <a href="Shaadi_Next_200_Queue.html" class="px-4 py-2 rounded-lg text-xs font-semibold text-slate-400 hover:text-white hover:bg-slate-800/80 transition flex items-center gap-1.5">
      🚀 Next 200 Queue <span class="px-1.5 py-0.5 rounded bg-sky-500/20 text-sky-400 font-bold text-[10px]">Validate & Replace</span>
    </a>
    <a href="Shaadi_Visual_Curation_Deck.html" class="px-4 py-2 rounded-lg text-xs font-semibold text-slate-400 hover:text-white hover:bg-slate-800/80 transition flex items-center gap-1.5">
      🌟 High-Profile Visual Deck <span class="px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-400 font-bold text-[10px]">Tier 1 >15L</span>
    </a>
    <a href="Shaadi_Before_Batch_Dashboard.html" class="px-4 py-2 rounded-lg text-xs font-semibold text-slate-400 hover:text-white hover:bg-slate-800/80 transition flex items-center gap-1.5">
      📜 Before-Batch Manual Outreach (426 Profiles) <span class="px-1.5 py-0.5 rounded bg-emerald-500/20 text-emerald-400 font-bold text-[10px]">29 Accepted</span>
    </a>
    <a href="Shaadi_180_Elite_33_Gunas_Review.html" class="px-4 py-2 rounded-lg text-xs font-bold bg-gradient-to-r from-amber-500 to-amber-600 text-slate-950 shadow-md shadow-amber-500/25 transition flex items-center gap-1.5 ring-1 ring-white/20">
      ⭐ Elite 180 (33.0 / 36 Gunas) <span class="px-1.5 py-0.5 rounded bg-slate-950/40 text-amber-200 font-black text-[10px]">180 Curated</span>
    </a>
    <a href="Shaadi_Visitor_Beacon_Tracker.html" class="px-4 py-2 rounded-lg text-xs font-semibold text-slate-400 hover:text-white hover:bg-slate-800/80 transition flex items-center gap-1.5">
      📡 Visitor Beacon Tracker
    </a>
  </div>

  <header class="mb-8">
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-6 border-b border-slate-800">
      <div>
        <div class="flex items-center gap-3">
          <div class="relative flex-shrink-0">
            <img src="shaadi_app_icon.png" alt="Shaadi Live App Icon" class="w-13 h-13 md:w-14 md:h-14 rounded-2xl shadow-xl shadow-indigo-500/30 ring-1 ring-white/20 object-cover" onerror="this.onerror=null; this.src='shaadi_app_icon_192.png';" />
            <div class="absolute -bottom-1 -right-1 w-4 h-4 bg-emerald-500 border-2 border-slate-900 rounded-full" title="Real-time Active"></div>
          </div>
          <div>
            <h1 class="text-2xl md:text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white via-slate-200 to-indigo-300">
              Shaadi.com Master Outreach & Astro Lakehouse
            </h1>
            <p class="text-sm text-slate-400 mt-0.5">
              Target Candidate: <span class="text-indigo-400 font-semibold">Pradeep Thallapelly</span> • Senior Data Engineer (Remote, ₹20–30L) • Krittika / Vrishabh (Max: 31.5)
            </p>
          </div>
        </div>
      </div>
      <div class="flex flex-wrap items-center gap-2">
        <span class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
          <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span> Hourly Refresh Active
        </span>
        <a href="file:///home/upc/Documents/Shaadi_Outreach_Master_Tracker.xlsx" download class="px-3.5 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-medium transition shadow-md flex items-center gap-1.5">
          📊 Open Excel Tracker
        </a>
      </div>
    </div>
  </header>


  <!-- Main View Mode Switcher: Master Tracker vs. Decline Intelligence -->
  <div class="flex flex-wrap items-center gap-3 mb-6 p-2 bg-slate-900/90 rounded-2xl border border-slate-800 w-fit shadow-xl">
    <button onclick="switchMainTab('tracker')" id="btn-tab-tracker" class="px-5 py-2.5 rounded-xl text-xs font-bold bg-indigo-600 text-white shadow-lg shadow-indigo-500/25 transition flex items-center gap-2">
      <span>💍</span> Master Outreach Directory ({total_eval} Profiles)
    </button>
    <button onclick="switchMainTab('decline')" id="btn-tab-decline" class="px-5 py-2.5 rounded-xl text-xs font-bold text-rose-300 hover:text-white bg-rose-950/40 hover:bg-rose-900/60 border border-rose-500/30 transition flex items-center gap-2">
      <span>📉</span> Decline Intelligence &amp; Pattern Analyzer ({declined_count} Passes)
    </button>
  </div>

  <!-- CONTAINER 1: MASTER TRACKER VIEW -->
  <div id="view-tracker">
  <!-- Elite 180 Celestial Ceiling Hero Callout -->
  <div class="glass-card p-4 rounded-2xl mb-8 border border-amber-500/30 glow-gold relative overflow-hidden flex flex-col md:flex-row md:items-center justify-between gap-4">
    <div class="flex items-center gap-3.5">
      <div class="w-12 h-12 rounded-2xl bg-amber-500/20 border border-amber-500/30 flex items-center justify-center text-2xl flex-shrink-0 shadow-lg shadow-amber-500/20">
        ⭐
      </div>
      <div>
        <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[10px] font-black uppercase tracking-wider bg-amber-500/20 text-amber-300 border border-amber-500/30 mb-1">
          <span>✨ Celestial Ceiling Pool</span>
          <span>•</span>
          <span>33.0 / 36 Gunas (Param Uttama)</span>
        </div>
        <h3 class="text-base font-bold text-white">Elite 180 Verified Candidates • Diversification Review Hub</h3>
        <p class="text-xs text-slate-300">180 Verified Top-Tier Matches: 113 Fresh in Queue for Tomorrow + 67 Contacted &amp; Tracked.</p>
      </div>
    </div>
    <div class="flex items-center gap-2">
      <a href="Shaadi_180_Elite_33_Gunas_Review.html" class="px-4 py-2.5 rounded-xl font-bold text-xs bg-gradient-to-r from-amber-400 to-amber-500 text-slate-950 hover:brightness-110 shadow-lg shadow-amber-500/25 transition flex items-center gap-1.5 whitespace-nowrap">
        <span>⭐ Open 180 Review Hub (All 180)</span> ↗
      </a>
      <a href="Shaadi_180_Elite_33_Gunas_Curation.xlsx" class="px-3.5 py-2.5 rounded-xl font-semibold text-xs bg-slate-800 hover:bg-slate-700 text-slate-200 border border-white/10 transition flex items-center gap-1 whitespace-nowrap">
        📊 Excel
      </a>
    </div>
  </div>

  <!-- Metric KPI Cards -->
  <section class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-8">
    <div class="glass-card p-4 rounded-2xl relative overflow-hidden">
      <div class="absolute -right-4 -bottom-4 w-16 h-16 bg-blue-500/10 rounded-full blur-xl"></div>
      <p class="text-xs text-slate-400 font-medium">Delivered Invites</p>
      <h3 id="kpi-delivered" class="text-2xl font-bold text-blue-400 mt-1">{delivered_count}</h3>
      <span class="text-[10px] text-blue-400 font-medium">100% 200 OK Paced</span>
    </div>

    <div class="glass-card p-4 rounded-2xl relative overflow-hidden border border-cyan-500/30">
      <div class="absolute -right-4 -bottom-4 w-16 h-16 bg-cyan-500/10 rounded-full blur-xl"></div>
      <p class="text-xs text-cyan-300 font-medium">👁️ Viewed</p>
      <h3 id="kpi-viewed" class="text-2xl font-bold text-cyan-400 mt-1">{viewed_count}</h3>
      <span class="text-[10px] text-cyan-400 font-medium">Active Consideration</span>
    </div>

    <div class="glass-card p-4 rounded-2xl relative overflow-hidden">
      <div class="absolute -right-4 -bottom-4 w-16 h-16 bg-amber-500/10 rounded-full blur-xl"></div>
      <p class="text-xs text-slate-400 font-medium">⏳ Not Yet Viewed</p>
      <h3 id="kpi-unopened" class="text-2xl font-bold text-amber-400 mt-1">{unopened_count}</h3>
      <span class="text-[10px] text-amber-400 font-medium">Unopened / In Transit</span>
    </div>

    <div class="glass-card p-4 rounded-2xl relative overflow-hidden">
      <div class="absolute -right-4 -bottom-4 w-16 h-16 bg-rose-500/10 rounded-full blur-xl"></div>
      <p class="text-xs text-slate-400 font-medium">❌ Declined</p>
      <h3 id="kpi-declined" class="text-2xl font-bold text-rose-400 mt-1">{declined_count}</h3>
      <span class="text-[10px] text-rose-400 font-medium">Explicit Pass</span>
    </div>

    <div class="glass-card p-4 rounded-2xl relative overflow-hidden">
      <div class="absolute -right-4 -bottom-4 w-16 h-16 bg-emerald-500/10 rounded-full blur-xl"></div>
      <p class="text-xs text-slate-400 font-medium">🎉 Accepted</p>
      <h3 id="kpi-accepted" class="text-2xl font-bold text-emerald-400 mt-1">{accepted_count}</h3>
      <span class="text-[10px] text-emerald-400 font-medium">Ready for Chat</span>
    </div>

    <div class="glass-card p-4 rounded-2xl relative overflow-hidden">
      <div class="absolute -right-4 -bottom-4 w-16 h-16 bg-purple-500/10 rounded-full blur-xl"></div>
      <p class="text-xs text-slate-400 font-medium">Total Pool</p>
      <h3 id="kpi-total" class="text-2xl font-bold text-purple-400 mt-1">{total_eval}</h3>
      <span class="text-[10px] text-purple-400 font-medium">{today_count} Today • {yesterday_count} Yesterday</span>
    </div>
  </section>

  <!-- Interactive Slicers & Comprehensive Filters -->
  <section class="glass-card p-6 rounded-2xl mb-8">
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-3 mb-4 pb-3 border-b border-slate-800/80">
      <div>
        <h2 class="text-base font-semibold text-white flex items-center gap-2">
          <span>⚡</span> Multi-Dimensional Lakehouse Filters & Slicers
        </h2>
        <p class="text-xs text-slate-400 mt-0.5">Filter by date, batch, caste, location, salary, family, and astrology</p>
      </div>
      <div class="flex items-center gap-2">
        <button id="reset-btn" class="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white rounded-lg text-xs font-medium transition border border-slate-700 flex items-center gap-1.5">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/></svg>
          Reset All Filters
        </button>
      </div>
    </div>

    <!-- Quick Preset Filter Pills -->
    <div class="flex flex-wrap items-center gap-2 mb-5 pb-3 border-b border-slate-800/50">
      <span class="text-[11px] text-slate-400 font-medium uppercase tracking-wider mr-1">Quick Views:</span>
      <button onclick="setPreset('all')" class="preset-pill active px-3 py-1 rounded-full text-xs font-medium bg-slate-800 text-slate-300 border border-slate-700" data-preset="all">
        ⚡ All {total_eval} Profiles
      </button>
      <button onclick="setPreset('today')" class="preset-pill px-3 py-1 rounded-full text-xs font-medium bg-slate-800 text-slate-300 border border-slate-700" data-preset="today">
        🔥 {latest_date} Latest ({today_count})
      </button>
      <button onclick="setPreset('batch5')" class="preset-pill px-3 py-1 rounded-full text-xs font-medium bg-amber-500/15 text-amber-300 border border-amber-500/30" data-preset="batch5">
        ⭐ Batch 5 (Special Affluent)
      </button>
      <button onclick="setPreset('hyderabad')" class="preset-pill px-3 py-1 rounded-full text-xs font-medium bg-slate-800 text-slate-300 border border-slate-700" data-preset="hyderabad">
        🏙️ Hyderabad Matches
      </button>
      <button onclick="setPreset('software')" class="preset-pill px-3 py-1 rounded-full text-xs font-medium bg-slate-800 text-slate-300 border border-slate-700" data-preset="software">
        💻 Software Developers
      </button>
      <button onclick="setPreset('high-income')" class="preset-pill px-3 py-1 rounded-full text-xs font-medium bg-slate-800 text-slate-300 border border-slate-700" data-preset="high-income">
        💰 High Income (20L - 50L+)
      </button>
      <button onclick="setPreset('uttama')" class="preset-pill px-3 py-1 rounded-full text-xs font-medium bg-purple-500/15 text-purple-300 border border-purple-500/30" data-preset="uttama">
        🪐 Uttama Tier (>= 28 Gunas)
      </button>
      <button onclick="setPreset('viewed')" class="preset-pill px-3 py-1 rounded-full text-xs font-medium bg-cyan-500/15 text-cyan-300 border border-cyan-500/30" data-preset="viewed">
        👁️ Viewed Profiles ({viewed_count})
      </button>
    </div>

    <!-- Filter Grid Row 1: Dispatch, Batch & Timing -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-6 gap-3 text-xs mb-3">
      <!-- Date Sent -->
      <div>
        <label class="block text-slate-400 font-medium mb-1">📅 Sent Date</label>
        <select id="date-select" class="w-full bg-slate-900/90 border border-slate-700/80 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-indigo-500 transition">
          {date_options_str}
        </select>
      </div>

      <!-- Batch Filter -->
      <div>
        <label class="block text-slate-400 font-medium mb-1">🎯 Batch Sent</label>
        <select id="batch-select" class="w-full bg-slate-900/90 border border-slate-700/80 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-indigo-500 transition">
          {batch_options_str}
        </select>
      </div>

      <!-- Outreach Status -->
      <div>
        <label class="block text-slate-400 font-medium mb-1">📡 Outreach Status</label>
        <select id="status-select" class="w-full bg-slate-900/90 border border-slate-700/80 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-indigo-500 transition">
          <option value="">All Statuses ({total_eval})</option>
          <option value="Viewed">👁️ Viewed by Candidate ({viewed_count})</option>
          <option value="Unopened">⏳ Not Yet Viewed ({unopened_count})</option>
          <option value="In Queue">⏱️ In Queue ({in_queue_count})</option>
          <option value="Declined">❌ Declined ({declined_count})</option>
          <option value="Accepted">🎉 Accepted ({accepted_count})</option>
        </select>
      </div>

      <!-- Managed By -->
      <div>
        <label class="block text-slate-400 font-medium mb-1">👥 Managed By</label>
        <select id="managed-select" class="w-full bg-slate-900/90 border border-slate-700/80 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-indigo-500 transition">
          <option value="">All Managers</option>
          <option value="Self">Self Managed</option>
          <option value="Parent">Parent / Guardian</option>
          <option value="Sibling">Sibling Managed</option>
        </select>
      </div>

      <!-- Min Kundali Score Slider -->
      <div>
        <div class="flex justify-between font-medium mb-1">
          <label class="text-slate-400">🪐 Min Kundali:</label>
          <span id="score-val" class="text-indigo-400 font-semibold">All Scores (0 - 36)</span>
        </div>
        <input type="range" id="score-slider" min="0" max="36" step="0.5" value="0" 
               class="w-full accent-indigo-500 cursor-pointer mt-1">
      </div>

      <!-- Search Input -->
      <div>
        <label class="block text-slate-400 font-medium mb-1">🔍 Search Anything</label>
        <input type="text" id="search-input" placeholder="Name, ID, City, Job, Caste..." 
               class="w-full bg-slate-900/90 border border-slate-700/80 rounded-xl px-3 py-2 text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition">
      </div>
    </div>

    <!-- Filter Grid Row 2: Demographics, Career & Family -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-3 text-xs">
      <!-- Community & Caste -->
      <div>
        <label class="block text-slate-400 font-medium mb-1">🏛️ Community & Caste</label>
        <select id="community-select" class="w-full bg-slate-900/90 border border-slate-700/80 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-indigo-500 transition">
          <option value="">All Communities & Castes</option>
          <optgroup label="Languages / Regions">
            <option value="telugu">Telugu</option>
            <option value="tamil">Tamil</option>
            <option value="hindi">Hindi</option>
            <option value="marathi">Marathi</option>
            <option value="kannada">Kannada</option>
            <option value="malayalam">Malayalam</option>
          </optgroup>
          <optgroup label="Prominent Castes">
            <option value="kapu">Kapu</option>
            <option value="reddy">Reddy</option>
            <option value="goud">Goud</option>
            <option value="brahmin">Brahmin</option>
            <option value="kayastha">Kayastha</option>
            <option value="baniya">Baniya / Agarwal</option>
            <option value="kshatriya">Kshatriya</option>
            <option value="96 kuli maratha">96 Kuli Maratha</option>
            <option value="arya vysya">Arya Vysya</option>
            <option value="arora">Arora</option>
          </optgroup>
        </select>
      </div>

      <!-- Location / City -->
      <div>
        <label class="block text-slate-400 font-medium mb-1">📍 Location & City</label>
        <select id="location-select" class="w-full bg-slate-900/90 border border-slate-700/80 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-indigo-500 transition">
          <option value="">All Locations</option>
          <option value="hyderabad">Hyderabad (67 Profiles)</option>
          <option value="bengaluru">Bengaluru (27 Profiles)</option>
          <option value="chennai">Chennai (12 Profiles)</option>
          <option value="mumbai">Mumbai (13 Profiles)</option>
          <option value="delhi-ncr">Delhi / NCR / Noida / Gurugram</option>
          <option value="pune">Pune</option>
          <option value="abroad">Abroad / Global (USA, UK, Europe, SG)</option>
          <option value="other">Other Indian Cities</option>
        </select>
      </div>

      <!-- Profession -->
      <div>
        <label class="block text-slate-400 font-medium mb-1">💼 Profession</label>
        <select id="profession-select" class="w-full bg-slate-900/90 border border-slate-700/80 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-indigo-500 transition">
          <option value="">All Professions</option>
          <option value="software">Software / IT / Developer (76 Profiles)</option>
          <option value="finance">Finance / CA / Accounting (20 Profiles)</option>
          <option value="manager">Manager / Lead / Consultant (38 Profiles)</option>
          <option value="doctor">Doctor / Healthcare / Dentist (12 Profiles)</option>
          <option value="creative">Designer / Creative / Media</option>
          <option value="engineer">Engineering (Non-IT)</option>
          <option value="not working">Not working / Homemaker</option>
        </select>
      </div>

      <!-- Salary Bracket -->
      <div>
        <label class="block text-slate-400 font-medium mb-1">💰 Annual Salary</label>
        <select id="salary-select" class="w-full bg-slate-900/90 border border-slate-700/80 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-indigo-500 transition">
          <option value="">All Salaries</option>
          <option value="30-50l+">INR 30 Lakh to 50 Lakh+ / USD</option>
          <option value="20-30l">INR 20 Lakh to 30 Lakh</option>
          <option value="15-20l">INR 15 Lakh to 20 Lakh</option>
          <option value="10-15l">INR 10 Lakh to 15 Lakh</option>
          <option value="under-10l">INR 4 Lakh to 10 Lakh</option>
          <option value="undisclosed">Undisclosed / Not Specified</option>
        </select>
      </div>

      <!-- Siblings & Family -->
      <div>
        <label class="block text-slate-400 font-medium mb-1">👨‍👩‍👧 Siblings & Family</label>
        <select id="family-select" class="w-full bg-slate-900/90 border border-slate-700/80 rounded-xl px-3 py-2 text-white focus:outline-none focus:border-indigo-500 transition">
          <option value="">All Family Structures</option>
          <option value="single-child">Only Daughter / 0 Siblings</option>
          <option value="has-sister">Has Sister(s) (1+ Sister)</option>
          <option value="has-brother">Has Brother(s) (1+ Brother)</option>
          <option value="affluent">Affluent / Upper Middle Class</option>
          <option value="nuclear">Nuclear Family</option>
          <option value="joint">Joint Family</option>
        </select>
      </div>
    </div>
  </section>

  <!-- Interactive Charts Row -->
  <section class="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
    <div class="glass-card p-5 rounded-2xl">
      <h3 class="text-sm font-semibold text-slate-200 mb-3 flex items-center justify-between">
        <span>Astro Score Distribution</span>
        <span class="text-[10px] text-slate-400">Gunas (Max 31.5)</span>
      </h3>
      <div class="h-48">
        <canvas id="chart-scores"></canvas>
      </div>
    </div>

    <div class="glass-card p-5 rounded-2xl">
      <h3 class="text-sm font-semibold text-slate-200 mb-3 flex items-center justify-between">
        <span>Community Breakdown</span>
        <span class="text-[10px] text-slate-400">Mother Tongue</span>
      </h3>
      <div class="h-48">
        <canvas id="chart-languages"></canvas>
      </div>
    </div>

    <div class="glass-card p-5 rounded-2xl">
      <h3 class="text-sm font-semibold text-slate-200 mb-3 flex items-center justify-between">
        <span>Profile Management</span>
        <span class="text-[10px] text-slate-400">Posted By</span>
      </h3>
      <div class="h-48">
        <canvas id="chart-managed"></canvas>
      </div>
    </div>
  </section>

  <!-- Data Table Section -->
  <section class="glass-card p-6 rounded-2xl">
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-4 pb-3 border-b border-slate-800">
      <div>
        <h2 class="text-base font-semibold text-white flex items-center gap-2">
          <span>📋</span> Matches Directory (<span id="results-count" class="text-indigo-400">{total_eval}</span> Profiles Showing)
        </h2>
        <p class="text-xs text-slate-400 mt-0.5">Click any candidate name, profile ID, or "Open Profile" button to view live on Shaadi.com.</p>
      </div>
      <div class="text-xs text-slate-400">
        Showing filtered results sorted by <span class="text-slate-200 font-medium">Kundali Score Descending</span>
      </div>
    </div>

    <div class="overflow-x-auto custom-scrollbar">
      <table class="w-full text-left border-collapse text-xs">
        <thead>
          <tr class="border-b border-slate-800 text-slate-400 font-medium">
            <th class="py-3 px-3">#</th>
            <th class="py-3 px-3">Batch & Date</th>
            <th class="py-3 px-3">Score & Tier</th>
            <th class="py-3 px-3">Photo & Candidate</th>
            <th class="py-3 px-3">Manager</th>
            <th class="py-3 px-3">Community & Location</th>
            <th class="py-3 px-3">Profession & Salary</th>
            <th class="py-3 px-3">Siblings & Family</th>
            <th class="py-3 px-3">Status</th>
            <th class="py-3 px-3 text-right">Actions</th>
          </tr>
        </thead>
        <tbody id="table-body" class="divide-y divide-slate-800/60">
          <!-- Dynamically Populated by JS -->
        </tbody>
      </table>
    </div>
  </section>


  </div> <!-- END view-tracker -->

  <!-- CONTAINER 2: DECLINE INTELLIGENCE & PATTERN ANALYZER VIEW -->
  <div id="view-decline" class="hidden">
    <!-- Decline Hero Diagnostic Barometer -->
    <section class="glass-card rounded-3xl p-6 md:p-8 border border-rose-500/30 mb-8 relative overflow-hidden">
      <div class="absolute -right-16 -top-16 w-80 h-80 bg-rose-500/10 rounded-full blur-3xl pointer-events-none"></div>
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-6 relative z-10">
        <div>
          <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-black uppercase tracking-wider bg-rose-500/15 text-rose-300 border border-rose-500/30 mb-3">
            <span>📉 Forensic Dropoff Analytics</span>
            <span class="w-1.5 h-1.5 rounded-full bg-rose-400"></span>
            <span>Root Cause Breakdown for {declined_count} Declines</span>
          </div>
          <h1 class="text-2xl md:text-3xl font-black text-white tracking-tight leading-tight mb-2">
            Decline Intelligence &amp; Pattern Discovery Engine
          </h1>
          <p class="text-xs md:text-sm text-slate-300 max-w-3xl leading-relaxed">
            Forensic analysis of all <strong>{declined_count} declined profiles</strong> across geography, community endogamy, educational asymmetry, and outreach messaging. <strong>93.1% of declines (121/130)</strong> originated from early automated blast batches, whereas recent targeted batches reduced declines to only <strong>10–15%</strong>.
          </p>
        </div>

        <div class="flex items-center gap-3">
          <div class="px-5 py-3 rounded-2xl bg-slate-900/90 border border-white/10 text-center">
            <div class="text-[11px] text-slate-400 uppercase font-semibold">Total Declines</div>
            <div class="text-3xl font-black text-rose-400">{declined_count}</div>
            <div class="text-[10px] text-slate-400">35.1% of 370 total</div>
          </div>
          <div class="px-5 py-3 rounded-2xl bg-slate-900/90 border border-white/10 text-center">
            <div class="text-[11px] text-slate-400 uppercase font-semibold">Batch 1–5 Dropoff</div>
            <div class="text-3xl font-black text-amber-400">121</div>
            <div class="text-[10px] text-amber-400">93.1% of all passes</div>
          </div>
          <div class="px-5 py-3 rounded-2xl bg-slate-900/90 border border-white/10 text-center">
            <div class="text-[11px] text-slate-400 uppercase font-semibold">Targeted Batches</div>
            <div class="text-3xl font-black text-emerald-400">9</div>
            <div class="text-[10px] text-emerald-400">12.8% decline rate</div>
          </div>
        </div>
      </div>
    </section>

    <!-- 4 Forensic Root Cause Cards -->
    <section class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
      <div class="glass-card p-5 rounded-2xl border border-rose-500/20 relative">
        <div class="text-2xl mb-2">🏰</div>
        <h3 class="text-sm font-bold text-white mb-1">1. Orthodox Caste Endogamy</h3>
        <p class="text-[11px] text-slate-300 leading-relaxed mb-3">
          Strict upper-caste communities reject outside castes regardless of compatibility.
        </p>
        <div class="space-y-1 text-[11px] font-mono bg-slate-900/80 p-2.5 rounded-xl border border-white/5">
          <div class="flex justify-between"><span class="text-slate-400">Kshatriya:</span> <strong class="text-rose-400">75.0% pass</strong></div>
          <div class="flex justify-between"><span class="text-slate-400">Kurmi / Bunt:</span> <strong class="text-rose-400">75.0% pass</strong></div>
          <div class="flex justify-between"><span class="text-slate-400">Kapu:</span> <strong class="text-rose-400">70.0% pass</strong></div>
          <div class="flex justify-between"><span class="text-slate-400">Brahmin - Kulin:</span> <strong class="text-rose-400">66.7% pass</strong></div>
        </div>
        <div class="mt-2 text-[10px] text-emerald-400 font-semibold">✓ Fix: Exclude rigid endogamous castes</div>
      </div>

      <div class="glass-card p-5 rounded-2xl border border-amber-500/20 relative">
        <div class="text-2xl mb-2">🗺️</div>
        <h3 class="text-sm font-bold text-white mb-1">2. Geographic Distance</h3>
        <p class="text-[11px] text-slate-300 leading-relaxed mb-3">
          Distant East and North families pass because they resist relocating to South India.
        </p>
        <div class="space-y-1 text-[11px] font-mono bg-slate-900/80 p-2.5 rounded-xl border border-white/5">
          <div class="flex justify-between"><span class="text-slate-400">West Bengal:</span> <strong class="text-rose-400">69.2% pass</strong></div>
          <div class="flex justify-between"><span class="text-slate-400">Orissa:</span> <strong class="text-rose-400">62.5% pass</strong></div>
          <div class="flex justify-between"><span class="text-slate-400">Maharashtra:</span> <strong class="text-amber-400">41.5% pass</strong></div>
          <div class="flex justify-between"><span class="text-slate-400">Karnataka / Blr:</span> <strong class="text-emerald-400">22.9% pass</strong></div>
        </div>
        <div class="mt-2 text-[10px] text-emerald-400 font-semibold">✓ Fix: Target South &amp; Cosmopolitan hubs</div>
      </div>

      <div class="glass-card p-5 rounded-2xl border border-indigo-500/20 relative">
        <div class="text-2xl mb-2">🎓</div>
        <h3 class="text-sm font-bold text-white mb-1">3. Degree Preconception</h3>
        <p class="text-[11px] text-slate-300 leading-relaxed mb-3">
          Academic elitists (Doctors/CAs/MBAs) pass on "B.A" before seeing ₹20–30L salary.
        </p>
        <div class="space-y-1 text-[11px] font-mono bg-slate-900/80 p-2.5 rounded-xl border border-white/5">
          <div class="flex justify-between"><span class="text-slate-400">M.Sc:</span> <strong class="text-rose-400">53.8% pass</strong></div>
          <div class="flex justify-between"><span class="text-slate-400">PGDM / MCA:</span> <strong class="text-rose-400">50.0% pass</strong></div>
          <div class="flex justify-between"><span class="text-slate-400">MBA:</span> <strong class="text-amber-400">44.0% pass</strong></div>
          <div class="flex justify-between"><span class="text-slate-400">B.E / B.Tech:</span> <strong class="text-emerald-400">34.1% pass</strong></div>
        </div>
        <div class="mt-2 text-[10px] text-emerald-400 font-semibold">✓ Fix: Frame as B.A in Economics (KU)</div>
      </div>

      <div class="glass-card p-5 rounded-2xl border border-purple-500/20 relative">
        <div class="text-2xl mb-2">🤖</div>
        <h3 class="text-sm font-bold text-white mb-1">4. Cold Blast Messaging</h3>
        <p class="text-[11px] text-slate-300 leading-relaxed mb-3">
          Early Batch 1-5 messages were long and robotic ("scores 28.5 Gunas").
        </p>
        <div class="space-y-1 text-[11px] font-mono bg-slate-900/80 p-2.5 rounded-xl border border-white/5">
          <div class="flex justify-between"><span class="text-slate-400">Batch 2 Automated:</span> <strong class="text-rose-400">48.8% pass</strong></div>
          <div class="flex justify-between"><span class="text-slate-400">Batch 5 Affluent:</span> <strong class="text-rose-400">47.4% pass</strong></div>
          <div class="flex justify-between"><span class="text-slate-400">Exact 31 Tall Telugu:</span> <strong class="text-emerald-400">10.0% pass</strong></div>
          <div class="flex justify-between"><span class="text-slate-400">33.0 Gunas Curated:</span> <strong class="text-emerald-400">15.0% pass</strong></div>
        </div>
        <div class="mt-2 text-[10px] text-emerald-400 font-semibold">✓ Fix: High-EQ, humble conversational pitch</div>
      </div>
    </section>

    <!-- Decline Slicers & Filters -->
    <section class="glass-card p-6 rounded-2xl mb-8">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-3 mb-4 pb-3 border-b border-slate-800">
        <div>
          <h2 class="text-base font-semibold text-white flex items-center gap-2">
            <span>🔍</span> Decline Multi-Dimensional Filters
          </h2>
          <p class="text-xs text-slate-400 mt-0.5">Filter declined profiles by place, caste, community, degree, salary, manager, and batch</p>
        </div>
        <button onclick="resetDeclineFilters()" class="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-medium transition border border-slate-700">
          Reset Decline Filters
        </button>
      </div>

      <!-- Quick Preset Pills for Declines -->
      <div class="flex flex-wrap items-center gap-2 mb-4 pb-3 border-b border-slate-800/50 text-xs">
        <span class="text-[11px] text-slate-400 font-medium uppercase tracking-wider mr-1">Quick Views:</span>
        <button onclick="setDeclinePreset('all')" id="btn-dec-all" class="dec-pill px-3 py-1 rounded-full bg-rose-600 text-white font-semibold">
          All Declines ({declined_count})
        </button>
        <button onclick="setDeclinePreset('orthodox')" id="btn-dec-orthodox" class="dec-pill px-3 py-1 rounded-full bg-slate-800 text-slate-300 hover:text-white">
          🏰 Orthodox Castes (Kapu, Kshatriya, Brahmin)
        </button>
        <button onclick="setDeclinePreset('distant')" id="btn-dec-distant" class="dec-pill px-3 py-1 rounded-full bg-slate-800 text-slate-300 hover:text-white">
          🗺️ Distant Regions (Bengal, Orissa, North)
        </button>
        <button onclick="setDeclinePreset('high-degree')" id="btn-dec-degree" class="dec-pill px-3 py-1 rounded-full bg-slate-800 text-slate-300 hover:text-white">
          🎓 High Degrees (MBA, Doctors, M.Sc)
        </button>
        <button onclick="setDeclinePreset('high-salary')" id="btn-dec-salary" class="dec-pill px-3 py-1 rounded-full bg-slate-800 text-slate-300 hover:text-white">
          💰 High Salary (20L - 50L+)
        </button>
      </div>

      <!-- Filter Grid: Place, Caste, Salary, Education -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-6 gap-3 text-xs">
        <div>
          <label class="block text-slate-400 font-medium mb-1">📍 State / Region</label>
          <select id="decline-state-select" onchange="applyDeclineFilters()" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-white text-xs">
            <option value="">All States / Regions</option>
            <option value="Telangana">Telangana (35)</option>
            <option value="Maharashtra">Maharashtra (17)</option>
            <option value="Karnataka">Karnataka (11)</option>
            <option value="West Bengal">West Bengal (9)</option>
            <option value="Delhi-NCR">Delhi-NCR (8)</option>
            <option value="Tamil Nadu">Tamil Nadu (9)</option>
            <option value="Andhra Pradesh">Andhra Pradesh (7)</option>
            <option value="Orissa">Orissa (5)</option>
          </select>
        </div>

        <div>
          <label class="block text-slate-400 font-medium mb-1">🏛️ Caste / Community</label>
          <select id="decline-caste-select" onchange="applyDeclineFilters()" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-white text-xs">
            <option value="">All Castes</option>
            <option value="Kapu">Kapu (70% pass)</option>
            <option value="Kshatriya">Kshatriya (75% pass)</option>
            <option value="Kayastha">Kayastha</option>
            <option value="Baniya">Baniya</option>
            <option value="Goud">Goud</option>
            <option value="Brahmin">Brahmin</option>
            <option value="Kurmi">Kurmi (75% pass)</option>
            <option value="Bunt">Bunt / Shetty (75% pass)</option>
          </select>
        </div>

        <div>
          <label class="block text-slate-400 font-medium mb-1">🎓 Education Degree</label>
          <select id="decline-edu-select" onchange="applyDeclineFilters()" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-white text-xs">
            <option value="">All Degrees</option>
            <option value="B.Tech">B.E / B.Tech</option>
            <option value="MBA">MBA</option>
            <option value="M.Sc">M.Sc</option>
            <option value="Doctor">Doctors / MBBS</option>
            <option value="MCA">MCA / PGDM</option>
            <option value="Graduate">Graduate</option>
          </select>
        </div>

        <div>
          <label class="block text-slate-400 font-medium mb-1">💰 Annual Salary</label>
          <select id="decline-salary-select" onchange="applyDeclineFilters()" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-white text-xs">
            <option value="">All Income Brackets</option>
            <option value="30-50">30L to 50L+</option>
            <option value="20-30">20L to 30L</option>
            <option value="10-20">10L to 20L</option>
            <option value="under-10">Under 10L</option>
            <option value="not">Not Applicable / None</option>
          </select>
        </div>

        <div>
          <label class="block text-slate-400 font-medium mb-1">👤 Managed By</label>
          <select id="decline-managed-select" onchange="applyDeclineFilters()" class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-white text-xs">
            <option value="">All Managers</option>
            <option value="Self">Self Managed</option>
            <option value="Parent">Parent / Guardian</option>
          </select>
        </div>

        <div>
          <label class="block text-slate-400 font-medium mb-1">🔍 Search Candidate</label>
          <input type="text" id="decline-search" oninput="applyDeclineFilters()" placeholder="Name, city, caste..." class="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-white text-xs focus:outline-none focus:border-rose-500">
        </div>
      </div>
    </section>

    <!-- Decline Profiles Directory Table -->
    <section class="glass-card p-6 rounded-2xl mb-8">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-4 pb-3 border-b border-slate-800">
        <div>
          <h2 class="text-base font-semibold text-white flex items-center gap-2">
            <span>📋</span> Declined Profiles Audit Log (<span id="decline-count-badge" class="text-rose-400 font-bold">{declined_count}</span> Profiles)
          </h2>
          <p class="text-xs text-slate-400 mt-0.5">Click any candidate to review their profile or inspect the exact message pitch sent.</p>
        </div>
      </div>

      <div class="overflow-x-auto custom-scrollbar">
        <table class="w-full text-left border-collapse text-xs">
          <thead>
            <tr class="border-b border-slate-800 text-slate-400 font-medium">
              <th class="py-3 px-3">#</th>
              <th class="py-3 px-3">Candidate &amp; Photo</th>
              <th class="py-3 px-3">Score &amp; Batch</th>
              <th class="py-3 px-3">Community &amp; Caste</th>
              <th class="py-3 px-3">Location</th>
              <th class="py-3 px-3">Education &amp; Career</th>
              <th class="py-3 px-3">Annual Salary</th>
              <th class="py-3 px-3">Identified Root Cause</th>
              <th class="py-3 px-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody id="decline-table-body" class="divide-y divide-slate-800/60">
            <!-- Dynamically populated by JS -->
          </tbody>
        </table>
      </div>
    </section>
  </div> <!-- END view-decline -->

  <!-- Message Preview Modal -->
  <div id="msg-modal" class="fixed inset-0 bg-black/75 backdrop-blur-sm z-50 hidden flex items-center justify-center p-4">
    <div class="glass-card max-w-xl w-full p-6 rounded-2xl border border-slate-700/80 shadow-2xl">
      <div class="flex items-center justify-between pb-4 mb-4 border-b border-slate-800">
        <div>
          <h3 id="modal-name" class="font-bold text-white text-base">Message Sent</h3>
          <p id="modal-sub" class="text-xs text-slate-400">Customized High-EQ Outreach Pitch</p>
        </div>
        <button onclick="closeModal()" class="text-slate-400 hover:text-white transition text-lg">&times;</button>
      </div>
      <div class="bg-slate-900/90 rounded-xl p-4 border border-slate-800 text-xs text-slate-200 whitespace-pre-wrap leading-relaxed max-h-80 overflow-y-auto" id="modal-text">
        <!-- Message Content -->
      </div>
      <div class="mt-4 flex justify-end gap-2">
        <button onclick="copyModalMsg()" id="modal-copy-btn" class="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-xs font-medium transition flex items-center gap-1.5 shadow-md shadow-indigo-500/20">
          📋 Copy Text
        </button>
        <button onclick="closeModal()" class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-xl text-xs font-medium transition">
          Close
        </button>
      </div>
    </div>
  </div>

  <!-- Photo Lightbox Modal (Option A: High-Res Multi-Photo Gallery) -->
  <div id="photo-modal" class="fixed inset-0 bg-black/85 backdrop-blur-md z-50 hidden flex items-center justify-center p-3 sm:p-6" onclick="if(event.target === this) closePhotoModal()">
    <div class="glass-card max-w-3xl w-full p-4 sm:p-6 rounded-2xl border border-slate-700/80 shadow-2xl flex flex-col max-h-[92vh] overflow-hidden" onclick="event.stopPropagation()">
      <!-- Modal Header -->
      <div class="flex items-center justify-between pb-3 mb-3 border-b border-slate-800 flex-shrink-0">
        <div class="flex items-center gap-3">
          <div id="photo-modal-avatar-preview" class="w-10 h-10 rounded-xl bg-slate-800 flex items-center justify-center font-bold text-white text-xs border border-slate-700 overflow-hidden flex-shrink-0"></div>
          <div>
            <div class="flex items-center gap-2">
              <h3 id="photo-modal-name" class="font-bold text-white text-base">Candidate Name</h3>
              <span id="photo-modal-kundali" class="px-2 py-0.5 rounded text-[11px] font-bold bg-purple-500/10 text-purple-400 border border-purple-500/30">31.5 / 36</span>
            </div>
            <div class="text-xs text-slate-400 flex items-center gap-2 mt-0.5">
              <span id="photo-modal-id" class="font-mono text-indigo-400">Profile ID</span>
              <span>•</span>
              <span id="photo-modal-sub">Age • Profession • City</span>
            </div>
          </div>
        </div>
        <div class="flex items-center gap-2">
          <a id="photo-modal-link" href="#" target="_blank" rel="noopener noreferrer" class="px-3 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-xs font-medium transition flex items-center gap-1 shadow-sm">
            <span>Open Profile</span>
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/></svg>
          </a>
          <button onclick="closePhotoModal()" class="w-8 h-8 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white transition flex items-center justify-center text-xl font-bold cursor-pointer">&times;</button>
        </div>
      </div>

      <!-- Main Photo Display Area -->
      <div class="relative flex-1 min-h-[350px] max-h-[64vh] bg-slate-950/80 rounded-xl border border-slate-800 flex items-center justify-center overflow-hidden p-2">
        <!-- Main Image -->
        <img id="photo-modal-img" src="" alt="Candidate Photo" class="max-h-full max-w-full object-contain rounded-lg shadow-2xl transition duration-200" />
        
        <!-- Empty / No Photo Fallback State -->
        <div id="photo-modal-empty" class="hidden flex-col items-center justify-center p-8 text-center">
          <div class="w-16 h-16 rounded-full bg-slate-800/80 border border-slate-700 flex items-center justify-center text-3xl mb-3">
            📷
          </div>
          <h4 id="photo-empty-title" class="text-white font-semibold text-sm mb-1">No Public Photo Available</h4>
          <p id="photo-empty-desc" class="text-xs text-slate-400 max-w-sm mb-4">Candidate has photo privacy set to 'Photo Request' or only visible upon express connection.</p>
          <a id="photo-empty-btn" href="#" target="_blank" rel="noopener noreferrer" class="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-xs font-medium transition flex items-center gap-1.5 shadow-sm">
            Request / View on Shaadi.com ↗
          </a>
        </div>

        <!-- Prev Navigation Button -->
        <button id="photo-prev-btn" onclick="prevPhoto()" class="absolute left-3 top-1/2 -translate-y-1/2 w-10 h-10 rounded-full bg-black/60 hover:bg-black/80 text-white border border-white/20 backdrop-blur-md flex items-center justify-center text-lg transition shadow-lg opacity-80 hover:opacity-100 cursor-pointer">
          &#10094;
        </button>

        <!-- Next Navigation Button -->
        <button id="photo-next-btn" onclick="nextPhoto()" class="absolute right-3 top-1/2 -translate-y-1/2 w-10 h-10 rounded-full bg-black/60 hover:bg-black/80 text-white border border-white/20 backdrop-blur-md flex items-center justify-center text-lg transition shadow-lg opacity-80 hover:opacity-100 cursor-pointer">
          &#10095;
        </button>

        <!-- Counter Pill -->
        <div id="photo-modal-counter" class="absolute bottom-3 left-1/2 -translate-x-1/2 px-3 py-1 bg-black/70 backdrop-blur-md text-white text-xs font-mono font-medium rounded-full border border-white/10 shadow-lg">
          1 / 3
        </div>
      </div>

      <!-- Thumbnail Strip (for multiple photos) -->
      <div id="photo-modal-strip" class="flex items-center gap-2 mt-3 overflow-x-auto py-1 px-1 flex-shrink-0 custom-scrollbar">
        <!-- Rendered dynamically -->
      </div>
    </div>
  </div>

  <footer class="mt-8 pt-4 border-t border-slate-800 text-center text-xs text-slate-500">
    Databricks Medallion & Microsoft Fabric OneLake Lakehouse • Powered by Global Career AI Engine & Shaadi Toolkit
  </footer>

  <!-- Script for Dynamic Filtering & Charts -->
  <script>
    const data = {json_data_str};
    let scoreChart, langChart, managedChart;

    function renderTable(items) {{
      const tbody = document.getElementById('table-body');
      tbody.innerHTML = '';
      document.getElementById('results-count').innerText = items.length;

      items.forEach((p, i) => {{
        const isDelivered = p.Delivery_Status === 'Delivered';
        const isDeclined = p.Delivery_Status === 'Declined';
        const isUttama = p.Kundali_Score >= 28;

        const scoreBadge = isUttama 
          ? `<span class="px-2.5 py-1 rounded-md text-[11px] font-bold bg-purple-500/10 text-purple-400 border border-purple-500/30">` + p.Kundali_Score + ` / 36</span>`
          : `<span class="px-2.5 py-1 rounded-md text-[11px] font-bold bg-blue-500/10 text-blue-400 border border-blue-500/30">` + p.Kundali_Score + ` / 36</span>`;

        const isAccepted = p.Delivery_Status === 'Accepted';
        const isViewed = p.Viewed_Status === 'Viewed';
        
        let statusBadge;
        if (isAccepted) {{
          statusBadge = `<span class="px-2.5 py-1 rounded-full text-[10px] font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-500/40">🎉 Accepted</span>`;
        }} else if (isDeclined) {{
          statusBadge = `<span class="px-2.5 py-1 rounded-full text-[10px] font-semibold bg-rose-500/10 text-rose-400 border border-rose-500/20">❌ Declined</span>`;
        }} else if (isDelivered && isViewed) {{
          statusBadge = `<span class="px-2.5 py-1 rounded-full text-[10px] font-semibold bg-cyan-500/15 text-cyan-300 border border-cyan-500/30">👁️ Viewed</span>`;
        }} else if (isDelivered) {{
          statusBadge = `<span class="px-2.5 py-1 rounded-full text-[10px] font-semibold bg-blue-500/10 text-blue-400 border border-blue-500/20">⏳ Not Yet Viewed</span>`;
        }} else {{
          statusBadge = `<span class="px-2.5 py-1 rounded-full text-[10px] font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/20">⏳ In Queue</span>`;
        }}

        const isSpecialBatch = p.Batch && p.Batch.includes('Special');
        const batchBadgeClass = isSpecialBatch 
          ? 'bg-amber-500/15 text-amber-300 border border-amber-500/40 font-semibold' 
          : 'bg-indigo-500/10 text-indigo-300 border border-indigo-500/30 font-semibold';

        // Avatar & Photo Preview Logic
        const initials = (p.Full_Name || 'P').split(' ').map(w => w[0]).filter(Boolean).slice(0, 2).join('').toUpperCase() || 'P';
        const hasPhoto = p.Photo_Thumbnail && p.Photo_Status !== 'photo_request' && !p.Photo_Thumbnail.includes('photo-request');
        const photoCount = (p.Photo_List && p.Photo_List.length) ? p.Photo_List.length : (hasPhoto ? 1 : 0);
        const isBlur = p.Photo_Status === 'blurred' || (p.Photo_Thumbnail && p.Photo_Thumbnail.includes('_blur'));
        
        let avatarEl;
        if (hasPhoto) {{
          avatarEl = `
            <div class="relative w-11 h-11 rounded-xl overflow-hidden ring-1 ring-slate-700/80 group-hover/avatar:ring-2 group-hover/avatar:ring-indigo-400 group-hover/avatar:shadow-indigo-500/30 group-hover/avatar:scale-105 transition duration-200 shadow-md bg-slate-900 flex-shrink-0 cursor-pointer" onclick="openPhotoModal(` + p.Index + `)" title="Click to view full photos">
              <img src="` + p.Photo_Thumbnail + `" alt="` + (p.Full_Name || '') + `" class="w-full h-full object-cover ` + (isBlur ? 'filter blur-[1.5px]' : '') + `" loading="lazy" onerror="this.style.display='none';this.nextElementSibling.style.display='flex';" />
              <div class="hidden w-full h-full bg-gradient-to-tr from-indigo-600 to-purple-600 items-center justify-center font-bold text-white text-xs">` + initials + `</div>
              ` + (photoCount > 1 ? `<span class="absolute bottom-0 right-0 px-1 py-0.2 bg-slate-950/90 text-slate-200 border-t border-l border-slate-700/80 rounded-tl-md text-[9px] font-mono font-semibold flex items-center gap-0.5 shadow">📷 ` + photoCount + `</span>` : '') + `
              ` + (isBlur ? `<span class="absolute top-0 right-0 px-1 bg-amber-500/90 text-slate-950 rounded-bl-md text-[8px] font-bold">🔒</span>` : '') + `
              <div class="absolute inset-0 bg-black/30 opacity-0 group-hover/avatar:opacity-100 flex items-center justify-center transition">
                <svg class="w-4 h-4 text-white drop-shadow" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0zM10 7v6m3-3H7"/></svg>
              </div>
            </div>`;
        }} else {{
          avatarEl = `
            <div class="relative w-11 h-11 rounded-xl bg-gradient-to-tr from-indigo-600 to-purple-600 flex items-center justify-center font-bold text-white text-xs shadow-md ring-1 ring-white/10 group-hover/avatar:ring-2 group-hover/avatar:ring-indigo-400 group-hover/avatar:scale-105 transition duration-200 flex-shrink-0 cursor-pointer" onclick="openPhotoModal(` + p.Index + `)" title="No photo uploaded - click to view details">
              ` + initials + `
              <span class="absolute bottom-0 right-0 px-1 bg-slate-900/90 text-slate-400 border-t border-l border-slate-700/80 rounded-tl-md text-[8px] font-mono font-bold">REQ</span>
            </div>`;
        }}

        const tr = document.createElement('tr');
        tr.className = 'hover:bg-slate-800/40 transition';
        tr.innerHTML = `
          <td class="py-3 px-3 text-slate-400 font-mono text-[11px]">` + (i + 1) + `</td>
          <td class="py-3 px-3">
            <span class="px-2 py-0.5 rounded text-[11px] ` + batchBadgeClass + ` whitespace-nowrap">` + (p.Batch || 'Batch 1') + `</span>
            <div class="text-[10px] text-slate-400 mt-1 whitespace-nowrap flex items-center gap-1 font-mono">
              <svg class="w-3 h-3 text-slate-500 inline" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"/></svg>
              ` + (p.Sent_Date || '') + ` <span class="text-slate-500">` + (p.Sent_Time || '') + `</span>
            </div>
          </td>
          <td class="py-3 px-3">
            <div class="flex items-center gap-1.5">` + scoreBadge + `</div>
            <div class="text-[10px] text-slate-400 mt-1">` + (p.Moon_Sign_Rasi || '') + ` • ` + (p.Nakshatra || '') + `</div>
          </td>
          <td class="py-3 px-3">
            <div class="flex items-center gap-3">
              <div class="group/avatar flex-shrink-0">
                ` + avatarEl + `
              </div>
              <div class="min-w-0">
                <a href="` + p.Profile_URL + `" target="_blank" rel="noopener noreferrer" class="font-semibold text-white hover:text-indigo-400 transition flex items-center gap-1 group">
                  <span class="truncate">` + p.Full_Name + `</span>
                  <svg class="w-3.5 h-3.5 text-slate-500 group-hover:text-indigo-400 transition flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/></svg>
                </a>
                <div class="text-[10px] text-slate-400 font-mono mt-0.5 flex items-center gap-2">
                  <a href="` + p.Profile_URL + `" target="_blank" rel="noopener noreferrer" class="text-indigo-400/90 hover:text-indigo-300 underline font-mono">
                    ` + p.Profile_ID + `
                  </a>
                  <span>(Age ` + p.Age + `)</span>
                </div>
              </div>
            </div>
          </td>
          <td class="py-3 px-3">
            <span class="text-slate-300 font-medium">` + p.Managed_By + `</span>
          </td>
          <td class="py-3 px-3">
            <div class="text-slate-200 font-medium">` + p.Mother_Tongue + ` • ` + p.Caste + `</div>
            <div class="text-[10px] text-slate-400 mt-0.5">` + p.City + `, ` + p.State + `</div>
          </td>
          <td class="py-3 px-3">
            <div class="text-slate-200 font-medium">` + p.Occupation + (p.Company ? ` <span class="text-slate-400 text-[11px] font-normal">at ` + p.Company + `</span>` : '') + `</div>
            <div class="text-[10px] text-emerald-400 mt-0.5 font-mono font-semibold">` + (p.Annual_Salary && p.Annual_Salary !== '-' ? p.Annual_Salary : 'Not Disclosed') + `</div>
          </td>
          <td class="py-3 px-3">
            <div class="text-slate-300 font-medium">` + (p.Siblings_Summary && p.Siblings_Summary !== '-' ? p.Siblings_Summary : 'None / Not specified') + `</div>
            ` + (function() {{
              let fInfo = [];
              if (p.Father_Profession && p.Father_Profession !== '-' && p.Father_Profession !== 'Not Specified') {{
                fInfo.push('Father: ' + p.Father_Profession);
              }}
              if (p.Mother_Profession && p.Mother_Profession !== '-' && p.Mother_Profession !== 'Not Specified' && p.Mother_Profession !== 'Homemaker') {{
                fInfo.push('Mother: ' + p.Mother_Profession);
              }}
              if (!fInfo.length) {{
                if (p.Family_Affluence && p.Family_Affluence !== '-' && p.Family_Affluence !== 'Middle Class') {{
                  fInfo.push(p.Family_Affluence);
                }} else if (p.Family_Type && p.Family_Type !== '-') {{
                  fInfo.push(p.Family_Type + ' Family');
                }}
              }}
              return fInfo.length ? `<div class="text-[10px] text-slate-400 mt-0.5">` + fInfo.join(' • ') + `</div>` : '';
            }})() + `
          </td>
          <td class="py-3 px-3">` + statusBadge + `</td>
          <td class="py-3 px-3 text-right">
            <div class="flex items-center justify-end gap-1.5">
              <a href="` + p.Profile_URL + `" target="_blank" rel="noopener noreferrer" class="px-2.5 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-[11px] font-medium transition shadow-sm flex items-center gap-1 whitespace-nowrap">
                <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/></svg>
                Open Profile
              </a>
              <button onclick="openModal(` + p.Index + `)" class="px-2.5 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white border border-slate-700 rounded-lg text-[11px] font-medium transition">
                Note
              </button>
            </div>
          </td>
        `;
        tbody.appendChild(tr);
      }});
    }}

    function filterData() {{
      const search = document.getElementById('search-input').value.toLowerCase();
      const minScore = parseFloat(document.getElementById('score-slider').value) || 0;
      const date = document.getElementById('date-select').value;
      const batch = document.getElementById('batch-select').value;
      const status = document.getElementById('status-select').value;
      const managed = document.getElementById('managed-select').value;
      const community = document.getElementById('community-select').value.toLowerCase();
      const location = document.getElementById('location-select').value.toLowerCase();
      const profession = document.getElementById('profession-select').value.toLowerCase();
      const salary = document.getElementById('salary-select').value.toLowerCase();
      const family = document.getElementById('family-select').value.toLowerCase();

      if (minScore === 0) {{
        document.getElementById('score-val').innerText = 'All Scores (0 - 36)';
      }} else {{
        document.getElementById('score-val').innerText = minScore.toFixed(1) + '+ / 36';
      }}

      const filtered = data.filter(p => {{
        // Kundali Score
        if (minScore > 0 && p.Kundali_Score < minScore) return false;

        // Date Sent
        if (date && p.Sent_Date !== date) return false;

        // Batch Sent
        if (batch) {{
          if (batch === 'Batch 5 (Special Affluent)') {{
            if (!p.Batch || (!p.Batch.includes('Special') && !p.Batch.includes('Batch 5'))) return false;
          }} else {{
            if (p.Batch !== batch && !(p.Batch && p.Batch.toLowerCase().includes(batch.toLowerCase()))) return false;
          }}
        }}

        // Outreach Status
        if (status) {{
          if (status === 'Viewed' && (p.Viewed_Status !== 'Viewed' || p.Delivery_Status === 'Declined')) return false;
          if (status === 'Unopened' && (p.Delivery_Status !== 'Delivered' || p.Viewed_Status === 'Viewed')) return false;
          if (status === 'Declined' && p.Delivery_Status !== 'Declined') return false;
          if (status === 'Accepted' && p.Delivery_Status !== 'Accepted') return false;
          if (status === 'In Queue' && p.Delivery_Status !== 'In Queue') return false;
        }}

        // Managed By
        if (managed && !p.Managed_By.toLowerCase().includes(managed.toLowerCase())) return false;

        // Community & Caste
        if (community) {{
          const cBlob = ((p.Mother_Tongue || '') + ' ' + (p.Caste || '') + ' ' + (p.Religion || '')).toLowerCase();
          if (!cBlob.includes(community)) return false;
        }}

        // Location
        if (location) {{
          const lBlob = ((p.City || '') + ' ' + (p.State || '') + ' ' + (p.Country || '')).toLowerCase();
          if (location === 'abroad') {{
            const abroadCities = ['london', 'rotterdam', 'paris', 'singapore', 'los angeles', 'toronto', 'san jose', 'matsuyama'];
            const isOutside = (p.Country && p.Country.toLowerCase() !== 'india' && p.Country !== '-') || abroadCities.some(c => lBlob.includes(c));
            if (!isOutside) return false;
          }} else if (location === 'delhi-ncr') {{
            if (!['delhi', 'noida', 'gurugram', 'gurgaon', 'ghaziabad', 'faridabad'].some(c => lBlob.includes(c))) return false;
          }} else if (location === 'other') {{
            const major = ['hyderabad', 'bengaluru', 'chennai', 'mumbai', 'delhi', 'noida', 'gurugram', 'pune'];
            if (major.some(c => lBlob.includes(c))) return false;
          }} else {{
            if (!lBlob.includes(location)) return false;
          }}
        }}

        // Profession
        if (profession) {{
          const pBlob = (p.Occupation || '').toLowerCase();
          if (profession === 'software') {{
            if (!['software', 'developer', 'programmer', 'coder', 'devops'].some(c => pBlob.includes(c)) && !(pBlob.includes('engineer') && !pBlob.includes('mechanical') && !pBlob.includes('non it') && !pBlob.includes('telecom'))) return false;
          }} else if (profession === 'finance') {{
            if (!['finance', 'account', 'ca', 'chartered', 'banking', 'audit'].some(c => pBlob.includes(c))) return false;
          }} else if (profession === 'manager') {{
            if (!['manager', 'lead', 'supervisor', 'consultant', 'director', 'cxo'].some(c => pBlob.includes(c))) return false;
          }} else if (profession === 'doctor') {{
            if (!['doctor', 'dentist', 'physician', 'medical', 'surgeon', 'healthcare', 'nurse'].some(c => pBlob.includes(c))) return false;
          }} else if (profession === 'creative') {{
            if (!['designer', 'creative', 'wedding', 'artist', 'fashion', 'journalist'].some(c => pBlob.includes(c))) return false;
          }} else if (profession === 'engineer') {{
            if (!['mechanical', 'telecom', 'electronics', 'non it engineer'].some(c => pBlob.includes(c))) return false;
          }} else if (profession === 'not working') {{
            if (!pBlob.includes('not working') && !pBlob.includes('homemaker')) return false;
          }} else {{
            if (!pBlob.includes(profession)) return false;
          }}
        }}

        // Salary Bracket
        if (salary) {{
          const sBlob = (p.Annual_Salary || '').toLowerCase();
          if (salary === '30-50l+') {{
            if (!sBlob.includes('30') && !sBlob.includes('50') && !sBlob.includes('75') && !sBlob.includes('1 crore') && !sBlob.includes('usd') && !sBlob.includes('eur')) return false;
          }} else if (salary === '20-30l') {{
            if (!sBlob.includes('20 lakh to 30')) return false;
          }} else if (salary === '15-20l') {{
            if (!sBlob.includes('15 lakh to 20')) return false;
          }} else if (salary === '10-15l') {{
            if (!sBlob.includes('10 lakh to 15')) return false;
          }} else if (salary === 'under-10l') {{
            if (!sBlob.includes('4 lakh') && !sBlob.includes('7 lakh') && !sBlob.includes('2 lakh') && !sBlob.includes('upto 1')) return false;
          }} else if (salary === 'undisclosed') {{
            if (sBlob !== '' && !sBlob.includes('dont want') && !sBlob.includes('not specified') && !sBlob.includes('-')) return false;
          }}
        }}

        // Siblings & Family
        if (family) {{
          const fBlob = ((p.Siblings_Summary || '') + ' ' + (p.Family_Type || '') + ' ' + (p.Family_Affluence || '') + ' ' + (p.Father_Profession || '')).toLowerCase();
          if (family === 'single-child') {{
            if (!fBlob.includes('no siblings') && !fBlob.includes('only') && !fBlob.includes('none') && p.Siblings_Summary !== 'None / Not specified' && p.Brothers !== '0' && p.Sisters !== '0') return false;
          }} else if (family === 'has-sister') {{
            if (!fBlob.includes('sister')) return false;
          }} else if (family === 'has-brother') {{
            if (!fBlob.includes('brother')) return false;
          }} else if (family === 'affluent') {{
            if (!fBlob.includes('affluent') && !fBlob.includes('upper middle')) return false;
          }} else if (family === 'nuclear') {{
            if (!fBlob.includes('nuclear')) return false;
          }} else if (family === 'joint') {{
            if (!fBlob.includes('joint')) return false;
          }}
        }}

        // Free search query
        if (search) {{
          const blob = (
            (p.Full_Name || '') + ' ' + 
            (p.Profile_ID || '') + ' ' + 
            (p.City || '') + ' ' + 
            (p.State || '') + ' ' + 
            (p.Occupation || '') + ' ' + 
            (p.Education || '') + ' ' + 
            (p.Caste || '') + ' ' + 
            (p.Mother_Tongue || '') + ' ' + 
            (p.Batch || '') + ' ' + 
            (p.Sent_Date || '') + ' ' + 
            (p.Annual_Salary || '') + ' ' + 
            (p.Siblings_Summary || '')
          ).toLowerCase();
          if (!blob.includes(search)) return false;
        }}

        return true;
      }});

      renderTable(filtered);
    }}

    function setPreset(name) {{
      document.querySelectorAll('.preset-pill').forEach(el => el.classList.remove('active'));
      const activeBtn = document.querySelector(`.preset-pill[data-preset="${{name}}"]`);
      if (activeBtn) activeBtn.classList.add('active');

      // Clear standard controls first
      document.getElementById('search-input').value = '';
      document.getElementById('score-slider').value = 0;
      document.getElementById('score-val').innerText = 'All Scores (0 - 36)';
      document.getElementById('date-select').value = '';
      document.getElementById('batch-select').value = '';
      document.getElementById('status-select').value = '';
      document.getElementById('managed-select').value = '';
      document.getElementById('community-select').value = '';
      document.getElementById('location-select').value = '';
      document.getElementById('profession-select').value = '';
      document.getElementById('salary-select').value = '';
      document.getElementById('family-select').value = '';

      if (name === 'today') {{
        document.getElementById('date-select').value = '{latest_date}';
      }} else if (name === 'batch5') {{
        document.getElementById('batch-select').value = 'Batch 5 (Special Affluent)';
      }} else if (name === 'hyderabad') {{
        document.getElementById('location-select').value = 'hyderabad';
      }} else if (name === 'software') {{
        document.getElementById('profession-select').value = 'software';
      }} else if (name === 'high-income') {{
        document.getElementById('salary-select').value = '20-30l';
      }} else if (name === 'uttama') {{
        document.getElementById('score-slider').value = 28;
      }} else if (name === 'viewed') {{
        document.getElementById('status-select').value = 'Viewed';
      }}

      filterData();
    }}

    function initCharts() {{
      // Scores
      const scoreBins = {{ '31.5': 0, '30.5': 0, '28.5': 0, '28.0': 0, '27.5': 0, '24.5': 0, '< 24': 0 }};
      data.forEach(p => {{
        const s = p.Kundali_Score;
        if (s === 31.5) scoreBins['31.5']++;
        else if (s === 30.5) scoreBins['30.5']++;
        else if (s === 28.5) scoreBins['28.5']++;
        else if (s === 28.0) scoreBins['28.0']++;
        else if (s === 27.5) scoreBins['27.5']++;
        else if (s === 24.5) scoreBins['24.5']++;
        else scoreBins['< 24']++;
      }});

      scoreChart = new Chart(document.getElementById('chart-scores'), {{
        type: 'bar',
        data: {{
          labels: Object.keys(scoreBins),
          datasets: [{{
            data: Object.values(scoreBins),
            backgroundColor: '#6366f1',
            borderRadius: 6
          }}]
        }},
        options: {{
          responsive: true,
          maintainAspectRatio: false,
          plugins: {{ legend: {{ display: false }} }},
          scales: {{
            x: {{ grid: {{ display: false }}, ticks: {{ color: '#94a3b8', font: {{ size: 10 }} }} }},
            y: {{ grid: {{ color: '#1e293b' }}, ticks: {{ color: '#94a3b8', font: {{ size: 10 }} }} }}
          }}
        }}
      }});

      // Languages
      const langCounts = {{}};
      data.forEach(p => {{
        const l = p.Mother_Tongue || 'Other';
        langCounts[l] = (langCounts[l] || 0) + 1;
      }});
      const sortedLangs = Object.entries(langCounts).sort((a,b) => b[1] - a[1]).slice(0, 5);

      langChart = new Chart(document.getElementById('chart-languages'), {{
        type: 'doughnut',
        data: {{
          labels: sortedLangs.map(x => x[0]),
          datasets: [{{
            data: sortedLangs.map(x => x[1]),
            backgroundColor: ['#3b82f6', '#ec4899', '#10b981', '#f59e0b', '#8b5cf6'],
            borderWidth: 0
          }}]
        }},
        options: {{
          responsive: true,
          maintainAspectRatio: false,
          plugins: {{
            legend: {{ position: 'right', labels: {{ color: '#94a3b8', font: {{ size: 10 }}, boxWidth: 10 }} }}
          }}
        }}
      }});

      // Managed By
      const managedCounts = {{}};
      data.forEach(p => {{
        const m = p.Managed_By || 'Self';
        managedCounts[m] = (managedCounts[m] || 0) + 1;
      }});

      managedChart = new Chart(document.getElementById('chart-managed'), {{
        type: 'pie',
        data: {{
          labels: Object.keys(managedCounts),
          datasets: [{{
            data: Object.values(managedCounts),
            backgroundColor: ['#6366f1', '#10b981', '#f59e0b'],
            borderWidth: 0
          }}]
        }},
        options: {{
          responsive: true,
          maintainAspectRatio: false,
          plugins: {{
            legend: {{ position: 'right', labels: {{ color: '#94a3b8', font: {{ size: 10 }}, boxWidth: 10 }} }}
          }}
        }}
      }});
    }}

    function openModal(index) {{
      const p = data.find(x => x.Index === index);
      if (!p) return;
      document.getElementById('modal-name').innerText = p.Full_Name + ' (' + p.Profile_ID + ') • ' + p.Kundali_Score + '/36 Gunas';
      document.getElementById('modal-sub').innerText = (p.Batch ? p.Batch + ' (' + p.Sent_Date + ') • ' : '') + 'Managed by ' + p.Managed_By + ' • ' + p.Mother_Tongue + ' (' + p.City + ')';
      document.getElementById('modal-text').innerText = p.Message_Sent;
      document.getElementById('msg-modal').classList.remove('hidden');
    }}

    function closeModal() {{
      document.getElementById('msg-modal').classList.add('hidden');
    }}

    function copyModalMsg() {{
      const txt = document.getElementById('modal-text').innerText;
      navigator.clipboard.writeText(txt).then(() => {{
        const btn = document.getElementById('modal-copy-btn');
        btn.innerText = '✅ Copied!';
        setTimeout(() => {{ btn.innerText = '📋 Copy Text'; }}, 2000);
      }});
    }}

    // High-Res Photo Gallery Modal State & Functions
    let currentPhotoProfile = null;
    let currentPhotoIndex = 0;

    function openPhotoModal(index) {{
      const p = data.find(x => x.Index === index);
      if (!p) return;
      currentPhotoProfile = p;
      currentPhotoIndex = 0;

      // Populate candidate info
      document.getElementById('photo-modal-name').innerText = p.Full_Name;
      document.getElementById('photo-modal-id').innerText = p.Profile_ID;
      document.getElementById('photo-modal-sub').innerText = 'Age ' + p.Age + ' • ' + p.Occupation + ' • ' + p.City;
      document.getElementById('photo-modal-link').href = p.Profile_URL;

      const isUttama = p.Kundali_Score >= 28;
      const scoreEl = document.getElementById('photo-modal-kundali');
      scoreEl.innerText = p.Kundali_Score + ' / 36';
      scoreEl.className = isUttama 
        ? 'px-2 py-0.5 rounded text-[11px] font-bold bg-purple-500/10 text-purple-400 border border-purple-500/30'
        : 'px-2 py-0.5 rounded text-[11px] font-bold bg-blue-500/10 text-blue-400 border border-blue-500/30';

      const initials = (p.Full_Name || 'P').split(' ').map(w => w[0]).filter(Boolean).slice(0, 2).join('').toUpperCase() || 'P';
      const previewAvatar = document.getElementById('photo-modal-avatar-preview');
      if (p.Photo_Thumbnail && p.Photo_Status !== 'photo_request' && !p.Photo_Thumbnail.includes('photo-request')) {{
        previewAvatar.innerHTML = `<img src="` + p.Photo_Thumbnail + `" class="w-full h-full object-cover" />`;
      }} else {{
        previewAvatar.innerHTML = `<span class="bg-gradient-to-tr from-indigo-600 to-purple-600 w-full h-full flex items-center justify-center font-bold text-white text-xs">` + initials + `</span>`;
      }}

      updatePhotoView();
      document.getElementById('photo-modal').classList.remove('hidden');
    }}

    function updatePhotoView() {{
      if (!currentPhotoProfile) return;
      const p = currentPhotoProfile;
      const photos = p.Photo_List || [];
      const imgEl = document.getElementById('photo-modal-img');
      const emptyEl = document.getElementById('photo-modal-empty');
      const prevBtn = document.getElementById('photo-prev-btn');
      const nextBtn = document.getElementById('photo-next-btn');
      const counterEl = document.getElementById('photo-modal-counter');
      const stripEl = document.getElementById('photo-modal-strip');

      if (photos.length > 0) {{
        imgEl.classList.remove('hidden');
        emptyEl.classList.add('hidden');
        emptyEl.classList.remove('flex');
        
        imgEl.src = photos[currentPhotoIndex];
        
        if (photos.length > 1) {{
          prevBtn.classList.remove('hidden');
          nextBtn.classList.remove('hidden');
          counterEl.classList.remove('hidden');
          counterEl.innerText = 'Photo ' + (currentPhotoIndex + 1) + ' of ' + photos.length;
          
          stripEl.classList.remove('hidden');
          stripEl.innerHTML = '';
          photos.forEach((photoUrl, idx) => {{
            const thumb = document.createElement('div');
            const isActive = idx === currentPhotoIndex;
            thumb.className = `w-14 h-14 rounded-lg overflow-hidden cursor-pointer border-2 transition duration-150 flex-shrink-0 bg-slate-800 ` + 
              (isActive ? 'border-indigo-500 ring-2 ring-indigo-500/50 scale-105' : 'border-slate-700 opacity-60 hover:opacity-100');
            thumb.innerHTML = `<img src="` + photoUrl + `" class="w-full h-full object-cover" />`;
            thumb.onclick = () => selectPhoto(idx);
            stripEl.appendChild(thumb);
          }});
        }} else {{
          prevBtn.classList.add('hidden');
          nextBtn.classList.add('hidden');
          counterEl.classList.remove('hidden');
          counterEl.innerText = '1 Photo';
          stripEl.classList.add('hidden');
        }}
      }} else {{
        imgEl.classList.add('hidden');
        emptyEl.classList.remove('hidden');
        emptyEl.classList.add('flex');
        prevBtn.classList.add('hidden');
        nextBtn.classList.add('hidden');
        counterEl.classList.add('hidden');
        stripEl.classList.add('hidden');
        
        const titleEl = document.getElementById('photo-empty-title');
        const descEl = document.getElementById('photo-empty-desc');
        const btnEl = document.getElementById('photo-empty-btn');
        btnEl.href = p.Profile_URL;

        if (p.Photo_Status === 'photo_request') {{
          titleEl.innerText = 'Photo Request Pending';
          descEl.innerText = 'Candidate has not made photos publicly available yet. You can request photos directly on Shaadi.com.';
        }} else if (p.Photo_Status === 'blurred') {{
          titleEl.innerText = 'Photos Visible On Request';
          descEl.innerText = 'Candidate has privacy restrictions set to "Visible only to accepted contacts".';
        }} else {{
          titleEl.innerText = 'No Public Photos Uploaded';
          descEl.innerText = 'Candidate has not uploaded a photo to their profile yet.';
        }}
      }}
    }}

    function nextPhoto() {{
      if (!currentPhotoProfile || !currentPhotoProfile.Photo_List || currentPhotoProfile.Photo_List.length <= 1) return;
      currentPhotoIndex = (currentPhotoIndex + 1) % currentPhotoProfile.Photo_List.length;
      updatePhotoView();
    }}

    function prevPhoto() {{
      if (!currentPhotoProfile || !currentPhotoProfile.Photo_List || currentPhotoProfile.Photo_List.length <= 1) return;
      currentPhotoIndex = (currentPhotoIndex - 1 + currentPhotoProfile.Photo_List.length) % currentPhotoProfile.Photo_List.length;
      updatePhotoView();
    }}

    function selectPhoto(idx) {{
      currentPhotoIndex = idx;
      updatePhotoView();
    }}

    function closePhotoModal() {{
      document.getElementById('photo-modal').classList.add('hidden');
      currentPhotoProfile = null;
    }}

    // Global keyboard navigation
    window.addEventListener('keydown', (e) => {{
      const photoModal = document.getElementById('photo-modal');
      const msgModal = document.getElementById('msg-modal');

      if (!photoModal.classList.contains('hidden')) {{
        if (e.key === 'Escape') closePhotoModal();
        else if (e.key === 'ArrowRight') nextPhoto();
        else if (e.key === 'ArrowLeft') prevPhoto();
      }} else if (!msgModal.classList.contains('hidden')) {{
        if (e.key === 'Escape') closeModal();
      }}
    }});

    // Attach Event Listeners to all Slicers
    document.getElementById('search-input').addEventListener('input', filterData);
    document.getElementById('score-slider').addEventListener('input', filterData);
    document.getElementById('date-select').addEventListener('change', filterData);
    document.getElementById('batch-select').addEventListener('change', filterData);
    document.getElementById('status-select').addEventListener('change', filterData);
    document.getElementById('managed-select').addEventListener('change', filterData);
    document.getElementById('community-select').addEventListener('change', filterData);
    document.getElementById('location-select').addEventListener('change', filterData);
    document.getElementById('profession-select').addEventListener('change', filterData);
    document.getElementById('salary-select').addEventListener('change', filterData);
    document.getElementById('family-select').addEventListener('change', filterData);

    document.getElementById('reset-btn').addEventListener('click', () => {{
      setPreset('all');
    }});

    // Initialize Table & Charts

    // ==========================================
    // DECLINE INTELLIGENCE DASHBOARD LOGIC
    // ==========================================
    let currentMainTab = 'tracker';
    const declineData = data.filter(p => p.Delivery_Status === 'Declined' || p.Response_Status === 'Declined');

    function switchMainTab(tab) {{
      currentMainTab = tab;
      const trackerBtn = document.getElementById('btn-tab-tracker');
      const declineBtn = document.getElementById('btn-tab-decline');
      const trackerView = document.getElementById('view-tracker');
      const declineView = document.getElementById('view-decline');

      if (tab === 'tracker') {{
        trackerBtn.className = 'px-5 py-2.5 rounded-xl text-xs font-bold bg-indigo-600 text-white shadow-lg shadow-indigo-500/25 transition flex items-center gap-2';
        declineBtn.className = 'px-5 py-2.5 rounded-xl text-xs font-bold text-rose-300 hover:text-white bg-rose-950/40 hover:bg-rose-900/60 border border-rose-500/30 transition flex items-center gap-2';
        trackerView.classList.remove('hidden');
        declineView.classList.add('hidden');
      }} else {{
        declineBtn.className = 'px-5 py-2.5 rounded-xl text-xs font-bold bg-rose-600 text-white shadow-lg shadow-rose-500/25 transition flex items-center gap-2';
        trackerBtn.className = 'px-5 py-2.5 rounded-xl text-xs font-bold text-slate-400 hover:text-white bg-slate-800/60 hover:bg-slate-800 transition flex items-center gap-2 border border-slate-700';
        trackerView.classList.add('hidden');
        declineView.classList.remove('hidden');
        applyDeclineFilters();
      }}
    }}

    function getDeclineRootCause(p) {{
      const c = (p.Caste || '').toLowerCase();
      const s = (p.State || '').toLowerCase();
      const e = (p.Education || '').toLowerCase();
      const b = (p.Batch || '').toLowerCase();

      if (['kshatriya', 'kapu', 'brahmin', 'kurmi', 'bunt', 'baniya'].some(k => c.includes(k))) {{
        return '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-500/15 text-rose-300 border border-rose-500/30">🏰 Caste Rigidity</span>';
      }}
      if (['west bengal', 'orissa', 'delhi', 'punjab', 'rajasthan'].some(k => s.includes(k))) {{
        return '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/15 text-amber-300 border border-amber-500/30">🗺️ Distance Barrier</span>';
      }}
      if (['doctor', 'mbbs', 'md', 'mba', 'm.sc', 'ca'].some(k => e.includes(k))) {{
        return '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-purple-500/15 text-purple-300 border border-purple-500/30">🎓 Degree Filter</span>';
      }}
      if (b.includes('batch 1') || b.includes('batch 2') || b.includes('batch 5')) {{
        return '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-blue-500/15 text-blue-300 border border-blue-500/30">🤖 Cold Automation</span>';
      }}
      return '<span class="px-2 py-0.5 rounded text-[10px] font-medium bg-slate-800 text-slate-400 border border-slate-700">General Pass</span>';
    }}

    function applyDeclineFilters() {{
      const stateVal = document.getElementById('decline-state-select').value.toLowerCase();
      const casteVal = document.getElementById('decline-caste-select').value.toLowerCase();
      const eduVal = document.getElementById('decline-edu-select').value.toLowerCase();
      const salaryVal = document.getElementById('decline-salary-select').value;
      const managedVal = document.getElementById('decline-managed-select').value.toLowerCase();
      const searchVal = document.getElementById('decline-search').value.toLowerCase().trim();

      const filtered = declineData.filter(p => {{
        if (stateVal && !(p.State || '').toLowerCase().includes(stateVal)) return false;
        if (casteVal && !(p.Caste || '').toLowerCase().includes(casteVal)) return false;
        if (eduVal) {{
          const e = (p.Education || '').toLowerCase();
          if (eduVal === 'b.tech' && !e.includes('b.e') && !e.includes('b.tech') && !e.includes('engineer')) return false;
          else if (eduVal === 'doctor' && !e.includes('doctor') && !e.includes('mbbs') && !e.includes('md')) return false;
          else if (!e.includes(eduVal)) return false;
        }}
        if (salaryVal) {{
          const s = (p.Annual_Salary || '').toLowerCase();
          if (salaryVal === '30-50' && !s.includes('30') && !s.includes('50')) return false;
          if (salaryVal === '20-30' && !s.includes('20 lakh to 30')) return false;
          if (salaryVal === '10-20' && !s.includes('10 lakh') && !s.includes('15 lakh')) return false;
          if (salaryVal === 'under-10' && !s.includes('4 lakh') && !s.includes('7 lakh') && !s.includes('2 lakh')) return false;
          if (salaryVal === 'not' && !s.includes('not') && !s.includes('dont')) return false;
        }}
        if (managedVal && !(p.Managed_By || '').toLowerCase().includes(managedVal)) return false;
        if (searchVal) {{
          const blob = ((p.Full_Name || '') + ' ' + (p.Profile_ID || '') + ' ' + (p.City || '') + ' ' + (p.Caste || '') + ' ' + (p.Occupation || '')).toLowerCase();
          if (!blob.includes(searchVal)) return false;
        }}
        return true;
      }});

      renderDeclineTable(filtered);
    }}

    function renderDeclineTable(items) {{
      const tbody = document.getElementById('decline-table-body');
      tbody.innerHTML = '';
      document.getElementById('decline-count-badge').innerText = items.length;

      if (items.length === 0) {{
        tbody.innerHTML = '<tr><td colspan="9" class="py-12 text-center text-slate-500 font-medium">No declined profiles match the selected filters.</td></tr>';
        return;
      }}

      items.forEach((p, idx) => {{
        const initials = (p.Full_Name || 'P').split(' ').map(w => w[0]).filter(Boolean).slice(0, 2).join('').toUpperCase() || 'P';
        const hasPhoto = p.Photo_Thumbnail && p.Photo_Status !== 'photo_request' && !p.Photo_Thumbnail.includes('photo-request');
        
        const photoEl = hasPhoto
          ? '<div class="w-10 h-10 rounded-xl bg-slate-800 flex items-center justify-center font-bold text-slate-400 text-xs flex-shrink-0 relative overflow-hidden ring-1 ring-rose-500/30"><span class="absolute">' + initials + '</span><img src="' + p.Photo_Thumbnail + '" alt="' + (p.Full_Name || '') + '" class="w-full h-full object-cover relative z-10" onerror="this.remove()"></div>'
          : '<div class="w-10 h-10 rounded-xl bg-slate-800 flex items-center justify-center font-bold text-slate-400 text-xs flex-shrink-0 ring-1 ring-rose-500/30">' + initials + '</div>';

        const tr = document.createElement('tr');
        tr.className = 'hover:bg-slate-800/40 transition';
        tr.innerHTML = 
          '<td class="py-3 px-3 text-slate-500 font-mono text-[11px]">' + (idx + 1) + '</td>' +
          '<td class="py-3 px-3">' +
            '<div class="flex items-center gap-2.5">' +
              photoEl +
              '<div>' +
                '<a href="' + p.Profile_URL + '" target="_blank" class="font-bold text-white hover:text-rose-400 transition flex items-center gap-1">' + (p.Full_Name || p.Profile_ID) + '</a>' +
                '<span class="text-[10px] text-slate-400">' + p.Age + ' yrs • ' + p.Height + '</span>' +
              '</div>' +
            '</div>' +
          '</td>' +
          '<td class="py-3 px-3">' +
            '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-500/10 text-rose-400 border border-rose-500/20">' + p.Kundali_Score + ' Gunas</span>' +
            '<div class="text-[10px] text-slate-400 font-mono mt-1">' + (p.Batch || 'Batch 1') + '</div>' +
          '</td>' +
          '<td class="py-3 px-3">' +
            '<div class="font-semibold text-slate-200">' + (p.Caste || 'Community') + '</div>' +
            '<div class="text-[10px] text-slate-400">' + (p.Mother_Tongue || 'Telugu') + '</div>' +
          '</td>' +
          '<td class="py-3 px-3">' +
            '<div class="text-slate-200 font-medium">' + (p.City || '-') + '</div>' +
            '<div class="text-[10px] text-slate-400">' + (p.State || '-') + '</div>' +
          '</td>' +
          '<td class="py-3 px-3">' +
            '<div class="text-slate-200 font-medium truncate max-w-[150px]">' + (p.Occupation || 'Professional') + '</div>' +
            '<div class="text-[10px] text-slate-400 truncate max-w-[150px]">' + (p.Education || 'Degree') + '</div>' +
          '</td>' +
          '<td class="py-3 px-3">' +
            '<span class="text-emerald-400 font-medium">' + (p.Annual_Salary || 'Confidential') + '</span>' +
          '</td>' +
          '<td class="py-3 px-3">' +
            getDeclineRootCause(p) +
          '</td>' +
          '<td class="py-3 px-3 text-right">' +
            '<div class="flex items-center justify-end gap-1.5">' +
              '<button onclick="openModal(' + p.Index + ')" class="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px] font-medium transition" title="Inspect sent message">✉️ Pitch</button>' +
              '<a href="' + p.Profile_URL + '" target="_blank" class="px-2.5 py-1 rounded-lg bg-rose-950/40 hover:bg-rose-900/60 text-rose-300 border border-rose-500/30 text-[11px] font-bold transition">Open ↗</a>' +
            '</div>' +
          '</td>';

        tbody.appendChild(tr);
      }});
    }}

    function setDeclinePreset(preset) {{
      document.querySelectorAll('.dec-pill').forEach(btn => btn.className = 'dec-pill px-3 py-1 rounded-full bg-slate-800 text-slate-300 hover:text-white');
      resetDeclineFilters(false);

      if (preset === 'all') {{
        document.getElementById('btn-dec-all').className = 'dec-pill px-3 py-1 rounded-full bg-rose-600 text-white font-semibold';
      }} else if (preset === 'orthodox') {{
        document.getElementById('btn-dec-orthodox').className = 'dec-pill px-3 py-1 rounded-full bg-rose-600 text-white font-semibold';
        document.getElementById('decline-caste-select').value = 'kapu';
      }} else if (preset === 'distant') {{
        document.getElementById('btn-dec-distant').className = 'dec-pill px-3 py-1 rounded-full bg-rose-600 text-white font-semibold';
        document.getElementById('decline-state-select').value = 'west bengal';
      }} else if (preset === 'high-degree') {{
        document.getElementById('btn-dec-degree').className = 'dec-pill px-3 py-1 rounded-full bg-rose-600 text-white font-semibold';
        document.getElementById('decline-edu-select').value = 'mba';
      }} else if (preset === 'high-salary') {{
        document.getElementById('btn-dec-salary').className = 'dec-pill px-3 py-1 rounded-full bg-rose-600 text-white font-semibold';
        document.getElementById('decline-salary-select').value = '20-30';
      }}
      applyDeclineFilters();
    }}

    function resetDeclineFilters(trigger=true) {{
      document.getElementById('decline-state-select').value = '';
      document.getElementById('decline-caste-select').value = '';
      document.getElementById('decline-edu-select').value = '';
      document.getElementById('decline-salary-select').value = '';
      document.getElementById('decline-managed-select').value = '';
      document.getElementById('decline-search').value = '';
      if (trigger) applyDeclineFilters();
    }}

    setPreset('all');
    applyDeclineFilters();
    initCharts();
  </script>
</body>
</html>
"""

dash_dir = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/dashboard')
os.makedirs(dash_dir, exist_ok=True)
with open(os.path.join(dash_dir, 'Shaadi_Live_Dashboard.html'), 'w', encoding='utf-8') as f:
    f.write(html_content)

with open(os.path.join(dash_dir, 'dashboard.html'), 'w', encoding='utf-8') as f:
    f.write(html_content)

with open(os.path.join(BASE_DIR, 'dashboard.html'), 'w', encoding='utf-8') as f:
    f.write(html_content)

with open(os.path.join(BASE_DIR, 'Shaadi_Live_Dashboard.html'), 'w', encoding='utf-8') as f:
    f.write(html_content)

docs_dir = os.path.expanduser('~/Documents')
os.makedirs(docs_dir, exist_ok=True)
with open(os.path.join(docs_dir, 'Shaadi_Live_Dashboard.html'), 'w', encoding='utf-8') as f:
    f.write(html_content)

print('Generated all dashboard versions successfully.')
