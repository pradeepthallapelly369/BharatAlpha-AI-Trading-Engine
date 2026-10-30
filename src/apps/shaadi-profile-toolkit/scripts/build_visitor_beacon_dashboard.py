import json
import os
import re
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')):
    TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
else:
    TOOLKIT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))
DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')

BEACONS_FILE = os.path.join(DATA_DIR, 'shaadi_visited_beacons.json')
LEADS_FILE = os.path.join(DATA_DIR, 'shaadi_inbound_warm_leads.json')
PHONE_DIR_FILE = os.path.join(DATA_DIR, 'shaadi_phone_directory.json')
WA_DISPATCH_FILE = os.path.join(DATA_DIR, 'whatsapp_dispatched.json')

with open(BEACONS_FILE, 'r', encoding='utf-8') as f:
    beacons_raw = json.load(f)

leads_raw = {}
if os.path.exists(LEADS_FILE):
    with open(LEADS_FILE, 'r', encoding='utf-8') as f:
        leads_raw = json.load(f)

phone_dir = {}
if os.path.exists(PHONE_DIR_FILE):
    with open(PHONE_DIR_FILE, 'r', encoding='utf-8') as f:
        phone_dir = json.load(f)

wa_raw = {}
if os.path.exists(WA_DISPATCH_FILE):
    with open(WA_DISPATCH_FILE, 'r', encoding='utf-8') as f:
        wa_raw = json.load(f)

# Helper to find phone for a pid or name
def find_phone(pid, name=''):
    # Check phone_dir by pid
    for ph, info in phone_dir.items():
        if info.get('pid') == pid:
            return ph
    # Check wa_raw
    if pid in wa_raw and wa_raw[pid].get('phone'):
        clean = re.sub(r'[^0-9]', '', str(wa_raw[pid]['phone']))
        return clean[-10:] if len(clean) >= 10 else clean
    # Check name match in phone_dir
    if name:
        for ph, info in phone_dir.items():
            if info.get('name', '').lower() == name.lower():
                return ph
    return ''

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

    c_name = lead_info.get('name') or b.get('name') or pid
    phone = find_phone(pid, c_name)
        
    combined_list.append({
        'profile_id': pid,
        'name': c_name,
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
        'phone': phone,
        'status_label': '🔥 Viewed You Back' if is_warm else '📡 Beacon Delivered',
        'profile_url': f'https://my.shaadi.com/profile?profileid={pid}'
    })

# Also ensure candidates with known phones are present in list even if not in beacons
for ph, info in phone_dir.items():
    p_id = info.get('pid')
    if p_id and not any(x['profile_id'] == p_id for x in combined_list):
        combined_list.append({
            'profile_id': p_id,
            'name': info.get('name') or p_id,
            'age': None,
            'city': 'Hyderabad',
            'caste': 'Non-SC',
            'occupation': 'Professional',
            'income': 'Not Disclosed',
            'score': 25.0,
            'tier': 'High Tier',
            'photo_url': '',
            'visited_at': datetime.now().isoformat(),
            'viewed_back': True,
            'phone': ph,
            'status_label': '💬 WhatsApp Connected',
            'profile_url': f'https://my.shaadi.com/profile?profileid={p_id}'
        })

for item in combined_list:
    p_url = item.get('photo_url') or ''
    if p_url and not p_url.startswith('http'):
        item['photo_url'] = f"https://img3.shaadi.com{p_url}" if p_url.startswith('/') else f"https://img3.shaadi.com/{p_url}"

combined_list.sort(key=lambda x: (bool(x.get('phone')), x['viewed_back'], x['score']), reverse=True)

