def get_modal_dossier():
    return """
  <!-- Profile Intelligence Dossier Modal / Drawer -->
  <div id="profileDossierModal" class="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm hidden flex items-center justify-center p-4">
    <div class="glass-card w-full max-w-3xl rounded-2xl border border-slate-700 shadow-2xl overflow-hidden max-h-[90vh] flex flex-col bg-[#0a0f1d]">
      
      <!-- Modal Header -->
      <div class="p-5 border-b border-slate-800 flex items-center justify-between bg-slate-900/80">
        <div class="flex items-center gap-3">
          <div class="w-12 h-12 rounded-xl bg-gradient-to-tr from-emerald-500 to-cyan-500 flex items-center justify-center text-white font-bold text-lg font-mono shadow-md" id="dossierAvatar">
            JD
          </div>
          <div>
            <div class="flex items-center gap-2">
              <h3 class="text-base font-display font-bold text-white" id="dossierName">Candidate Profile</h3>
              <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold" id="dossierStatusBadge">Accepted</span>
            </div>
            <div class="text-xs text-slate-400 font-mono flex items-center gap-2 mt-0.5">
              <span id="dossierId">PID: PSH12345678</span>
              <span>•</span>
              <span id="dossierAgeLoc">28 yrs • Hyderabad</span>
            </div>
          </div>
        </div>

        <button onclick="closeDossierModal()" class="p-2 text-slate-400 hover:text-white rounded-lg hover:bg-slate-800 transition-colors text-lg font-bold">
          ✕
        </button>
      </div>

      <!-- Modal Body (Scrollable) -->
      <div class="p-6 overflow-y-auto space-y-5 text-xs text-slate-300">
        
        <!-- Astrological & Vital Compatibility Banner -->
        <div class="p-4 rounded-xl bg-gradient-to-r from-indigo-950/40 via-slate-900 to-slate-900 border border-indigo-500/30 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <div class="text-[10px] font-mono uppercase text-indigo-400 font-semibold">Astrological Alignment Score</div>
            <div class="text-xl font-mono font-bold text-white mt-0.5 flex items-center gap-2">
              <span id="dossierGunas">31.5 / 36 Gunas</span>
              <span class="text-xs font-normal text-emerald-400 font-sans" id="dossierGunaTier">(Uttama Tier)</span>
            </div>
            <div class="text-[11px] text-slate-400 mt-1">Krittika Nakshatra Compatibility with Zero Doshas</div>
          </div>

          <div class="flex items-center gap-4 text-center border-t sm:border-t-0 sm:border-l border-slate-800 pt-2 sm:pt-0 sm:pl-4 font-mono">
            <div>
              <div class="text-[10px] text-slate-400">Height</div>
              <div class="text-sm font-bold text-white" id="dossierHeight">5'6"</div>
            </div>
            <div>
              <div class="text-[10px] text-slate-400">Managed By</div>
              <div class="text-sm font-bold text-white" id="dossierManagedBy">Self</div>
            </div>
          </div>
        </div>

        <!-- Career, Education & Financials Grid -->
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div class="p-4 rounded-xl bg-slate-900 border border-slate-800 space-y-2">
            <div class="text-[11px] uppercase font-mono text-cyan-400 font-bold">Career & Professional Details</div>
            <div class="space-y-1">
              <div><span class="text-slate-400">Occupation:</span> <strong class="text-white" id="dossierOccupation">Senior Software Engineer</strong></div>
              <div><span class="text-slate-400">Category:</span> <span class="text-slate-300" id="dossierOccCategory">Software & Technology</span></div>
              <div><span class="text-slate-400">Annual Income:</span> <strong class="text-emerald-400 font-mono" id="dossierSalary">INR 15 Lakh to 20 Lakh</strong></div>
            </div>
          </div>

          <div class="p-4 rounded-xl bg-slate-900 border border-slate-800 space-y-2">
            <div class="text-[11px] uppercase font-mono text-purple-400 font-bold">Education & Background</div>
            <div class="space-y-1">
              <div><span class="text-slate-400">Education:</span> <strong class="text-white" id="dossierEducation">B.Tech Computer Science</strong></div>
              <div><span class="text-slate-400">Community:</span> <span class="text-slate-300" id="dossierCaste">Goud (Telugu)</span></div>
              <div><span class="text-slate-400">Location:</span> <span class="text-slate-300" id="dossierLocation">Hyderabad, Telangana</span></div>
            </div>
          </div>
        </div>

        <!-- Outreach High-EQ Message Sent -->
        <div class="p-4 rounded-xl bg-slate-900 border border-slate-800 space-y-2">
          <div class="flex items-center justify-between text-[11px] font-mono text-slate-400 uppercase font-bold">
            <span>Personalized High-EQ Outreach Note Dispatched</span>
            <span class="text-emerald-400 text-[10px]">Delivered</span>
          </div>
          <div class="p-3 rounded-lg bg-slate-950 border border-slate-800/80 text-xs text-slate-300 italic leading-relaxed" id="dossierMessageSnippet">
            "Came across your profile and really liked your bio and career in software engineering. Standing 6'0", I work as a Senior Data Engineer (remote) based in Hyderabad..."
          </div>
        </div>

        <!-- Milestone Timeline -->
        <div class="p-4 rounded-xl bg-slate-900 border border-slate-800 space-y-2">
          <div class="text-[11px] uppercase font-mono text-slate-400 font-bold mb-3">Engagement Milestone Timeline</div>
          <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 text-center text-xs font-mono">
            <div class="p-2 rounded bg-slate-950 border border-slate-800">
              <div class="text-[10px] text-slate-500">Invitation Sent</div>
              <div class="text-slate-200 font-bold text-[11px] mt-0.5" id="dossierSentDate">2026-10-28</div>
            </div>
            <div class="p-2 rounded bg-slate-950 border border-slate-800">
              <div class="text-[10px] text-slate-500">Response Status</div>
              <div class="text-emerald-400 font-bold text-[11px] mt-0.5" id="dossierRespStatus">Accepted</div>
            </div>
            <div class="p-2 rounded bg-slate-950 border border-slate-800">
              <div class="text-[10px] text-slate-500">Response Latency</div>
              <div class="text-cyan-400 font-bold text-[11px] mt-0.5" id="dossierLatency">1.8 Days</div>
            </div>
            <div class="p-2 rounded bg-slate-950 border border-slate-800">
              <div class="text-[10px] text-slate-500">Current Stage</div>
              <div class="text-indigo-400 font-bold text-[11px] mt-0.5" id="dossierStage">Meaningful Chat</div>
            </div>
          </div>
        </div>

      </div>

      <!-- Modal Footer -->
      <div class="p-4 border-t border-slate-800 bg-slate-900/90 flex flex-wrap items-center justify-between gap-3">
        <div class="text-[11px] text-slate-400 font-mono">
          Confidential Partner Intelligence Record
        </div>
        <div class="flex items-center gap-2">
          <button onclick="copyWhatsAppIntro()" class="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700 flex items-center gap-1.5 transition-colors">
            <span>Copy Outreach Note</span>
          </button>
          <a id="dossierExternalLink" href="#" target="_blank" class="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-medium flex items-center gap-1.5 transition-colors shadow-sm">
            <span>View on Shaadi.com ↗</span>
          </a>
        </div>
      </div>

    </div>
  </div>
"""
