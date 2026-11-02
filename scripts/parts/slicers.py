def get_slicers():
    return """
  <!-- Dedicated Executive Slicers & Filter Panel -->
  <section class="bg-[#080d1a]/95 border-b border-slate-800/80 px-4 lg:px-8 py-3.5 sticky top-[61px] z-30 backdrop-blur-md shadow-md">
    <div class="max-w-7xl mx-auto">
      
      <!-- Top Row: Search + Quick Slicers + Reset -->
      <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 xl:grid-cols-12 gap-2.5 items-center">
        
        <!-- Search Input -->
        <div class="col-span-2 xl:col-span-3 relative">
          <input type="text" id="globalSearchInput" oninput="handleSearchInput(this.value)" placeholder="Search ID, name, city, role, caste..." class="w-full bg-slate-900/90 border border-slate-700/80 rounded-lg pl-8 pr-3 py-1.5 text-xs text-white placeholder-slate-400 focus:ring-1 focus:ring-emerald-500 focus:border-emerald-500 outline-none transition-all">
          <svg class="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
        </div>

        <!-- Status Filter -->
        <div class="col-span-1 xl:col-span-2">
          <select id="filterStatus" onchange="updateFilters()" class="w-full bg-slate-900 border border-slate-700/80 text-xs text-slate-200 rounded-lg px-2.5 py-1.5 focus:ring-1 focus:ring-emerald-500 outline-none">
            <option value="all">All Statuses</option>
            <option value="Accepted">● Accepted & Warm</option>
            <option value="Declined">✕ Declined / Rejected</option>
            <option value="Pending">⏳ Pending / In Queue</option>
            <option value="WhatsApp Active">💬 WhatsApp Active</option>
          </select>
        </div>

        <!-- Date Range Filter -->
        <div class="col-span-1 xl:col-span-1">
          <select id="filterDateRange" onchange="updateFilters()" class="w-full bg-slate-900 border border-slate-700/80 text-xs text-slate-200 rounded-lg px-2 py-1.5 focus:ring-1 focus:ring-emerald-500 outline-none">
            <option value="all">All Dates</option>
            <option value="7d">Last 7D</option>
            <option value="14d">Last 14D</option>
            <option value="30d">Last 30D</option>
          </select>
        </div>

        <!-- Age Group Filter -->
        <div class="col-span-1 xl:col-span-1">
          <select id="filterAgeGroup" onchange="updateFilters()" class="w-full bg-slate-900 border border-slate-700/80 text-xs text-slate-200 rounded-lg px-2 py-1.5 focus:ring-1 focus:ring-emerald-500 outline-none">
            <option value="all">All Ages</option>
            <option value="Below 24">&lt; 24</option>
            <option value="24–26">24–26</option>
            <option value="27–29">27–29</option>
            <option value="30–32">30–32</option>
            <option value="33–35">33–35</option>
            <option value="36+">36+</option>
          </select>
        </div>

        <!-- Community / Caste Filter -->
        <div class="col-span-1 xl:col-span-2">
          <select id="filterCaste" onchange="updateFilters()" class="w-full bg-slate-900 border border-slate-700/80 text-xs text-slate-200 rounded-lg px-2.5 py-1.5 focus:ring-1 focus:ring-emerald-500 outline-none">
            <option value="all">All Communities</option>
            <option value="Goud">Goud (Primary)</option>
            <option value="Reddy">Reddy</option>
            <option value="Kamma">Kamma</option>
            <option value="Kapu">Kapu</option>
            <option value="Padmasali">Padmasali</option>
            <option value="Kayastha">Kayastha</option>
            <option value="Kshatriya">Kshatriya</option>
            <option value="Brahmin">Brahmin</option>
            <option value="Balija / Naidu">Balija / Naidu</option>
            <option value="Yadav">Yadav</option>
            <option value="Other">Other</option>
          </select>
        </div>

        <!-- Region Filter -->
        <div class="col-span-1 xl:col-span-1">
          <select id="filterRegion" onchange="updateFilters()" class="w-full bg-slate-900 border border-slate-700/80 text-xs text-slate-200 rounded-lg px-2 py-1.5 focus:ring-1 focus:ring-emerald-500 outline-none">
            <option value="all">All Regions</option>
            <option value="Hyderabad / Native AP-TS">Hyderabad / AP-TS</option>
            <option value="Bengaluru">Bengaluru</option>
            <option value="Mumbai & Pune">Mumbai & Pune</option>
            <option value="Chennai">Chennai</option>
            <option value="Delhi-NCR">Delhi-NCR</option>
            <option value="International">International</option>
            <option value="Other Indian Cities">Other Cities</option>
          </select>
        </div>

        <!-- Profession Filter -->
        <div class="col-span-1 xl:col-span-1">
          <select id="filterProfession" onchange="updateFilters()" class="w-full bg-slate-900 border border-slate-700/80 text-xs text-slate-200 rounded-lg px-2 py-1.5 focus:ring-1 focus:ring-emerald-500 outline-none">
            <option value="all">All Roles</option>
            <option value="Software & Technology">Tech / Software</option>
            <option value="Healthcare & Medicine">Healthcare / Doctor</option>
            <option value="Finance & Banking">Finance & Banking</option>
            <option value="Management & Consulting">Management / Lead</option>
            <option value="Government & Public Sector">Govt / Civil</option>
            <option value="Business & Entrepreneur">Business</option>
            <option value="Other Corporate Roles">Other Roles</option>
          </select>
        </div>

        <!-- Income Filter -->
        <div class="col-span-1 xl:col-span-1">
          <select id="filterIncome" onchange="updateFilters()" class="w-full bg-slate-900 border border-slate-700/80 text-xs text-slate-200 rounded-lg px-2 py-1.5 focus:ring-1 focus:ring-emerald-500 outline-none">
            <option value="all">All Incomes</option>
            <option value="Above ₹50 LPA">&gt; ₹50 LPA</option>
            <option value="₹30–50 LPA">₹30–50 LPA</option>
            <option value="₹20–30 LPA">₹20–30 LPA</option>
            <option value="₹15–20 LPA">₹15–20 LPA</option>
            <option value="₹10–15 LPA">₹10–15 LPA</option>
            <option value="₹7–10 LPA">₹7–10 LPA</option>
            <option value="₹4–7 LPA">₹4–7 LPA</option>
            <option value="&lt; ₹4 LPA">&lt; ₹4 LPA</option>
            <option value="Undisclosed">Undisclosed</option>
          </select>
        </div>

        <!-- Reset Button -->
        <div class="col-span-2 xl:col-span-1 flex justify-end">
          <button onclick="resetAllFilters()" class="w-full py-1.5 px-2 bg-slate-800 hover:bg-rose-500/20 hover:text-rose-300 hover:border-rose-500/40 text-slate-400 border border-slate-700 text-xs rounded-lg transition-colors font-medium flex items-center justify-center gap-1" title="Reset All Filters">
            <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/></svg>
            <span>Reset</span>
          </button>
        </div>

      </div>

      <!-- Bottom Row: Active Filter Tags & Dynamic Count -->
      <div class="mt-2.5 flex flex-wrap items-center justify-between text-xs text-slate-400 gap-2 border-t border-slate-800/60 pt-2">
        <div class="flex flex-wrap items-center gap-1.5" id="activeFilterTagsContainer">
          <span class="text-[11px] text-slate-400">Active Filters:</span>
          <span id="activeFilterCountPill" class="px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 text-[10px] font-mono font-medium">None (Full Dataset)</span>
          <!-- Dynamic tags will be injected here -->
        </div>

        <div class="flex items-center gap-2 font-mono text-[11px]">
          <span class="text-slate-400">Filtered Records:</span>
          <span id="filteredRecordCount" class="text-emerald-400 font-bold text-xs">1,270</span>
          <span class="text-slate-400">/ 1,270 Total</span>
        </div>
      </div>

    </div>
  </section>
"""
