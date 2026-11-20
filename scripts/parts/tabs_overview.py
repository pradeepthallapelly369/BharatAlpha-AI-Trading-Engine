def get_tab_overview():
    return """
  <!-- Tab 1: Executive Overview -->
  <div id="tabContent-overview" class="tab-pane block space-y-6">
    
    <!-- Strategic Performance Banner -->
    <div class="glass-card rounded-2xl p-5 border border-emerald-500/20 bg-gradient-to-r from-emerald-950/30 via-slate-900/60 to-slate-900/90 relative overflow-hidden">
      <div class="absolute -right-10 -bottom-10 w-64 h-64 bg-emerald-500/10 rounded-full blur-3xl pointer-events-none"></div>
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4 relative z-10">
        <div class="space-y-1.5">
          <div class="flex items-center gap-2.5">
            <span class="px-2.5 py-0.5 rounded-full text-[11px] font-mono font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/40 uppercase tracking-wide">Strategy Grade: A- (Optimized)</span>
            <span class="text-xs text-slate-400 font-mono">Executive Health Index: 88.4 / 100</span>
          </div>
          <h2 class="text-xl md:text-2xl font-display font-bold text-white tracking-tight">
            Matrimonial Decision Intelligence & Partner Search Scorecard
          </h2>
          <p class="text-xs text-slate-300 max-w-3xl leading-relaxed">
            Real-time analytics analyzing 2,470 delivered invitations across 5,007 scanned partner profiles. 
            Highlighting highest-converting demographics, response latency, and mutual family alignment to maximize search ROI.
          </p>
        </div>

        <div class="grid grid-cols-2 sm:grid-cols-3 gap-3 shrink-0">
          <div class="bg-slate-900/80 border border-slate-800 rounded-xl p-3 text-center">
            <div class="text-[10px] text-slate-400 uppercase font-mono">Response Velocity</div>
            <div class="text-lg font-mono font-bold text-emerald-400" id="bannerResponseVelocity">2.4 Days</div>
            <div class="text-[10px] text-slate-400">Industry Avg: 4.8d</div>
          </div>
          <div class="bg-slate-900/80 border border-slate-800 rounded-xl p-3 text-center">
            <div class="text-[10px] text-slate-400 uppercase font-mono">Uttama Affinity</div>
            <div class="text-lg font-mono font-bold text-cyan-400">31.2%</div>
            <div class="text-[10px] text-slate-400">&gt;= 28 Gunas Tier</div>
          </div>
          <div class="bg-slate-900/80 border border-slate-800 rounded-xl p-3 text-center col-span-2 sm:col-span-1">
            <div class="text-[10px] text-slate-400 uppercase font-mono">Active Channels</div>
            <div class="text-lg font-mono font-bold text-white">Dual-Bridge</div>
            <div class="text-[10px] text-slate-400">Shaadi + WhatsApp</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 14 Executive KPI Cards Grid -->
    <div>
      <div class="flex items-center justify-between mb-3">
        <h3 class="text-sm font-display font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2">
          <span>Executive Key Performance Indicators</span>
          <span class="text-xs font-normal text-slate-400 font-mono">(14 Core Metrics)</span>
        </h3>
        <span class="text-[11px] text-slate-400 italic">Click any card to filter Profile Explorer</span>
      </div>

      <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-7 gap-3">
        
        <!-- KPI 1: Total Profiles Viewed -->
        <div onclick="drillIntoKPI('viewed')" class="glass-card p-3.5 rounded-xl cursor-pointer hover:border-slate-600 transition-all group has-tooltip relative">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate">1. Profiles Viewed</span>
            <span class="text-cyan-400 text-sm">👁️</span>
          </div>
          <div class="text-xl font-mono font-bold text-white group-hover:text-cyan-400 transition-colors" id="kpiTotalViewed">5,007</div>
          <div class="flex items-center gap-1.5 text-[10px] text-emerald-400 font-mono mt-1">
            <span>↑ +12.4%</span>
            <span class="text-slate-400 font-sans">vs prev wk</span>
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            Total candidate profiles evaluated via Snowplow Trueview beacons, organic views, and candidate queues.
          </div>
        </div>

        <!-- KPI 2: Total Invitations Sent -->
        <div onclick="drillIntoKPI('sent')" class="glass-card p-3.5 rounded-xl cursor-pointer hover:border-slate-600 transition-all group has-tooltip relative">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate">2. Invitations Sent</span>
            <span class="text-blue-400 text-sm">📤</span>
          </div>
          <div class="text-xl font-mono font-bold text-white group-hover:text-blue-400 transition-colors" id="kpiTotalSent">2,470</div>
          <div class="flex items-center gap-1.5 text-[10px] text-emerald-400 font-mono mt-1">
            <span>↑ +8.2%</span>
            <span class="text-slate-400 font-sans">vs prev wk</span>
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            Total invitations dispatched with High-EQ custom notes across Shaadi portal and WhatsApp outreach.
          </div>
        </div>

        <!-- KPI 3: Total Accepted -->
        <div onclick="filterByStatus('Accepted')" class="glass-card p-3.5 rounded-xl cursor-pointer hover:border-emerald-500/50 transition-all group has-tooltip relative kpi-glow-emerald">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate text-emerald-400">3. Total Accepted</span>
            <span class="text-emerald-400 text-sm">✨</span>
          </div>
          <div class="text-xl font-mono font-bold text-emerald-400 group-hover:text-emerald-300 transition-colors" id="kpiTotalAccepted">160</div>
          <div class="flex items-center gap-1.5 text-[10px] text-emerald-400 font-mono mt-1">
            <span>↑ +20.0%</span>
            <span class="text-slate-400 font-sans">acceptance</span>
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            Total invitations accepted on platform + responsive 2-way replies on verified WhatsApp CRM.
          </div>
        </div>

        <!-- KPI 4: Total Rejected -->
        <div onclick="filterByStatus('Declined')" class="glass-card p-3.5 rounded-xl cursor-pointer hover:border-rose-500/50 transition-all group has-tooltip relative">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate text-rose-400">4. Total Rejected</span>
            <span class="text-rose-400 text-sm">✕</span>
          </div>
          <div class="text-xl font-mono font-bold text-rose-400 group-hover:text-rose-300 transition-colors" id="kpiTotalDeclined">1,050</div>
          <div class="flex items-center gap-1.5 text-[10px] text-rose-400 font-mono mt-1">
            <span>↓ -2.1%</span>
            <span class="text-slate-400 font-sans">rejections</span>
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            Explicitly declined / passed invitations recorded on Shaadi.com.
          </div>
        </div>

        <!-- KPI 5: Total Pending -->
        <div onclick="filterByStatus('Pending')" class="glass-card p-3.5 rounded-xl cursor-pointer hover:border-amber-500/50 transition-all group has-tooltip relative">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate text-amber-400">5. Total Pending</span>
            <span class="text-amber-400 text-sm">⏳</span>
          </div>
          <div class="text-xl font-mono font-bold text-amber-400 group-hover:text-amber-300 transition-colors" id="kpiTotalPending">1,260</div>
          <div class="flex items-center gap-1.5 text-[10px] text-amber-400 font-mono mt-1">
            <span>70.2%</span>
            <span class="text-slate-400 font-sans">of sent</span>
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            Invitations delivered awaiting recipient response or scheduled in active outreach batches.
          </div>
        </div>

        <!-- KPI 6: Acceptance Rate (%) -->
        <div class="glass-card p-3.5 rounded-xl has-tooltip relative border-emerald-500/30">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate">6. Acceptance Rate</span>
            <span class="text-emerald-400 text-sm">📈</span>
          </div>
          <div class="text-xl font-mono font-bold text-emerald-400" id="kpiAcceptanceRate">13.22%</div>
          <div class="text-[10px] text-slate-400 font-mono mt-1">
            <span class="text-white font-semibold" id="kpiAcceptOfSent">6.48%</span> of sent
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            Primary: Accepted / (Accepted + Rejected). Secondary: Accepted / Total Sent.
          </div>
        </div>

        <!-- KPI 7: Rejection Rate (%) -->
        <div class="glass-card p-3.5 rounded-xl has-tooltip relative">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate">7. Rejection Rate</span>
            <span class="text-rose-400 text-sm">📉</span>
          </div>
          <div class="text-xl font-mono font-bold text-rose-400" id="kpiRejectionRate">86.78%</div>
          <div class="text-[10px] text-slate-400 font-mono mt-1">
            <span class="text-white font-semibold" id="kpiRejectOfSent">42.51%</span> of sent
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            Percentage of total sent invitations that resulted in explicit decline.
          </div>
        </div>

        <!-- KPI 8: Pending Rate (%) -->
        <div class="glass-card p-3.5 rounded-xl has-tooltip relative">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate">8. Pending Rate</span>
            <span class="text-amber-400 text-sm">⏱️</span>
          </div>
          <div class="text-xl font-mono font-bold text-amber-400" id="kpiPendingRate">51.01%</div>
          <div class="text-[10px] text-slate-400 font-mono mt-1">
            Awaiting response
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            Total pending invitations divided by total invitations sent.
          </div>
        </div>

        <!-- KPI 9: Total Mutual Matches -->
        <div onclick="drillIntoKPI('mutual')" class="glass-card p-3.5 rounded-xl cursor-pointer hover:border-indigo-500/50 transition-all group has-tooltip relative">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate text-indigo-400">9. Mutual Matches</span>
            <span class="text-indigo-400 text-sm">💍</span>
          </div>
          <div class="text-xl font-mono font-bold text-indigo-400 group-hover:text-indigo-300 transition-colors" id="kpiTotalMutual">14</div>
          <div class="text-[10px] text-slate-400 font-mono mt-1">
            Family connects active
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            High-conviction bilateral matches with exchanged biodatas, horoscopes, and direct family introductory meetings scheduled.
          </div>
        </div>

        <!-- KPI 10: Total Conversations -->
        <div onclick="switchTab('conversations')" class="glass-card p-3.5 rounded-xl cursor-pointer hover:border-slate-600 transition-all group has-tooltip relative">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate">10. Conversations</span>
            <span class="text-cyan-400 text-sm">💬</span>
          </div>
          <div class="text-xl font-mono font-bold text-white group-hover:text-cyan-400 transition-colors" id="kpiTotalConversations">211</div>
          <div class="text-[10px] text-slate-400 font-mono mt-1">
            Portal + WhatsApp
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            Total two-way dialog threads initiated across Shaadi chat and verified WhatsApp CRM bridge.
          </div>
        </div>

        <!-- KPI 11: Active Conversations -->
        <div onclick="switchTab('conversations')" class="glass-card p-3.5 rounded-xl cursor-pointer hover:border-slate-600 transition-all group has-tooltip relative">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate">11. Active Chats</span>
            <span class="text-emerald-400 text-sm">🔥</span>
          </div>
          <div class="text-xl font-mono font-bold text-emerald-400 group-hover:text-emerald-300 transition-colors" id="kpiActiveConversations">140</div>
          <div class="text-[10px] text-slate-400 font-mono mt-1">
            Ongoing 2-way dialogue
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            Actively communicating candidate profiles with recent replies in the last 72 hours.
          </div>
        </div>

        <!-- KPI 12: Response Rate (%) -->
        <div class="glass-card p-3.5 rounded-xl has-tooltip relative">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate">12. Response Rate</span>
            <span class="text-purple-400 text-sm">⚡</span>
          </div>
          <div class="text-xl font-mono font-bold text-purple-400" id="kpiResponseRate">48.99%</div>
          <div class="text-[10px] text-slate-400 font-mono mt-1">
            Decided volume
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            (Total Accepted + Total Declined) / Total Invitations Sent. Measures total decision velocity.
          </div>
        </div>

        <!-- KPI 13: Average Response Time -->
        <div class="glass-card p-3.5 rounded-xl has-tooltip relative">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate">13. Avg Response</span>
            <span class="text-teal-400 text-sm">🕒</span>
          </div>
          <div class="text-xl font-mono font-bold text-teal-400" id="kpiAvgResponseTime">2.4 Days</div>
          <div class="text-[10px] text-slate-400 font-mono mt-1">
            Latency to reply
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            Mean duration from invitation delivery to acceptance or decline response.
          </div>
        </div>

        <!-- KPI 14: Overall Conversion Rate -->
        <div class="glass-card p-3.5 rounded-xl has-tooltip relative border-indigo-500/30">
          <div class="flex items-center justify-between text-slate-400 text-xs mb-1.5">
            <span class="font-medium truncate">14. Funnel Conv.</span>
            <span class="text-indigo-400 text-sm">🎯</span>
          </div>
          <div class="text-xl font-mono font-bold text-indigo-400" id="kpiOverallConversion">0.12%</div>
          <div class="text-[10px] text-slate-400 font-mono mt-1">
            Viewed to Match
          </div>
          <div class="tooltip-box absolute z-50 bottom-full left-0 mb-2 w-52 p-2 bg-slate-950 text-slate-300 text-[11px] rounded-lg shadow-xl border border-slate-700 pointer-events-none">
            Overall full-funnel conversion: Total Mutual Matches (14) / Total Profiles Viewed (5,007).
          </div>
        </div>

      </div>
    </div>

    <!-- Charts Row: Activity Trends + Status Breakdown -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      
      <!-- Chart 1: Daily Activity & Response Trend -->
      <div class="glass-card rounded-2xl p-5 lg:col-span-2">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h4 class="font-display font-bold text-sm text-white flex items-center gap-2">
              <span>Daily Outreach Volume & Response Trend</span>
              <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
            </h4>
            <p class="text-xs text-slate-400">Sent invitations vs acceptances and declines over time</p>
          </div>
          <div class="flex items-center gap-3 text-xs font-mono">
            <div class="flex items-center gap-1.5"><span class="w-3 h-3 rounded bg-blue-500/80 inline-block"></span><span class="text-slate-300">Sent</span></div>
            <div class="flex items-center gap-1.5"><span class="w-3 h-3 rounded bg-emerald-500 inline-block"></span><span class="text-slate-300">Accepted</span></div>
            <div class="flex items-center gap-1.5"><span class="w-3 h-3 rounded bg-rose-500 inline-block"></span><span class="text-slate-300">Declined</span></div>
          </div>
        </div>
        <div class="h-64 relative">
          <canvas id="overviewActivityChart"></canvas>
        </div>
      </div>

      <!-- Chart 2: Pipeline Status Doughnut -->
      <div class="glass-card rounded-2xl p-5 flex flex-col justify-between">
        <div>
          <div class="flex items-center justify-between mb-2">
            <h4 class="font-display font-bold text-sm text-white">Response Status Distribution</h4>
            <span class="text-xs font-mono text-emerald-400 font-bold" id="statusRespondedPct">29.8% Decided</span>
          </div>
          <p class="text-xs text-slate-400 mb-4">Decided outcomes vs pending pipeline volume</p>
          
          <div class="h-48 relative flex items-center justify-center">
            <canvas id="overviewStatusChart"></canvas>
            <div class="absolute text-center pointer-events-none">
              <div class="text-2xl font-mono font-bold text-white" id="donutCenterCount">2,470</div>
              <div class="text-[10px] uppercase font-mono text-slate-400">Total Sent</div>
            </div>
          </div>
        </div>

        <div class="grid grid-cols-3 gap-2 pt-3 border-t border-slate-800/80 text-center text-xs mt-2">
          <div>
            <div class="text-emerald-400 font-mono font-bold" id="donutAccepted">160</div>
            <div class="text-[10px] text-slate-400">Accepted</div>
          </div>
          <div>
            <div class="text-rose-400 font-mono font-bold" id="donutDeclined">1,050</div>
            <div class="text-[10px] text-slate-400">Declined</div>
          </div>
          <div>
            <div class="text-amber-400 font-mono font-bold" id="donutPending">1,260</div>
            <div class="text-[10px] text-slate-400">Pending</div>
          </div>
        </div>
      </div>

    </div>

    <!-- Executive Insights & AI Diagnostic Engine -->
    <div class="glass-card rounded-2xl p-5 border border-indigo-500/20 bg-slate-900/40">
      <div class="flex items-center justify-between mb-4">
        <div class="flex items-center gap-2.5">
          <div class="w-8 h-8 rounded-lg bg-indigo-500/20 text-indigo-400 flex items-center justify-center font-bold text-sm border border-indigo-500/30">
            AI
          </div>
          <div>
            <h4 class="font-display font-bold text-sm text-white">Executive Pattern Insights & Strategy Intelligence</h4>
            <p class="text-xs text-slate-400">Statistically validated observations dynamically derived from current active slice</p>
          </div>
        </div>
        <span class="text-[10px] font-mono px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-300 border border-indigo-500/30">Real-Time Inferred</span>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3.5" id="overviewInsightsGrid">
        <!-- Dynamic insights injected here by JavaScript -->
      </div>
    </div>

  </div>
"""
