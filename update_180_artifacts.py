import json
import os
import shutil
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

BASE_DIR = '/home/upc/every_thing_claude'
DATA_180 = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data/candidates_180_elite_33_gunas.json')
DOCS_DIR = '/home/upc/Documents'

with open(DATA_180, 'r', encoding='utf-8') as f:
    candidates = json.load(f)

json_payload = json.dumps(candidates, ensure_ascii=False)

def is_high_salary(inc):
    s = str(inc).lower()
    return any(k in s for k in ['10 lakh', '15 lakh', '20 lakh', '30 lakh', '50 lakh', '75 lakh', 'crore', '$', '£', '€'])

total = len(candidates)
contacted = sum(1 for c in candidates if c.get('contacted'))
uncontacted = total - contacted
telugu = sum(1 for c in candidates if c.get('mother_tongue') == 'Telugu')
tech_all = sum(1 for c in candidates if c.get('career_category') == 'Tech & Software')
tech_high = sum(1 for c in candidates if c.get('career_category') == 'Tech & Software' and is_high_salary(c.get('income', '')))
non_tech = sum(1 for c in candidates if c.get('career_category') != 'Tech & Software')
all_high = sum(1 for c in candidates if is_high_salary(c.get('income', '')))

bank_cnt = sum(1 for c in candidates if c.get('career_category') == 'Banking & Finance')
hr_cnt = sum(1 for c in candidates if c.get('career_category') == 'HR & Corporate')
home_cnt = sum(1 for c in candidates if c.get('career_category') == 'Homemaker & Family')
health_cnt = sum(1 for c in candidates if c.get('career_category') == 'Healthcare & Science')
edu_cnt = sum(1 for c in candidates if c.get('career_category') == 'Education & Teaching')
prof_cnt = sum(1 for c in candidates if c.get('career_category') == 'Creative & Professional')