total_beacons = len(combined_list)
warm_leads_count = len([c for c in combined_list if c['viewed_back']])
uttama_count = len([c for c in combined_list if c['score'] >= 28.0])
high_count = len([c for c in combined_list if 24.0 <= c['score'] < 28.0])
phone_count = len([c for c in combined_list if c.get('phone')])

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
    .badge-phone { background: rgba(16, 185, 129, 0.2); border: 1px solid rgba(16, 185, 129, 0.5); color: #6ee7b7; }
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
        <a href="Shaadi_180_Elite_33_Gunas_Review.html" class="px-3.5 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition flex items-center gap-1.5">
          ⭐ Elite 180 Review
        </a>
        <a href="Shaadi_Next_200_Queue.html" class="px-3.5 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition flex items-center gap-1.5">
          🚀 Next 200 Outreach Queue
        </a>
        <a href="Shaadi_Visitor_Beacon_Tracker.html" class="px-4 py-2 rounded-xl text-xs font-bold bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-lg shadow-indigo-500/25 transition flex items-center gap-2 ring-1 ring-white/20">
          📡 Visitor Beacons (__TOTAL__)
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

    <!-- Main Title Banner -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-6 p-6 md:p-8 rounded-3xl glass-card border border-white/10 glow-indigo">
      <div>
        <div class="flex items-center gap-2 mb-2">
          <span class="px-2.5 py-1 rounded-md text-[11px] font-bold tracking-wide uppercase bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
            Autonomous Lead Magnet Engine
          </span>
          <span class="text-xs text-slate-400">• High Compatibility Filters Active</span>
        </div>
        <h1 class="text-2xl md:text-4xl font-extrabold text-white tracking-tight">
          Shaadi.com Visitor Beacon & Inbound Tracker
        </h1>
        <p class="text-sm text-slate-400 mt-2 max-w-2xl leading-relaxed">
          High-cadence dual-channel profile beacons triggering real-time mobile push notifications and registered view events. Instantly search any candidate by phone number, name, or profile ID.
        </p>
      </div>

      <!-- Quick Metrics Grid -->
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 flex-shrink-0">
        <div class="p-3.5 rounded-2xl bg-slate-900/80 border border-white/5 text-center">
          <div class="text-xl md:text-2xl font-black text-indigo-400 font-heading">__TOTAL__</div>
          <div class="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mt-0.5">Total Beacons</div>
        </div>
        <div class="p-3.5 rounded-2xl bg-emerald-950/40 border border-emerald-500/30 text-center glow-emerald">
          <div class="text-xl md:text-2xl font-black text-emerald-400 font-heading">__WARM__</div>
          <div class="text-[11px] font-semibold text-emerald-300 uppercase tracking-wider mt-0.5">🔥 Viewed Back</div>
        </div>
        <div class="p-3.5 rounded-2xl bg-emerald-950/40 border border-emerald-500/30 text-center">
          <div class="text-xl md:text-2xl font-black text-emerald-300 font-heading">__PHONE_COUNT__</div>
          <div class="text-[11px] font-semibold text-emerald-400 uppercase tracking-wider mt-0.5">💬 WhatsApp Phones</div>
        </div>
        <div class="p-3.5 rounded-2xl bg-slate-900/80 border border-white/5 text-center">
          <div class="text-xl md:text-2xl font-black text-purple-400 font-heading">__UTTAMA__</div>
          <div class="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mt-0.5">Uttama &ge;28</div>
        </div>
      </div>
    </div>
  </header>

  <!-- Interactive WhatsApp Phone Quick Search Bar -->
  <section class="mb-6 p-4 md:p-6 rounded-2xl glass-card border border-emerald-500/30 glow-emerald">
    <div class="flex items-center gap-2 mb-3">
      <span class="w-3 h-3 rounded-full bg-emerald-400 animate-pulse"></span>
      <h3 class="text-sm font-bold text-white uppercase tracking-wider">
        💬 Quick Phone & WhatsApp Replied Lookup
      </h3>
      <span class="text-xs text-slate-400">• Click any candidate or type any 10-digit number</span>
    </div>
    <div class="flex flex-wrap items-center gap-2" id="phoneQuickPills">
      <!-- Injected by JavaScript -->
    </div>
  </section>

  <!-- Filters & Search Bar -->
  <section class="mb-6">
    <div class="flex flex-wrap items-center justify-between gap-4 p-4 rounded-2xl glass-card border border-white/10">
      
      <!-- Search Box with Phone Search Support -->
      <div class="relative flex-1 min-w-[300px]">
        <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-emerald-400 font-bold">
          📞
        </span>
        <input type="text" id="searchInput" onkeyup="filterProfiles()" placeholder="Search by Phone (e.g. 9963128065, 7416195147), Name, or Profile ID..." 
          class="w-full pl-10 pr-4 py-2.5 bg-slate-900/90 border border-emerald-500/30 rounded-xl text-sm text-white placeholder-slate-400 focus:outline-none focus:border-emerald-400 transition shadow-inner">
      </div>

      <!-- Filter Buttons -->
      <div class="flex flex-wrap items-center gap-2">
        <button onclick="setStatusFilter('all')" id="btn-all" class="filter-btn px-3.5 py-1.5 rounded-xl text-xs font-semibold bg-indigo-600 text-white transition shadow">
          All (__TOTAL__)
        </button>
        <button onclick="setStatusFilter('phones')" id="btn-phones" class="filter-btn px-3.5 py-1.5 rounded-xl text-xs font-semibold bg-emerald-600/30 text-emerald-300 hover:bg-emerald-600 hover:text-white transition border border-emerald-500/40">
          💬 Has Phone (__PHONE_COUNT__)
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
    <p>Shaadi.com Automated Visitor Beacon System • Built for Pradeep Thallapelly • Real-time WhatsApp & Beacon Integration</p>
  </footer>

  <script>
    const allProfiles = __JSON_PAYLOAD__;
    let currentFilter = 'all';

    function handleImgError(img) {
      img.onerror = null;
      img.src = 'shaadi_app_icon_192.png';
    }

    // Build quick phone pills
    function buildPhonePills() {
      const pillsContainer = document.getElementById('phoneQuickPills');
      const phoneProfiles = allProfiles.filter(p => p.phone && p.phone.length >= 10);
      
      let html = '';
      for (const p of phoneProfiles) {
        html += '<button onclick="searchExact(\\'' + p.phone + '\\')" class="px-3 py-1.5 rounded-xl text-xs font-medium bg-slate-800/80 hover:bg-emerald-600/30 text-slate-300 hover:text-emerald-300 border border-white/10 hover:border-emerald-500/40 transition flex items-center gap-1.5">' +
          '<span class="w-1.5 h-1.5 rounded-full bg-emerald-400"></span>' +
          '<strong>' + p.name + '</strong>' +
          '<span class="text-emerald-400 font-mono text-[11px]">' + p.phone + '</span>' +
        '</button>';
      }
      pillsContainer.innerHTML = html;
    }

    function searchExact(val) {
      const input = document.getElementById('searchInput');
      input.value = val;
      filterProfiles();
      window.scrollTo({ top: input.offsetTop - 100, behavior: 'smooth' });
    }

    function renderProfiles(list) {
      const grid = document.getElementById('profilesGrid');
      document.getElementById('visibleCount').innerText = list.length;
      
      if (list.length === 0) {
        grid.innerHTML = '<div class="col-span-full py-16 text-center text-slate-400 glass-card rounded-2xl"><p class="text-3xl mb-2">🔍</p><p class="text-sm font-semibold text-white">No matching candidate profiles found.</p><p class="text-xs text-slate-500 mt-1">Try searching by 10-digit phone, profile ID, or name.</p></div>';
        return;
      }

      let html = '';
      for (const p of list) {
        const isWarm = p.viewed_back;
        const hasPhone = Boolean(p.phone && p.phone.length >= 10);
        const borderClass = hasPhone ? 'border-emerald-500/50 glow-emerald ring-1 ring-emerald-500/20' : (isWarm ? 'border-indigo-500/40 glow-indigo' : 'border-white/5 hover:border-indigo-500/30');
        const badgeClass = hasPhone ? 'badge-phone font-bold' : (isWarm ? 'badge-warm' : 'badge-beacon');
        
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

        let phoneBlock = '';
        if (hasPhone) {
          phoneBlock = '<div class="flex items-center justify-between gap-2 py-1.5 px-3 rounded-xl bg-emerald-950/40 border border-emerald-500/30 mb-2.5">' +
            '<span class="text-xs font-mono font-bold text-emerald-300 flex items-center gap-1.5">' +
              '<span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span> +91 ' + p.phone +
            '</span>' +
            '<a href="https://wa.me/91' + p.phone + '" target="_blank" class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-emerald-500 text-slate-950 hover:bg-emerald-400 transition shadow flex items-center gap-1">' +
              'WhatsApp 💬' +
            '</a>' +
          '</div>';
        }

        html += '<div class="glass-card p-4 rounded-2xl border ' + borderClass + ' transition-all duration-200 flex flex-col justify-between hover:-translate-y-1">' +
            '<div>' +
              '<div class="flex items-center gap-3 mb-3">' +
                photoImg +
                '<div class="flex-1 min-w-0">' +
                  '<div class="flex items-center justify-between gap-1">' +
                    '<h4 class="text-sm font-bold text-white truncate">' + p.name + '</h4>' +
                    '<span class="text-[10px] font-semibold px-2 py-0.5 rounded-full ' + badgeClass + ' flex-shrink-0">' +
                      (hasPhone ? '💬 WhatsApp Verified' : p.status_label) +
                    '</span>' +
                  '</div>' +
                  '<p class="text-xs text-indigo-300 font-medium truncate mt-0.5">' + p.occupation + '</p>' +
                  '<p class="text-[11px] text-slate-400 truncate">' + (p.age ? p.age + ' yrs • ' : '') + p.city + ' • ' + (p.caste || 'Non-SC') + '</p>' +
                '</div>' +
              '</div>' +
              phoneBlock +
              '<div class="flex items-center justify-between gap-2 py-2 px-3 rounded-xl bg-slate-900/60 border border-white/5 mb-3">' +
                '<span class="text-[11px] text-slate-400 font-medium">Kundali Match:</span>' +
                scoreBadge +
              '</div>' +
            '</div>' +
            '<div class="pt-2 border-t border-white/5 flex items-center justify-between gap-2">' +
              '<span class="text-[10px] text-slate-500 truncate font-mono">ID: ' + p.profile_id + '</span>' +
              '<a href="' + p.profile_url + '" target="_blank" class="px-3 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600/30 hover:bg-indigo-600 text-indigo-200 hover:text-white transition shadow flex items-center gap-1">' +
                'Shaadi Profile 👉' +
              '</a>' +
            '</div>' +
          '</div>';
      }
      grid.innerHTML = html;
    }

    function filterProfiles() {
      const rawQuery = document.getElementById('searchInput').value.trim();
      const query = rawQuery.toLowerCase();
      const cleanDigits = rawQuery.replace(/[^0-9]/g, '');
      
      let filtered = allProfiles.filter(p => {
        let matchesPhone = false;
        if (cleanDigits && cleanDigits.length >= 3 && p.phone) {
          matchesPhone = p.phone.includes(cleanDigits) || cleanDigits.includes(p.phone);
        }

        const matchesQuery = !query || 
          matchesPhone ||
          p.name.toLowerCase().includes(query) || 
          p.profile_id.toLowerCase().includes(query) || 
          p.occupation.toLowerCase().includes(query) || 
          p.city.toLowerCase().includes(query);

        if (!matchesQuery) return false;

        if (currentFilter === 'phones') return Boolean(p.phone && p.phone.length >= 10);
        if (currentFilter === 'warm') return p.viewed_back;
        if (currentFilter === 'uttama') return p.score >= 28.0;
        if (currentFilter === 'high') return p.score >= 24.0 && p.score < 28.0;

        return true;
      });

      renderProfiles(filtered);
    }

    function setStatusFilter(filter) {
      currentFilter = filter;
      document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.classList.remove('bg-indigo-600', 'bg-emerald-600', 'text-white');
        btn.classList.add('bg-slate-800', 'text-slate-300');
      });
      const activeBtn = document.getElementById('btn-' + filter);
      if (activeBtn) {
        activeBtn.classList.remove('bg-slate-800', 'text-slate-300');
        if (filter === 'phones') {
          activeBtn.classList.add('bg-emerald-600', 'text-white');
        } else {
          activeBtn.classList.add('bg-indigo-600', 'text-white');
        }
      }
      filterProfiles();
    }

    window.addEventListener('DOMContentLoaded', () => {
      buildPhonePills();
      renderProfiles(allProfiles);
    });
  </script>
