def get_tab_profession_income():
    return """
  <!-- Tab 6: Profession & Income Analytics -->
  <div id="tabContent-profession_income" class="tab-pane hidden space-y-6">
    
    <!-- Top Financial & Occupational KPI Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <div class="glass-card p-4 rounded-xl border-l-4 border-emerald-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Highest Receptive Profession</div>
        <div class="text-xl font-display font-bold text-white mt-1">Software & Tech</div>
        <div class="text-xs text-emerald-400 font-mono mt-0.5">9.4% Acceptance Rate (45 / 479)</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-cyan-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Financial Parity Bracket</div>
        <div class="text-xl font-display font-bold text-white mt-1">₹20L–₹30L (Same Tier)</div>
        <div class="text-xs text-cyan-400 font-mono mt-0.5">9.2% Acceptance • Highest Rapport</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-amber-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">High-Income Disparity</div>
        <div class="text-xl font-display font-bold text-white mt-1">&gt; ₹50L PA Cohort</div>
        <div class="text-xs text-amber-400 font-mono mt-0.5">4.8% Acceptance • 82% Declines</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-purple-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Doctor & Healthcare Receptivity</div>
        <div class="text-xl font-display font-bold text-white mt-1">Healthcare & Medicine</div>
        <div class="text-xs text-purple-400 font-mono mt-0.5">6.8% Acceptance (5 / 74)</div>
      </div>
    </div>

    <!-- Charts Row: Profession Breakdown + Income Tier Breakdown -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      
      <!-- Chart: Profession Acceptance Rates -->
      <div class="glass-card rounded-2xl p-5">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h4 class="font-display font-bold text-sm text-white">Acceptance Rate by Occupational Category (%)</h4>
            <p class="text-xs text-slate-400">Response rates across technical, medical, and corporate roles</p>
          </div>
          <span class="text-xs font-mono text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">Professions</span>
        </div>
        <div class="h-64 relative">
          <canvas id="professionChart"></canvas>
        </div>
      </div>

      <!-- Chart: Income Tier Outcomes -->
      <div class="glass-card rounded-2xl p-5">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h4 class="font-display font-bold text-sm text-white">Income Tier Acceptance & Rejection Breakdown</h4>
            <p class="text-xs text-slate-400">Evaluating hypergamy, financial parity, and undisclosed income</p>
          </div>
          <span class="text-xs font-mono text-cyan-400 bg-cyan-500/10 px-2 py-0.5 rounded border border-cyan-500/20">Income Brackets</span>
        </div>
        <div class="h-64 relative">
          <canvas id="incomeTierChart"></canvas>
        </div>
      </div>

    </div>

    <!-- Profession & Financial Analytics Tables Row -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      
      <!-- Table: Profession Detailed Breakdown -->
      <div class="glass-card rounded-2xl p-5">
        <h4 class="font-display font-bold text-sm text-white mb-3">Profession Performance Breakdown</h4>
        <div class="overflow-x-auto">
          <table class="w-full text-xs text-left border-collapse" id="professionTable">
            <thead>
              <tr class="border-b border-slate-800 text-slate-400 font-mono text-[10px] uppercase">
                <th class="py-2 px-2.5">Role Category</th>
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

      <!-- Table: Income Tier Detailed Breakdown -->
      <div class="glass-card rounded-2xl p-5">
        <h4 class="font-display font-bold text-sm text-white mb-3">Annual Income Bracket Performance</h4>
        <div class="overflow-x-auto">
          <table class="w-full text-xs text-left border-collapse" id="incomeTable">
            <thead>
              <tr class="border-b border-slate-800 text-slate-400 font-mono text-[10px] uppercase">
                <th class="py-2 px-2.5">Income Bracket</th>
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
