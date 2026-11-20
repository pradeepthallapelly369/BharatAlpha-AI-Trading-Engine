def get_header():
    return """
  <!-- Top Executive Brand Bar -->
  <header class="sticky top-0 z-40 bg-[#050811]/90 backdrop-blur-md border-b border-slate-800/80 px-4 lg:px-8 py-3">
    <div class="max-w-7xl mx-auto flex flex-col md:flex-row md:items-center justify-between gap-4">
      
      <!-- Brand & Title -->
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-emerald-500 via-teal-500 to-cyan-500 flex items-center justify-center shadow-lg shadow-emerald-500/20">
          <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path>
          </svg>
        </div>
        <div>
          <div class="flex items-center gap-2">
            <h1 class="font-display font-bold text-lg md:text-xl text-white tracking-tight flex items-center gap-2">
              Shaadi.com <span class="text-transparent bg-clip-text bg-gradient-to-r from-emerald-400 to-cyan-400">Partner Search Intelligence</span>
            </h1>
            <span class="px-2 py-0.5 text-[10px] font-mono font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 rounded-full uppercase tracking-wider">Executive Edition</span>
          </div>
          <p class="text-xs text-slate-400 font-medium">Matrimonial Decision Intelligence & Strategy Analytics • Personal CEO Command Dashboard</p>
        </div>
      </div>

      <!-- Candidate Baseline & Quick Controls -->
      <div class="flex flex-wrap items-center gap-2 lg:gap-3">
        <!-- Switch to Shaadi Suite Portal Button -->
        <a href="/Shaadi_Suite_Portal.html" class="px-3 py-1.5 rounded-lg bg-pink-500/10 hover:bg-pink-500/20 text-pink-300 border border-pink-500/30 text-xs font-semibold flex items-center gap-1.5 transition-colors shadow-sm" title="Switch to Shaadi Suite Operational Candidate Hub & WhatsApp CRM">
          <span>💍 Shaadi Suite Portal</span>
        </a>

        <!-- Candidate Profile Badge -->
        <div class="hidden xl:flex items-center gap-2.5 px-3 py-1.5 rounded-lg bg-slate-900/90 border border-slate-800 text-xs text-slate-300">
          <div class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></div>
          <div>
            <span class="font-semibold text-white">Pradeep Thallapelly</span>
            <span class="text-slate-400"> • Sr. Data Engineer (Remote) • Hyderabad • Goud • ₹20–30L</span>
          </div>
        </div>

        <!-- Data Source Mode Selector -->
        <div class="relative">
          <select id="dataSourceSelect" onchange="handleDataSourceChange(this.value)" class="bg-slate-900 border border-slate-700 hover:border-slate-600 text-xs text-slate-200 rounded-lg px-2.5 py-1.5 font-medium focus:ring-1 focus:ring-emerald-500 outline-none cursor-pointer">
            <option value="live">● Live Master Data (2,565 Profiles)</option>
            <option value="demo">★ Benchmark Demo Scenario</option>
            <option value="custom">📁 Upload Custom File (CSV/Excel)</option>
          </select>
        </div>

        <!-- Export Dropdown -->
        <div class="flex items-center gap-1.5">
          <button onclick="exportMasterExcel()" class="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-medium flex items-center gap-1.5 transition-colors" title="Export Master Data to Excel (.xlsx)">
            <svg class="w-3.5 h-3.5 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/></svg>
            <span>Excel</span>
          </button>
          <button onclick="exportMasterCSV()" class="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-medium flex items-center gap-1.5 transition-colors" title="Export Master Data to CSV">
            <span>CSV</span>
          </button>
          <button onclick="window.print()" class="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-medium flex items-center gap-1.5 transition-colors no-print" title="Print Executive Summary">
            <svg class="w-3.5 h-3.5 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z"/></svg>
          </button>
        </div>

        <!-- Dark / Light Theme Toggle -->
        <button onclick="toggleTheme()" class="p-1.5 rounded-lg bg-slate-900 border border-slate-700 hover:border-slate-600 text-slate-300 text-xs transition-colors" title="Toggle Dark / Light Theme">
          <span id="themeIcon">🌙</span>
        </button>

      </div>
    </div>
  </header>
"""
