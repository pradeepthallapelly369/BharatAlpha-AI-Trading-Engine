def get_tab_demographics():
    return """
  <!-- Tab 4: Age & Community Analytics -->
  <div id="tabContent-demographics" class="tab-pane hidden space-y-6">
    
    <!-- Top Demographic Summary Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <div class="glass-card p-4 rounded-xl border-l-4 border-emerald-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Peak Converting Age Bracket</div>
        <div class="text-xl font-display font-bold text-white mt-1">27–29 Years</div>
        <div class="text-xs text-emerald-400 font-mono mt-0.5">8.6% Acceptance Rate (55 / 641)</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-cyan-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Core Community Volume</div>
        <div class="text-xl font-display font-bold text-white mt-1">Goud (Telugu)</div>
        <div class="text-xs text-cyan-400 font-mono mt-0.5">409 Profiles (32.2% of Pool)</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-indigo-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Endogamy Acceptance</div>
        <div class="text-xl font-display font-bold text-white mt-1">8.8% in Goud</div>
        <div class="text-xs text-indigo-400 font-mono mt-0.5">vs 6.2% Cross-Community</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-amber-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Under-24 Resistance</div>
        <div class="text-xl font-display font-bold text-white mt-1">12.5% Response</div>
        <div class="text-xs text-amber-400 font-mono mt-0.5">87.5% Unanswered / Declined</div>
      </div>
    </div>

    <!-- Charts Row: Age Breakdown + Community Breakdown -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      
      <!-- Chart: Age Group Analytics -->
      <div class="glass-card rounded-2xl p-5">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h4 class="font-display font-bold text-sm text-white">Age Cohort Distribution & Outcomes</h4>
            <p class="text-xs text-slate-400">Invitations sent, accepted, and declined by age group</p>
          </div>
          <span class="text-xs font-mono text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">6 Cohorts</span>
        </div>
        <div class="h-64 relative">
          <canvas id="demographicsAgeChart"></canvas>
        </div>
      </div>

      <!-- Chart: Community Acceptance Rates -->
      <div class="glass-card rounded-2xl p-5">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h4 class="font-display font-bold text-sm text-white">Top Communities: Volume vs Acceptance %</h4>
            <p class="text-xs text-slate-400">Analysis of top 10 communities in candidate outreach pool</p>
          </div>
          <span class="text-xs font-mono text-cyan-400 bg-cyan-500/10 px-2 py-0.5 rounded border border-cyan-500/20">Top Castes</span>
        </div>
        <div class="h-64 relative">
          <canvas id="demographicsCommunityChart"></canvas>
        </div>
      </div>

    </div>

    <!-- Age Groups & Community Data Tables Row -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      
      <!-- Table: Age Groups Detailed Performance -->
      <div class="glass-card rounded-2xl p-5">
        <h4 class="font-display font-bold text-sm text-white mb-3">Age Cohort Performance Matrix</h4>
        <div class="overflow-x-auto">
          <table class="w-full text-xs text-left border-collapse" id="ageGroupsTable">
            <thead>
              <tr class="border-b border-slate-800 text-slate-400 font-mono text-[10px] uppercase">
                <th class="py-2 px-2.5">Age Cohort</th>
                <th class="py-2 px-2.5">Sent</th>
                <th class="py-2 px-2.5">Accepted</th>
                <th class="py-2 px-2.5">Declined</th>
                <th class="py-2 px-2.5">Pending</th>
                <th class="py-2 px-2.5">Accept %</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-800/60 font-mono">
              <!-- Rendered dynamically by JS -->
            </tbody>
          </table>
        </div>
      </div>

      <!-- Table: Community Detailed Performance -->
      <div class="glass-card rounded-2xl p-5">
        <h4 class="font-display font-bold text-sm text-white mb-3">Community Response Comparison Table</h4>
        <div class="overflow-x-auto">
          <table class="w-full text-xs text-left border-collapse" id="communityTable">
            <thead>
              <tr class="border-b border-slate-800 text-slate-400 font-mono text-[10px] uppercase">
                <th class="py-2 px-2.5">Community / Caste</th>
                <th class="py-2 px-2.5">Sent</th>
                <th class="py-2 px-2.5">Accepted</th>
                <th class="py-2 px-2.5">Declined</th>
                <th class="py-2 px-2.5">Pending</th>
                <th class="py-2 px-2.5">Accept %</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-800/60 font-mono">
              <!-- Rendered dynamically by JS -->
            </tbody>
          </table>
        </div>
      </div>

    </div>

  </div>
"""
