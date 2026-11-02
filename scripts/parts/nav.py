def get_nav():
    return """
  <!-- Main Executive Navigation Tabs -->
  <nav class="bg-[#060a16] border-b border-slate-800/80 px-4 lg:px-8 py-2 overflow-x-auto scrollbar-none sticky top-[138px] z-20 backdrop-blur-md">
    <div class="max-w-7xl mx-auto flex items-center space-x-1 min-w-max">
      <button onclick="switchTab('overview')" id="navBtn-overview" class="nav-tab active px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
        <span>📊</span>
        <span>Executive Overview</span>
      </button>
      <button onclick="switchTab('bi_studio')" id="navBtn-bi_studio" class="nav-tab px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 text-cyan-400 hover:text-white hover:bg-slate-800/60 border border-cyan-500/20 bg-cyan-500/10">
        <span>🧭</span>
        <span>Enterprise BI Studio (Qlik)</span>
      </button>
      <button onclick="switchTab('funnel')" id="navBtn-funnel" class="nav-tab px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 text-slate-400 hover:text-white hover:bg-slate-800/60">
        <span>🌪️</span>
        <span>Invitation Funnel</span>
      </button>
      <button onclick="switchTab('intelligence')" id="navBtn-intelligence" class="nav-tab px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 text-slate-400 hover:text-white hover:bg-slate-800/60">
        <span>🎯</span>
        <span>Acceptance & Rejection</span>
      </button>
      <button onclick="switchTab('demographics')" id="navBtn-demographics" class="nav-tab px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 text-slate-400 hover:text-white hover:bg-slate-800/60">
        <span>👥</span>
        <span>Age & Community</span>
      </button>
      <button onclick="switchTab('geography')" id="navBtn-geography" class="nav-tab px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 text-slate-400 hover:text-white hover:bg-slate-800/60">
        <span>🗺️</span>
        <span>Geography & Location</span>
      </button>
      <button onclick="switchTab('profession_income')" id="navBtn-profession_income" class="nav-tab px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 text-slate-400 hover:text-white hover:bg-slate-800/60">
        <span>💼</span>
        <span>Profession & Income</span>
      </button>
      <button onclick="switchTab('education')" id="navBtn-education" class="nav-tab px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 text-slate-400 hover:text-white hover:bg-slate-800/60">
        <span>🎓</span>
        <span>Education Analytics</span>
      </button>
      <button onclick="switchTab('conversations')" id="navBtn-conversations" class="nav-tab px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 text-slate-400 hover:text-white hover:bg-slate-800/60">
        <span>💬</span>
        <span>Conversations & WhatsApp</span>
      </button>
      <button onclick="switchTab('time_trends')" id="navBtn-time_trends" class="nav-tab px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 text-slate-400 hover:text-white hover:bg-slate-800/60">
        <span>📈</span>
        <span>Time-Based Trends</span>
      </button>
      <button onclick="switchTab('profile_explorer')" id="navBtn-profile_explorer" class="nav-tab px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 text-slate-400 hover:text-white hover:bg-slate-800/60">
        <span>🔍</span>
        <span>Profile Explorer</span>
      </button>
      <button onclick="switchTab('probability_matrix')" id="navBtn-probability_matrix" class="nav-tab px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 text-slate-400 hover:text-white hover:bg-slate-800/60">
        <span>🎲</span>
        <span>Probability Matrix</span>
      </button>
      <button onclick="switchTab('executive_summary')" id="navBtn-executive_summary" class="nav-tab px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 text-slate-400 hover:text-white hover:bg-slate-800/60">
        <span>💡</span>
        <span>Strategy & Executive Summary</span>
      </button>
      <button onclick="switchTab('data_model')" id="navBtn-data_model" class="nav-tab px-3.5 py-2 text-xs font-semibold rounded-lg transition-all flex items-center gap-2 text-slate-400 hover:text-white hover:bg-slate-800/60">
        <span>⚙️</span>
        <span>Data Model & Settings</span>
      </button>
    </div>
  </nav>
"""
