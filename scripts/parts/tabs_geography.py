def get_tab_geography():
    return """
  <!-- Tab 5: Geography & Location Analytics -->
  <div id="tabContent-geography" class="tab-pane hidden space-y-6">
    
    <!-- Top Geographic Regional Performance Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <div class="glass-card p-4 rounded-xl border-l-4 border-emerald-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Home Market (Hyderabad / AP-TS)</div>
        <div class="text-xl font-display font-bold text-white mt-1">8.9% Acceptance</div>
        <div class="text-xs text-emerald-400 font-mono mt-0.5">321 Sent • 24 Accepted</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-cyan-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Bengaluru Tech Corridor</div>
        <div class="text-xl font-display font-bold text-white mt-1">7.6% Acceptance</div>
        <div class="text-xs text-cyan-400 font-mono mt-0.5">119 Sent • 9 Accepted</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-indigo-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Mumbai & Pune Belt</div>
        <div class="text-xl font-display font-bold text-white mt-1">6.1% Acceptance</div>
        <div class="text-xs text-indigo-400 font-mono mt-0.5">82 Sent • 5 Accepted</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-purple-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">International (USA / UK / UAE)</div>
        <div class="text-xl font-display font-bold text-white mt-1">7.1% Acceptance</div>
        <div class="text-xs text-purple-400 font-mono mt-0.5">28 Sent • 2 Accepted</div>
      </div>
    </div>

    <!-- Charts Row: State-Wise Performance + City Breakdown -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      
      <!-- Chart: State-Wise Acceptance & Volume -->
      <div class="glass-card rounded-2xl p-5">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h4 class="font-display font-bold text-sm text-white">State-Wise Outreach Volume & Acceptance Rate</h4>
            <p class="text-xs text-slate-400">Comparing conversion performance across Indian states</p>
          </div>
          <span class="text-xs font-mono text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">Top States</span>
        </div>
        <div class="h-64 relative">
          <canvas id="geographyStateChart"></canvas>
        </div>
      </div>

      <!-- Chart: Metro vs Non-Metro Distribution -->
      <div class="glass-card rounded-2xl p-5">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h4 class="font-display font-bold text-sm text-white">Urban Tier Response Velocity & Receptivity</h4>
            <p class="text-xs text-slate-400">Metro tech hubs vs Tier-2 cities vs Non-metro locations</p>
          </div>
          <span class="text-xs font-mono text-cyan-400 bg-cyan-500/10 px-2 py-0.5 rounded border border-cyan-500/20">Urban Tiers</span>
        </div>
        <div class="h-64 relative">
          <canvas id="geographyTierChart"></canvas>
        </div>
      </div>

    </div>

    <!-- City-Wise Detailed Performance Table -->
    <div class="glass-card rounded-2xl p-5">
      <div class="flex items-center justify-between mb-3">
        <div>
          <h4 class="font-display font-bold text-sm text-white">City-Level Geographic Intelligence Table</h4>
          <p class="text-xs text-slate-400">Granular response rates, pending requests, and decision speed by city</p>
        </div>
        <button onclick="exportGeographicCSV()" class="px-2.5 py-1 text-xs font-mono rounded bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700">Export Geo CSV</button>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-xs text-left border-collapse" id="geographyCitiesTable">
          <thead>
            <tr class="border-b border-slate-800 text-slate-400 font-mono text-[10px] uppercase">
              <th class="py-2 px-3">City / Metro</th>
              <th class="py-2 px-3">State</th>
              <th class="py-2 px-3">Sent</th>
              <th class="py-2 px-3">Accepted</th>
              <th class="py-2 px-3">Declined</th>
              <th class="py-2 px-3">Pending</th>
              <th class="py-2 px-3">Acceptance %</th>
              <th class="py-2 px-3">Avg Response Time</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-800/60 font-mono">
            <!-- Rendered dynamically by JS -->
          </tbody>
        </table>
      </div>
    </div>

  </div>
"""
