# -*- coding: utf-8 -*-
"""
Build Interactive Candidate Validation Deck for Medium Elite Cohort (5'3" to 5'6")
With 4 Batch Filter Chips:
- Batch 1: 🌟 Uttama Elite (28-36 Gunas) (84)
- Batch 2: 💫 Height 5'6" & Active 5'5" (150)
- Batch 3: 💫 Active 5'5" & 5'4" (150)
- Batch 4: 💫 Active 5'4" & 5'3" (153)
"""

import os, sys, json

PRIMARY_DATA_DIR = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data'
DATA_FILE = os.path.join(PRIMARY_DATA_DIR, 'elite_5_3_to_5_6_curated.json')
EXCLUDED_FILE = os.path.join(PRIMARY_DATA_DIR, 'goud_excluded_pids.json')

with open(DATA_FILE, 'r', encoding='utf-8') as f:
    candidates = json.load(f)

initial_excluded = []
if os.path.exists(EXCLUDED_FILE):
    try:
        with open(EXCLUDED_FILE, 'r') as f:
            initial_excluded = json.load(f)
    except Exception:
        initial_excluded = []

json_data = json.dumps(candidates, ensure_ascii=False)
initial_excluded_json = json.dumps(initial_excluded)

b1_count = sum(1 for c in candidates if c.get('Batch_Number') == 1)
b2_count = sum(1 for c in candidates if c.get('Batch_Number') == 2)
b3_count = sum(1 for c in candidates if c.get('Batch_Number') == 3)
b4_count = sum(1 for c in candidates if c.get('Batch_Number') == 4)

