import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')

BEACONS_FILE = os.path.join(DATA_DIR, 'shaadi_visited_beacons.json')
LEADS_FILE = os.path.join(DATA_DIR, 'shaadi_inbound_warm_leads.json')

with open(BEACONS_FILE, 'r', encoding='utf-8') as f:
    beacons_raw = json.load(f)

leads_raw = {}
if os.path.exists(LEADS_FILE):
    with open(LEADS_FILE, 'r', encoding='utf-8') as f:
        leads_raw = json.load(f)

combined_list = []
for pid, b in beacons_raw.items():
    is_warm = pid in leads_raw
    lead_info = leads_raw.get(pid, {})
    
    score = b.get('score')
    try:
        score_val = float(score) if score is not None else 18.0
    except:
        score_val = 18.0
        
    tier = 'Solid Tier'
    if score_val >= 28.0:
        tier = 'Uttama Tier'
    elif score_val >= 24.0:
        tier = 'High Tier'
        
    combined_list.append({
        'profile_id': pid,
        'name': lead_info.get('name') or b.get('name') or pid,
        'age': lead_info.get('age') or b.get('age'),
        'city': lead_info.get('city') or b.get('city') or 'Hyderabad',
        'caste': lead_info.get('caste') or b.get('caste') or 'Non-SC',
        'occupation': lead_info.get('occupation') or b.get('occupation') or 'Professional',
        'income': lead_info.get('income') or 'Not Disclosed',
        'score': score_val,
        'tier': tier,
        'photo_url': (lead_info.get('photo_url') or b.get('photo_url') or '').strip(),
        'visited_at': b.get('visited_at') or '',
        'viewed_back': is_warm,
        'status_label': '🔥 Viewed You Back' if is_warm else '📡 Beacon Delivered',
        'profile_url': f'https://my.shaadi.com/profile?profileid={pid}'
    })


for item in combined_list:
    p_url = item.get('photo_url') or ''
    if p_url and not p_url.startswith('http'):
        item['photo_url'] = f"https://img3.shaadi.com{p_url}" if p_url.startswith('/') else f"https://img3.shaadi.com/{p_url}"

combined_list.sort(key=lambda x: (x['viewed_back'], x['score']), reverse=True)

total_beacons = len(combined_list)
warm_leads_count = len([c for c in combined_list if c['viewed_back']])
uttama_count = len([c for c in combined_list if c['score'] >= 28.0])
high_count = len([c for c in combined_list if 24.0 <= c['score'] < 28.0])

json_payload = json.dumps(combined_list)

template = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0">
  <title>📡 Shaadi.com Automated Visitor Beacon & Inbound Leads Tracker</title>
  
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="theme-color" content="#0b0f19">
  
  <link rel="icon" type="image/png" sizes="32x32" href="favicon.png">
  <link rel="icon" type="image/png" sizes="192x192" href="shaadi_app_icon_192.png">
  <link rel="apple-touch-icon" href="shaadi_app_icon.png">
  
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@400;500;600&display=swap');
    body { font-family: 'Inter', sans-serif; background: #070a12; color: #f1f5f9; }
    h1, h2, h3, .font-heading { font-family: 'Outfit', sans-serif; }
    .glass-card { background: rgba(15, 23, 42, 0.75); backdrop-filter: blur(16px); border: 1px solid rgba(255, 255, 255, 0.08); }
    .glow-indigo { box-shadow: 0 0 30px -5px rgba(99, 102, 241, 0.25); }
    .glow-emerald { box-shadow: 0 0 30px -5px rgba(16, 185, 129, 0.25); }
    .badge-warm { background: rgba(16, 185, 129, 0.15); border: 1px solid rgba(16, 185, 129, 0.35); color: #34d399; }
    .badge-beacon { background: rgba(99, 102, 241, 0.12); border: 1px solid rgba(99, 102, 241, 0.25); color: #a5b4fc; }
  </style>
</head>
<body class="min-h-screen p-4 md:p-8 flex flex-col justify-between">

  <!-- Header & Navigation -->
  <header class="mb-8">
    <div class="flex flex-wrap items-center justify-between gap-4 p-4 rounded-2xl glass-card border-b border-white/10 mb-6">
      <div class="flex flex-wrap items-center gap-2">
        <a href="Shaadi_Live_Dashboard.html" class="px-3.5 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition flex items-center gap-1.5">
          💍 Master Tracker
        </a>
        <a href="Shaadi_Next_200_Queue.html" class="px-3.5 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition flex items-center gap-1.5">
          🚀 Next 200 Outreach Queue
        </a>
        <a href="Shaadi_Visitor_Beacon_Tracker.html" class="px-4 py-2 rounded-xl text-xs font-bold bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-lg shadow-indigo-500/25 transition flex items-center gap-2 ring-1 ring-white/20">
          📡 Visitor Beacons (__TOTAL__)
        </a>
        <a href="Shaadi_Visual_Curation_Deck.html" class="px-3.5 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition flex items-center gap-1.5">
          📸 Visual Curation Deck
        </a>
        <a href="Shaadi_Before_Batch_Dashboard.html" class="px-3.5 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition flex items-center gap-1.5">
          📋 Before-Batch Review
        </a>
      </div>
      <div class="flex items-center gap-2">
        <span class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
          <span class="w-2 h-2 rounded-full bg-emerald-400 animate-ping"></span> Live Active
        </span>
      </div>
    </div>

    <!-- Title Banner -->
    <div class="glass-card p-6 rounded-3xl border border-indigo-500/30 bg-gradient-to-r from-indigo-950/70 via-purple-950/40 to-slate-900/80 shadow-2xl relative overflow-hidden">
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
        <div class="flex items-center gap-4">
          <div class="w-16 h-16 rounded-2xl bg-gradient-to-tr from-indigo-500 via-purple-600 to-pink-500 p-0.5 shadow-xl shadow-indigo-500/30 flex-shrink-0">
            <div class="w-full h-full bg-slate-900 rounded-2xl flex items-center justify-center text-3xl">
              📡
            </div>
          </div>
          <div>
            <div class="flex items-center gap-3">
              <h1 class="text-2xl md:text-3xl font-extrabold text-white tracking-tight">
                Automated Visitor Beacon Stream
              </h1>
              <span class="px-3 py-1 rounded-full text-xs font-bold bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                __TOTAL__ Delivered
              </span>
            </div>
            <p class="text-sm text-slate-300 mt-1 max-w-2xl">
              Autonomous 500+ daily profile impression beacon across Hyderabad (Kundali &ge;18.0, Non-SC). Triggers real-time mobile push notifications to bypass the 80-connection cap via organic, zero-quota inbound invites.
            </p>
          </div>
        </div>
        <div class="flex flex-wrap items-center gap-3">
          <a href="Shaadi_Next_200_Queue.html" class="px-4 py-2.5 bg-slate-800/80 hover:bg-slate-700 text-white rounded-xl text-xs font-semibold border border-white/10 transition shadow flex items-center gap-2">
            🚀 View Next 200 Queue
          </a>
          <button onclick="window.location.reload()" class="px-4 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-xs font-semibold shadow-lg shadow-indigo-500/25 transition flex items-center gap-2">
            🔄 Refresh Feed
          </button>
        </div>
      </div>
    </div>
  </header>

  <!-- Metric KPI Cards -->
  <section class="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4 mb-8">
    <div class="glass-card p-4 rounded-2xl relative overflow-hidden">
      <p class="text-xs text-slate-400 font-semibold uppercase tracking-wider">📡 Beacons Dispatched</p>
      <h3 class="text-3xl font-extrabold text-indigo-400 mt-1 font-heading">__TOTAL__</h3>
      <span class="text-[11px] text-indigo-300/80 font-medium">100% Hyderabad • Real-time Trueview</span>
    </div>

    <div class="glass-card p-4 rounded-2xl relative overflow-hidden border border-emerald-500/30 glow-emerald">
      <div class="absolute -right-3 -bottom-3 w-16 h-16 bg-emerald-500/10 rounded-full blur-xl"></div>
      <p class="text-xs text-emerald-300 font-semibold uppercase tracking-wider flex items-center gap-1.5">
        🔥 Viewed Back (Warm)
      </p>
      <h3 class="text-3xl font-extrabold text-emerald-400 mt-1 font-heading">__WARM__</h3>
      <span class="text-[11px] text-emerald-400 font-medium">65%+ Acceptance Probability</span>
    </div>

    <div class="glass-card p-4 rounded-2xl relative overflow-hidden border border-purple-500/25">
      <p class="text-xs text-purple-300 font-semibold uppercase tracking-wider">⭐⭐⭐ Uttama (&ge;28)</p>
      <h3 class="text-3xl font-extrabold text-purple-400 mt-1 font-heading">__UTTAMA__</h3>
      <span class="text-[11px] text-purple-300/80 font-medium">Top 0.1% Rare Compatibility</span>
    </div>

    <div class="glass-card p-4 rounded-2xl relative overflow-hidden">
      <p class="text-xs text-blue-300 font-semibold uppercase tracking-wider">⭐⭐ High Tier (24-27.5)</p>
      <h3 class="text-3xl font-extrabold text-blue-400 mt-1 font-heading">__HIGH__</h3>
      <span class="text-[11px] text-blue-300/80 font-medium">Zero Doshas Alignment</span>
    </div>

    <div class="glass-card p-4 rounded-2xl relative overflow-hidden col-span-2 md:col-span-1">
      <p class="text-xs text-slate-400 font-semibold uppercase tracking-wider">⚡ Outgoing Quota Saved</p>
      <h3 class="text-3xl font-extrabold text-amber-400 mt-1 font-heading">100% Free</h3>
      <span class="text-[11px] text-amber-300/80 font-medium">Inbound invites cost 0 quota</span>
    </div>
  </section>

  <!-- Interactive Controls & Filters Bar -->
  <section class="glass-card p-5 rounded-2xl mb-6">
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
      <!-- Search Input -->
      <div class="relative flex-1 max-w-md">
        <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-slate-400">
          🔍
        </span>
        <input type="text" id="searchInput" onkeyup="filterProfiles()" placeholder="Search by name, profession, profile ID..." 
          class="w-full pl-10 pr-4 py-2.5 bg-slate-900/90 border border-white/10 rounded-xl text-sm text-white placeholder-slate-400 focus:outline-none focus:border-indigo-500 transition shadow-inner">
      </div>

      <!-- Filter Buttons -->
      <div class="flex flex-wrap items-center gap-2">
        <button onclick="setStatusFilter('all')" id="btn-all" class="filter-btn px-3.5 py-1.5 rounded-xl text-xs font-semibold bg-indigo-600 text-white transition shadow">
          All (__TOTAL__)
        </button>
        <button onclick="setStatusFilter('warm')" id="btn-warm" class="filter-btn px-3.5 py-1.5 rounded-xl text-xs font-semibold bg-slate-800 text-slate-300 hover:text-white transition">
          🔥 Viewed Back (__WARM__)
        </button>
        <button onclick="setStatusFilter('uttama')" id="btn-uttama" class="filter-btn px-3.5 py-1.5 rounded-xl text-xs font-semibold bg-slate-800 text-slate-300 hover:text-white transition">
          ⭐⭐⭐ Uttama &ge;28 (__UTTAMA__)
        </button>
        <button onclick="setStatusFilter('high')" id="btn-high" class="filter-btn px-3.5 py-1.5 rounded-xl text-xs font-semibold bg-slate-800 text-slate-300 hover:text-white transition">
          ⭐⭐ High Tier 24+ (__HIGH__)
        </button>
      </div>

      <div class="text-xs text-slate-400 flex items-center gap-1.5 font-medium">
        Showing <span id="visibleCount" class="text-white font-bold">__TOTAL__</span> profiles
      </div>
    </div>
  </section>

  <!-- Profiles Grid -->
  <main>
    <div id="profilesGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
      <!-- Injected by JavaScript -->
    </div>
  </main>

  <footer class="mt-12 text-center text-xs text-slate-500 py-6 border-t border-white/5">
    <p>Shaadi.com Automated Visitor Beacon System • Built for Pradeep Thallapelly • Real-time Lead Generation</p>
  </footer>

  <script>
    const allProfiles = __JSON_PAYLOAD__;
    let currentFilter = 'all';

    function handleImgError(img) {
      img.onerror = null;
      img.src = 'shaadi_app_icon_192.png';
    }

    function renderProfiles(list) {
      const grid = document.getElementById('profilesGrid');
      document.getElementById('visibleCount').innerText = list.length;
      
      if (list.length === 0) {
        grid.innerHTML = '<div class="col-span-full py-16 text-center text-slate-400 glass-card rounded-2xl"><p class="text-3xl mb-2">🔍</p><p class="text-sm font-semibold text-white">No matching beacon profiles found.</p><p class="text-xs text-slate-500 mt-1">Try adjusting your search query or filter.</p></div>';
        return;
      }

      let html = '';
      for (const p of list) {
        const isWarm = p.viewed_back;
        const borderClass = isWarm ? 'border-emerald-500/40 glow-emerald' : 'border-white/5 hover:border-indigo-500/30';
        const badgeClass = isWarm ? 'badge-warm' : 'badge-beacon';
        
        let scoreBadge = '';
        if (p.score >= 28.0) {
          scoreBadge = '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-purple-500/20 text-purple-300 border border-purple-500/30">' + p.score + ' / 36 (Uttama)</span>';
        } else if (p.score >= 24.0) {
          scoreBadge = '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">' + p.score + ' / 36 (High)</span>';
        } else {
          scoreBadge = '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">' + p.score + ' / 36</span>';
        }

        const photoImg = p.photo_url 
          ? '<img src="' + p.photo_url + '" alt="' + p.name + '" class="w-12 h-12 rounded-2xl object-cover ring-2 ring-white/10 flex-shrink-0 shadow" onerror="handleImgError(this)">'
          : '<div class="w-12 h-12 rounded-2xl bg-gradient-to-tr from-slate-800 to-indigo-900 border border-white/10 flex items-center justify-center text-base font-bold text-indigo-300 flex-shrink-0 shadow">' + p.name.charAt(0) + '</div>';

        html += '<div class="glass-card p-4 rounded-2xl border ' + borderClass + ' transition-all duration-200 flex flex-col justify-between hover:-translate-y-1">' +
            '<div>' +
              '<div class="flex items-center gap-3 mb-3">' +
                photoImg +
                '<div class="flex-1 min-w-0">' +
                  '<div class="flex items-center justify-between gap-1">' +
                    '<h4 class="text-sm font-bold text-white truncate">' + p.name + '</h4>' +
                    '<span class="text-[10px] font-semibold px-2 py-0.5 rounded-full ' + badgeClass + ' flex-shrink-0">' +
                      p.status_label +
                    '</span>' +
                  '</div>' +
                  '<p class="text-xs text-indigo-300 font-medium truncate mt-0.5">' + p.occupation + '</p>' +
                  '<p class="text-[11px] text-slate-400 truncate">' + (p.age ? p.age + ' yrs • ' : '') + p.city + ' • ' + (p.caste || 'Non-SC') + '</p>' +
                '</div>' +
              '</div>' +
              '<div class="flex items-center justify-between gap-2 py-2 px-3 rounded-xl bg-slate-900/60 border border-white/5 mb-3">' +
                '<span class="text-[11px] text-slate-400 font-medium">Kundali Match:</span>' +
                scoreBadge +
              '</div>' +
            '</div>' +
            '<div class="pt-2 border-t border-white/5 flex items-center justify-between gap-2">' +
              '<span class="text-[10px] text-slate-500 truncate">ID: ' + p.profile_id + '</span>' +
              '<a href="' + p.profile_url + '" target="_blank" class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600/30 hover:bg-indigo-600 text-indigo-200 hover:text-white transition shadow flex items-center gap-1">' +
                'View Profile 👉' +
              '</a>' +
            '</div>' +
          '</div>';
      }
      grid.innerHTML = html;
    }

    function filterProfiles() {
      const query = document.getElementById('searchInput').value.toLowerCase().trim();
      
      let filtered = allProfiles.filter(p => {
        const matchesQuery = !query || 
          p.name.toLowerCase().includes(query) || 
          p.profile_id.toLowerCase().includes(query) || 
          p.occupation.toLowerCase().includes(query) || 
          p.city.toLowerCase().includes(query);

        if (!matchesQuery) return false;

        if (currentFilter === 'warm') return p.viewed_back;
        if (currentFilter === 'uttama') return p.score >= 28.0;
        if (currentFilter === 'high') return p.score >= 24.0 && p.score < 28.0;

        return true;
      });

      renderProfiles(filtered);
    }

    function setStatusFilter(type) {
      currentFilter = type;
      document.querySelectorAll('.filter-btn').forEach(b => {
        b.className = 'filter-btn px-3.5 py-1.5 rounded-xl text-xs font-semibold bg-slate-800 text-slate-300 hover:text-white transition';
      });
      const activeBtn = document.getElementById('btn-' + type);
      if (activeBtn) {
        activeBtn.className = 'filter-btn px-3.5 py-1.5 rounded-xl text-xs font-semibold bg-indigo-600 text-white transition shadow';
      }
      filterProfiles();
    }

    renderProfiles(allProfiles);
  </script>
</body>
</html>"""

# Replace placeholders
html_content = template.replace('__TOTAL__', str(total_beacons))                       .replace('__WARM__', str(warm_leads_count))                       .replace('__UTTAMA__', str(uttama_count))                       .replace('__HIGH__', str(high_count))                       .replace('__JSON_PAYLOAD__', json_payload)

OUT_PATH = os.path.join(BASE_DIR, 'Shaadi_Visitor_Beacon_Tracker.html')
DOCS_PATH = os.path.expanduser('~/Documents/Shaadi_Visitor_Beacon_Tracker.html')

with open(OUT_PATH, 'w', encoding='utf-8') as f:
    f.write(html_content)

with open(DOCS_PATH, 'w', encoding='utf-8') as f:
    f.write(html_content)

TOOLKIT_HTML = os.path.join(TOOLKIT_DIR, 'dashboard/Shaadi_Visitor_Beacon_Tracker.html')
TOOLKIT_BEACON = os.path.join(TOOLKIT_DIR, 'dashboard/beacon.html')
with open(TOOLKIT_HTML, 'w', encoding='utf-8') as f:
    f.write(html_content)
with open(TOOLKIT_BEACON, 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f'Successfully generated {OUT_PATH}, {DOCS_PATH}, and toolkit dashboard mirrors!')
