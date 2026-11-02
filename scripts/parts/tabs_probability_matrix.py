def get_tab_probability_matrix():
    return """
  <!-- Tab 11: Predictive Intelligence & Probability Matrix -->
  <div id="tabContent-probability_matrix" class="tab-pane hidden space-y-6">
    
    <!-- Header & Statistical Disclaimer Banner -->
    <div class="glass-card rounded-2xl p-5 border-indigo-500/30 bg-gradient-to-r from-indigo-950/20 via-slate-900/60 to-slate-900">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div class="flex items-center gap-2 mb-1">
            <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-indigo-500/20 text-indigo-400 border border-indigo-500/30 uppercase">Predictive Intelligence</span>
            <span class="text-xs text-slate-400 font-mono">Wilson 95% Confidence Score Intervals</span>
          </div>
          <h3 class="text-lg font-display font-bold text-white">Acceptance Probability Cross-Tabulation Matrix</h3>
          <p class="text-xs text-slate-300 max-w-2xl mt-1 leading-relaxed">
            Calculates empirical acceptance probabilities across multi-dimensional attribute intersections with sample size weighting (N) and statistical uncertainty bounds.
          </p>
        </div>

        <div class="p-3 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs max-w-sm shrink-0">
          <div class="font-bold flex items-center gap-1.5 mb-1">
            <span>⚠️</span>
            <span>Statistical Caution</span>
          </div>
          <p class="text-[11px] leading-relaxed text-slate-300">
            Statistical correlation does not establish causation. Matrimonial decisions rest fundamentally on individual values, emotional maturity, and mutual respect. Small sample sizes (N &lt; 10) carry wide confidence intervals.
          </p>
        </div>
      </div>
    </div>

    <!-- Matrix Mode Selector -->
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-2">
        <span class="text-xs text-slate-400 font-mono">Matrix View:</span>
        <div class="flex items-center bg-slate-900 p-1 rounded-lg border border-slate-800 text-xs font-mono">
          <button onclick="switchMatrixMode('age_income')" id="matrixBtn-age_income" class="px-3 py-1 rounded bg-slate-800 text-white font-medium">Age Cohort × Income Tier</button>
          <button onclick="switchMatrixMode('caste_location')" id="matrixBtn-caste_location" class="px-3 py-1 rounded text-slate-400 hover:text-white">Community × Location</button>
          <button onclick="switchMatrixMode('profession_education')" id="matrixBtn-profession_education" class="px-3 py-1 rounded text-slate-400 hover:text-white">Profession × Education</button>
        </div>
      </div>

      <div class="flex items-center gap-3 text-xs font-mono text-slate-400">
        <div class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-emerald-500"></span><span>High Confidence (N ≥ 30)</span></div>
        <div class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-cyan-500"></span><span>Medium (10 ≤ N &lt; 30)</span></div>
        <div class="flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-amber-500"></span><span>Low (N &lt; 10)</span></div>
      </div>
    </div>

    <!-- Main Probability Matrix Table Card -->
    <div class="glass-card rounded-2xl p-5">
      <h4 class="font-display font-bold text-sm text-white mb-3" id="matrixTitle">Age Cohort vs Income Tier Probability Matrix</h4>
      <div class="overflow-x-auto" id="matrixTableContainer">
        <!-- Injected dynamically by JS -->
      </div>
    </div>

  </div>
"""
