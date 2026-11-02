def get_tab_conversations():
    return """
  <!-- Tab 8: Conversation & Engagement Analytics -->
  <div id="tabContent-conversations" class="tab-pane hidden space-y-6">
    
    <!-- Top Engagement Health KPIs -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <div class="glass-card p-4 rounded-xl border-l-4 border-emerald-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Active 2-Way Dialogues</div>
        <div class="text-xl font-display font-bold text-white mt-1" id="convActiveCount">30 Profiles</div>
        <div class="text-xs text-emerald-400 font-mono mt-0.5">39.0% Retention Rate</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-cyan-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Meaningful Conversations</div>
        <div class="text-xl font-display font-bold text-white mt-1" id="convMeaningfulCount">14 Profiles</div>
        <div class="text-xs text-cyan-400 font-mono mt-0.5">Horoscopes & Biodatas Exchanged</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-indigo-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Family Introductory Meets</div>
        <div class="text-xl font-display font-bold text-white mt-1" id="convMutualCount">6 Profiles</div>
        <div class="text-xs text-indigo-400 font-mono mt-0.5">High-Conviction Bilateral Alignment</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-teal-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Avg Messages Exchanged</div>
        <div class="text-xl font-display font-bold text-white mt-1">8.4 Messages</div>
        <div class="text-xs text-teal-400 font-mono mt-0.5">Avg 18.2h First Reply Latency</div>
      </div>
    </div>

    <!-- Charts Row: Conversation Funnel + Channel Velocity -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      
      <!-- Chart: Conversation Progression Funnel -->
      <div class="glass-card rounded-2xl p-5">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h4 class="font-display font-bold text-sm text-white">Post-Acceptance Conversation Funnel</h4>
            <p class="text-xs text-slate-400">Progression from initial hello to family telephonic connects</p>
          </div>
          <span class="text-xs font-mono text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">Engagement</span>
        </div>
        <div class="h-64 relative">
          <canvas id="conversationFunnelChart"></canvas>
        </div>
      </div>

      <!-- Chart: Channel Comparison (Shaadi Portal vs WhatsApp CRM) -->
      <div class="glass-card rounded-2xl p-5">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h4 class="font-display font-bold text-sm text-white">Channel Comparison: Portal Chat vs WhatsApp CRM</h4>
            <p class="text-xs text-slate-400">Response latency and message depth across platforms</p>
          </div>
          <span class="text-xs font-mono text-cyan-400 bg-cyan-500/10 px-2 py-0.5 rounded border border-cyan-500/20">Dual-Channel</span>
        </div>
        <div class="h-64 relative">
          <canvas id="conversationChannelChart"></canvas>
        </div>
      </div>

    </div>

    <!-- Active Conversation Engagement Leaderboard Table -->
    <div class="glass-card rounded-2xl p-5">
      <div class="flex items-center justify-between mb-4">
        <div>
          <h4 class="font-display font-bold text-sm text-white flex items-center gap-2">
            <span>Active Conversation Leaderboard & CRM Follow-up Queue</span>
            <span class="px-2 py-0.5 rounded-full text-[10px] bg-emerald-500/20 text-emerald-400 font-mono font-bold">Live Synced</span>
          </h4>
          <p class="text-xs text-slate-400">Candidate profiles currently in active 2-way dialogue across Shaadi and WhatsApp</p>
        </div>
        <button onclick="exportConversationsCSV()" class="px-2.5 py-1 text-xs font-mono rounded bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700">Export CRM CSV</button>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-xs text-left border-collapse" id="conversationsLeaderboardTable">
          <thead>
            <tr class="border-b border-slate-800 text-slate-400 font-mono text-[10px] uppercase">
              <th class="py-2.5 px-3">Candidate Name / ID</th>
              <th class="py-2.5 px-3">Age / Caste</th>
              <th class="py-2.5 px-3">Location</th>
              <th class="py-2.5 px-3">Profession</th>
              <th class="py-2.5 px-3">Gunas</th>
              <th class="py-2.5 px-3">Engagement Stage</th>
              <th class="py-2.5 px-3">Messages</th>
              <th class="py-2.5 px-3">Last Activity</th>
              <th class="py-2.5 px-3">Action</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-800/60 font-sans">
            <!-- Rendered dynamically by JS -->
          </tbody>
        </table>
      </div>
    </div>

  </div>
"""