# 1. Generate Review HTML
html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Elite 180 (33.0 / 36 Gunas) • Career &amp; Income Diversification Hub</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');
    body {{ font-family: 'Inter', sans-serif; background: #070a12; color: #f1f5f9; }}
    h1, h2, h3, .font-heading {{ font-family: 'Outfit', sans-serif; }}
    .glass-card {{ background: rgba(15, 23, 42, 0.78); backdrop-filter: blur(16px); border: 1px solid rgba(255, 255, 255, 0.08); }}
    .glow-gold {{ box-shadow: 0 0 35px -5px rgba(234, 179, 8, 0.22); }}
    .glow-cyan {{ box-shadow: 0 0 35px -5px rgba(6, 182, 212, 0.22); }}
    .card-contacted {{ border-color: rgba(16, 185, 129, 0.35) !important; background: rgba(6, 78, 59, 0.12) !important; }}
    .card-excluded {{ opacity: 0.38 !important; filter: grayscale(0.85) !important; border-color: rgba(239, 68, 68, 0.45) !important; background: rgba(69, 10, 10, 0.2) !important; }}
    .custom-scrollbar::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    .custom-scrollbar::-webkit-scrollbar-track {{ background: rgba(15, 23, 42, 0.6); }}
    .custom-scrollbar::-webkit-scrollbar-thumb {{ background: rgba(234, 179, 8, 0.3); border-radius: 9999px; }}
  </style>
</head>
<body class="min-h-screen p-4 md:p-8 flex flex-col justify-between">
  <!-- Top Navigation & Ecosystem Links -->
  <header class="mb-8">
    <div class="flex flex-wrap items-center justify-between gap-4 p-4 rounded-2xl glass-card border-b border-white/10 mb-6">
      <div class="flex flex-wrap items-center gap-2">
        <a href="Shaadi_Live_Dashboard.html" class="px-3.5 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition">
          💍 Master Tracker
        </a>
        <a href="Shaadi_Visitor_Beacon_Tracker.html" class="px-3.5 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition">
          📡 Visitor Beacon Engine
        </a>
        <a href="Shaadi_Above_31_Gunas_Review.html" class="px-3.5 py-2 rounded-xl text-xs font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition">
          ⚡ Above 31 Gunas Review
        </a>
        <a href="Shaadi_180_Elite_33_Gunas_Review.html" class="px-4 py-2 rounded-xl text-xs font-bold bg-gradient-to-r from-amber-500 to-amber-600 text-slate-950 shadow-lg shadow-amber-500/25 transition ring-1 ring-white/20">
          ⭐ Elite 180 (33.0 / 36 Gunas)
        </a>
      </div>
      <div class="flex items-center gap-2">
        <span class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
          ✅ {contacted} Contacted
        </span>
        <span id="activeQueueBadge" class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold bg-amber-500/10 text-amber-400 border border-amber-500/20">
          <span class="w-2 h-2 rounded-full bg-amber-400 animate-ping"></span> <span id="topActiveCount">{uncontacted}</span> Approved in Queue
        </span>
        <span id="topExcludedBadge" class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold bg-rose-500/10 text-rose-400 border border-rose-500/20">
          🗑️ <span id="topExcludedCount">0</span> Excluded
        </span>
      </div>
    </div>

    <!-- Hero Title Banner -->
    <div class="glass-card rounded-3xl p-6 md:p-8 border border-amber-500/30 glow-gold relative overflow-hidden mb-6">
      <div class="absolute -right-16 -top-16 w-80 h-80 bg-amber-500/10 rounded-full blur-3xl pointer-events-none"></div>
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-6 relative z-10">
        <div>
          <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-black uppercase tracking-wider bg-amber-500/15 text-amber-300 border border-amber-500/30 mb-3">
            <span>✨ Absolute Celestial Ceiling</span>
            <span class="w-1.5 h-1.5 rounded-full bg-amber-400"></span>
            <span>33.0 / 36 Gunas (Param Uttama)</span>
          </div>
          <h1 class="text-2xl md:text-4xl font-black text-white tracking-tight leading-tight mb-2">
            180 Verified Matches • Career &amp; Wealth Diversification Hub
          </h1>
          <p class="text-sm text-slate-300 max-w-3xl leading-relaxed mb-4">
            Combining <strong>High-Salary Tech Professionals (up to ₹50 LPA)</strong> for dual-income wealth creation with <strong>Diversified Non-IT Careers</strong> (Banking, Healthcare, Corporate, Education &amp; Homemakers) for complete layoff-proof family security.
          </p>

          <!-- 4 Strategic Pillars Pill Bar -->
          <div class="flex flex-wrap items-center gap-2 pt-1 text-xs">
            <span class="px-3 py-1.5 rounded-xl bg-indigo-500/15 border border-indigo-500/30 text-indigo-300 font-medium flex items-center gap-1.5">
              <span>💻 High-Salary Tech:</span> <strong class="text-white font-bold">{tech_high} High Earners</strong>
            </span>
            <span class="px-3 py-1.5 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 font-medium flex items-center gap-1.5">
              <span>🏦 Banking &amp; Finance:</span> <strong class="text-white font-bold">{bank_cnt} Profiles</strong>
            </span>
            <span class="px-3 py-1.5 rounded-xl bg-cyan-500/15 border border-cyan-500/30 text-cyan-300 font-medium flex items-center gap-1.5">
              <span>🏥 Healthcare &amp; Teaching:</span> <strong class="text-white font-bold">{health_cnt + edu_cnt} Recession-Proof</strong>
            </span>
            <span class="px-3 py-1.5 rounded-xl bg-amber-500/15 border border-amber-500/30 text-amber-300 font-medium flex items-center gap-1.5">
              <span>🏡 Family &amp; Homemaker:</span> <strong class="text-white font-bold">{home_cnt} Anchors</strong>
            </span>
          </div>
        </div>

        <div class="flex flex-col sm:flex-row items-center gap-3">
          <div class="px-5 py-3 rounded-2xl bg-slate-900/90 border border-white/10 text-center sm:text-right">
            <div class="text-[11px] text-slate-400 uppercase font-semibold">Approved Active Queue</div>
            <div id="heroActiveCount" class="text-3xl font-black text-amber-400">{uncontacted}</div>
          </div>
          <button onclick="copyApprovedPids()" class="w-full sm:w-auto px-5 py-3.5 rounded-2xl font-bold text-xs bg-gradient-to-r from-amber-400 to-amber-500 text-slate-950 hover:brightness-110 transition shadow-lg shadow-amber-500/25 flex items-center justify-center gap-2">
            <span>📋 Copy Approved Active IDs (<span id="copyBtnCount">{uncontacted}</span>)</span>
          </button>
          <button onclick="resetExclusions()" title="Restore all excluded profiles" class="px-3.5 py-3.5 rounded-2xl font-semibold text-xs bg-slate-800/80 hover:bg-slate-700 text-slate-300 hover:text-white border border-white/10 transition">
            🔄 Reset Exclusions
          </button>
        </div>
      </div>
    </div>
  </header>

  <!-- Filter & Search Toolbar with Enhanced Career Diversification & Salary Toggles -->
  <section class="glass-card p-4 rounded-2xl border border-white/10 mb-6 flex flex-col gap-3.5">
    <!-- Row 1: Primary Status & Strategic Combinations -->
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div class="flex flex-wrap items-center gap-2">
        <button onclick="setFilter('approved')" id="btn-approved" class="filter-btn px-4 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 transition shadow">
          ⭐ Approved Queue (<span id="tabApprovedCount">{uncontacted}</span>)
        </button>
        <button onclick="setFilter('high-tech')" id="btn-high-tech" class="filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-indigo-950/60 text-indigo-300 border border-indigo-500/30 hover:bg-indigo-900/60 transition">
          💻 High-Salary IT ({tech_high})
        </button>
        <button onclick="setFilter('diversified')" id="btn-diversified" class="filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-emerald-950/60 text-emerald-300 border border-emerald-500/30 hover:bg-emerald-900/60 transition">
          🌐 All Diversified Non-IT ({non_tech})
        </button>
        <button onclick="setFilter('top-earners')" id="btn-top-earners" class="filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-teal-950/60 text-teal-300 border border-teal-500/30 hover:bg-teal-900/60 transition">
          💎 Top Earners All Fields ({all_high})
        </button>
        <button onclick="setFilter('telugu')" id="btn-telugu" class="filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800/80 text-slate-300 hover:text-white transition">
          ✨ Telugu Matches ({telugu})
        </button>
        <button onclick="setFilter('all')" id="btn-all" class="filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800/80 text-slate-300 hover:text-white transition">
          All 180
        </button>
        <button onclick="setFilter('contacted')" id="btn-contacted" class="filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800/80 text-slate-300 hover:text-white transition">
          Contacted ({contacted})
        </button>
        <button onclick="setFilter('excluded')" id="btn-excluded" class="filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-rose-900/30 text-rose-300 border border-rose-500/30 hover:bg-rose-900/50 transition">
          🗑️ Excluded (<span id="tabExcludedCount">0</span>)
        </button>
      </div>

      <div class="relative w-full sm:w-72">
        <input type="text" id="searchInput" oninput="applyFilters()" placeholder="Search name, career, city, caste, income..." class="w-full pl-9 pr-4 py-2 rounded-xl bg-slate-900/80 border border-white/10 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-amber-500 transition">
        <span class="absolute left-3 top-2.5 text-slate-500 text-xs">🔍</span>
      </div>
    </div>

    <!-- Row 2: Specific Career Sectors Breakdown -->
    <div class="pt-2.5 border-t border-white/5 flex flex-wrap items-center gap-2 text-xs">
      <span class="text-[11px] uppercase tracking-wider text-slate-400 font-bold mr-1 flex items-center gap-1">
        <span>🧭 Individual Sectors:</span>
      </span>
      <button onclick="setFilter('cat-tech')" id="btn-cat-tech" class="filter-btn px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-900/80 text-indigo-300 border border-indigo-500/30 hover:bg-indigo-950/50 transition">
        💻 All Tech &amp; Software ({tech_all})
      </button>
      <button onclick="setFilter('cat-bank')" id="btn-cat-bank" class="filter-btn px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-900/80 text-emerald-300 border border-emerald-500/30 hover:bg-emerald-950/50 transition">
        🏦 Banking &amp; Finance ({bank_cnt})
      </button>
      <button onclick="setFilter('cat-hr')" id="btn-cat-hr" class="filter-btn px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-900/80 text-violet-300 border border-violet-500/30 hover:bg-violet-950/50 transition">
        💼 HR &amp; Corporate ({hr_cnt})
      </button>
      <button onclick="setFilter('cat-home')" id="btn-cat-home" class="filter-btn px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-900/80 text-amber-300 border border-amber-500/30 hover:bg-amber-950/50 transition">
        🏡 Homemaker &amp; Family ({home_cnt})
      </button>
      <button onclick="setFilter('cat-health')" id="btn-cat-health" class="filter-btn px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-900/80 text-cyan-300 border border-cyan-500/30 hover:bg-cyan-950/50 transition">
        🏥 Healthcare &amp; Science ({health_cnt})
      </button>
      <button onclick="setFilter('cat-edu')" id="btn-cat-edu" class="filter-btn px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-900/80 text-sky-300 border border-sky-500/30 hover:bg-sky-950/50 transition">
        🎓 Education &amp; Teaching ({edu_cnt})
      </button>
      <button onclick="setFilter('cat-prof')" id="btn-cat-prof" class="filter-btn px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-900/80 text-slate-300 border border-white/10 hover:bg-slate-800 transition">
        🎨 Other Professionals ({prof_cnt})
      </button>
    </div>
  </section>

  <!-- Profiles Card Grid -->
  <main class="flex-1 mb-8">
    <div id="cardsGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5"></div>
  </main>

  <footer class="pt-6 border-t border-white/10 text-center text-xs text-slate-500 flex flex-col sm:flex-row items-center justify-between gap-4">
    <div>
      Shaadi.com Autonomous Matrimonial AI Engine • Hyderabad, India
    </div>
    <div class="flex items-center gap-4">
      <a href="Shaadi_180_Elite_33_Gunas_Curation.xlsx" class="text-amber-400 hover:underline flex items-center gap-1 font-semibold">
        📊 Download 180-Curation Excel
      </a>
      <span class="text-slate-700">|</span>
      <span class="text-slate-400">Celestial Ceiling: 33.0 / 36 (Param Uttama)</span>
    </div>
  </footer>

  <!-- Profile Detail Modal -->
  <div id="detailModal" class="fixed inset-0 z-50 hidden bg-black/80 backdrop-blur-md flex items-center justify-center p-4">
    <div class="glass-card max-w-2xl w-full rounded-3xl p-6 border border-amber-500/40 relative max-h-[90vh] overflow-y-auto custom-scrollbar">
      <button onclick="closeModal()" class="absolute top-5 right-5 text-slate-400 hover:text-white text-xl font-bold">✕</button>
      <div id="modalContent"></div>
    </div>
  </div>

  <script>
    const candidates = {json_payload};
    let currentFilter = 'approved';

    // Load excluded PIDs from localStorage
    const STORAGE_KEY = 'shaadi_180_excluded_pids';
    let excludedPids = new Set();
    try {{
      const saved = localStorage.getItem(STORAGE_KEY) || localStorage.getItem('shaadi_150_excluded_pids');
      if (saved) {{
        const arr = JSON.parse(saved);
        if (Array.isArray(arr)) {{
          excludedPids = new Set(arr);
        }}
      }}
    }} catch (e) {{
      console.warn('Could not load excluded PIDs:', e);
    }}

    function saveExclusions() {{
      try {{
        localStorage.setItem(STORAGE_KEY, JSON.stringify([...excludedPids]));
        localStorage.setItem('shaadi_150_excluded_pids', JSON.stringify([...excludedPids]));
      }} catch (e) {{
        console.warn('Could not save excluded PIDs:', e);
      }}
      updateCounters();
    }}

    function toggleExclude(pid, evt) {{
      if (evt) evt.stopPropagation();
      if (excludedPids.has(pid)) {{
        excludedPids.delete(pid);
      }} else {{
        excludedPids.add(pid);
      }}
      saveExclusions();
      applyFilters();
      const modal = document.getElementById('detailModal');
      if (!modal.classList.contains('hidden')) {{
        showModal(pid);
      }}
    }}

    function resetExclusions() {{
      if (excludedPids.size === 0) {{
        alert('No candidates are currently excluded.');
        return;
      }}
      if (confirm('Are you sure you want to restore all ' + excludedPids.size + ' excluded candidates back to the queue?')) {{
        excludedPids.clear();
        saveExclusions();
        applyFilters();
      }}
    }}

    function isHighSalary(inc) {{
      if (!inc) return false;
      const s = String(inc).toLowerCase();
      return s.includes('10 lakh') || s.includes('15 lakh') || s.includes('20 lakh') || 
             s.includes('30 lakh') || s.includes('50 lakh') || s.includes('75 lakh') || 
             s.includes('crore') || s.includes('$') || s.includes('£') || s.includes('€');
    }}

    function isVeryHighSalary(inc) {{
      if (!inc) return false;
      const s = String(inc).toLowerCase();
      return s.includes('20 lakh') || s.includes('30 lakh') || s.includes('50 lakh') || 
             s.includes('75 lakh') || s.includes('crore') || s.includes('$') || s.includes('£') || s.includes('€');
    }}

    function updateCounters() {{
      const uncontacted = candidates.filter(c => !c.contacted);
      const activeUncontacted = uncontacted.filter(c => !excludedPids.has(c.pid));
      const exclCount = excludedPids.size;

      document.getElementById('topActiveCount').innerText = activeUncontacted.length;
      document.getElementById('heroActiveCount').innerText = activeUncontacted.length;
      document.getElementById('copyBtnCount').innerText = activeUncontacted.length;
      document.getElementById('tabApprovedCount').innerText = activeUncontacted.length;

      document.getElementById('topExcludedCount').innerText = exclCount;
      document.getElementById('tabExcludedCount').innerText = exclCount;
    }}

    function handleImgError(img) {{
      img.onerror = null;
      img.src = 'shaadi_app_icon_192.png';
    }}

    function setFilter(filter) {{
      currentFilter = filter;
      document.querySelectorAll('.filter-btn').forEach(btn => {{
        if (btn.id.startsWith('btn-cat-')) {{
          btn.className = 'filter-btn px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-900/80 text-slate-300 border border-white/10 hover:bg-slate-800 transition';
        }} else {{
          btn.className = 'filter-btn px-4 py-2 rounded-xl text-xs font-semibold bg-slate-800/80 text-slate-300 hover:text-white transition';
        }}
      }});
      const activeBtn = document.getElementById('btn-' + filter);
      if (activeBtn) {{
        if (filter === 'excluded') {{
          activeBtn.className = 'filter-btn px-4 py-2 rounded-xl text-xs font-bold bg-rose-500 text-white transition shadow';
        }} else if (filter === 'high-tech') {{
          activeBtn.className = 'filter-btn px-4 py-2 rounded-xl text-xs font-bold bg-indigo-500 text-white transition shadow';
        }} else if (filter === 'diversified') {{
          activeBtn.className = 'filter-btn px-4 py-2 rounded-xl text-xs font-bold bg-emerald-500 text-slate-950 transition shadow';
        }} else if (filter === 'top-earners') {{
          activeBtn.className = 'filter-btn px-4 py-2 rounded-xl text-xs font-bold bg-teal-500 text-slate-950 transition shadow';
        }} else if (filter.startsWith('cat-')) {{
          activeBtn.className = 'filter-btn px-3 py-1.5 rounded-lg text-xs font-bold bg-amber-500 text-slate-950 transition shadow';
        }} else {{
          activeBtn.className = 'filter-btn px-4 py-2 rounded-xl text-xs font-bold bg-amber-500 text-slate-950 transition shadow';
        }}
      }}
      applyFilters();
    }}

    function getCareerBadge(cat) {{
      switch(cat) {{
        case 'Tech & Software':
          return '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">💻 Tech & Software</span>';
        case 'Banking & Finance':
          return '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">🏦 Banking & Finance</span>';
        case 'HR & Corporate':
          return '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-violet-500/20 text-violet-300 border border-violet-500/30">💼 HR & Corporate</span>';
        case 'Homemaker & Family':
          return '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">🏡 Homemaker & Family</span>';
        case 'Healthcare & Science':
          return '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-cyan-500/20 text-cyan-300 border border-cyan-500/30">🏥 Healthcare & Science</span>';
        case 'Education & Teaching':
          return '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-sky-500/20 text-sky-300 border border-sky-500/30">🎓 Education & Teaching</span>';
        default:
          return '<span class="px-2 py-0.5 rounded-md text-[10px] font-medium bg-slate-800 text-slate-300 border border-white/5">🎨 Professional</span>';
      }}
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
          c.mother_tongue.toLowerCase().includes(query) ||
          (c.income && c.income.toLowerCase().includes(query)) ||
          (c.career_category && c.career_category.toLowerCase().includes(query)) ||
          (c.company && c.company.toLowerCase().includes(query));

        if (!matchesQuery) return false;

        const isExcluded = excludedPids.has(c.pid);

        if (currentFilter === 'approved') return !c.contacted && !isExcluded;
        if (currentFilter === 'excluded') return isExcluded;
        if (currentFilter === 'contacted') return c.contacted;
        if (currentFilter === 'telugu') return c.mother_tongue === 'Telugu';

        // Career Diversification & Salary filters
        if (currentFilter === 'high-tech') {{
          return c.career_category === 'Tech & Software' && isHighSalary(c.income);
        }}
        if (currentFilter === 'diversified') {{
          return c.career_category !== 'Tech & Software';
        }}
        if (currentFilter === 'top-earners') {{
          return isHighSalary(c.income);
        }}

        // Sector breakdown filters
        if (currentFilter === 'cat-tech') return c.career_category === 'Tech & Software';
        if (currentFilter === 'cat-bank') return c.career_category === 'Banking & Finance';
        if (currentFilter === 'cat-hr') return c.career_category === 'HR & Corporate';
        if (currentFilter === 'cat-home') return c.career_category === 'Homemaker & Family';
        if (currentFilter === 'cat-health') return c.career_category === 'Healthcare & Science';
        if (currentFilter === 'cat-edu') return c.career_category === 'Education & Teaching';
        if (currentFilter === 'cat-prof') return c.career_category === 'Creative & Professional';

        return true;
      }});
      renderGrid(filtered);
    }}

    function renderGrid(list) {{
      const grid = document.getElementById('cardsGrid');
      if (list.length === 0) {{
        grid.innerHTML = '<div class="col-span-full py-16 text-center text-slate-400 glass-card rounded-2xl"><p class="text-3xl mb-2">🔍</p><p class="text-sm font-semibold text-white">No candidates match your current filter.</p></div>';
        return;
      }}

      let html = '';
      for (const c of list) {{
        const isExcluded = excludedPids.has(c.pid);
        let cardClass = 'border-amber-500/20 hover:border-amber-400/50 glow-gold';
        if (c.contacted) {{ 
          cardClass += ' card-contacted'; 
        }} else if (isExcluded) {{
          cardClass += ' card-excluded';
        }}

        const photoImg = c.photo_url 
          ? '<img src="' + c.photo_url + '" alt="' + c.name + '" class="w-14 h-14 rounded-2xl object-cover ring-2 ring-amber-400/30 flex-shrink-0 shadow" onerror="handleImgError(this)">'
          : '<div class="w-14 h-14 rounded-2xl bg-gradient-to-tr from-amber-900/60 to-purple-900 border border-white/10 flex items-center justify-center text-lg font-black text-amber-300 flex-shrink-0">' + c.name.charAt(0) + '</div>';

        const isTelugu = c.mother_tongue === 'Telugu';
        const langBadge = isTelugu 
          ? '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30">Telugu</span>'
          : '<span class="px-2 py-0.5 rounded-md text-[10px] font-medium bg-slate-800 text-slate-300 border border-white/5">' + c.mother_tongue + '</span>';

        const careerPill = getCareerBadge(c.career_category);

        // High Salary badge
        let salaryHighlightBadge = '';
        if (isVeryHighSalary(c.income)) {{
          salaryHighlightBadge = '<span class="px-2 py-0.5 rounded-md text-[10px] font-black bg-emerald-500/20 text-emerald-300 border border-emerald-500/40">💎 High Earner</span>';
        }} else if (isHighSalary(c.income)) {{
          salaryHighlightBadge = '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-teal-500/20 text-teal-300 border border-teal-500/30">💰 ₹10L+ Earner</span>';
        }}

        let statusBadge = '';
        if (c.contacted) {{
          statusBadge = '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">✅ Contacted</span>';
        }} else if (isExcluded) {{
          statusBadge = '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-rose-500/20 text-rose-400 border border-rose-500/30">🗑️ Excluded</span>';
        }} else {{
          statusBadge = '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-amber-500/20 text-amber-400 border border-amber-500/30">⭐ Approved Queue</span>';
        }}

        const deleteBtn = isExcluded
          ? '<button data-pid="' + c.pid + '" onclick="toggleExclude(this.dataset.pid, event)" class="px-3 py-1.5 rounded-xl font-bold text-xs bg-rose-500/20 hover:bg-rose-500/30 text-rose-300 border border-rose-500/40 transition flex items-center gap-1">↩️ Undo</button>'
          : '<button data-pid="' + c.pid + '" onclick="toggleExclude(this.dataset.pid, event)" class="px-3 py-1.5 rounded-xl font-bold text-xs bg-slate-800/80 hover:bg-rose-950/60 text-slate-400 hover:text-rose-300 border border-white/10 hover:border-rose-500/40 transition flex items-center gap-1" title="Exclude from queue">🗑️ Delete</button>';

        html += 
          '<div class="glass-card rounded-2xl p-5 border transition-all duration-200 flex flex-col justify-between ' + cardClass + '">' +
            '<div>' +
              '<div class="flex items-start justify-between gap-3 mb-3.5">' +
                '<div class="flex items-center gap-3">' +
                  photoImg +
                  '<div>' +
                    '<div class="flex items-center gap-1.5">' +
                      '<h3 class="font-bold text-base text-white tracking-tight leading-snug">' + c.name + '</h3>' +
                    '</div>' +
                    '<p class="text-xs text-slate-400">' + c.age + ' yrs • ' + c.height + ' • ' + c.city + '</p>' +
                  '</div>' +
                '</div>' +
                '<div class="text-right flex-shrink-0">' +
                  '<div class="text-amber-400 font-extrabold text-sm">' + Number(c.score).toFixed(1) + ' / 36</div>' +
                  '<div class="text-[9px] uppercase tracking-wider text-amber-300/80 font-bold">' + c.tier + '</div>' +
                '</div>' +
              '</div>' +

              '<div class="flex flex-wrap items-center gap-1.5 mb-3">' +
                statusBadge +
                careerPill +
                salaryHighlightBadge +
                langBadge +
                '<span class="px-2 py-0.5 rounded-md text-[10px] font-medium bg-slate-800 text-slate-300 border border-white/5">' + c.caste + '</span>' +
              '</div>' +

              '<div class="space-y-1.5 bg-slate-900/60 p-3 rounded-xl border border-white/5 mb-4">' +
                '<div class="flex justify-between items-center text-[11px]">' +
                  '<span class="text-slate-400">Career / Role:</span>' +
                  '<span class="text-slate-200 font-semibold truncate max-w-[170px]">' + (c.occupation || 'Professional') + '</span>' +
                '</div>' +
                '<div class="flex justify-between items-center text-[11px]">' +
                  '<span class="text-slate-400">Annual Salary:</span>' +
                  '<span class="text-emerald-400 font-semibold">' + (c.income || 'Confidential') + '</span>' +
                '</div>' +
                '<div class="flex justify-between items-center text-[11px]">' +
                  '<span class="text-slate-400">Education:</span>' +
                  '<span class="text-slate-300 font-medium truncate max-w-[170px]">' + (c.education || 'Graduate') + '</span>' +
                '</div>' +
                '<div class="flex justify-between items-center text-[11px]">' +
                  '<span class="text-slate-400">Managed By:</span>' +
                  '<span class="text-indigo-300 font-medium">' + c.managed_by + '</span>' +
                '</div>' +
              '</div>' +
            '</div>' +

            '<div class="flex items-center gap-2 pt-2 border-t border-white/5">' +
              '<button data-pid="' + c.pid + '" onclick="showModal(this.dataset.pid)" class="flex-1 py-2 rounded-xl font-bold text-xs bg-slate-800 hover:bg-slate-700 text-slate-200 hover:text-white border border-white/10 transition flex items-center justify-center gap-1.5">' +
                '<span>🔍 Biodata</span>' +
              '</button>' +
              '<a href="' + c.profile_url + '" target="_blank" class="px-3.5 py-2 rounded-xl font-bold text-xs bg-amber-500/10 hover:bg-amber-500/20 text-amber-300 border border-amber-500/30 transition flex items-center justify-center gap-1">' +
                '<span>Open</span> ↗' +
              '</a>' +
              deleteBtn +
            '</div>' +
          '</div>';
      }}
      grid.innerHTML = html;
    }}

    function showModal(pid) {{
      const c = candidates.find(x => x.pid === pid);
      if (!c) return;

      const isExcluded = excludedPids.has(c.pid);
      const isTelugu = c.mother_tongue === 'Telugu';

      const photoHtml = c.photo_url 
        ? '<img src="' + c.photo_url + '" alt="' + c.name + '" class="w-24 h-24 rounded-2xl object-cover ring-2 ring-amber-400/50 shadow-lg" onerror="handleImgError(this)">'
        : '<div class="w-24 h-24 rounded-2xl bg-gradient-to-tr from-amber-900/60 to-purple-900 border border-white/10 flex items-center justify-center text-3xl font-black text-amber-300">' + c.name.charAt(0) + '</div>';

      const deleteModalBtn = isExcluded
        ? '<button data-pid="' + c.pid + '" onclick="toggleExclude(this.dataset.pid, event)" class="px-4 py-2.5 rounded-xl font-bold text-xs bg-rose-500/20 hover:bg-rose-500/30 text-rose-300 border border-rose-500/40 transition">↩️ Restore to Queue</button>'
        : '<button data-pid="' + c.pid + '" onclick="toggleExclude(this.dataset.pid, event)" class="px-4 py-2.5 rounded-xl font-bold text-xs bg-rose-950/40 hover:bg-rose-950/70 text-rose-300 border border-rose-500/40 transition">🗑️ Exclude Profile</button>';

      const content = 
        '<div class="flex items-center gap-4 mb-6">' +
          photoHtml +
          '<div>' +
            '<div class="flex items-center gap-2 mb-1">' +
              '<h2 class="text-2xl font-black text-white">' + c.name + '</h2>' +
              getCareerBadge(c.career_category) +
            '</div>' +
            '<p class="text-sm text-slate-300">' + c.age + ' Years • ' + c.height + ' • ' + c.city + ', ' + c.state + '</p>' +
            '<p class="text-xs text-amber-400 font-semibold mt-0.5">Shaadi ID: ' + c.pid + '</p>' +
          '</div>' +
        '</div>' +

        '<div class="grid grid-cols-2 gap-3 text-xs mb-6">' +
          '<div class="p-3 rounded-xl bg-slate-900/80 border border-white/5">' +
            '<span class="text-slate-400 block mb-1">Career Field</span>' +
            '<span class="text-white font-bold">' + (c.career_category || 'Professional') + '</span>' +
          '</div>' +
          '<div class="p-3 rounded-xl bg-slate-900/80 border border-white/5">' +
            '<span class="text-slate-400 block mb-1">Occupation & Company</span>' +
            '<span class="text-white font-bold">' + (c.occupation || 'Professional') + (c.company ? ' at ' + c.company : '') + '</span>' +
          '</div>' +
          '<div class="p-3 rounded-xl bg-slate-900/80 border border-white/5">' +
            '<span class="text-slate-400 block mb-1">Education & College</span>' +
            '<span class="text-white font-bold">' + (c.education || 'Graduate') + (c.college ? ' (' + c.college + ')' : '') + '</span>' +
          '</div>' +
          '<div class="p-3 rounded-xl bg-slate-900/80 border border-white/5">' +
            '<span class="text-slate-400 block mb-1">Annual Salary</span>' +
            '<span class="text-emerald-400 font-bold">' + (c.income || 'Confidential') + '</span>' +
          '</div>' +
          '<div class="p-3 rounded-xl bg-slate-900/80 border border-white/5">' +
            '<span class="text-slate-400 block mb-1">Astrological Nakshatra</span>' +
            '<span class="text-amber-300 font-bold">' + c.nakshatra + ' (Moon: ' + c.moon_sign + ')</span>' +
          '</div>' +
          '<div class="p-3 rounded-xl bg-slate-900/80 border border-white/5">' +
            '<span class="text-slate-400 block mb-1">Community & Caste</span>' +
            '<span class="text-slate-200 font-bold">' + c.caste + (c.sub_caste && c.sub_caste !== '-' ? ' (' + c.sub_caste + ')' : '') + '</span>' +
          '</div>' +
        '</div>' +

        '<div class="p-4 rounded-2xl bg-amber-500/10 border border-amber-500/20 mb-6">' +
          '<div class="text-xs uppercase tracking-wider font-extrabold text-amber-300 mb-1">Astrological Compatibility</div>' +
          '<div class="text-lg font-black text-white">' + Number(c.score).toFixed(1) + ' / 36 Gunas • ' + c.tier + '</div>' +
          '<p class="text-xs text-slate-300 mt-1">Exceptional astrological harmony with zero Nadi or Bhakoot doshas, ensuring marital bliss and long-term peace.</p>' +
        '</div>' +

        '<div class="flex items-center justify-between gap-3 pt-3 border-t border-white/10">' +
          deleteModalBtn +
          '<div class="flex items-center gap-2">' +
            '<button onclick="closeModal()" class="px-4 py-2.5 rounded-xl font-bold text-xs bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition">Close</button>' +
            '<a href="' + c.profile_url + '" target="_blank" class="px-5 py-2.5 rounded-xl font-bold text-xs bg-amber-500 hover:bg-amber-400 text-slate-950 transition flex items-center gap-1 shadow-lg shadow-amber-500/20">Open on Shaadi.com ↗</a>' +
          '</div>' +
        '</div>';

      document.getElementById('modalContent').innerHTML = content;
      document.getElementById('detailModal').classList.remove('hidden');
    }}

    function closeModal() {{
      document.getElementById('detailModal').classList.add('hidden');
    }}

    function copyApprovedPids() {{
      const uncontacted = candidates.filter(c => !c.contacted);
      const activeApproved = uncontacted.filter(c => !excludedPids.has(c.pid));
      const pids = activeApproved.map(c => c.pid).join(', ');
      navigator.clipboard.writeText(pids).then(() => {{
        alert('✅ Copied ' + activeApproved.length + ' approved active profile IDs to clipboard!');
      }}).catch(err => {{
        prompt('Copy approved profile IDs manually:', pids);
      }});
    }}

    // Initial render
    updateCounters();
    applyFilters();
  </script>