html_content = f"""<!DOCTYPE html>
<html lang="en" class="h-full bg-[#070b14] text-slate-100">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>👑 Medium Elite Cohort (5'3" - 5'6") • Candidate Validation Deck</title>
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
            surface: {{
              800: '#141c2e',
              850: '#111728',
              900: '#0c111d',
              950: '#070b14',
            }}
          }}
        }}
      }}
    }}
  </script>
  <style>
    .glass-card {{
      background: rgba(20, 28, 46, 0.7);
      backdrop-filter: blur(12px);
      border: 1px solid rgba(255, 255, 255, 0.08);
      transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
    }}
    .glass-card:hover {{
      border-color: rgba(245, 158, 11, 0.35);
      box-shadow: 0 10px 32px rgba(0, 0, 0, 0.55);
      transform: translateY(-2px);
    }}
    .card-excluded {{
      opacity: 0.32;
      filter: grayscale(90%);
      border-color: rgba(239, 68, 68, 0.45) !important;
      transform: none !important;
    }}
    .custom-scrollbar::-webkit-scrollbar {{
      width: 6px;
      height: 6px;
    }}
    .custom-scrollbar::-webkit-scrollbar-track {{
      background: #070b14;
    }}
    .custom-scrollbar::-webkit-scrollbar-thumb {{
      background: #1e293b;
      border-radius: 9999px;
    }}
  </style>
</head>
<body class="min-h-full flex flex-col font-sans antialiased text-slate-200">

  <!-- TOP APP HEADER -->
  <header class="sticky top-0 z-50 border-b border-white/10 bg-[#070b14]/90 backdrop-blur-xl">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3.5 flex flex-wrap items-center justify-between gap-4">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-amber-500 to-indigo-600 flex items-center justify-center shadow-lg shadow-amber-500/20 text-white text-xl font-bold">
          👑
        </div>
        <div>
          <div class="flex items-center gap-2">
            <h1 class="text-lg font-bold font-display text-white tracking-tight">Medium Elite Cohort Validation Deck</h1>
            <span class="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-amber-500/20 text-amber-300 border border-amber-500/30">HEIGHT 5'3" – 5'6"</span>
            <span class="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">4 BATCHES</span>
          </div>
          <p class="text-xs text-slate-400">Batch 1: 28+ Gunas (84) • Batch 2: 5'6" & 5'5" (150) • Batch 3: 5'5" & 5'4" (150) • Batch 4: 5'3" (153)</p>
        </div>
      </div>

      <!-- Live Counters & Navigation -->
      <div class="flex items-center gap-3">
        <div class="px-3 py-1.5 rounded-xl bg-surface-900 border border-white/10 flex items-center gap-3 text-xs">
          <div><span class="text-slate-400">Total:</span> <span id="statTotal" class="font-bold text-white">537</span></div>
          <div class="w-px h-3 bg-white/10"></div>
          <div><span class="text-emerald-400">Delivered Today:</span> <span class="font-bold text-emerald-400">51</span></div>
          <div class="w-px h-3 bg-white/10"></div>
          <div><span class="text-amber-400">Standby (7:30 AM):</span> <span class="font-bold text-amber-300">28</span></div>
          <div class="w-px h-3 bg-white/10"></div>
          <div><span class="text-rose-400">Excluded:</span> <span id="statExcluded" class="font-bold text-rose-400">5</span></div>
        </div>

        <a href="/Shaadi_Tall_Elite_355_Validation.html" class="px-3 py-1.5 rounded-xl text-xs font-medium bg-surface-800 hover:bg-surface-700 text-slate-300 border border-white/10 transition">
          Tall Elite (355) ➔
        </a>

        <a href="/Shaadi_Suite_Portal.html" class="px-3.5 py-1.5 rounded-xl text-xs font-semibold bg-amber-500 hover:bg-amber-400 text-slate-950 shadow-md shadow-amber-500/20 transition flex items-center gap-1.5">
          <span>Shaadi Command Hub ➔</span>
        </a>
      </div>
    </div>
  </header>

  <!-- VALIDATION NOTICE BAR -->
  <div class="bg-amber-500/10 border-b border-amber-500/20 px-4 py-2.5 text-center text-xs text-amber-200 flex items-center justify-center gap-2">
    <span>🛡️</span>
    <span class="font-medium"><strong>⚡ Wave 1 Active:</strong> <strong>51 Batch 1 invitations successfully delivered</strong> today (HTTP 200). Daily quota limit reached. <strong>⏰ Auto-Standby Active:</strong> Automatically resuming at <strong>07:30 AM IST tomorrow (Nov 4)</strong> to deliver the remaining 28 profiles!</span>
  </div>

  <!-- MAIN CONTAINER -->
  <main class="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6">

    <!-- SEARCH & FILTER TOOLBAR -->
    <div class="glass-card rounded-2xl p-4 space-y-3 shadow-xl">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <!-- Quick Filter Chips -->
        <div class="flex flex-wrap items-center gap-2">
          <button onclick="setFilter('ALL')" id="pill-ALL" class="filter-pill px-3 py-1.5 rounded-xl text-xs font-semibold bg-amber-500 text-slate-950 transition">
            All Candidates (<span id="countAll">537</span>)
          </button>
          <button onclick="setFilter('BATCH1')" id="pill-BATCH1" class="filter-pill px-3 py-1.5 rounded-xl text-xs font-semibold bg-surface-900 border border-amber-500/30 text-amber-300 hover:bg-amber-500/10 transition">
            🌟 Batch 1: 28+ Gunas ({b1_count})
          </button>
          <button onclick="setFilter('BATCH2')" id="pill-BATCH2" class="filter-pill px-3 py-1.5 rounded-xl text-xs font-semibold bg-surface-900 border border-emerald-500/30 text-emerald-300 hover:bg-emerald-500/10 transition">
            💫 Batch 2: 5'6" & 5'5" ({b2_count})
          </button>
          <button onclick="setFilter('BATCH3')" id="pill-BATCH3" class="filter-pill px-3 py-1.5 rounded-xl text-xs font-semibold bg-surface-900 border border-blue-500/30 text-blue-300 hover:bg-blue-500/10 transition">
            💫 Batch 3: 5'5" & 5'4" ({b3_count})
          </button>
          <button onclick="setFilter('BATCH4')" id="pill-BATCH4" class="filter-pill px-3 py-1.5 rounded-xl text-xs font-semibold bg-surface-900 border border-purple-500/30 text-purple-300 hover:bg-purple-500/10 transition">
            💫 Batch 4: 5'4" & 5'3" ({b4_count})
          </button>
          <button onclick="setFilter('EXCLUDED')" id="pill-EXCLUDED" class="filter-pill px-3 py-1.5 rounded-xl text-xs font-semibold bg-surface-900 border border-rose-500/30 text-rose-300 hover:bg-rose-500/10 transition">
            ❌ Excluded (<span id="countExcludedPill">0</span>)
          </button>
        </div>

        <!-- View Controls & Export -->
        <div class="flex items-center gap-2">
          <!-- View switch -->
          <div class="bg-surface-900 border border-white/10 rounded-xl p-0.5 flex items-center text-xs">
            <button onclick="setView('grid')" id="btnViewGrid" class="px-2.5 py-1 rounded-lg bg-surface-800 text-white font-semibold">
              🎴 Cards
            </button>
            <button onclick="setView('compact')" id="btnViewCompact" class="px-2.5 py-1 rounded-lg text-slate-400 hover:text-white">
              📋 List
            </button>
          </div>

          <!-- Sort dropdown -->
          <select id="sortSelect" onchange="applyFilters()" class="bg-surface-900 border border-white/10 rounded-xl px-2.5 py-1 text-xs text-slate-300 focus:outline-none focus:border-amber-500">
            <option value="priority_asc">Sort: Batch & Priority Order</option>
            <option value="gunas_desc">Sort: Highest Gunas First</option>
            <option value="height_desc">Sort: Height (Tallest 5'6")</option>
            <option value="photos_desc">Sort: Most Photos</option>
            <option value="age_asc">Sort: Age (Youngest First)</option>
          </select>

          <!-- Export -->
          <button onclick="exportActiveList()" class="px-3 py-1.5 rounded-xl text-xs font-medium bg-surface-800 hover:bg-surface-700 text-slate-300 border border-white/10 transition flex items-center gap-1">
            <span>📥 Export</span>
          </button>
        </div>
      </div>

      <!-- Instant Search Bar -->
      <div class="relative">
        <input 
          type="text" 
          id="searchInput" 
          oninput="applyFilters()" 
          placeholder="Instant search by Name, Occupation, Employer, City, Caste, Mother Tongue, or Profile ID..."
          class="w-full bg-surface-900/90 border border-white/10 rounded-xl px-4 py-2.5 pl-10 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-amber-500 transition"
        >
        <span class="absolute left-3.5 top-3 text-slate-500 text-xs">🔍</span>
      </div>
    </div>

    <!-- CANDIDATES GRID CONTAINER -->
    <div id="candidatesContainer" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <!-- Injected via JS -->
    </div>

    <!-- EMPTY STATE -->
    <div id="emptyState" class="hidden glass-card rounded-2xl p-12 text-center space-y-3">
      <div class="text-4xl">🔍</div>
      <h3 class="text-base font-bold text-white">No candidates match your current filter</h3>
      <p class="text-xs text-slate-400">Try adjusting your search query or selecting a different filter chip.</p>
      <button onclick="setFilter('ALL')" class="px-4 py-2 rounded-xl bg-amber-500 text-slate-950 font-semibold text-xs">
        Reset All Filters
      </button>
    </div>

  </main>

  <!-- PROFILE MODAL -->
  <div id="profileModal" class="fixed inset-0 z-50 hidden flex items-center justify-center p-4 bg-black/80 backdrop-blur-md">
    <div class="glass-card max-w-2xl w-full rounded-2xl p-6 space-y-5 max-h-[90vh] overflow-y-auto custom-scrollbar border border-white/15">
      <div class="flex items-start justify-between gap-4">
        <div class="flex items-center gap-3">
          <img id="modalPhoto" src="" class="w-16 h-16 rounded-xl object-cover border border-white/10 shadow-md">
          <div>
            <h3 id="modalName" class="text-lg font-bold font-display text-white"></h3>
            <p id="modalSub" class="text-xs text-slate-400"></p>
            <div class="flex items-center gap-2 mt-1">
              <span id="modalBatchBadge" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-indigo-500/20 text-indigo-300 border border-indigo-500/30"></span>
              <span id="modalGunasBadge" class="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30"></span>
            </div>
          </div>
        </div>
        <button onclick="closeModal()" class="w-8 h-8 rounded-lg bg-surface-800 hover:bg-surface-700 text-slate-400 hover:text-white flex items-center justify-center text-sm font-bold">
          ✕
        </button>
      </div>

      <!-- Ashtakoot Kundali Gunas Breakdown -->
      <div class="p-3 rounded-xl bg-surface-900 border border-white/10 space-y-2">
        <h4 class="text-xs font-bold text-amber-300">🌟 Ashtakoot Kundali 8-Fold Gunas Breakdown</h4>
        <div id="modalGunasBreakdown" class="grid grid-cols-4 gap-2 text-[11px] text-slate-300">
          <!-- Injected via JS -->
        </div>
      </div>

      <!-- High-EQ Personalized Drafts -->
      <div class="space-y-3">
        <div class="flex items-center justify-between">
          <h4 class="text-xs font-bold text-white">📝 High-EQ Personalized Message Drafts</h4>
          <span class="text-[10px] text-slate-400">Tailored to profession, vegetarian lifestyle & horoscope</span>
        </div>

        <div class="space-y-3">
          <!-- Family Note -->
          <div class="space-y-1">
            <div class="flex items-center justify-between text-[11px]">
              <span class="font-semibold text-slate-300">👨‍👩‍👧 Family Note (for Parent / Guardian Managed)</span>
              <button onclick="copyModalText('modalMsgFamily')" class="text-amber-400 hover:text-amber-300 text-[10px] font-semibold">
                📋 Copy Family Note
              </button>
            </div>
            <textarea id="modalMsgFamily" readonly rows="5" class="w-full bg-surface-950 border border-white/10 rounded-xl p-3 text-xs text-slate-300 font-sans custom-scrollbar"></textarea>
          </div>

          <!-- Self Note -->
          <div class="space-y-1">
            <div class="flex items-center justify-between text-[11px]">
              <span class="font-semibold text-slate-300">👤 Direct Note (for Self Managed)</span>
              <button onclick="copyModalText('modalMsgSelf')" class="text-indigo-400 hover:text-indigo-300 text-[10px] font-semibold">
                📋 Copy Direct Note
              </button>
            </div>
            <textarea id="modalMsgSelf" readonly rows="5" class="w-full bg-surface-950 border border-white/10 rounded-xl p-3 text-xs text-slate-300 font-sans custom-scrollbar"></textarea>
          </div>
        </div>
      </div>

      <div class="flex items-center justify-between pt-2 border-t border-white/10">
        <a id="modalShaadiLink" href="#" target="_blank" class="text-xs text-amber-400 hover:underline flex items-center gap-1 font-semibold">
          <span>Open Full Profile on Shaadi.com ➔</span>
        </a>
        <button onclick="closeModal()" class="px-4 py-1.5 rounded-xl bg-surface-800 hover:bg-surface-700 text-white text-xs font-medium">
          Close
        </button>
      </div>
    </div>
  </div>

  <!-- SCRIPT LOGIC -->
  <script>
    const CANDIDATES = {json_data};
    let excludedSet = new Set({initial_excluded_json});

    // Check localStorage for saved exclusions
    try {{
      const savedEx = localStorage.getItem('shaadi_medium_elite_excluded');
      if (savedEx) {{
        JSON.parse(savedEx).forEach(p => excludedSet.add(p));
      }}
    }} catch (e) {{}}

    let currentFilter = 'ALL';
    let currentView = 'grid';

    function setFilter(filt) {{
      currentFilter = filt;
      document.querySelectorAll('.filter-pill').forEach(btn => {{
        btn.classList.remove('bg-amber-500', 'text-slate-950');
        btn.classList.add('bg-surface-900', 'text-slate-300');
      }});
      const activeBtn = document.getElementById('pill-' + filt);
      if (activeBtn) {{
        activeBtn.classList.remove('bg-surface-900', 'text-slate-300');
        activeBtn.classList.add('bg-amber-500', 'text-slate-950');
      }}
      applyFilters();
    }}

    function setView(view) {{
      currentView = view;
      const btnGrid = document.getElementById('btnViewGrid');
      const btnCompact = document.getElementById('btnViewCompact');
      if (view === 'grid') {{
        btnGrid.classList.add('bg-surface-800', 'text-white', 'font-semibold');
        btnGrid.classList.remove('text-slate-400');
        btnCompact.classList.remove('bg-surface-800', 'text-white', 'font-semibold');
        btnCompact.classList.add('text-slate-400');
        document.getElementById('candidatesContainer').className = 'grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4';
      }} else {{
        btnCompact.classList.add('bg-surface-800', 'text-white', 'font-semibold');
        btnCompact.classList.remove('text-slate-400');
        btnGrid.classList.remove('bg-surface-800', 'text-white', 'font-semibold');
        btnGrid.classList.add('text-slate-400');
        document.getElementById('candidatesContainer').className = 'space-y-2';
      }}
      applyFilters();
    }}

    function toggleExclude(pid, evt) {{
      if (evt) evt.stopPropagation();
      if (excludedSet.has(pid)) {{
        excludedSet.delete(pid);
        fetch('/api/restore', {{
          method: 'POST',
          headers: {{'Content-Type': 'application/json'}},
          body: JSON.stringify({{pid: pid}})
        }}).catch(e => {{}});
      }} else {{
        excludedSet.add(pid);
        fetch('/api/exclude', {{
          method: 'POST',
          headers: {{'Content-Type': 'application/json'}},
          body: JSON.stringify({{pid: pid}})
        }}).catch(e => {{}});
      }}

      try {{
        localStorage.setItem('shaadi_medium_elite_excluded', JSON.stringify(Array.from(excludedSet)));
      }} catch (e) {{}}

      updateStats();
      applyFilters();
    }}

    function updateStats() {{
      const total = CANDIDATES.length;
      const excluded = excludedSet.size;
      const approved = total - excluded;

      document.getElementById('statTotal').textContent = total;
      document.getElementById('statApproved').textContent = approved;
      document.getElementById('statExcluded').textContent = excluded;
      document.getElementById('countAll').textContent = total;
      document.getElementById('countExcludedPill').textContent = excluded;
    }}

    function applyFilters() {{
      const search = (document.getElementById('searchInput').value || '').toLowerCase().trim();
      const sort = document.getElementById('sortSelect').value;

      let filtered = CANDIDATES.filter(c => {{
        // Filter pills
        if (currentFilter === 'BATCH1' && c.Batch_Number !== 1) return false;
        if (currentFilter === 'BATCH2' && c.Batch_Number !== 2) return false;
        if (currentFilter === 'BATCH3' && c.Batch_Number !== 3) return false;
        if (currentFilter === 'BATCH4' && c.Batch_Number !== 4) return false;
        if (currentFilter === 'EXCLUDED' && !excludedSet.has(c.Profile_ID)) return false;

        // Search text
        if (search) {{
          const blob = `${{c.Full_Name}} ${{c.Profile_ID}} ${{c.Occupation}} ${{c.Employer}} ${{c.Education}} ${{c.City}} ${{c.State}} ${{c.Caste}} ${{c.Mother_Tongue}}`.toLowerCase();
          if (!blob.includes(search)) return false;
        }}

        return true;
      }});

      // Sort
      if (sort === 'priority_asc') {{
        filtered.sort((a, b) => {{
          if (a.Batch_Number !== b.Batch_Number) return a.Batch_Number - b.Batch_Number;
          return (a.Batch_Priority_Rank || 0) - (b.Batch_Priority_Rank || 0);
        }});
      }} else if (sort === 'gunas_desc') {{
        filtered.sort((a, b) => (b.Kundali_Gunas || -1) - (a.Kundali_Gunas || -1));
      }} else if (sort === 'height_desc') {{
        filtered.sort((a, b) => (b.Height_Inches || 0) - (a.Height_Inches || 0));
      }} else if (sort === 'photos_desc') {{
        filtered.sort((a, b) => (b.Photo_Count || 0) - (a.Photo_Count || 0));
      }} else if (sort === 'age_asc') {{
        filtered.sort((a, b) => (a.Age || 99) - (b.Age || 99));
      }}

      renderCandidates(filtered);
    }}

    function renderCandidates(list) {{
      const container = document.getElementById('candidatesContainer');
      const emptyState = document.getElementById('emptyState');

      if (!list.length) {{
        container.innerHTML = '';
        emptyState.classList.remove('hidden');
        return;
      }}

      emptyState.classList.add('hidden');

      if (currentView === 'grid') {{
        container.innerHTML = list.map(c => renderCard(c)).join('');
      }} else {{
        container.innerHTML = list.map(c => renderCompactRow(c)).join('');
      }}
    }}

    function renderCard(c) {{
      const isEx = excludedSet.has(c.Profile_ID);
      const gunasBadgeColor = (c.Kundali_Gunas >= 28.0) 
        ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40' 
        : (c.Kundali_Gunas >= 18.0 ? 'bg-blue-500/20 text-blue-300 border-blue-500/40' : 'bg-amber-500/20 text-amber-300 border-amber-500/40');

      const batchBadgeColor = c.Batch_Number === 1 
        ? 'bg-amber-500/20 text-amber-300 border-amber-500/40'
        : (c.Batch_Number === 2 ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40' : 'bg-blue-500/20 text-blue-300 border-blue-500/40');

      return `
        <div class="glass-card rounded-2xl p-4 flex flex-col justify-between space-y-3 relative overflow-hidden ${{isEx ? 'card-excluded' : ''}}">
          <div class="flex items-start gap-3">
            <div class="relative flex-shrink-0">
              <img 
                src="${{c.Photo_Thumbnail}}" 
                class="w-16 h-20 rounded-xl object-cover border border-white/10 shadow-md cursor-pointer hover:scale-105 transition"
                onclick="openModal('${{c.Profile_ID}}')"
                onerror="this.src='https://img2.shaadi.com/imgs/profiles/450-photo-request-female.png'"
              >
              <span class="absolute bottom-1 right-1 px-1.5 py-0.2 rounded bg-black/70 text-[9px] font-mono text-white">
                📸 ${{c.Photo_Count}}
              </span>
            </div>

            <div class="flex-1 min-w-0 space-y-1">
              <div class="flex items-center justify-between gap-1">
                <h3 class="text-sm font-bold text-white truncate cursor-pointer hover:text-amber-400 transition" onclick="openModal('${{c.Profile_ID}}')">
                  ${{c.Full_Name}}
                </h3>
                <span class="text-[11px] font-mono text-slate-400 flex-shrink-0">${{c.Age}}y • ${{c.Height_Inches ? (Math.floor(c.Height_Inches/12) + \"'\" + (c.Height_Inches%12) + '\"') : c.Height}}</span>
              </div>

              <!-- Batch & Gunas Badges -->
              <div class="flex items-center gap-1.5 flex-wrap">
                ${{c.Delivery_Status === 'Delivered' ? '<span class="px-2 py-0.5 rounded-md text-[10px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/40">✅ SENT</span>' : ''}}
                <span class="px-2 py-0.5 rounded-md text-[10px] font-bold border ${{batchBadgeColor}}">
                  B${{c.Batch_Number}} • #${{c.Batch_Priority_Rank || 1}}
                </span>
                <span class="px-2 py-0.5 rounded-md text-[10px] font-bold border ${{gunasBadgeColor}}">
                  🌟 ${{c.Kundali_Gunas !== null ? c.Kundali_Gunas + '/36' : 'Astro'}}
                </span>
                <span class="text-[10px] text-slate-400 font-medium truncate">
                  ${{c.Nakshatra || '-'}} • ${{c.Rashi || '-'}}
                </span>
              </div>

              <!-- Career & Edu -->
              <p class="text-[11px] text-slate-300 truncate" title="${{c.Occupation}} at ${{c.Employer}}">
                💼 <span class="font-medium">${{c.Occupation}}</span> <span class="text-slate-400">(${{c.Employer}})</span>
              </p>
              <p class="text-[10px] text-slate-400 truncate">
                🎓 ${{c.Education}} ${{c.College ? '• ' + c.College : ''}}
              </p>
            </div>
          </div>

          <!-- Tags row -->
          <div class="pt-2 border-t border-white/5 flex flex-wrap items-center gap-1.5 text-[10px] text-slate-400">
            <span class="px-2 py-0.5 rounded bg-surface-900 border border-white/5 text-slate-300">
              📍 ${{c.City || c.Location}}
            </span>
            <span class="px-2 py-0.5 rounded bg-surface-900 border border-white/5 text-slate-300">
              🗣️ ${{c.Mother_Tongue}}
            </span>
            <span class="px-2 py-0.5 rounded bg-surface-900 border border-white/5 text-slate-300">
              🏛️ ${{c.Caste}}
            </span>
            ${{c.Is_Veg ? '<span class=\"px-2 py-0.5 rounded bg-emerald-500/10 border border-emerald-500/20 text-emerald-300\">🥗 Veg</span>' : ''}}
            <span class="px-2 py-0.5 rounded bg-surface-900 border border-white/5 text-slate-400 font-mono">
              💰 ${{c.Annual_Salary}}
            </span>
          </div>

          <!-- Bottom Action Buttons -->
          <div class="pt-2 flex items-center justify-between gap-2">
            <button onclick="openModal('${{c.Profile_ID}}')" class="flex-1 py-1.5 rounded-xl bg-surface-800 hover:bg-surface-700 text-xs font-semibold text-slate-200 border border-white/10 transition">
              👁️ View Notes
            </button>
            <button onclick="toggleExclude('${{c.Profile_ID}}', event)" class="px-3 py-1.5 rounded-xl text-xs font-semibold border transition ${{isEx ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40 hover:bg-emerald-500/30' : 'bg-rose-500/10 text-rose-300 border-rose-500/30 hover:bg-rose-500/20'}}">
              ${{isEx ? '✓ Restore' : '✕ Exclude'}}
            </button>
          </div>
        </div>
      `;
    }}

    function renderCompactRow(c) {{
      const isEx = excludedSet.has(c.Profile_ID);
      const gunasBadgeColor = (c.Kundali_Gunas >= 28.0) ? 'text-emerald-300' : (c.Kundali_Gunas >= 18.0 ? 'text-blue-300' : 'text-amber-300');

      return `
        <div class="glass-card rounded-xl p-3 flex items-center justify-between gap-4 text-xs ${{isEx ? 'card-excluded' : ''}}">
          <div class="flex items-center gap-3 min-w-0">
            <img src="${{c.Photo_Thumbnail}}" class="w-10 h-10 rounded-lg object-cover flex-shrink-0" onerror="this.src='https://img2.shaadi.com/imgs/profiles/450-photo-request-female.png'">
            <div class="min-w-0">
              <div class="flex items-center gap-2 flex-wrap">
                <span class="px-1.5 py-0.2 rounded text-[10px] font-bold bg-surface-900 border border-white/10 text-slate-400">Batch ${{c.Batch_Number}}</span>
                <h4 class="font-bold text-white text-sm hover:text-amber-400 cursor-pointer truncate" onclick="openModal('${{c.Profile_ID}}')">${{c.Full_Name}}</h4>
                <span class="text-slate-400 font-mono">(${{c.Age}}y, ${{c.Height_Inches ? (Math.floor(c.Height_Inches/12) + \"'\" + (c.Height_Inches%12) + '\"') : c.Height}})</span>
                <span class="px-1.5 py-0.2 rounded text-[10px] font-bold bg-surface-900 border border-white/10 font-mono ${{gunasBadgeColor}}">${{c.Kundali_Gunas !== null ? c.Kundali_Gunas : '-'}}/36 Gunas</span>
              </div>
              <p class="text-slate-400 truncate">${{c.Occupation}} • ${{c.Location}} • ${{c.Caste}} • ${{c.Mother_Tongue}}</p>
            </div>
          </div>
          <div class="flex items-center gap-2 flex-shrink-0">
            <button onclick="openModal('${{c.Profile_ID}}')" class="px-2.5 py-1 rounded-lg bg-surface-800 hover:bg-surface-700 text-white text-xs">
              View Note
            </button>
            <button onclick="toggleExclude('${{c.Profile_ID}}', event)" class="px-2.5 py-1 rounded-lg ${{isEx ? 'bg-emerald-500/20 text-emerald-300' : 'bg-rose-500/20 text-rose-300'}} text-xs font-semibold">
              ${{isEx ? 'Restore' : 'Exclude'}}
            </button>
          </div>
        </div>
      `;
    }}

    function openModal(pid) {{
      const c = CANDIDATES.find(x => x.Profile_ID === pid);
      if (!c) return;

      document.getElementById('modalPhoto').src = c.Photo_Thumbnail;
      document.getElementById('modalName').textContent = c.Full_Name + ' (' + c.Age + 'y, ' + (c.Height_Inches ? (Math.floor(c.Height_Inches/12) + \"'\" + (c.Height_Inches%12) + '\"') : c.Height) + ')';
      document.getElementById('modalSub').textContent = c.Occupation + ' at ' + c.Employer + ' • ' + c.Location + ' • ' + c.Caste;
      document.getElementById('modalBatchBadge').textContent = 'Batch ' + c.Batch_Number + ' (Rank #' + (c.Batch_Priority_Rank || 1) + ')';
      document.getElementById('modalGunasBadge').textContent = (c.Kundali_Gunas !== null ? c.Kundali_Gunas + ' / 36 Gunas' : 'Horoscope Needed') + ' (' + c.Gunas_Category + ')';
      
      const b = c.Gunas_Breakdown || {{}};
      document.getElementById('modalGunasBreakdown').innerHTML = `
        <div>Varna: <strong>${{b.varna || '-'}}/1</strong></div>
        <div>Vashya: <strong>${{b.vashya || '-'}}/2</strong></div>
        <div>Tara: <strong>${{b.tara || '-'}}/3</strong></div>
        <div>Yoni: <strong>${{b.yoni || '-'}}/4</strong></div>
        <div>Maitri: <strong>${{b.maitri || '-'}}/5</strong></div>
        <div>Gan: <strong>${{b.gan || '-'}}/6</strong></div>
        <div>Bhakoot: <strong>${{b.bhakoot || '-'}}/7</strong></div>
        <div>Nadi: <strong>${{b.nadi || '-'}}/8</strong></div>
      `;

      document.getElementById('modalMsgFamily').value = c.High_EQ_Message_Family;
      document.getElementById('modalMsgSelf').value = c.High_EQ_Message_Self;
      document.getElementById('modalShaadiLink').href = c.Shaadi_URL;

      document.getElementById('profileModal').classList.remove('hidden');
    }}

    function closeModal() {{
      document.getElementById('profileModal').classList.add('hidden');
    }}

    function copyModalText(elId) {{
      const el = document.getElementById(elId);
      if (el) {{
        navigator.clipboard.writeText(el.value);
        alert('High-EQ message copied to clipboard!');
      }}
    }}

    function exportActiveList() {{
      const active = CANDIDATES.filter(c => !excludedSet.has(c.Profile_ID));
      const blob = new Blob([JSON.stringify(active, null, 2)], {{type: 'application/json'}});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `shaadi_medium_elite_approved_${{active.length}}.json`;
      a.click();
    }}

    // Initial render
    updateStats();
    applyFilters();
  </script>
</body>
</html>
"""

OUTPUT_DIRS = [
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/dashboard',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/dashboard',
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard',
    '/home/upc/pradeep-workspace/.claude/worktrees/shaadi-engine'
]

for d in OUTPUT_DIRS:
    os.makedirs(d, exist_ok=True)
    out_path = os.path.join(d, 'Shaadi_Elite_5_3_to_5_6_Validation.html')
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"Generated validation deck: {out_path} ({len(html_content)} bytes)")

print("SUCCESS: Medium Elite 537 Validation Deck Updated with 4 Batches!")
