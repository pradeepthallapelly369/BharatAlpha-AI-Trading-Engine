#!/usr/bin/env python3
"""
Interactive Review & Selection Tool for Candidates with Kundali Score >= 31.0
Allows Pradeep to inspect, filter, review bio details, and toggle/delete candidates before dispatch.
Synchronized with shaadi_outreach_master.json to display live dispatch status.
"""

import json
import os
import shutil

BASE_DIR = '/home/upc/every_thing_claude'
TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
INPUT_FILE = os.path.join(DATA_DIR, 'candidates_above_31_gunas.json')
MASTER_JSON = os.path.join(DATA_DIR, 'shaadi_outreach_master.json')
OUTPUT_HTML = os.path.join(BASE_DIR, 'Shaadi_Above_31_Gunas_Review.html')
DOCS_HTML = os.path.expanduser('~/Documents/Shaadi_Above_31_Gunas_Review.html')

def build_review_tool():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found.")
        return

    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        candidates = json.load(f)

    # Load contacted status from master JSON
    contacted_map = {}
    if os.path.exists(MASTER_JSON):
        try:
            with open(MASTER_JSON, 'r', encoding='utf-8') as mf:
                m_data = json.load(mf)
                for r in m_data:
                    pid = r.get('Profile_ID')
                    if pid:
                        contacted_map[pid] = {
                            'status': r.get('Delivery_Status', 'Delivered'),
                            'batch': r.get('Batch', 'Outreach Batch'),
                            'time': r.get('Sent_Timestamp', '')
                        }
        except Exception as e:
            print(f"Error reading master: {e}")

    # Annotate candidates
    for c in candidates:
        pid = c['pid']
        if pid in contacted_map:
            c['contacted'] = True
            c['contacted_status'] = contacted_map[pid]['status']
            c['contacted_batch'] = contacted_map[pid]['batch']
        elif pid == '9SHa2366696': # Kamali Varikunta was contacted earlier today
            c['contacted'] = True
            c['contacted_status'] = 'Contacted Today'
            c['contacted_batch'] = 'Pre-contacted on Shaadi'
        else:
            c['contacted'] = False
            c['contacted_status'] = 'Uncontacted'
            c['contacted_batch'] = ''

    total_count = len(candidates)
    uncontacted_count = sum(1 for c in candidates if not c.get('contacted'))
    contacted_count = sum(1 for c in candidates if c.get('contacted'))
    score_33_count = sum(1 for c in candidates if float(c.get('score', 0)) >= 33.0)
    telugu_count = sum(1 for c in candidates if c.get('mother_tongue') == 'Telugu')

    json_payload = json.dumps(candidates, ensure_ascii=False)

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Celestial Harmony Review (Scores &ge; 31.0 Gunas) | Shaadi Outreach</title>
  <meta name="theme-color" content="#0b0f19">
  <link rel="icon" type="image/png" sizes="192x192" href="shaadi_app_icon_192.png">
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@400;500;600&display=swap');
    body {{ font-family: 'Inter', sans-serif; background: #070a12; color: #f1f5f9; }}
    h1, h2, h3, .font-heading {{ font-family: 'Outfit', sans-serif; }}
    .glass-card {{ background: rgba(15, 23, 42, 0.75); backdrop-filter: blur(16px); border: 1px solid rgba(255, 255, 255, 0.08); }}
    .glow-gold {{ box-shadow: 0 0 35px -5px rgba(234, 179, 8, 0.25); }}
    .card-excluded {{ opacity: 0.35; filter: grayscale(1); }}
    .card-sent {{ border-color: rgba(16, 185, 129, 0.4) !important; background: rgba(6, 78, 59, 0.15) !important; }}
  </style>
</head>
<body class="min-h-screen p-4 md:p-8 flex flex-col justify-between">

  <!-- Header Navigation -->
  <header class="mb-8">
    <div class="flex flex-wrap items-center justify-between gap-4 p-4 rounded-2xl glass-card border-b border-white/10 mb-6">
      <div class="flex flex-wrap items-center gap-2">
        <a href="Shaadi_Live_Dashboard.html" class="px-3.5 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition">
          💍 Master Outreach Tracker
        </a>
        <a href="Shaadi_Visitor_Beacon_Tracker.html" class="px-3.5 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition">
          📡 Visitor Beacon Engine
        </a>
        <a href="Shaadi_Above_31_Gunas_Review.html" class="px-4 py-2 rounded-xl text-xs font-bold bg-gradient-to-r from-amber-500 to-amber-600 text-slate-950 shadow-lg shadow-amber-500/25 transition ring-1 ring-white/20">
          ⭐ Top Score Review ({total_count})
        </a>
      </div>
      <div class="flex items-center gap-2">
        <span class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
          ✅ {contacted_count} Contacted
        </span>
        <span class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/20">
          <span class="w-2 h-2 rounded-full bg-amber-400 animate-ping"></span> {uncontacted_count} Uncontacted in Option B
        </span>
      </div>
    </div>

    <!-- Title Banner -->
    <div class="glass-card p-6 rounded-3xl border border-amber-500/30 bg-gradient-to-r from-amber-950/40 via-purple-950/30 to-slate-900/80 shadow-2xl relative overflow-hidden">
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
        <div>
          <div class="flex items-center gap-2 text-amber-400 text-xs font-bold uppercase tracking-widest mb-1">
            <span>✨ Ultra-Rare Compatibility Tier (Top 0.01%)</span>
            <span class="w-1.5 h-1.5 rounded-full bg-amber-400"></span>
            <span>Non-SC Verified</span>
          </div>
          <h1 class="text-3xl md:text-4xl font-extrabold text-white tracking-tight mb-2">
            Candidates with &ge; 31.0 Gunas Review Hub
          </h1>
          <p class="text-sm text-slate-300 max-w-2xl leading-relaxed">
            Review full photos, education, profession, and family background. Click <span class="text-rose-400 font-semibold">❌ Exclude / Delete</span> on any card you do not want to message. Option A (Telugu batch) is already delivered!
          </p>
        </div>

        <!-- Real-time Control Widget -->
        <div class="flex flex-col sm:flex-row items-center gap-3">
          <div class="px-5 py-3 rounded-2xl bg-slate-900/90 border border-white/10 text-center sm:text-right">
            <div class="text-[11px] text-slate-400 uppercase font-semibold">Option B Ready Pool</div>
            <div class="text-2xl font-black text-amber-400" id="selectedCount">{uncontacted_count}</div>
          </div>
          <button onclick="copyApprovedPids()" class="w-full sm:w-auto px-5 py-3 rounded-2xl font-bold text-xs bg-gradient-to-r from-amber-400 to-amber-500 text-slate-950 hover:brightness-110 transition shadow-lg shadow-amber-500/20 flex items-center justify-center gap-2">
            <span>📋 Copy Active Candidate IDs</span>
          </button>
        </div>
      </div>
    </div>
  </header>

  <!-- Filter & Search Toolbar -->
  <section class="glass-card p-4 rounded-2xl border border-white/10 mb-6 flex flex-wrap items-center justify-between gap-4">
    <div class="flex flex-wrap items-center gap-2">
      <button onclick="setFilter('uncontacted')" id="btn-uncontacted" class="filter-btn px-4 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 transition shadow">
        Option B Queue ({uncontacted_count})
      </button>
      <button onclick="setFilter('telugu')" id="btn-telugu" class="filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800/80 text-slate-300 hover:text-white transition">
        Telugu Batch ({telugu_count})
      </button>
      <button onclick="setFilter('score33')" id="btn-score33" class="filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800/80 text-slate-300 hover:text-white transition">
        Score 33.0 ({score_33_count})
      </button>
      <button onclick="setFilter('working')" id="btn-working" class="filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800/80 text-slate-300 hover:text-white transition">
        Working Professionals
      </button>
      <button onclick="setFilter('self')" id="btn-self" class="filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800/80 text-slate-300 hover:text-white transition">
        Self Managed
      </button>
      <button onclick="setFilter('all')" id="btn-all" class="filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800/80 text-slate-300 hover:text-white transition">
        All ({total_count})
      </button>
    </div>

    <div class="relative w-full sm:w-72">
      <input type="text" id="searchInput" oninput="applyFilters()" placeholder="Search by name, city, caste, job..." class="w-full pl-9 pr-4 py-2 rounded-xl bg-slate-900/80 border border-white/10 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-amber-500 transition">
      <span class="absolute left-3 top-2.5 text-slate-500 text-xs">🔍</span>
    </div>
  </section>

  <!-- Profile Cards Grid -->
  <main class="flex-1 mb-8">
    <div id="cardsGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5"></div>
  </main>

  <script>
    const candidates = {json_payload};
    let excludedPids = new Set();
    let currentFilter = 'uncontacted';

    function handleImgError(img) {{
      img.onerror = null;
      img.src = 'shaadi_app_icon_192.png';
    }}

    function toggleExclude(pid) {{
      if (excludedPids.has(pid)) {{
        excludedPids.delete(pid);
      }} else {{
        excludedPids.add(pid);
      }}
      updateSelectedCount();
      applyFilters();
    }}

    function updateSelectedCount() {{
      const uncontacted = candidates.filter(c => !c.contacted);
      const activeUncontacted = uncontacted.filter(c => !excludedPids.has(c.pid));
      document.getElementById('selectedCount').innerText = activeUncontacted.length;
    }}

    function setFilter(filter) {{
      currentFilter = filter;
      document.querySelectorAll('.filter-btn').forEach(btn => {{
        btn.className = 'filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800/80 text-slate-300 hover:text-white transition';
      }});
      const activeBtn = document.getElementById('btn-' + filter);
      if (activeBtn) {{
        activeBtn.className = 'filter-btn px-4 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 transition shadow';
      }}
      applyFilters();
    }}

    function applyFilters() {{
      const query = document.getElementById('searchInput').value.toLowerCase().trim();
      
      const filtered = candidates.filter(c => {{
        const matchesQuery = !query || 
          c.name.toLowerCase().includes(query) || 
          c.pid.toLowerCase().includes(query) || 
          c.city.toLowerCase().includes(query) || 
          c.caste.toLowerCase().includes(query) || 
          c.occupation.toLowerCase().includes(query) ||
          c.mother_tongue.toLowerCase().includes(query);

        if (!matchesQuery) return false;

        if (currentFilter === 'uncontacted') return !c.contacted;
        if (currentFilter === 'telugu') return c.mother_tongue === 'Telugu';
        if (currentFilter === 'score33') return c.score >= 33.0;
        if (currentFilter === 'working') return c.occupation && !c.occupation.toLowerCase().includes('not working');
        if (currentFilter === 'self') return c.managed_by.toLowerCase().includes('self');

        return true;
      }});

      renderGrid(filtered);
    }}

    function renderGrid(list) {{
      const grid = document.getElementById('cardsGrid');
      if (list.length === 0) {{
        grid.innerHTML = '<div class="col-span-full py-16 text-center text-slate-400 glass-card rounded-2xl"><p class="text-3xl mb-2">🔍</p><p class="text-sm font-semibold text-white">No matching candidates found.</p></div>';
        return;
      }}

      let html = '';
      for (const c of list) {{
        const isExcluded = excludedPids.has(c.pid);
        let cardClass = isExcluded ? 'card-excluded' : 'border-amber-500/20 hover:border-amber-400/50 glow-gold';
        if (c.contacted) {{
          cardClass += ' card-sent';
        }}

        const btnText = isExcluded ? '➕ Re-include' : '❌ Exclude / Delete';
        const btnClass = isExcluded ? 'bg-emerald-600 hover:bg-emerald-500 text-white' : 'bg-rose-500/20 hover:bg-rose-600 text-rose-300 hover:text-white border border-rose-500/30';

        const photoImg = c.photo_url 
          ? '<img src="' + c.photo_url + '" alt="' + c.name + '" class="w-14 h-14 rounded-2xl object-cover ring-2 ring-amber-400/30 flex-shrink-0 shadow" onerror="handleImgError(this)">'
          : '<div class="w-14 h-14 rounded-2xl bg-gradient-to-tr from-amber-900/60 to-purple-900 border border-white/10 flex items-center justify-center text-lg font-black text-amber-300 flex-shrink-0">' + c.name.charAt(0) + '</div>';

        const isTelugu = c.mother_tongue === 'Telugu';
        const langBadge = isTelugu 
          ? '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">Telugu</span>'
          : '<span class="px-2 py-0.5 rounded-md text-[10px] font-medium bg-slate-800 text-slate-300 border border-white/5">' + c.mother_tongue + '</span>';

        const statusBadge = c.contacted 
          ? '<span class="px-2 py-0.5 rounded-full text-[10px] font-black bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">✅ Contacted</span>'
          : '<span class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/10 text-amber-300 border border-amber-500/20">Pending Review</span>';

        html += '<div class="glass-card p-5 rounded-3xl border ' + cardClass + ' transition-all duration-200 flex flex-col justify-between hover:-translate-y-1">' +
          '<div>' +
            '<div class="flex items-start gap-3.5 mb-3.5">' +
              photoImg +
              '<div class="flex-1 min-w-0">' +
                '<div class="flex items-center justify-between gap-1">' +
                  '<h3 class="text-base font-bold text-white truncate">' + c.name + '</h3>' +
                  '<span class="px-2.5 py-0.5 rounded-full text-xs font-black bg-amber-500/20 text-amber-300 border border-amber-500/40">' + c.score + ' / 36</span>' +
                '</div>' +
                '<p class="text-xs text-amber-200/80 font-medium truncate mt-0.5">' + (c.occupation || 'Professional') + '</p>' +
                '<p class="text-[11px] text-slate-400 truncate mt-0.5">' + (c.age ? c.age + ' yrs • ' : '') + c.height + ' • ' + c.city + '</p>' +
              '</div>' +
            '</div>' +

            '<div class="space-y-1.5 p-3 rounded-2xl bg-slate-900/70 border border-white/5 text-xs mb-3.5">' +
              '<div class="flex justify-between items-center text-[11px]">' +
                '<span class="text-slate-400">Status:</span>' +
                statusBadge +
              '</div>' +
              '<div class="flex justify-between items-center text-[11px]">' +
                '<span class="text-slate-400">Community / Caste:</span>' +
                '<span class="text-white font-medium truncate max-w-[170px]">' + c.caste + '</span>' +
              '</div>' +
              '<div class="flex justify-between items-center text-[11px]">' +
                '<span class="text-slate-400">Mother Tongue:</span>' +
                langBadge +
              '</div>' +
              '<div class="flex justify-between items-center text-[11px]">' +
                '<span class="text-slate-400">Salary / Income:</span>' +
                '<span class="text-emerald-400 font-semibold">' + (c.income || 'Confidential') + '</span>' +
              '</div>' +
              '<div class="flex justify-between items-center text-[11px]">' +
                '<span class="text-slate-400">Managed By:</span>' +
                '<span class="text-indigo-300 font-medium">' + c.managed_by + '</span>' +
              '</div>' +
            '</div>' +

            (c.about ? '<p class="text-[11px] text-slate-300/80 italic line-clamp-2 mb-3.5 px-1">"' + c.about.trim().replace(/"/g, '&quot;') + '"</p>' : '') +
          '</div>' +

          '<div class="pt-3 border-t border-white/5 flex items-center justify-between gap-2">' +
            (c.contacted 
              ? '<span class="text-xs text-emerald-400 font-semibold flex items-center gap-1">💌 Sent on Shaadi</span>'
              : '<button data-pid="' + c.pid + '" onclick="toggleExclude(this.dataset.pid)" class="px-3 py-1.5 rounded-xl text-xs font-semibold ' + btnClass + ' transition">' +
                  btnText +
                '</button>'
            ) +
            '<a href="' + c.profile_url + '" target="_blank" class="px-3.5 py-1.5 rounded-xl text-xs font-bold bg-indigo-600 hover:bg-indigo-500 text-white transition shadow flex items-center gap-1">' +
              'View on Shaadi 👉' +
            '</a>' +
          '</div>' +
        '</div>';
      }}
      grid.innerHTML = html;
    }}

    function copyApprovedPids() {{
      const uncontacted = candidates.filter(c => !c.contacted);
      const active = uncontacted.filter(c => !excludedPids.has(c.pid)).map(c => c.pid);
      if (active.length === 0) {{
        alert('All uncontacted candidates are currently excluded.');
        return;
      }}
      navigator.clipboard.writeText(JSON.stringify(active, null, 2)).then(() => {{
        alert('Copied ' + active.length + ' active uncontacted Profile IDs to clipboard!');
      }}).catch(() => {{
        prompt('Active Profile IDs:', JSON.stringify(active));
      }});
    }}

    // Init
    applyFilters();
  </script>
</body>
</html>
"""

    with open(OUTPUT_HTML, 'w', encoding='utf-8') as f:
        f.write(html_content)

    try:
        shutil.copy2(OUTPUT_HTML, DOCS_HTML)
    except Exception as e:
        print(f"Docs copy notice: {e}")

    print(f"Successfully generated Review Hub: {OUTPUT_HTML} and {DOCS_HTML}")

if __name__ == '__main__':
    build_review_tool()
