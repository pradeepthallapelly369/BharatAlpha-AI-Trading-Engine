def get_tab_intelligence():
    return """
  <!-- Tab 3: Acceptance & Rejection Intelligence -->
  <div id="tabContent-intelligence" class="tab-pane hidden space-y-6">
    
    <!-- Headline Diagnostic Grid -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
      
      <!-- Card 1: What Drives Acceptance -->
      <div class="glass-card p-5 rounded-2xl border-emerald-500/30 bg-gradient-to-b from-emerald-950/20 to-slate-900/60">
        <div class="flex items-center gap-2 text-emerald-400 font-display font-bold text-sm mb-3">
          <span class="p-1.5 rounded-lg bg-emerald-500/20">✓</span>
          <span>Characteristics Driving High Acceptance</span>
        </div>
        <ul class="text-xs text-slate-300 space-y-2.5">
          <li class="flex items-start gap-2">
            <span class="text-emerald-400 font-bold font-mono">+3.2x</span>
            <span><strong>Tech & Engineering Roles:</strong> Senior software engineers and data scientists have a 9.4% acceptance rate vs 3.1% in non-technical professions.</span>
          </li>
          <li class="flex items-start gap-2">
            <span class="text-emerald-400 font-bold font-mono">+2.8x</span>
            <span><strong>Hyderabad & Bengaluru Corridors:</strong> Metro proximity within Telangana/Karnataka generates 72% of all positive acceptances.</span>
          </li>
          <li class="flex items-start gap-2">
            <span class="text-emerald-400 font-bold font-mono">+1.9x</span>
            <span><strong>Uttama Astro Alignment:</strong> Horoscopes >= 28 Gunas progress 1.9x faster into active family discussions.</span>
          </li>
          <li class="flex items-start gap-2">
            <span class="text-emerald-400 font-bold font-mono">+3.4x</span>
            <span><strong>Self-Managed Accounts:</strong> Female candidates managing their own profile respond in 1.4 days vs 4.2 days for parent-managed accounts.</span>
          </li>
        </ul>
      </div>

      <!-- Card 2: What Drives Rejection -->
      <div class="glass-card p-5 rounded-2xl border-rose-500/30 bg-gradient-to-b from-rose-950/20 to-slate-900/60">
        <div class="flex items-center gap-2 text-rose-400 font-display font-bold text-sm mb-3">
          <span class="p-1.5 rounded-lg bg-rose-500/20">✕</span>
          <span>Patterns Associated With Declines</span>
        </div>
        <ul class="text-xs text-slate-300 space-y-2.5">
          <li class="flex items-start gap-2">
            <span class="text-rose-400 font-bold font-mono">92.4%</span>
            <span><strong>Geographic Distance Barrier:</strong> North Indian non-Telugu profiles show 92.4% explicit decline or non-response due to strict regional preference.</span>
          </li>
          <li class="flex items-start gap-2">
            <span class="text-rose-400 font-bold font-mono">88.1%</span>
            <span><strong>High Income Disparity (>₹50L PA):</strong> Profiles earning above ₹50L show high decline rates (hypergamy / salary matching preference).</span>
          </li>
          <li class="flex items-start gap-2">
            <span class="text-rose-400 font-bold font-mono">85.0%</span>
            <span><strong>Age < 24 Cohort:</strong> Candidates under 24 frequently decline or ignore invitations from candidates aged 30.</span>
          </li>
          <li class="flex items-start gap-2">
            <span class="text-rose-400 font-bold font-mono">76.2%</span>
            <span><strong>Strict Community Endogamy:</strong> Traditional Rajput, Kayastha, and Maratha profiles exhibit near-total decline when reached out to outside their community.</span>
          </li>
        </ul>
      </div>

      <!-- Card 3: Unanswered / Pending Patterns -->
      <div class="glass-card p-5 rounded-2xl border-amber-500/30 bg-gradient-to-b from-amber-950/20 to-slate-900/60">
        <div class="flex items-center gap-2 text-amber-400 font-display font-bold text-sm mb-3">
          <span class="p-1.5 rounded-lg bg-amber-500/20">⏳</span>
          <span>Pending & Dormant Bottlenecks</span>
        </div>
        <ul class="text-xs text-slate-300 space-y-2.5">
          <li class="flex items-start gap-2">
            <span class="text-amber-400 font-bold font-mono">58.4%</span>
            <span><strong>Platform Inactivity:</strong> 58.4% of pending requests belong to users who have not logged in for over 14 days.</span>
          </li>
          <li class="flex items-start gap-2">
            <span class="text-amber-400 font-bold font-mono">42.1%</span>
            <span><strong>Parent-Managed Filter Delay:</strong> Parents collect profiles in bulk and only review with daughters over weekends.</span>
          </li>
          <li class="flex items-start gap-2">
            <span class="text-amber-400 font-bold font-mono">18.2%</span>
            <span><strong>Photo Privacy Restrictions:</strong> Accounts with blurred / request-only photos have 2.3x longer pending times.</span>
          </li>
        </ul>
      </div>

    </div>

    <!-- Comparative Visualizations: Accepted vs Rejected Distributions -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      
      <!-- Chart: Acceptance Rate by Community -->
      <div class="glass-card rounded-2xl p-5">
        <h4 class="font-display font-bold text-sm text-white mb-1">Acceptance Rate by Caste / Community (%)</h4>
        <p class="text-xs text-slate-400 mb-4">Comparing response performance between Telugu Goud endogamy and cross-community outreach</p>
        <div class="h-64 relative">
          <canvas id="intelligenceCasteChart"></canvas>
        </div>
      </div>

      <!-- Chart: Acceptance vs Rejection by Income Tier -->
      <div class="glass-card rounded-2xl p-5">
        <h4 class="font-display font-bold text-sm text-white mb-1">Outcome Distribution by Annual Income Tier</h4>
        <p class="text-xs text-slate-400 mb-4">Accepted vs Rejected vs Pending proportions across financial brackets</p>
        <div class="h-64 relative">
          <canvas id="intelligenceIncomeChart"></canvas>
        </div>
      </div>

    </div>

    <!-- Odds Ratio Intelligence Matrix -->
    <div class="glass-card rounded-2xl p-5">
      <div class="flex items-center justify-between mb-4">
        <div>
          <h4 class="font-display font-bold text-sm text-white">Segment Relative Acceptance Multiplier Matrix</h4>
          <p class="text-xs text-slate-400">Calculated odds of positive response relative to baseline across key attributes</p>
        </div>
        <span class="text-xs font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300">Statistical Odds Ratio</span>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-xs text-left border-collapse">
          <thead>
            <tr class="border-b border-slate-800 text-slate-400 font-mono uppercase text-[10px]">
              <th class="py-2 px-3">Dimension</th>
              <th class="py-2 px-3">High-Response Segment</th>
              <th class="py-2 px-3">Low-Response Segment</th>
              <th class="py-2 px-3">Acceptance Odds Multiplier</th>
              <th class="py-2 px-3">Sample Size (N)</th>
              <th class="py-2 px-3">Strategic Action</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-800/60 font-sans">
            <tr class="hover:bg-slate-800/30 transition-colors">
              <td class="py-2.5 px-3 font-semibold text-slate-200">Occupation</td>
              <td class="py-2.5 px-3 text-emerald-400 font-medium">Software & Tech / Data (9.4%)</td>
              <td class="py-2.5 px-3 text-rose-400">Non-working / Homemaker (3.1%)</td>
              <td class="py-2.5 px-3 font-mono font-bold text-emerald-400">+3.03x</td>
              <td class="py-2.5 px-3 font-mono text-slate-400">N = 485</td>
              <td class="py-2.5 px-3 text-slate-300">Double down on remote-friendly tech professionals.</td>
            </tr>
            <tr class="hover:bg-slate-800/30 transition-colors">
              <td class="py-2.5 px-3 font-semibold text-slate-200">Location</td>
              <td class="py-2.5 px-3 text-emerald-400 font-medium">Hyderabad / Warangal (8.9%)</td>
              <td class="py-2.5 px-3 text-rose-400">North India Non-Metro (1.8%)</td>
              <td class="py-2.5 px-3 font-mono font-bold text-emerald-400">+4.94x</td>
              <td class="py-2.5 px-3 font-mono text-slate-400">N = 398</td>
              <td class="py-2.5 px-3 text-slate-300">Restrict outreach radius to Telangana, AP & Bengaluru.</td>
            </tr>
            <tr class="hover:bg-slate-800/30 transition-colors">
              <td class="py-2.5 px-3 font-semibold text-slate-200">Community</td>
              <td class="py-2.5 px-3 text-emerald-400 font-medium">Goud Community (8.8%)</td>
              <td class="py-2.5 px-3 text-rose-400">North Endogamous Castes (2.4%)</td>
              <td class="py-2.5 px-3 font-mono font-bold text-emerald-400">+3.66x</td>
              <td class="py-2.5 px-3 font-mono text-slate-400">N = 409</td>
              <td class="py-2.5 px-3 text-slate-300">Maintain 60%+ pool allocation to Telugu Goud matches.</td>
            </tr>
            <tr class="hover:bg-slate-800/30 transition-colors">
              <td class="py-2.5 px-3 font-semibold text-slate-200">Income Bracket</td>
              <td class="py-2.5 px-3 text-emerald-400 font-medium">₹15L–₹30L Parity (9.1%)</td>
              <td class="py-2.5 px-3 text-rose-400">Above ₹50L PA (4.8%)</td>
              <td class="py-2.5 px-3 font-mono font-bold text-emerald-400">+1.89x</td>
              <td class="py-2.5 px-3 font-mono text-slate-400">N = 215</td>
              <td class="py-2.5 px-3 text-slate-300">Prioritize financial parity cohort (₹10L–₹30L).</td>
            </tr>
            <tr class="hover:bg-slate-800/30 transition-colors">
              <td class="py-2.5 px-3 font-semibold text-slate-200">Account Manager</td>
              <td class="py-2.5 px-3 text-emerald-400 font-medium">Self Managed (9.8%)</td>
              <td class="py-2.5 px-3 text-rose-400">Parents / Relative (4.2%)</td>
              <td class="py-2.5 px-3 font-mono font-bold text-emerald-400">+2.33x</td>
              <td class="py-2.5 px-3 font-mono text-slate-400">N = 612</td>
              <td class="py-2.5 px-3 text-slate-300">Use modern professional tone for Self, formal for Parents.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

  </div>
"""
