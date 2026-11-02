def get_tab_education():
    return """
  <!-- Tab 7: Education Analytics -->
  <div id="tabContent-education" class="tab-pane hidden space-y-6">
    
    <!-- Top Education Summary Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <div class="glass-card p-4 rounded-xl border-l-4 border-emerald-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">B.E / B.Tech (Engineering)</div>
        <div class="text-xl font-display font-bold text-white mt-1">8.4% Acceptance</div>
        <div class="text-xs text-emerald-400 font-mono mt-0.5">425 Sent • 36 Accepted</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-cyan-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">M.Tech / M.S (Postgrad Tech)</div>
        <div class="text-xl font-display font-bold text-white mt-1">9.8% Acceptance</div>
        <div class="text-xs text-cyan-400 font-mono mt-0.5">102 Sent • 10 Accepted</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-indigo-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">MBA / Management Degrees</div>
        <div class="text-xl font-display font-bold text-white mt-1">7.1% Acceptance</div>
        <div class="text-xs text-indigo-400 font-mono mt-0.5">241 Sent • 17 Accepted</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-purple-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Medicine (MBBS / MD)</div>
        <div class="text-xl font-display font-bold text-white mt-1">6.5% Acceptance</div>
        <div class="text-xs text-purple-400 font-mono mt-0.5">46 Sent • 3 Accepted</div>
      </div>
    </div>

    <!-- Charts Row: Education Acceptance Rates + Volume Breakdown -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      
      <!-- Chart: Education Acceptance Rate -->
      <div class="glass-card rounded-2xl p-5">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h4 class="font-display font-bold text-sm text-white">Acceptance Rate by Academic Qualification (%)</h4>
            <p class="text-xs text-slate-400">Response rates across engineering, medical, and postgrad degrees</p>
          </div>
          <span class="text-xs font-mono text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">Degrees</span>
        </div>
        <div class="h-64 relative">
          <canvas id="educationChart"></canvas>
        </div>
      </div>

      <!-- Chart: Degree Level Distribution -->
      <div class="glass-card rounded-2xl p-5">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h4 class="font-display font-bold text-sm text-white">Academic Tier Volume & Status Mix</h4>
            <p class="text-xs text-slate-400">Decided vs pending distribution across education levels</p>
          </div>
          <span class="text-xs font-mono text-cyan-400 bg-cyan-500/10 px-2 py-0.5 rounded border border-cyan-500/20">Status Mix</span>
        </div>
        <div class="h-64 relative">
          <canvas id="educationVolumeChart"></canvas>
        </div>
      </div>

    </div>

    <!-- Detailed Education Table -->
    <div class="glass-card rounded-2xl p-5">
      <h4 class="font-display font-bold text-sm text-white mb-3">Education Performance Intelligence Matrix</h4>
      <div class="overflow-x-auto">
        <table class="w-full text-xs text-left border-collapse" id="educationTable">
          <thead>
            <tr class="border-b border-slate-800 text-slate-400 font-mono text-[10px] uppercase">
              <th class="py-2 px-3">Degree Category</th>
              <th class="py-2 px-3">Total Sent</th>
              <th class="py-2 px-3">Accepted</th>
              <th class="py-2 px-3">Declined</th>
              <th class="py-2 px-3">Pending</th>
              <th class="py-2 px-3">Acceptance %</th>
              <th class="py-2 px-3">Avg Response Speed</th>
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
