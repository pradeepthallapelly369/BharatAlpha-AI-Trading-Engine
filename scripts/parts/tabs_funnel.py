def get_tab_funnel():
    return """
  <!-- Tab 2: Invitation Funnel Analytics -->
  <div id="tabContent-funnel" class="tab-pane hidden space-y-6">
    
    <div class="glass-card rounded-2xl p-5">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-3 mb-6">
        <div>
          <h3 class="text-lg font-display font-bold text-white flex items-center gap-2">
            <span>Interactive Matrimonial Conversion Funnel</span>
            <span class="px-2 py-0.5 text-[10px] font-mono rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">6-Stage Architecture</span>
          </h3>
          <p class="text-xs text-slate-400">Tracking candidate progression from initial beacon scanning to direct family introductory meetings.</p>
        </div>
        <div class="flex items-center gap-2 text-xs font-mono text-slate-300 bg-slate-900 px-3 py-1.5 rounded-lg border border-slate-800">
          <span>Overall End-to-End Conversion:</span>
          <span class="font-bold text-emerald-400">0.28%</span>
          <span class="text-slate-400">(1 in 358 viewed)</span>
        </div>
      </div>

      <!-- 6 Funnel Steps Cards Grid -->
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-6 gap-3 mb-6" id="funnelStepsGrid">
        <!-- Dynamic funnel cards rendered by JS -->
      </div>

      <!-- Funnel Chart + Bottleneck Diagnostic Row -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6 pt-4 border-t border-slate-800/80">
        
        <!-- Left: Funnel Chart -->
        <div class="lg:col-span-2">
          <h4 class="text-sm font-display font-bold text-slate-200 mb-3 flex items-center justify-between">
            <span>Conversion Volume & Stage Drop-off Velocity</span>
            <span class="text-xs text-slate-400 font-mono">Logarithmic Scale View</span>
          </h4>
          <div class="h-72 relative">
            <canvas id="funnelBarChart"></canvas>
          </div>
        </div>

        <!-- Right: Bottleneck Diagnostic & Tactical Levers -->
        <div class="space-y-4">
          <div class="bg-rose-500/10 border border-rose-500/30 rounded-xl p-4">
            <div class="flex items-center gap-2 text-rose-400 font-display font-bold text-sm mb-2">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/></svg>
              <span>Primary Conversion Bottleneck</span>
            </div>
            <p class="text-xs text-slate-300 leading-relaxed">
              <strong class="text-white font-semibold">Stage 2 → Stage 3 (Invitation to Acceptance):</strong> 
              93.52% drop-off rate. Out of 2,470 delivered invitations, 160 transitioned into positive acceptances. 
            </p>
            <div class="mt-3 pt-2 border-t border-rose-500/20 text-[11px] text-slate-300 space-y-1 font-mono">
              <div>• Decision Latency: 2.4 Days average</div>
              <div>• Unanswered / Pending Rate: 51.01%</div>
              <div>• Decline Rate: 42.51% (86.78% of decided)</div>
            </div>
          </div>

          <div class="bg-slate-900/90 border border-slate-800 rounded-xl p-4">
            <h5 class="text-xs font-display font-bold text-white mb-2 flex items-center gap-1.5">
              <span class="text-emerald-400">✓</span>
              <span>Tactical Optimization Levers</span>
            </h5>
            <ul class="text-xs text-slate-300 space-y-2">
              <li class="flex items-start gap-1.5">
                <span class="text-emerald-400 text-xs font-bold">1.</span>
                <span><strong>Active Presence Filtering:</strong> Restrict outreach strictly to profiles active in the last 24–48 hours to eliminate dormant accounts.</span>
              </li>
              <li class="flex items-start gap-1.5">
                <span class="text-emerald-400 text-xs font-bold">2.</span>
                <span><strong>WhatsApp CRM Follow-up:</strong> Dispatches via WhatsApp show 3.8x faster response times than platform-only inboxes.</span>
              </li>
              <li class="flex items-start gap-1.5">
                <span class="text-emerald-400 text-xs font-bold">3.</span>
                <span><strong>Peak Timing Window:</strong> Transmit batches during 7:30 PM – 9:30 PM IST when female candidates and families review daily notifications.</span>
              </li>
            </ul>
          </div>
        </div>

      </div>

    </div>

  </div>
"""
