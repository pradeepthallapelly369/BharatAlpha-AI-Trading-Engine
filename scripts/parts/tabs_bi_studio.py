def get_tab_bi_studio():
    return """
  <!-- 🧭 Enterprise BI Studio & Multidimensional Decision Cockpit (Qlik Sense Style) -->
  <div id="tabContent-bi_studio" class="tab-pane hidden space-y-6">
    
    <!-- Strategic Header & Context Banner -->
    <div class="glass-card rounded-2xl p-6 border border-cyan-500/30 bg-gradient-to-r from-cyan-950/20 via-slate-900 to-indigo-950/20 relative overflow-hidden">
      <div class="absolute -right-8 -top-8 w-64 h-64 bg-cyan-500/10 rounded-full blur-3xl pointer-events-none"></div>
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4 relative z-10">
        <div>
          <div class="flex items-center gap-2 mb-2">
            <span class="px-2.5 py-0.5 rounded-full bg-cyan-500/20 text-cyan-300 border border-cyan-500/40 text-xs font-mono font-bold tracking-wider uppercase">Qlik Sense Enterprise Suite</span>
            <span class="px-2.5 py-0.5 rounded-full bg-indigo-500/20 text-indigo-300 border border-indigo-500/40 text-xs font-mono">Multi-Dimensional Decision Engine</span>
            <span class="px-2.5 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 text-xs font-mono font-medium">Global Operations Model</span>
          </div>
          <h2 class="text-2xl font-display font-bold text-white tracking-tight">Enterprise Portfolio Studio & Decision Cockpit</h2>
          <p class="text-xs text-slate-400 max-w-3xl mt-1">
            Modeled as a multinational talent acquisition and strategic partnership portfolio. Evaluates market segments using Boston Consulting Group (BCG) quadrant scatter plots, multi-axis radar benchmarks, pipeline attrition waterfall bridges, cross-tab heatmaps, and real-time capital allocation simulators.
          </p>
        </div>

        <div class="flex items-center gap-2 self-start lg:self-center">
          <button onclick="exportStudioAnalytics()" class="px-3.5 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-medium flex items-center gap-2 transition-all">
            <span>📥</span>
            <span>Export BI Matrix (.xlsx)</span>
          </button>
          <button onclick="resetSimulator()" class="px-3.5 py-2 rounded-lg bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-300 border border-cyan-500/40 text-xs font-semibold flex items-center gap-1.5 transition-all">
            <span>🔄</span>
            <span>Reset What-If Simulator</span>
          </button>
        </div>
      </div>

      <!-- Corporate Executive SLA / Target vs Actual Gauge Cards -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6 pt-5 border-t border-slate-800/80">
        <div class="p-3 rounded-xl bg-slate-900/60 border border-slate-800">
          <div class="flex items-center justify-between text-[11px] text-slate-400 font-mono mb-1">
            <span>ACCEPTANCE RATE SLA</span>
            <span class="text-emerald-400 font-bold">7.94% / 10.0%</span>
          </div>
          <div class="w-full bg-slate-800 rounded-full h-2 overflow-hidden mb-1">
            <div class="bg-gradient-to-r from-emerald-500 to-cyan-400 h-2 rounded-full" style="width: 79.4%"></div>
          </div>
          <div class="flex justify-between text-[10px] text-slate-500 font-mono">
            <span>Floor: 5.0%</span>
            <span>Target: 10.0%</span>
          </div>
        </div>

        <div class="p-3 rounded-xl bg-slate-900/60 border border-slate-800">
          <div class="flex items-center justify-between text-[11px] text-slate-400 font-mono mb-1">
            <span>RESPONSE VELOCITY SLA</span>
            <span class="text-cyan-400 font-bold">2.4d / 2.0d Target</span>
          </div>
          <div class="w-full bg-slate-800 rounded-full h-2 overflow-hidden mb-1">
            <div class="bg-gradient-to-r from-cyan-500 to-indigo-400 h-2 rounded-full" style="width: 83.3%"></div>
          </div>
          <div class="flex justify-between text-[10px] text-slate-500 font-mono">
            <span>Benchmark: 4.5d</span>
            <span>Elite SLA: 2.0d</span>
          </div>
        </div>

        <div class="p-3 rounded-xl bg-slate-900/60 border border-slate-800">
          <div class="flex items-center justify-between text-[11px] text-slate-400 font-mono mb-1">
            <span>TECH DIVERSIFICATION</span>
            <span class="text-indigo-400 font-bold">61.2% / 75.0% Target</span>
          </div>
          <div class="w-full bg-slate-800 rounded-full h-2 overflow-hidden mb-1">
            <div class="bg-gradient-to-r from-indigo-500 to-purple-400 h-2 rounded-full" style="width: 81.6%"></div>
          </div>
          <div class="flex justify-between text-[10px] text-slate-500 font-mono">
            <span>Current: 777 profiles</span>
            <span>Target: 75%</span>
          </div>
        </div>

        <div class="p-3 rounded-xl bg-slate-900/60 border border-slate-800">
          <div class="flex items-center justify-between text-[11px] text-slate-400 font-mono mb-1">
            <span>HIGH-GUNA COHORT (>28)</span>
            <span class="text-amber-400 font-bold">82.5% / 80.0% Target</span>
          </div>
          <div class="w-full bg-slate-800 rounded-full h-2 overflow-hidden mb-1">
            <div class="bg-gradient-to-r from-amber-500 to-emerald-400 h-2 rounded-full" style="width: 100%"></div>
          </div>
          <div class="flex justify-between text-[10px] text-slate-500 font-mono">
            <span>Threshold: 80%</span>
            <span class="text-emerald-400">Target Exceeded (+2.5%)</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 1. The 4-Quadrant Strategic Portfolio Scatter Plot (BCG / Gartner Matrix) -->
    <div class="glass-card rounded-2xl p-6 border border-slate-800">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-4">
        <div>
          <div class="flex items-center gap-2">
            <span class="text-cyan-400 font-bold text-sm">BCG PORTFOLIO MATRIX</span>
            <span class="px-2 py-0.5 rounded text-[10px] font-mono bg-cyan-500/10 text-cyan-400 border border-cyan-500/30">Qlik Quadrant Analysis</span>
          </div>
          <h3 class="text-lg font-bold text-white mt-0.5">Response Velocity vs. Decided Acceptance Rate</h3>
          <p class="text-xs text-slate-400">Bubble Size = Total Volume Dispatched (N). Click dimensions below to pivot the portfolio analysis dynamically.</p>
        </div>

        <!-- Cyclic Dimension Switcher Buttons -->
        <div class="flex flex-wrap items-center gap-1.5 p-1 rounded-xl bg-slate-900 border border-slate-800 self-start">
          <span class="text-[10px] font-mono text-slate-400 px-2 uppercase">Pivot Dimension:</span>
          <button onclick="setScatterDimension('region')" id="scatterBtn-region" class="scatter-dim-btn active px-2.5 py-1 rounded-lg text-xs font-mono font-medium transition-all bg-cyan-500/20 text-cyan-300 border border-cyan-500/40">
            Region / Hub
          </button>
          <button onclick="setScatterDimension('age')" id="scatterBtn-age" class="scatter-dim-btn px-2.5 py-1 rounded-lg text-xs font-mono font-medium transition-all text-slate-400 hover:text-white">
            Age Cohort
          </button>
          <button onclick="setScatterDimension('profession')" id="scatterBtn-profession" class="scatter-dim-btn px-2.5 py-1 rounded-lg text-xs font-mono font-medium transition-all text-slate-400 hover:text-white">
            Profession Vertical
          </button>
          <button onclick="setScatterDimension('income')" id="scatterBtn-income" class="scatter-dim-btn px-2.5 py-1 rounded-lg text-xs font-mono font-medium transition-all text-slate-400 hover:text-white">
            Income Tier
          </button>
          <button onclick="setScatterDimension('community')" id="scatterBtn-community" class="scatter-dim-btn px-2.5 py-1 rounded-lg text-xs font-mono font-medium transition-all text-slate-400 hover:text-white">
            Community
          </button>
        </div>
      </div>

      <!-- Quadrant Visual Legend & Strategic Directives -->
      <div class="grid grid-cols-2 md:grid-cols-4 gap-2 mb-4 text-[11px] font-mono">
        <div class="p-2 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-300">
          <span class="font-bold">🌟 Top-Left: "Golden Stars"</span><br>
          <span class="text-[10px] text-slate-400">High Acceptance (>9%), Fast Turnaround (<2.5d). <strong>Action: Aggressive Scale.</strong></span>
        </div>
        <div class="p-2 rounded-lg bg-indigo-500/10 border border-indigo-500/30 text-indigo-300">
          <span class="font-bold">💎 Top-Right: "Strategic Value"</span><br>
          <span class="text-[10px] text-slate-400">High Acceptance (>9%), Deliberate Turnaround (>2.5d). <strong>Action: Nurture & Nudge.</strong></span>
        </div>
        <div class="p-2 rounded-lg bg-amber-500/10 border border-amber-500/30 text-amber-300">
          <span class="font-bold">⚡ Bottom-Left: "Fast Friction"</span><br>
          <span class="text-[10px] text-slate-400">Low Acceptance (<9%), Fast Decline (<2.5d). <strong>Action: Tighten Eligibility.</strong></span>
        </div>
        <div class="p-2 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-300">
          <span class="font-bold">⏳ Bottom-Right: "Quota Drain"</span><br>
          <span class="text-[10px] text-slate-400">Low Acceptance (<9%), Sluggish Turnaround (>2.5d). <strong>Action: Deprioritize.</strong></span>
        </div>
      </div>

      <div class="relative h-96 w-full">
        <canvas id="scatterPortfolioChart"></canvas>
      </div>
    </div>

    <!-- 2. Dual-Axis Pareto Trends & Multi-Axis Radar Benchmark -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      
      <!-- Multi-Axis Radar Benchmark -->
      <div class="glass-card rounded-2xl p-6 border border-slate-800">
        <div class="flex items-center justify-between mb-2">
          <div>
            <span class="text-indigo-400 font-bold text-xs uppercase font-mono">Profile Competency Benchmark</span>
            <h3 class="text-base font-bold text-white mt-0.5">Multi-Axis Radar: Core Segments vs. Benchmark</h3>
          </div>
          <span class="px-2 py-0.5 rounded text-[10px] font-mono bg-indigo-500/10 text-indigo-400 border border-indigo-500/30">6 Dimensions</span>
        </div>
        <p class="text-xs text-slate-400 mb-4">Compares relative operational strengths: Acceptance Propensity, Velocity, Astrological Harmony, Parity, WhatsApp Depth, and Family Yield.</p>
        <div class="relative h-80 w-full flex items-center justify-center">
          <canvas id="radarProfileBenchmarkChart"></canvas>
        </div>
      </div>

      <!-- Waterfall Attrition / Pipeline Bridge -->
      <div class="glass-card rounded-2xl p-6 border border-slate-800">
        <div class="flex items-center justify-between mb-2">
          <div>
            <span class="text-emerald-400 font-bold text-xs uppercase font-mono">Conversion Bridge</span>
            <h3 class="text-base font-bold text-white mt-0.5">Funnel Attrition & Conversion Waterfall</h3>
          </div>
          <span class="px-2 py-0.5 rounded text-[10px] font-mono bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">Volume Attribution</span>
        </div>
        <p class="text-xs text-slate-400 mb-4">Tracks exactly where candidate volume expands, drops out through criteria filtering or inactivity, and converts to family calls.</p>
        <div class="relative h-80 w-full">
          <canvas id="waterfallPipelineChart"></canvas>
        </div>
      </div>

    </div>

    <!-- 3. Dual-Axis Strategic Growth Pareto Chart -->
    <div class="glass-card rounded-2xl p-6 border border-slate-800">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-4">
        <div>
          <div class="flex items-center gap-2">
            <span class="text-cyan-400 font-bold text-xs uppercase font-mono">Dual-Axis Pareto Analytics</span>
            <span class="px-2 py-0.5 rounded text-[10px] font-mono bg-cyan-500/10 text-cyan-400 border border-cyan-500/30">Bar + Dual Spline</span>
          </div>
          <h3 class="text-lg font-bold text-white mt-0.5">Weekly Outreach Volume vs. Conversion Elasticity</h3>
          <p class="text-xs text-slate-400">Does expanding outbound volume dilute quality? (Left Axis: Invitations Dispatched. Right Axis: Acceptance Rate % & WhatsApp Conversion %)</p>
        </div>
        <div class="flex items-center gap-3 text-xs font-mono text-slate-400">
          <span class="flex items-center gap-1.5"><span class="w-3 h-3 rounded bg-indigo-500/70 inline-block"></span> Delivered Volume</span>
          <span class="flex items-center gap-1.5"><span class="w-3 h-1 bg-emerald-400 inline-block"></span> Acceptance Rate %</span>
          <span class="flex items-center gap-1.5"><span class="w-3 h-1 bg-cyan-400 inline-block"></span> WhatsApp Active %</span>
        </div>
      </div>
      <div class="relative h-80 w-full">
        <canvas id="dualAxisParetoChart"></canvas>
      </div>
    </div>

    <!-- 4. Interactive Dynamic Cross-Tab Matrix & Heatmap Grid -->
    <div class="glass-card rounded-2xl p-6 border border-slate-800">
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4 mb-4">
        <div>
          <div class="flex items-center gap-2">
            <span class="text-amber-400 font-bold text-xs uppercase font-mono">Multidimensional Cross-Tabulation</span>
            <span class="px-2 py-0.5 rounded text-[10px] font-mono bg-amber-500/10 text-amber-400 border border-amber-500/30">Dynamic Heatmap Grid</span>
          </div>
          <h3 class="text-lg font-bold text-white mt-0.5">Interactive Multi-Dimensional Heatmap Matrix</h3>
          <p class="text-xs text-slate-400">Cross-tabulate any two operational dimensions with dynamic metric calculation and heat intensity scaling.</p>
        </div>

        <!-- Matrix Slicer Selectors -->
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
          <div>
            <label class="block text-[10px] font-mono text-slate-400 uppercase mb-1">Row Dimension</label>
            <select id="matrixRowDim" onchange="renderDynamicHeatmap()" class="w-full bg-slate-900 border border-slate-700 text-xs text-slate-200 rounded-lg px-2.5 py-1.5 focus:border-cyan-500 focus:outline-none">
              <option value="age_group" selected>Age Group</option>
              <option value="income_tier">Income Tier</option>
              <option value="region_tier">Region Tier</option>
              <option value="caste">Caste / Community</option>
            </select>
          </div>
          <div>
            <label class="block text-[10px] font-mono text-slate-400 uppercase mb-1">Column Dimension</label>
            <select id="matrixColDim" onchange="renderDynamicHeatmap()" class="w-full bg-slate-900 border border-slate-700 text-xs text-slate-200 rounded-lg px-2.5 py-1.5 focus:border-cyan-500 focus:outline-none">
              <option value="occupation_category" selected>Profession Category</option>
              <option value="education_category">Education Category</option>
              <option value="managed_by">Managed By (Self/Parent)</option>
            </select>
          </div>
          <div>
            <label class="block text-[10px] font-mono text-slate-400 uppercase mb-1">Aggregation Metric</label>
            <select id="matrixMetric" onchange="renderDynamicHeatmap()" class="w-full bg-slate-900 border border-slate-700 text-xs text-emerald-400 font-bold rounded-lg px-2.5 py-1.5 focus:border-emerald-500 focus:outline-none">
              <option value="acceptance_rate" selected>Decided Acceptance Rate (%)</option>
              <option value="total_volume">Total Volume Dispatched (N)</option>
              <option value="avg_velocity">Avg Response Time (Days)</option>
            </select>
          </div>
        </div>
      </div>

      <!-- Live Dynamic Heatmap Container -->
      <div class="overflow-x-auto rounded-xl border border-slate-800 bg-slate-950/60 p-1">
        <table class="w-full text-xs text-left" id="dynamicHeatmapTable">
          <!-- Dynamically populated via renderDynamicHeatmap() -->
        </table>
      </div>
      <div class="flex items-center justify-between text-[11px] font-mono text-slate-500 mt-2">
        <span>* Green intensity scales with positive performance; Slate represents baseline or sparse sample.</span>
        <span>Marginal row and column totals calculated dynamically.</span>
      </div>
    </div>

    <!-- 5. Executive Decision Support: What-If Strategy Simulator & Capital Allocation -->
    <div class="glass-card rounded-2xl p-6 border border-cyan-500/30 bg-gradient-to-b from-slate-900 via-slate-900 to-[#070b18]">
      <div class="flex items-center gap-2 mb-2">
        <span class="px-2.5 py-0.5 rounded-full bg-cyan-500/20 text-cyan-300 border border-cyan-500/40 text-xs font-mono font-bold uppercase">Executive Decision Sandbox</span>
        <span class="px-2.5 py-0.5 rounded-full bg-indigo-500/20 text-indigo-300 border border-indigo-500/40 text-xs font-mono">What-If Optimization</span>
      </div>
      <h3 class="text-xl font-bold text-white">Strategic Portfolio Capital Allocation Simulator</h3>
      <p class="text-xs text-slate-400 max-w-3xl mb-6">
        Simulate the impact of shifting outbound monthly capacity across high-conversion segments, adjusting follow-up recovery rates, and focusing regional investment on Hyderabad & Bengaluru.
      </p>

      <div class="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        <!-- Interactive Controls (Left 6 Cols) -->
        <div class="lg:col-span-6 space-y-5 bg-slate-950/70 p-5 rounded-xl border border-slate-800">
          <div>
            <div class="flex justify-between text-xs font-mono mb-1.5">
              <span class="text-slate-300 font-semibold">1. Monthly Outbound Quota (Invitations)</span>
              <span class="text-cyan-400 font-bold" id="simVal-quota">200 Invitations/mo</span>
            </div>
            <input type="range" id="simSlider-quota" min="50" max="600" step="25" value="200" oninput="runWhatIfSimulation()" class="w-full accent-cyan-400 bg-slate-800 h-2 rounded-lg cursor-pointer">
            <div class="flex justify-between text-[10px] text-slate-500 font-mono mt-1">
              <span>50 (Conservative)</span>
              <span>200 (Default Current)</span>
              <span>600 (High Scale)</span>
            </div>
          </div>

          <div>
            <div class="flex justify-between text-xs font-mono mb-1.5">
              <span class="text-slate-300 font-semibold">2. Software & Data Science Allocation</span>
              <span class="text-emerald-400 font-bold" id="simVal-techShare">65% Target</span>
            </div>
            <input type="range" id="simSlider-techShare" min="20" max="95" step="5" value="65" oninput="runWhatIfSimulation()" class="w-full accent-emerald-400 bg-slate-800 h-2 rounded-lg cursor-pointer">
            <div class="flex justify-between text-[10px] text-slate-500 font-mono mt-1">
              <span>20% (Diversified)</span>
              <span>65% (Current Balance)</span>
              <span>95% (Laser Focused)</span>
            </div>
          </div>

          <div>
            <div class="flex justify-between text-xs font-mono mb-1.5">
              <span class="text-slate-300 font-semibold">3. Hyderabad & Bengaluru Core Focus</span>
              <span class="text-indigo-400 font-bold" id="simVal-metroShare">75% Target</span>
            </div>
            <input type="range" id="simSlider-metroShare" min="30" max="95" step="5" value="75" oninput="runWhatIfSimulation()" class="w-full accent-indigo-400 bg-slate-800 h-2 rounded-lg cursor-pointer">
            <div class="flex justify-between text-[10px] text-slate-500 font-mono mt-1">
              <span>30% (Broad India)</span>
              <span>75% (Core Hubs)</span>
              <span>95% (Exclusive Metros)</span>
            </div>
          </div>

          <div>
            <div class="flex justify-between text-xs font-mono mb-1.5">
              <span class="text-slate-300 font-semibold">4. 8–15d Pending Nudge Recovery Rate</span>
              <span class="text-amber-400 font-bold" id="simVal-nudgeRate">12% Recovery</span>
            </div>
            <input type="range" id="simSlider-nudgeRate" min="0" max="25" step="1" value="12" oninput="runWhatIfSimulation()" class="w-full accent-amber-400 bg-slate-800 h-2 rounded-lg cursor-pointer">
            <div class="flex justify-between text-[10px] text-slate-500 font-mono mt-1">
              <span>0% (No Follow-up)</span>
              <span>12% (Organic Automated)</span>
              <span>25% (High Recovery)</span>
            </div>
          </div>
        </div>

        <!-- Forecasted Outcomes (Right 6 Cols) -->
        <div class="lg:col-span-6 flex flex-col justify-between space-y-4">
          <div class="grid grid-cols-2 gap-4">
            <div class="p-4 rounded-xl bg-slate-900/80 border border-emerald-500/30">
              <div class="text-[10px] font-mono text-emerald-400 uppercase font-semibold">Projected Acceptances</div>
              <div class="text-2xl font-bold font-mono text-white mt-1" id="simOut-acceptances">22 / mo</div>
              <div class="text-[11px] text-slate-400 mt-1" id="simOut-accRate">Est. Rate: 11.2%</div>
            </div>

            <div class="p-4 rounded-xl bg-slate-900/80 border border-cyan-500/30">
              <div class="text-[10px] font-mono text-cyan-400 uppercase font-semibold">Active WhatsApp Chats</div>
              <div class="text-2xl font-bold font-mono text-white mt-1" id="simOut-chats">14 / mo</div>
              <div class="text-[11px] text-slate-400 mt-1">64% conversation depth</div>
            </div>

            <div class="p-4 rounded-xl bg-slate-900/80 border border-indigo-500/30">
              <div class="text-[10px] font-mono text-indigo-400 uppercase font-semibold">Mutual Family Connects</div>
              <div class="text-2xl font-bold font-mono text-white mt-1" id="simOut-families">4.2 / mo</div>
              <div class="text-[11px] text-slate-400 mt-1">High-alignment introductions</div>
            </div>

            <div class="p-4 rounded-xl bg-slate-900/80 border border-amber-500/30">
              <div class="text-[10px] font-mono text-amber-400 uppercase font-semibold">Strategy Multiplier</div>
              <div class="text-2xl font-bold font-mono text-white mt-1" id="simOut-multiplier">2.4x ROI</div>
              <div class="text-[11px] text-slate-400 mt-1">vs. uncalibrated baseline</div>
            </div>
          </div>

          <!-- Dynamic Strategic AI Recommendation Card -->
          <div class="p-4 rounded-xl bg-gradient-to-r from-cyan-950/40 to-slate-900 border border-cyan-500/40">
            <div class="flex items-center gap-2 mb-1">
              <span class="text-base">🧠</span>
              <span class="text-xs font-bold text-cyan-300 uppercase font-mono">Qlik Executive Strategic Prescriptive Insight</span>
            </div>
            <p class="text-xs text-slate-300 leading-relaxed" id="simOut-recommendation">
              By concentrating 65% of your quota on Tech talent in Hyderabad/Bengaluru and enabling automated 8–15 day gentle reminders, you generate an estimated 22 affirmative acceptances and ~4 direct family calls per month, maximizing partner alignment while minimizing wasted quota.
            </p>
          </div>
        </div>

      </div>
    </div>

  </div>
"""
