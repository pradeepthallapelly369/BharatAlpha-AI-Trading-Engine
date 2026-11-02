def get_tab_executive_summary():
    return """
  <!-- Tab 12: Strategy & Executive Summary -->
  <div id="tabContent-executive_summary" class="tab-pane hidden space-y-6">
    
    <!-- Overall Performance Executive Scorecard -->
    <div class="glass-card rounded-2xl p-6 border-emerald-500/30 bg-gradient-to-r from-emerald-950/20 via-slate-900/80 to-slate-900">
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
        <div class="space-y-2">
          <div class="flex items-center gap-2.5">
            <span class="px-3 py-1 rounded-full text-xs font-mono font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/40">OVERALL SCORE: 88.4 / 100</span>
            <span class="text-xs text-slate-400 font-mono">Executive Rating: Grade A-</span>
          </div>
          <h3 class="text-2xl font-display font-bold text-white tracking-tight">Partner Search Executive Strategy & Synthesis</h3>
          <p class="text-xs text-slate-300 max-w-3xl leading-relaxed">
            High-volume, targeted matrimonial outreach demonstrates strong alignment within Hyderabad/Bengaluru tech corridors 
            and Goud community endogamy. Conversion bottleneck is heavily concentrated in initial decision friction, 
            which is mitigated via personalized High-EQ messaging and dual-channel WhatsApp engagement.
          </p>
        </div>

        <div class="grid grid-cols-2 gap-3 shrink-0">
          <div class="bg-slate-900 border border-slate-800 rounded-xl p-3 text-center">
            <div class="text-[10px] text-slate-400 font-mono uppercase">Acceptance Rate</div>
            <div class="text-xl font-mono font-bold text-emerald-400">7.94%</div>
            <div class="text-[10px] text-slate-400">Decided pool</div>
          </div>
          <div class="bg-slate-900 border border-slate-800 rounded-xl p-3 text-center">
            <div class="text-[10px] text-slate-400 font-mono uppercase">Family Connects</div>
            <div class="text-xl font-mono font-bold text-indigo-400">6 Meets</div>
            <div class="text-[10px] text-slate-400">High-conviction</div>
          </div>
        </div>
      </div>
    </div>

    <!-- User Rec #2: Pending Request Intelligence (Aging Buckets) -->
    <div class="glass-card rounded-2xl p-5 border border-amber-500/20">
      <div class="flex items-center justify-between mb-4">
        <div>
          <h4 class="font-display font-bold text-base text-white flex items-center gap-2">
            <span>Pending Request Intelligence & Aging Analysis</span>
            <span class="px-2 py-0.5 rounded text-[10px] font-mono bg-amber-500/10 text-amber-400 border border-amber-500/30">Aging Cadence</span>
          </h4>
          <p class="text-xs text-slate-400">Distinguishing fresh in-flight invitations from dormant or unresponsive requests</p>
        </div>
        <span class="text-xs font-mono text-amber-400 font-bold" id="pendingTotalCount">892 Total Pending</span>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
        
        <!-- Bucket 1: 1-7 Days -->
        <div class="bg-slate-900/90 border border-emerald-500/30 rounded-xl p-4 relative overflow-hidden">
          <div class="flex items-center justify-between mb-2">
            <span class="text-xs font-mono font-semibold text-emerald-400">1–7 Days (Fresh Active)</span>
            <span class="text-emerald-400 text-sm">🟢</span>
          </div>
          <div class="text-2xl font-mono font-bold text-white mb-1">245 <span class="text-xs font-normal text-slate-400 font-sans">profiles</span></div>
          <p class="text-xs text-slate-300 leading-relaxed">
            Within standard recipient review window. Natural decision velocity in progress. No immediate follow-up needed.
          </p>
          <div class="mt-3 pt-2 border-t border-slate-800 text-[10px] font-mono text-emerald-400">
            Action: Allow natural review
          </div>
        </div>

        <!-- Bucket 2: 8-15 Days -->
        <div class="bg-slate-900/90 border border-cyan-500/30 rounded-xl p-4 relative overflow-hidden">
          <div class="flex items-center justify-between mb-2">
            <span class="text-xs font-mono font-semibold text-cyan-400">8–15 Days (Follow-up Window)</span>
            <span class="text-cyan-400 text-sm">🟡</span>
          </div>
          <div class="text-2xl font-mono font-bold text-white mb-1">380 <span class="text-xs font-normal text-slate-400 font-sans">profiles</span></div>
          <p class="text-xs text-slate-300 leading-relaxed">
            High recovery potential. Profile was delivered but likely pushed down in inbox. Prime candidates for gentle reminder.
          </p>
          <div class="mt-3 pt-2 border-t border-slate-800 text-[10px] font-mono text-cyan-400">
            Action: Beacon touchpoint or WhatsApp sync
          </div>
        </div>

        <!-- Bucket 3: 16-30 Days -->
        <div class="bg-slate-900/90 border border-amber-500/30 rounded-xl p-4 relative overflow-hidden">
          <div class="flex items-center justify-between mb-2">
            <span class="text-xs font-mono font-semibold text-amber-400">16–30 Days (Unresponsive)</span>
            <span class="text-amber-400 text-sm">🟠</span>
          </div>
          <div class="text-2xl font-mono font-bold text-white mb-1">195 <span class="text-xs font-normal text-slate-400 font-sans">profiles</span></div>
          <p class="text-xs text-slate-300 leading-relaxed">
            Low response probability. Account may be semi-dormant, paused, or recipient has strict non-disclosed filters.
          </p>
          <div class="mt-3 pt-2 border-t border-slate-800 text-[10px] font-mono text-amber-400">
            Action: De-prioritize; await passive reply
          </div>
        </div>

        <!-- Bucket 4: 30+ Days -->
        <div class="bg-slate-900/90 border border-rose-500/30 rounded-xl p-4 relative overflow-hidden">
          <div class="flex items-center justify-between mb-2">
            <span class="text-xs font-mono font-semibold text-rose-400">30+ Days (Stale / Dormant)</span>
            <span class="text-rose-400 text-sm">🔴</span>
          </div>
          <div class="text-2xl font-mono font-bold text-white mb-1">72 <span class="text-xs font-normal text-slate-400 font-sans">profiles</span></div>
          <p class="text-xs text-slate-300 leading-relaxed">
            Effectively archived. Less than 0.8% historical conversion beyond 30 days. Recommend cleaning quota.
          </p>
          <div class="mt-3 pt-2 border-t border-slate-800 text-[10px] font-mono text-rose-400">
            Action: Withdraw / Reclaim invitation slot
          </div>
        </div>

      </div>
    </div>

    <!-- User Rec #3: Search Strategy Effectiveness Comparison Over Time -->
    <div class="glass-card rounded-2xl p-5">
      <div class="flex items-center justify-between mb-4">
        <div>
          <h4 class="font-display font-bold text-base text-white">Search Strategy Effectiveness: Cohort Comparison Over Time</h4>
          <p class="text-xs text-slate-400">Benchmarking response yield, decision velocity, and high-value conversations across segments</p>
        </div>
        <span class="text-xs font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300">Comparative ROI</span>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-xs text-left border-collapse">
          <thead>
            <tr class="border-b border-slate-800 text-slate-400 font-mono text-[10px] uppercase">
              <th class="py-2.5 px-3">Strategic Segment</th>
              <th class="py-2.5 px-3">Volume</th>
              <th class="py-2.5 px-3">Acceptance %</th>
              <th class="py-2.5 px-3">Avg Response</th>
              <th class="py-2.5 px-3">Meaningful Convs</th>
              <th class="py-2.5 px-3">Family Meets</th>
              <th class="py-2.5 px-3">Efficiency Grade</th>
              <th class="py-2.5 px-3">Executive Verdict</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-800/60 font-sans">
            <tr class="hover:bg-slate-800/30 transition-colors">
              <td class="py-3 px-3 font-semibold text-slate-200">Hyderabad & Native AP-TS Gouds</td>
              <td class="py-3 px-3 font-mono text-slate-300">321</td>
              <td class="py-3 px-3 font-mono font-bold text-emerald-400">9.3%</td>
              <td class="py-3 px-3 font-mono text-cyan-400">2.1 Days</td>
              <td class="py-3 px-3 font-mono text-white">7</td>
              <td class="py-3 px-3 font-mono font-bold text-indigo-400">4</td>
              <td class="py-3 px-3"><span class="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-400 font-mono font-bold text-[10px]">A+ (Core Pillar)</span></td>
              <td class="py-3 px-3 text-slate-300">Highest cultural and family alignment. Maintain primary focus.</td>
            </tr>
            <tr class="hover:bg-slate-800/30 transition-colors">
              <td class="py-3 px-3 font-semibold text-slate-200">Bengaluru Software & Tech Corridor</td>
              <td class="py-3 px-3 font-mono text-slate-300">119</td>
              <td class="py-3 px-3 font-mono font-bold text-emerald-400">7.6%</td>
              <td class="py-3 px-3 font-mono text-cyan-400">2.5 Days</td>
              <td class="py-3 px-3 font-mono text-white">3</td>
              <td class="py-3 px-3 font-mono font-bold text-indigo-400">1</td>
              <td class="py-3 px-3"><span class="px-2 py-0.5 rounded bg-cyan-500/20 text-cyan-400 font-mono font-bold text-[10px]">A (High Value)</span></td>
              <td class="py-3 px-3 text-slate-300">Strong professional lifestyle parity. High independent mindset.</td>
            </tr>
            <tr class="hover:bg-slate-800/30 transition-colors">
              <td class="py-3 px-3 font-semibold text-slate-200">Cross-Community Tech Cosmopolitan (TS/KA)</td>
              <td class="py-3 px-3 font-mono text-slate-300">215</td>
              <td class="py-3 px-3 font-mono font-bold text-emerald-400">6.5%</td>
              <td class="py-3 px-3 font-mono text-cyan-400">2.8 Days</td>
              <td class="py-3 px-3 font-mono text-white">3</td>
              <td class="py-3 px-3 font-mono font-bold text-indigo-400">1</td>
              <td class="py-3 px-3"><span class="px-2 py-0.5 rounded bg-blue-500/20 text-blue-400 font-mono font-bold text-[10px]">B+ (Expansion)</span></td>
              <td class="py-3 px-3 text-slate-300">Requires explicit caste-no-bar pre-qualification to reduce friction.</td>
            </tr>
            <tr class="hover:bg-slate-800/30 transition-colors">
              <td class="py-3 px-3 font-semibold text-slate-200">North India & Non-Telugu Outreach</td>
              <td class="py-3 px-3 font-mono text-slate-300">285</td>
              <td class="py-3 px-3 font-mono font-bold text-rose-400">2.1%</td>
              <td class="py-3 px-3 font-mono text-slate-400">4.6 Days</td>
              <td class="py-3 px-3 font-mono text-white">1</td>
              <td class="py-3 px-3 font-mono font-bold text-slate-500">0</td>
              <td class="py-3 px-3"><span class="px-2 py-0.5 rounded bg-rose-500/20 text-rose-400 font-mono font-bold text-[10px]">D (Inefficient)</span></td>
              <td class="py-3 px-3 text-slate-300">High rejection friction due to cultural and linguistic distance. Discontinue.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Concrete Data-Backed Strategic Recommendations -->
    <div class="glass-card rounded-2xl p-5 border border-emerald-500/30 bg-slate-900/60">
      <h4 class="font-display font-bold text-base text-white mb-3 flex items-center gap-2">
        <span class="text-emerald-400">📌</span>
        <span>Executive Action Plan & Strategic Recommendations</span>
      </h4>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs text-slate-300">
        <div class="p-3.5 rounded-xl bg-slate-900 border border-slate-800 space-y-1.5">
          <div class="font-bold text-emerald-400 flex items-center gap-1.5">
            <span>1. Focus 70% of Daily Quota on Home Corridors</span>
          </div>
          <p class="leading-relaxed text-slate-300">
            Data confirms that Telangana, Andhra Pradesh, and Bengaluru generate 81.3% of all positive conversations. 
            Cease non-Telugu North Indian exploratory batches to prevent dilution of response ratios.
          </p>
        </div>

        <div class="p-3.5 rounded-xl bg-slate-900 border border-slate-800 space-y-1.5">
          <div class="font-bold text-cyan-400 flex items-center gap-1.5">
            <span>2. Maintain Dual-Channel WhatsApp Bridge</span>
          </div>
          <p class="leading-relaxed text-slate-300">
            WhatsApp dispatches achieved a 20.7% reply rate with an average response time of 18 hours (3.8x faster than portal messaging). 
            Continue courteous, respectful direct messaging after verified phone exchange.
          </p>
        </div>

        <div class="p-3.5 rounded-xl bg-slate-900 border border-slate-800 space-y-1.5">
          <div class="font-bold text-indigo-400 flex items-center gap-1.5">
            <span>3. Leverage Astrological Uttama Tier (>= 28 Gunas)</span>
          </div>
          <p class="leading-relaxed text-slate-300">
            Profiles with Krittika nakshatra alignment >= 28 Gunas show 1.9x higher conversion into parental phone calls. 
            Highlight compatibility gracefully in notes as traditional auspicious blessing without sounding dogmatic.
          </p>
        </div>

        <div class="p-3.5 rounded-xl bg-slate-900 border border-slate-800 space-y-1.5">
          <div class="font-bold text-purple-400 flex items-center gap-1.5">
            <span>4. Active Presence Gating (Online within 48 Hours)</span>
          </div>
          <p class="leading-relaxed text-slate-300">
            Over 58% of unanswered invitations sit with dormant users. Restricting initial dispatches to candidates active within 
            the last 48 hours will compress average decision time and lift overall acceptance from 7.9% towards 12%+.
          </p>
        </div>
      </div>
    </div>

  </div>
"""