</body>
</html>
"""

# Save to both Shaadi_180_Elite_33_Gunas_Review.html and Shaadi_150_Elite_33_Gunas_Review.html
out_180_html = os.path.join(BASE_DIR, 'Shaadi_180_Elite_33_Gunas_Review.html')
out_150_html = os.path.join(BASE_DIR, 'Shaadi_150_Elite_33_Gunas_Review.html')

with open(out_180_html, 'w', encoding='utf-8') as f:
    f.write(html)
with open(out_150_html, 'w', encoding='utf-8') as f:
    f.write(html)

try:
    shutil.copy2(out_180_html, os.path.join(DOCS_DIR, 'Shaadi_180_Elite_33_Gunas_Review.html'))
    shutil.copy2(out_150_html, os.path.join(DOCS_DIR, 'Shaadi_150_Elite_33_Gunas_Review.html'))
except Exception as e:
    print('Docs mirror error:', e)

# 2. Generate Excel Workbook for 180
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Elite 180 - 33 Gunas"

headers = [
    "#", "Profile ID", "Candidate Name", "Gunas Score", "Celestial Tier",
    "Career Sector", "Income Tier", "Annual Income", "Occupation", "Employer",
    "Education", "College", "Age", "Height", "Mother Tongue",
    "Caste / Community", "Nakshatra", "City", "State", "Managed By",
    "Outreach Status", "Shaadi Profile URL"
]

header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
header_font = Font(name="Calibri", size=11, bold=True, color="F59E0B")
center_align = Alignment(horizontal="center", vertical="center")
left_align = Alignment(horizontal="left", vertical="center")
thin_border = Border(
    left=Side(style='thin', color='CBD5E1'),
    right=Side(style='thin', color='CBD5E1'),
    top=Side(style='thin', color='CBD5E1'),
    bottom=Side(style='thin', color='CBD5E1')
)

ws.append(headers)
for col_idx in range(1, len(headers) + 1):
    cell = ws.cell(row=1, column=col_idx)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = center_align

contacted_fill = PatternFill(start_color="ECFDF5", end_color="ECFDF5", fill_type="solid")

for idx, c in enumerate(candidates, 1):
    inc = c.get('income', 'Confidential')
    cat = c.get('career_category', 'Professional')
    
    if is_high_salary(inc):
        inc_tier = "High Earner (₹10L+)"
    elif inc and 'not' in inc.lower():
        inc_tier = "Family Focus / Non-earning"
    elif inc and 'dont' in inc.lower():
        inc_tier = "Private / Confidential"
    else:
        inc_tier = "Standard Professional"

    status = "Contacted (Awaiting Reply)" if c.get('contacted') else "Approved in Queue"
    
    row = [
        idx,
        c.get('pid'),
        c.get('name'),
        c.get('score', 33.0),
        c.get('tier', 'Param Uttama'),
        cat,
        inc_tier,
        inc,
        c.get('occupation', '-'),
        c.get('company', '-'),
        c.get('education', '-'),
        c.get('college', '-'),
        c.get('age', '-'),
        c.get('height', '-'),
        c.get('mother_tongue', '-'),
        c.get('caste', '-'),
        c.get('nakshatra', '-'),
        c.get('city', '-'),
        c.get('state', '-'),
        c.get('managed_by', '-'),
        status,
        c.get('profile_url', '')
    ]
    ws.append(row)
    
    current_row = idx + 1
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=current_row, column=col_idx)
        cell.border = thin_border
        if col_idx in [1, 2, 4, 5, 7, 13, 14, 15, 21]:
            cell.alignment = center_align
        else:
            cell.alignment = left_align
            
        if c.get('contacted') and col_idx == 21:
            cell.fill = contacted_fill

for col in ws.columns:
    max_len = max(len(str(cell.value or '')) for cell in col)
    col_letter = openpyxl.utils.get_column_letter(col[0].column)
    ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

out_180_xlsx = os.path.join(BASE_DIR, 'Shaadi_180_Elite_33_Gunas_Curation.xlsx')
out_150_xlsx = os.path.join(BASE_DIR, 'Shaadi_150_Elite_33_Gunas_Curation.xlsx')

wb.save(out_180_xlsx)
wb.save(out_150_xlsx)
try:
    shutil.copy2(out_180_xlsx, os.path.join(DOCS_DIR, 'Shaadi_180_Elite_33_Gunas_Curation.xlsx'))
    shutil.copy2(out_150_xlsx, os.path.join(DOCS_DIR, 'Shaadi_150_Elite_33_Gunas_Curation.xlsx'))
except Exception as e:
    print('Docs save error:', e)

print(f"Artifacts successfully written for 180 candidates:")
print(f" - HTML Review Hub: {out_180_html}")
print(f" - Excel Workbook: {out_180_xlsx}")
