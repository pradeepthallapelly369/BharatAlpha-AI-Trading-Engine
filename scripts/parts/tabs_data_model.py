def get_tab_data_model():
    return """
  <!-- Tab 13: Data Model & Architecture Settings -->
  <div id="tabContent-data_model" class="tab-pane hidden space-y-6">
    
    <!-- Top Dimensional Model Overview -->
    <div class="glass-card rounded-2xl p-5 border-cyan-500/30 bg-gradient-to-r from-cyan-950/20 via-slate-900/60 to-slate-900">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div class="flex items-center gap-2 mb-1">
            <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-cyan-500/20 text-cyan-400 border border-cyan-500/30 uppercase">Star Schema Architecture</span>
            <span class="text-xs text-slate-400 font-mono">Enterprise Dimensional Data Pipeline</span>
          </div>
          <h3 class="text-lg font-display font-bold text-white">Matrimonial Decision Lakehouse Data Model</h3>
          <p class="text-xs text-slate-300 max-w-2xl mt-1 leading-relaxed">
            Standardized Kimball dimensional model underpinning all dashboard calculations. Central transaction fact table joined to 7 normalized dimension tables with strict primary key constraints.
          </p>
        </div>

        <div class="text-right text-xs font-mono">
          <div class="text-emerald-400 font-bold">Data Quality Index: 99.4%</div>
          <div class="text-slate-400">2,470 Unique Profile IDs</div>
        </div>
      </div>
    </div>

    <!-- Star Schema Visual Architecture Grid -->
    <div class="glass-card rounded-2xl p-6">
      <h4 class="font-display font-bold text-sm text-white mb-4 text-center">Star Schema Conceptual Entity Relationship</h4>
      
      <div class="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-4 gap-4 items-center">
        
        <!-- Dim_Profile -->
        <div class="bg-slate-900 border border-slate-800 rounded-xl p-3.5 space-y-1.5 shadow-sm">
          <div class="font-mono font-bold text-xs text-cyan-400 flex items-center justify-between">
            <span>Dim_Profile</span>
            <span class="text-[10px] text-slate-500">DIM</span>
          </div>
          <div class="text-[11px] text-slate-300 space-y-0.5 font-mono">
            <div class="text-emerald-400 font-bold">• Profile_ID (PK)</div>
            <div>• Full_Name</div>
            <div>• Age & Age_Group</div>
            <div>• Gender</div>
            <div>• Mother_Tongue</div>
            <div>• Profile_URL</div>
          </div>
        </div>

        <!-- Dim_Location -->
        <div class="bg-slate-900 border border-slate-800 rounded-xl p-3.5 space-y-1.5 shadow-sm">
          <div class="font-mono font-bold text-xs text-cyan-400 flex items-center justify-between">
            <span>Dim_Location</span>
            <span class="text-[10px] text-slate-500">DIM</span>
          </div>
          <div class="text-[11px] text-slate-300 space-y-0.5 font-mono">
            <div class="text-emerald-400 font-bold">• Location_ID (PK)</div>
            <div>• City</div>
            <div>• State</div>
            <div>• Country</div>
            <div>• Region_Group</div>
            <div>• Urban_Tier (Metro/T2)</div>
          </div>
        </div>

        <!-- Dim_Career -->
        <div class="bg-slate-900 border border-slate-800 rounded-xl p-3.5 space-y-1.5 shadow-sm">
          <div class="font-mono font-bold text-xs text-cyan-400 flex items-center justify-between">
            <span>Dim_Career</span>
            <span class="text-[10px] text-slate-500">DIM</span>
          </div>
          <div class="text-[11px] text-slate-300 space-y-0.5 font-mono">
            <div class="text-emerald-400 font-bold">• Career_ID (PK)</div>
            <div>• Occupation</div>
            <div>• Occupation_Category</div>
            <div>• Education</div>
            <div>• Education_Category</div>
            <div>• Annual_Salary & Tier</div>
          </div>
        </div>

        <!-- Dim_Astrology -->
        <div class="bg-slate-900 border border-slate-800 rounded-xl p-3.5 space-y-1.5 shadow-sm">
          <div class="font-mono font-bold text-xs text-cyan-400 flex items-center justify-between">
            <span>Dim_Astrology</span>
            <span class="text-[10px] text-slate-500">DIM</span>
          </div>
          <div class="text-[11px] text-slate-300 space-y-0.5 font-mono">
            <div class="text-emerald-400 font-bold">• Astro_ID (PK)</div>
            <div>• Kundali_Score (Gunas)</div>
            <div>• Gunas_Tier (Uttama)</div>
            <div>• Nakshatra & Raashi</div>
            <div>• Dosha_Status</div>
          </div>
        </div>

      </div>

      <!-- Center Hub: Fact_Outreach -->
      <div class="my-4 p-5 rounded-2xl bg-gradient-to-r from-emerald-950/40 via-slate-900 to-emerald-950/40 border-2 border-emerald-500/40 max-w-2xl mx-auto shadow-xl text-center">
        <div class="font-mono font-bold text-sm text-emerald-400 flex items-center justify-center gap-2 mb-2">
          <span>⚡ FACT_OUTREACH (Central Transaction Grain)</span>
          <span class="px-2 py-0.5 text-[10px] rounded bg-emerald-500/20 text-emerald-300">2,470 Rows</span>
        </div>
        <div class="grid grid-cols-2 sm:grid-cols-3 gap-2 text-[11px] font-mono text-slate-300 text-left pt-2 border-t border-slate-800">
          <div>• <span class="text-emerald-400 font-bold">Invitation_ID (PK)</span></div>
          <div>• Profile_ID (FK)</div>
          <div>• Sent_Timestamp</div>
          <div>• Response_Date</div>
          <div>• Response_Time_Days</div>
          <div>• Delivery_Status</div>
          <div>• Response_Status</div>
          <div>• Channel (Shaadi/WA)</div>
          <div>• Conversation_Stage</div>
        </div>
      </div>

      <!-- Bottom Dimension Tables -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <!-- Dim_Demographics -->
        <div class="bg-slate-900 border border-slate-800 rounded-xl p-3.5 space-y-1.5">
          <div class="font-mono font-bold text-xs text-cyan-400 flex items-center justify-between">
            <span>Dim_Demographics</span>
            <span class="text-[10px] text-slate-500">DIM</span>
          </div>
          <div class="text-[11px] text-slate-300 space-y-0.5 font-mono">
            <div class="text-emerald-400 font-bold">• Demographic_ID (PK)</div>
            <div>• Caste & Sub_Caste</div>
            <div>• Community_Endogamy_Tag</div>
            <div>• Religion & Gotra</div>
          </div>
        </div>

        <!-- Dim_Engagement -->
        <div class="bg-slate-900 border border-slate-800 rounded-xl p-3.5 space-y-1.5">
          <div class="font-mono font-bold text-xs text-cyan-400 flex items-center justify-between">
            <span>Dim_Engagement</span>
            <span class="text-[10px] text-slate-500">DIM</span>
          </div>
          <div class="text-[11px] text-slate-300 space-y-0.5 font-mono">
            <div class="text-emerald-400 font-bold">• Engagement_ID (PK)</div>
            <div>• Messages_Exchanged</div>
            <div>• WhatsApp_Contact_Status</div>
            <div>• Last_Online_Activity</div>
          </div>
        </div>

        <!-- Dim_Date -->
        <div class="bg-slate-900 border border-slate-800 rounded-xl p-3.5 space-y-1.5">
          <div class="font-mono font-bold text-xs text-cyan-400 flex items-center justify-between">
            <span>Dim_Date</span>
            <span class="text-[10px] text-slate-500">DIM</span>
          </div>
          <div class="text-[11px] text-slate-300 space-y-0.5 font-mono">
            <div class="text-emerald-400 font-bold">• Date_Key (PK)</div>
            <div>• Calendar_Date (YYYY-MM-DD)</div>
            <div>• Day_Of_Week</div>
            <div>• Month & Quarter</div>
          </div>
        </div>
      </div>

    </div>

    <!-- Live Custom File Upload Section -->
    <div class="glass-card rounded-2xl p-5 border border-indigo-500/30">
      <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-4">
        <div>
          <h4 class="font-display font-bold text-base text-white flex items-center gap-2">
            <span>Custom File Ingestion (Live Excel / CSV Parser)</span>
            <span class="px-2 py-0.5 text-[10px] font-mono rounded bg-indigo-500/20 text-indigo-300">Client-Side Engine</span>
          </h4>
          <p class="text-xs text-slate-400">Upload your own Shaadi.com export tracker (.xlsx or .csv) to immediately recompute all KPIs and charts in real-time.</p>
        </div>
      </div>

      <!-- Drag & Drop Area -->
      <div id="dropZone" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event)" ondrop="handleFileDrop(event)" class="border-2 border-dashed border-slate-700 hover:border-emerald-500/60 rounded-xl p-8 text-center transition-colors cursor-pointer bg-slate-900/50">
        <input type="file" id="customFileInput" accept=".csv,.xlsx,.xls" onchange="handleFileSelect(event)" class="hidden">
        <div onclick="document.getElementById('customFileInput').click()" class="space-y-2">
          <div class="w-12 h-12 mx-auto rounded-full bg-slate-800 flex items-center justify-center text-emerald-400 text-xl">
            📁
          </div>
          <div class="text-sm font-semibold text-white">Click to select file or drag & drop here</div>
          <div class="text-xs text-slate-400">Supports Shaadi_Outreach_Master_Tracker.xlsx or any UTF-8 CSV with Profile_ID, Age, Caste, Status</div>
        </div>
      </div>
      
      <div id="uploadStatusMessage" class="mt-3 text-xs font-mono text-center hidden"></div>
    </div>

  </div>
"""
