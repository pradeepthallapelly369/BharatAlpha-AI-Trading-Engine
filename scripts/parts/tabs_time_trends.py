def get_tab_time_trends():
    return """
  <!-- Tab 9: Time-Based Trends -->
  <div id="tabContent-time_trends" class="tab-pane hidden space-y-6">
    
    <!-- Top Trend Summary Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <div class="glass-card p-4 rounded-xl border-l-4 border-emerald-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Best Performing Day</div>
        <div class="text-xl font-display font-bold text-white mt-1">Sunday Evening</div>
        <div class="text-xs text-emerald-400 font-mono mt-0.5">11.2% Acceptance Rate</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-cyan-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Peak Activity Time</div>
        <div class="text-xl font-display font-bold text-white mt-1">7:30 PM – 9:30 PM</div>
        <div class="text-xs text-cyan-400 font-mono mt-0.5">3.2x Higher Open Velocity</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-indigo-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">7-Day Rolling Acceptance</div>
        <div class="text-xl font-display font-bold text-white mt-1">8.1% (Trending Up)</div>
        <div class="text-xs text-indigo-400 font-mono mt-0.5">↑ +1.4% vs Previous Cycle</div>
      </div>
      <div class="glass-card p-4 rounded-xl border-l-4 border-purple-500">
        <div class="text-xs text-slate-400 font-medium uppercase font-mono">Average Decision Window</div>
        <div class="text-xl font-display font-bold text-white mt-1">58.4 Hours</div>
        <div class="text-xs text-purple-400 font-mono mt-0.5">Median: 36.0 Hours</div>
      </div>
    </div>

    <!-- Daily Time-Series Spline Chart -->
    <div class="glass-card rounded-2xl p-5">
      <div class="flex items-center justify-between mb-4">
        <div>
          <h4 class="font-display font-bold text-sm text-white">Comprehensive Timeline: Sent vs Accepted vs Declined</h4>
          <p class="text-xs text-slate-400">Day-by-day progression across recent outreach batches</p>
        </div>
        <div class="flex items-center gap-3 text-xs font-mono">
          <div class="flex items-center gap-1.5"><span class="w-3 h-3 rounded bg-blue-500 inline-block"></span><span class="text-slate-300">Sent Volume</span></div>
          <div class="flex items-center gap-1.5"><span class="w-3 h-3 rounded bg-emerald-500 inline-block"></span><span class="text-slate-300">Acceptances</span></div>
          <div class="flex items-center gap-1.5"><span class="w-3 h-3 rounded bg-rose-500 inline-block"></span><span class="text-slate-300">Declines</span></div>
        </div>
      </div>
      <div class="h-72 relative">
        <canvas id="timeSeriesTimelineChart"></canvas>
      </div>
    </div>

    <!-- Day of Week & Performance Scorecard Row -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      
      <!-- Chart: Day of Week Performance -->
      <div class="glass-card rounded-2xl p-5">
        <h4 class="font-display font-bold text-sm text-white mb-1">Day of Week Response Velocity (%)</h4>
        <p class="text-xs text-slate-400 mb-4">Acceptance and response rate variation across days of the week</p>
        <div class="h-64 relative">
          <canvas id="timeDayOfWeekChart"></canvas>
        </div>
      </div>

      <!-- MoM & Period Comparison Scorecard -->
      <div class="glass-card rounded-2xl p-5 flex flex-col justify-between">
        <div>
          <h4 class="font-display font-bold text-sm text-white mb-1">Period-over-Period Performance Scorecard</h4>
          <p class="text-xs text-slate-400 mb-4">Comparative analysis of weekly and monthly partner search progress</p>
          
          <div class="space-y-3 font-mono text-xs">
            <div class="flex items-center justify-between p-3 rounded-xl bg-slate-900 border border-slate-800">
              <div>
                <div class="font-semibold text-white">Weekly Volume Delivered</div>
                <div class="text-[10px] text-slate-400">Current vs Prior Week</div>
              </div>
              <div class="text-right">
                <div class="text-emerald-400 font-bold">+8.2% ↑</div>
                <div class="text-[10px] text-slate-400">1,270 vs 1,174</div>
              </div>
            </div>

            <div class="flex items-center justify-between p-3 rounded-xl bg-slate-900 border border-slate-800">
              <div>
                <div class="font-semibold text-white">Acceptance Rate Trajectory</div>
                <div class="text-[10px] text-slate-400">Decided Pool Conversion</div>
              </div>
              <div class="text-right">
                <div class="text-emerald-400 font-bold">+1.8% ↑</div>
                <div class="text-[10px] text-slate-400">7.94% vs 6.14%</div>
              </div>
            </div>

            <div class="flex items-center justify-between p-3 rounded-xl bg-slate-900 border border-slate-800">
              <div>
                <div class="font-semibold text-white">Average Response Speed</div>
                <div class="text-[10px] text-slate-400">Turnaround Duration</div>
              </div>
              <div class="text-right">
                <div class="text-cyan-400 font-bold">-0.6 Days ↓ (Faster)</div>
                <div class="text-[10px] text-slate-400">2.4d vs 3.0d</div>
              </div>
            </div>

            <div class="flex items-center justify-between p-3 rounded-xl bg-slate-900 border border-slate-800">
              <div>
                <div class="font-semibold text-white">Meaningful Conversation Yield</div>
                <div class="text-[10px] text-slate-400">Conversion to Direct Dialogue</div>
              </div>
              <div class="text-right">
                <div class="text-indigo-400 font-bold">+22.5% ↑</div>
                <div class="text-[10px] text-slate-400">14 Profiles</div>
              </div>
            </div>
          </div>
        </div>

        <div class="text-[11px] text-slate-400 pt-3 border-t border-slate-800 mt-3">
          Optimal search velocity achieved through daily batch throttling and personalized High-EQ messaging notes.
        </div>
      </div>

    </div>

  </div>
"""
