def get_tab_profile_explorer():
    return """
  <!-- Tab 10: Profile-Level Explorer -->
  <div id="tabContent-profile_explorer" class="tab-pane hidden space-y-4">
    
    <div class="glass-card rounded-2xl p-5">
      
      <!-- Top Grid Controls Bar -->
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4 mb-4 pb-4 border-b border-slate-800/80">
        
        <div>
          <h3 class="text-base font-display font-bold text-white flex items-center gap-2">
            <span>Profile-Level Intelligence Explorer</span>
            <span class="px-2 py-0.5 rounded-full text-[10px] font-mono bg-emerald-500/10 text-emerald-400 border border-emerald-500/30" id="gridTotalBadge">1,270 Records</span>
          </h3>
          <p class="text-xs text-slate-400">Search, filter, sort, and inspect granular candidate attributes and historical outreach logs.</p>
        </div>

        <div class="flex flex-wrap items-center gap-2">
          <!-- Quick Status Pills -->
          <div class="flex items-center gap-1 bg-slate-900 p-1 rounded-lg border border-slate-800 text-xs font-mono">
            <button onclick="filterGridStatus('all')" id="gridPill-all" class="px-2.5 py-1 rounded bg-slate-800 text-white font-medium">All</button>
            <button onclick="filterGridStatus('Accepted')" id="gridPill-Accepted" class="px-2.5 py-1 rounded text-slate-400 hover:text-emerald-400">Accepted</button>
            <button onclick="filterGridStatus('Declined')" id="gridPill-Declined" class="px-2.5 py-1 rounded text-slate-400 hover:text-rose-400">Declined</button>
            <button onclick="filterGridStatus('Pending')" id="gridPill-Pending" class="px-2.5 py-1 rounded text-slate-400 hover:text-amber-400">Pending</button>
            <button onclick="filterGridStatus('WhatsApp Active')" id="gridPill-WhatsApp" class="px-2.5 py-1 rounded text-slate-400 hover:text-cyan-400">WhatsApp</button>
          </div>

          <!-- Export Buttons -->
          <button onclick="exportFilteredExcel()" class="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-medium text-xs flex items-center gap-1.5 transition-colors shadow-sm">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/></svg>
            <span>Export Excel</span>
          </button>
          <button onclick="exportFilteredCSV()" class="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 font-medium text-xs flex items-center gap-1.5 transition-colors">
            <span>Export CSV</span>
          </button>
        </div>

      </div>

      <!-- Search & Page Size Row -->
      <div class="flex flex-col sm:flex-row items-center justify-between gap-3 mb-3 text-xs">
        <div class="relative w-full sm:w-80">
          <input type="text" id="gridLocalSearch" oninput="handleGridSearch(this.value)" placeholder="Quick search records..." class="w-full bg-slate-900 border border-slate-700 rounded-lg pl-8 pr-3 py-1.5 text-xs text-white focus:ring-1 focus:ring-emerald-500 outline-none">
          <svg class="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
        </div>

        <div class="flex items-center gap-3 text-slate-400 font-mono text-[11px]">
          <span>Rows per page:</span>
          <select id="gridPageSize" onchange="changePageSize(Number(this.value))" class="bg-slate-900 border border-slate-700 rounded px-2 py-1 text-slate-200 outline-none">
            <option value="10">10</option>
            <option value="25" selected>25</option>
            <option value="50">50</option>
            <option value="100">100</option>
          </select>
          <span id="gridPaginationInfo">Showing 1–25 of 1,270</span>
        </div>
      </div>

      <!-- Main Enterprise Data Grid Table -->
      <div class="overflow-x-auto rounded-xl border border-slate-800/80">
        <table class="w-full text-xs text-left border-collapse" id="profileExplorerTable">
          <thead class="bg-slate-900/90 text-slate-400 font-mono text-[10px] uppercase select-none sticky top-0">
            <tr class="border-b border-slate-800">
              <th onclick="sortTable('profile_id')" class="py-3 px-3 cursor-pointer hover:text-white">Profile ID ↕</th>
              <th onclick="sortTable('full_name')" class="py-3 px-3 cursor-pointer hover:text-white">Name ↕</th>
              <th onclick="sortTable('age')" class="py-3 px-2.5 cursor-pointer hover:text-white">Age ↕</th>
              <th onclick="sortTable('caste')" class="py-3 px-3 cursor-pointer hover:text-white">Community ↕</th>
              <th onclick="sortTable('city')" class="py-3 px-3 cursor-pointer hover:text-white">Location ↕</th>
              <th onclick="sortTable('occupation_category')" class="py-3 px-3 cursor-pointer hover:text-white">Occupation ↕</th>
              <th onclick="sortTable('education_category')" class="py-3 px-3 cursor-pointer hover:text-white">Education ↕</th>
              <th onclick="sortTable('annual_salary')" class="py-3 px-3 cursor-pointer hover:text-white">Salary ↕</th>
              <th onclick="sortTable('kundali_score')" class="py-3 px-2.5 cursor-pointer hover:text-white">Gunas ↕</th>
              <th onclick="sortTable('sent_date')" class="py-3 px-2.5 cursor-pointer hover:text-white">Sent Date ↕</th>
              <th onclick="sortTable('invitation_status')" class="py-3 px-3 cursor-pointer hover:text-white">Status ↕</th>
              <th onclick="sortTable('response_time_days')" class="py-3 px-2.5 cursor-pointer hover:text-white">Days ↕</th>
              <th class="py-3 px-3 text-center">Action</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-800/60 font-sans" id="profileTableBody">
            <!-- Rendered dynamically by JS -->
          </tbody>
        </table>
      </div>

      <!-- Bottom Pagination Bar -->
      <div class="flex flex-col sm:flex-row items-center justify-between gap-3 mt-4 pt-3 border-t border-slate-800/80 text-xs">
        <div class="text-slate-400 font-mono text-[11px]" id="paginationSummary">
          Page 1 of 51 • 1,270 Total Records
        </div>

        <div class="flex items-center gap-1 font-mono text-xs">
          <button onclick="goToPage(1)" class="px-2 py-1 rounded bg-slate-900 border border-slate-800 hover:bg-slate-800 text-slate-300 disabled:opacity-40" id="btnPageFirst">« First</button>
          <button onclick="prevPage()" class="px-2.5 py-1 rounded bg-slate-900 border border-slate-800 hover:bg-slate-800 text-slate-300 disabled:opacity-40" id="btnPagePrev">‹ Prev</button>
          <span class="px-3 py-1 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 font-bold" id="currentPageIndicator">1</span>
          <button onclick="nextPage()" class="px-2.5 py-1 rounded bg-slate-900 border border-slate-800 hover:bg-slate-800 text-slate-300 disabled:opacity-40" id="btnPageNext">Next ›</button>
          <button onclick="goToPage('last')" class="px-2 py-1 rounded bg-slate-900 border border-slate-800 hover:bg-slate-800 text-slate-300 disabled:opacity-40" id="btnPageLast">Last »</button>
        </div>
      </div>

    </div>

  </div>
"""