</body>
</html>
"""

html_out = template.replace('__TOTAL__', str(total_beacons))
html_out = html_out.replace('__WARM__', str(warm_leads_count))
html_out = html_out.replace('__UTTAMA__', str(uttama_count))
html_out = html_out.replace('__HIGH__', str(high_count))
html_out = html_out.replace('__PHONE_COUNT__', str(phone_count))
html_out = html_out.replace('__JSON_PAYLOAD__', json_payload)

out_path = os.path.join(BASE_DIR, 'Shaadi_Visitor_Beacon_Tracker.html')
doc_path = os.path.expanduser('~/Documents/Shaadi_Visitor_Beacon_Tracker.html')
toolkit_path = os.path.join(TOOLKIT_DIR, 'dashboard/Shaadi_Visitor_Beacon_Tracker.html')
toolkit_beacon_path = os.path.join(TOOLKIT_DIR, 'dashboard/beacon.html')

with open(out_path, 'w', encoding='utf-8') as f:
    f.write(html_out)

try:
    with open(doc_path, 'w', encoding='utf-8') as f:
        f.write(html_out)
except Exception:
    pass

try:
    with open(toolkit_path, 'w', encoding='utf-8') as f:
        f.write(html_out)
    with open(toolkit_beacon_path, 'w', encoding='utf-8') as f:
        f.write(html_out)
except Exception:
    pass

etc_dash = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard'
if os.path.exists(etc_dash):
    try:
        with open(os.path.join(etc_dash, 'beacon.html'), 'w', encoding='utf-8') as f:
            f.write(html_out)
        with open(os.path.join(etc_dash, 'Shaadi_Visitor_Beacon_Tracker.html'), 'w', encoding='utf-8') as f:
            f.write(html_out)
    except Exception:
        pass

print(f"Successfully generated {out_path} with {phone_count} WhatsApp phone numbers mapped!")
