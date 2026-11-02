import json
import os

WORKSPACE_DIR = "/home/upc/every_thing_claude"
PHONE_DIR_PATH = os.path.join(WORKSPACE_DIR, "src/apps/shaadi-profile-toolkit/data/shaadi_phone_directory.json")
WHATSAPP_DISPATCH_PATH = os.path.join(WORKSPACE_DIR, "src/apps/shaadi-profile-toolkit/data/whatsapp_dispatched.json")
AUTO_REPLIES_PATH = os.path.join(WORKSPACE_DIR, "src/apps/shaadi-profile-toolkit/data/shaadi_auto_replies.json")

def load_data():
    phone_dir = {}
    if os.path.exists(PHONE_DIR_PATH):
        with open(PHONE_DIR_PATH, "r", encoding="utf-8") as f:
            phone_dir = json.load(f)
            
    whatsapp_dispatched = {}
    if os.path.exists(WHATSAPP_DISPATCH_PATH):
        with open(WHATSAPP_DISPATCH_PATH, "r", encoding="utf-8") as f:
            whatsapp_dispatched = json.load(f)

    auto_replies = {}
    if os.path.exists(AUTO_REPLIES_PATH):
        with open(AUTO_REPLIES_PATH, "r", encoding="utf-8") as f:
            auto_replies = json.load(f)

    return phone_dir, whatsapp_dispatched, auto_replies

def generate_portal_html(phone_dir, whatsapp_dispatched, auto_replies):
    phone_dir_json = json.dumps(phone_dir)
    dispatched_count = len(whatsapp_dispatched)
    phone_count = len(phone_dir)

    template = """<!DOCTYPE html>
<html lang="en" class="h-full bg-[#070b14]">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>💍 Shaadi Suite Pro • Unified Command Portal</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    window.tailwind = window.tailwind || {};
    tailwind.config = {
      darkMode: 'class',
      theme: {
        extend: {
          fontFamily: {
            sans: ['Inter', 'sans-serif'],
            display: ['"Plus Jakarta Sans"', 'sans-serif'],
            mono: ['"JetBrains Mono"', 'monospace'],
          },
          colors: {
            brand: {
              500: '#f43f5e',
              600: '#e11d48',
            },
            surface: {
              900: '#070b14',
              800: '#0c1220',
              700: '#131b2e',
              600: '#1e293b',
            }
          }
        }
      }
    }
  </script>
  <script>
    function sanitizeEmbeddedIframe(frame) {
      try {
        const doc = frame.contentDocument || frame.contentWindow.document;
        if (!doc) return;
        const styleId = 'portal-sanitizer';
        if (!doc.getElementById(styleId)) {
          const style = doc.createElement('style');
          style.id = styleId;
          style.textContent = '.nav-tabs, .standalone-nav-bar, div.flex.flex-wrap.items-center.gap-3.mb-6.bg-slate-900\\/60, header > div.flex.flex-wrap.items-center.justify-between.gap-4.p-4.rounded-2xl.glass-card { display: none !important; } body { padding-top: 14px !important; }';
          doc.head.appendChild(style);
        }
      } catch (e) {
        // Silently ignore cross-origin or file:// restrictions
      }
    }
  </script>
  <style>
    body {
      font-family: 'Inter', sans-serif;
      overflow: hidden;
      color-scheme: dark;
    }
    .custom-scrollbar::-webkit-scrollbar {
      width: 6px;
      height: 6px;
    }
    .custom-scrollbar::-webkit-scrollbar-track {
      background: rgba(15, 23, 42, 0.6);
    }
    .custom-scrollbar::-webkit-scrollbar-thumb {
      background: rgba(100, 116, 139, 0.4);
      border-radius: 9999px;
    }
    .custom-scrollbar::-webkit-scrollbar-thumb:hover {
      background: rgba(148, 163, 184, 0.6);
    }
    .glass-panel {
      background: rgba(12, 18, 32, 0.92);
      backdrop-filter: blur(20px);
      border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }
    .tab-btn {
      position: relative;
      transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .tab-btn.active {
      background: rgba(244, 63, 94, 0.12);
      color: #fda4af;
      border-color: rgba(244, 63, 94, 0.4);
    }
    .tab-btn.active::after {
      content: '';
      position: absolute;
      bottom: -1px;
      left: 12px;
      right: 12px;
      height: 2px;
      background: linear-gradient(90deg, #f43f5e, #fb7185);
      border-radius: 9999px;
      box-shadow: 0 0 12px rgba(244, 63, 94, 0.8);
    }
    .frame-container {
      position: relative;
      width: 100%;
      height: 100%;
      background: #070b14;
    }
    .tab-frame {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      border: none;
      display: none;
      background: #070b14;
    }
    .tab-frame.active {
      display: block;
    }
    @keyframes pulse-dot {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.5; transform: scale(0.85); }
    }
    .live-dot {
      animation: pulse-dot 2s infinite ease-in-out;
    }
  </style>
</head>
<body class="h-full flex flex-col bg-[#070b14] text-slate-100 select-none">

  <!-- TOP APP HEADER -->
  <header class="glass-panel z-40 px-4 py-2 flex items-center justify-between border-b border-white/10 shrink-0">
    <div class="flex items-center gap-3">
      <div class="relative w-8 h-8 rounded-xl bg-gradient-to-tr from-rose-600 via-pink-600 to-amber-500 flex items-center justify-center shadow-lg shadow-rose-950/50">
        <span class="text-base">💍</span>
        <span class="absolute -top-0.5 -right-0.5 w-2.5 h-2.5 bg-emerald-400 rounded-full border-2 border-[#070b14] live-dot"></span>
      </div>
      <div>
        <div class="flex items-center gap-2">
          <h1 class="text-xs font-bold tracking-tight font-display text-white">SHAADI SUITE PRO</h1>
          <span class="text-[10px] px-1.5 py-0.2 rounded-full bg-rose-500/20 text-rose-300 font-semibold border border-rose-500/30">UNIFIED COMMAND</span>
          <span class="text-[10px] px-1.5 py-0.2 rounded-full bg-indigo-500/20 text-indigo-300 font-semibold border border-indigo-500/30">DATA ENG ECOSYSTEM</span>
        </div>
        <p class="text-[10px] text-slate-400">Autonomous Inbound CRM • Astrological Curation • WhatsApp Gateway</p>
      </div>
    </div>

    <!-- GLOBAL SEARCH (Phone / Name / Profile ID) -->
    <div class="relative flex-1 max-w-md mx-4">
      <div class="relative">
        <span class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
        </span>
        <input 
          id="globalSearchInput" 
          type="text" 
          placeholder="Global Search: Phone (9963128065), Name (Anusha), or ID (wSH73281934)..." 
          class="w-full bg-[#131b2e]/90 text-xs text-white pl-8 pr-14 py-1.5 rounded-lg border border-white/10 focus:outline-none focus:border-rose-500/60 focus:ring-1 focus:ring-rose-500/50 transition placeholder-slate-500"
          autocomplete="off"
        >
        <span class="absolute inset-y-0 right-0 pr-2 flex items-center pointer-events-none">
          <kbd class="text-[9px] bg-slate-800 text-slate-400 px-1 py-0.5 rounded border border-white/5 font-mono">Ctrl+K</kbd>
        </span>
      </div>

      <!-- SEARCH POPUP RESULTS -->
      <div id="searchDropdown" class="hidden absolute top-full left-0 right-0 mt-2 bg-[#0c1220] border border-white/15 rounded-xl shadow-2xl p-2 z-50 max-h-96 overflow-y-auto custom-scrollbar">
        <div id="searchResultsList" class="space-y-1"></div>
      </div>
    </div>

    <!-- QUICK ACTIONS & SYSTEM TELEMETRY -->
    <div class="flex items-center gap-2.5">
      <!-- WhatsApp Directory Trigger -->
      <button onclick="openWhatsAppModal()" class="flex items-center gap-1.5 text-xs px-2.5 py-1.5 rounded-lg bg-emerald-500/20 text-emerald-300 font-semibold border border-emerald-500/40 hover:bg-emerald-500/30 transition shadow-sm">
        <svg class="w-3.5 h-3.5" fill="currentColor" viewBox="0 0 24 24"><path d="M12.031 6.172c-3.181 0-5.767 2.586-5.768 5.766-.001 1.298.38 2.27 1.019 3.287l-.582 2.128 2.182-.573c.978.58 1.911.928 3.145.929 3.178 0 5.767-2.587 5.768-5.766.001-3.187-2.575-5.77-5.764-5.771zm3.392 8.244c-.144.405-.837.774-1.17.824-.312.045-.694.07-2.02-.477-1.425-.588-2.348-2.035-2.42-2.129-.071-.095-.572-.76-.572-1.448s.362-1.026.49-1.168c.128-.142.28-.178.373-.178.093 0 .187.001.268.006.086.005.201-.033.315.241.118.283.402.978.438 1.05.036.071.06.155.012.25-.048.095-.072.155-.143.238-.071.083-.15.185-.214.249-.071.072-.146.15-.063.292.083.143.37 1.611 1.625 2.169.162.072.298.115.4.148.163.052.311.045.428.028.131-.02.402-.164.458-.323.057-.159.057-.295.04-.323-.016-.029-.07-.058-.152-.099z"/></svg>
        <span>WhatsApp CRM</span>
        <span class="px-1.5 py-0.2 rounded-full text-[10px] bg-emerald-500 text-black font-bold">__PHONE_COUNT__</span>
      </button>

      <!-- Telemetry Pills -->
      <div class="hidden xl:flex items-center gap-1.5 pl-2 border-l border-white/10 text-[10px] text-slate-300">
        <span class="flex items-center gap-1 px-2 py-0.5 rounded bg-[#131b2e] border border-white/5" title="Background Auto Reply Daemon Active">
          <span class="w-1.5 h-1.5 rounded-full bg-emerald-400 live-dot"></span>
          <span>Inbound Auto</span>
        </span>
        <span class="flex items-center gap-1 px-2 py-0.5 rounded bg-[#131b2e] border border-white/5" title="WhatsApp Automation Bridge Active">
          <span class="w-1.5 h-1.5 rounded-full bg-emerald-400"></span>
          <span>Bridge :3001</span>
        </span>
        <span class="flex items-center gap-1 px-2 py-0.5 rounded bg-cyan-500/10 text-cyan-300 border border-cyan-500/20">
          <span>📡 2k Beacons</span>
        </span>
      </div>

      <!-- Control Tools -->
      <div class="flex items-center gap-1 pl-2 border-l border-white/10">
        <button onclick="refreshActiveTab()" title="Reload Active Dashboard" class="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/></svg>
        </button>
        <button onclick="openTabInNewWindow()" title="Open Current Tab in Standalone Window" class="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition">
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/></svg>
        </button>
        <button onclick="copyPublicTunnelLink()" title="Copy Public Cloudflare URL for Mobile" class="flex items-center gap-1 text-[10px] px-2 py-1 rounded-lg bg-sky-500/20 text-sky-300 font-semibold border border-sky-500/40 hover:bg-sky-500/30 transition">
          <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"/></svg>
          <span>Tunnel</span>
        </button>
      </div>
    </div>
  </header>

  <!-- NAVIGATION TABS BAR -->
  <nav class="bg-[#0c1220] px-3 border-b border-white/10 flex items-center justify-between shrink-0 overflow-x-auto custom-scrollbar">
    <div class="flex items-center space-x-1 py-1.5" id="tabBar">
      <button onclick="switchTab('elite180')" id="tab-btn-elite180" class="tab-btn active px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white hover:bg-white/5 border border-transparent flex items-center gap-1.5">
        <span>🌟 Elite 180 (33 Gunas)</span>
        <span class="text-[10px] px-1.5 py-0.2 rounded-full bg-rose-500/20 text-rose-300 font-mono">180</span>
      </button>

      <button onclick="switchTab('beacon')" id="tab-btn-beacon" class="tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white hover:bg-white/5 border border-transparent flex items-center gap-1.5">
        <span>📡 Visitor Beacon Radar</span>
        <span class="text-[10px] px-1.5 py-0.2 rounded-full bg-cyan-500/20 text-cyan-300 font-mono">2,000</span>
      </button>

      <button onclick="switchTab('crm')" id="tab-btn-crm" class="tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white hover:bg-white/5 border border-transparent flex items-center gap-1.5">
        <span>📊 Master CRM & Funnel</span>
        <span class="text-[10px] px-1.5 py-0.2 rounded-full bg-indigo-500/20 text-indigo-300 font-mono">1,000+</span>
      </button>

      <button onclick="switchTab('beforebatch')" id="tab-btn-beforebatch" class="tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white hover:bg-white/5 border border-transparent flex items-center gap-1.5">
        <span>⚡ Before-Batch Outreach</span>
        <span class="text-[10px] px-1.5 py-0.2 rounded-full bg-amber-500/20 text-amber-300 font-mono">Priority</span>
      </button>

      <button onclick="switchTab('whatsapp')" id="tab-btn-whatsapp" class="tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white hover:bg-white/5 border border-transparent flex items-center gap-1.5">
        <span>📇 Verified WhatsApp CRM</span>
        <span class="text-[10px] px-1.5 py-0.2 rounded-full bg-emerald-500/20 text-emerald-300 font-mono">__PHONE_COUNT__</span>
      </button>

      <button onclick="switchTab('deck')" id="tab-btn-deck" class="tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white hover:bg-white/5 border border-transparent flex items-center gap-1.5">
        <span>🎴 Visual Curation Deck</span>
        <span class="text-[10px] px-1.5 py-0.2 rounded-full bg-purple-500/20 text-purple-300 font-mono">Deck</span>
      </button>

      <button onclick="switchTab('queue')" id="tab-btn-queue" class="tab-btn px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-300 hover:text-white hover:bg-white/5 border border-transparent flex items-center gap-1.5">
        <span>📋 Next 200 Pipeline</span>
        <span class="text-[10px] px-1.5 py-0.2 rounded-full bg-blue-500/20 text-blue-300 font-mono">Staged</span>
      </button>
    </div>

    <!-- Active Tab Context Indicator -->
    <div class="hidden md:flex items-center text-[10px] text-slate-400 gap-2 shrink-0 py-1">
      <span class="text-slate-500 font-mono">Active:</span>
      <span id="activeTabBadge" class="font-medium text-slate-300">Elite 180 Review</span>
      <span class="text-slate-600">•</span>
      <span id="tabUrlDisplay" class="font-mono text-[9px] text-slate-400">Shaadi_180_Elite_33_Gunas_Review.html</span>
    </div>
  </nav>

  <!-- MAIN TAB VIEWS CONTAINER -->
  <main class="flex-1 relative frame-container overflow-hidden">
    <!-- TAB 1: Elite 180 -->
    <iframe id="frame-elite180" class="tab-frame active" src="Shaadi_180_Elite_33_Gunas_Review.html" loading="eager" onload="sanitizeEmbeddedIframe(this)"></iframe>

    <!-- TAB 2: Beacon Tracker -->
    <iframe id="frame-beacon" class="tab-frame" data-src="Shaadi_Visitor_Beacon_Tracker.html" onload="sanitizeEmbeddedIframe(this)"></iframe>

    <!-- TAB 3: Master CRM -->
    <iframe id="frame-crm" class="tab-frame" data-src="Shaadi_Live_Dashboard.html" onload="sanitizeEmbeddedIframe(this)"></iframe>

    <!-- TAB 4: Before Batch -->
    <iframe id="frame-beforebatch" class="tab-frame" data-src="Shaadi_Before_Batch_Dashboard.html" onload="sanitizeEmbeddedIframe(this)"></iframe>

    <!-- TAB 5: Native WhatsApp CRM Directory -->
    <div id="view-whatsapp" class="tab-frame custom-scrollbar overflow-y-auto p-6 bg-[#070b14]">
      <div class="max-w-7xl mx-auto space-y-6">
        <!-- Directory Header -->
        <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 p-5 rounded-2xl bg-gradient-to-r from-emerald-950/40 via-slate-900 to-slate-900 border border-emerald-500/20">
          <div>
            <div class="flex items-center gap-2">
              <span class="text-2xl">💬</span>
              <h2 class="text-lg font-bold text-white font-display">Verified Phone & WhatsApp Inbound CRM</h2>
              <span class="px-2 py-0.5 rounded-full text-xs font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">__PHONE_COUNT__ Verified</span>
            </div>
            <p class="text-xs text-slate-400 mt-1">High-intent candidates who replied on WhatsApp or whose contact was unlocked for direct reachout.</p>
          </div>

          <div class="flex items-center gap-3">
            <input 
              id="waLocalSearch" 
              type="text" 
              placeholder="Filter contacts by name or phone..." 
              oninput="filterWhatsAppCards()"
              class="bg-slate-800/80 border border-white/10 rounded-lg px-3 py-1.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500"
            >
            <button onclick="copyAllPhones()" class="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-xs transition shadow-sm flex items-center gap-1.5">
              <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"/></svg>
              <span>Copy All (__PHONE_COUNT__)</span>
            </button>
          </div>
        </div>

        <!-- Candidate Cards Grid -->
        <div id="waCardsGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <!-- Populated by JavaScript -->
        </div>
      </div>
    </div>

    <!-- TAB 6: Visual Deck -->
    <iframe id="frame-deck" class="tab-frame" data-src="Shaadi_Visual_Curation_Deck.html" onload="sanitizeEmbeddedIframe(this)"></iframe>

    <!-- TAB 7: Next 200 Queue -->
    <iframe id="frame-queue" class="tab-frame" data-src="Shaadi_Next_200_Queue.html" onload="sanitizeEmbeddedIframe(this)"></iframe>
  </main>

  <!-- MODAL: WHATSAPP QUICK DIRECTORY -->
  <div id="whatsAppModal" class="hidden fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
    <div class="bg-[#0c1220] border border-white/15 rounded-2xl w-full max-w-3xl max-h-[85vh] flex flex-col shadow-2xl overflow-hidden">
      <div class="px-5 py-4 border-b border-white/10 flex items-center justify-between bg-slate-900/60">
        <div class="flex items-center gap-2.5">
          <span class="text-xl">📇</span>
          <h3 class="text-sm font-bold text-white font-display">Verified WhatsApp Directory (__PHONE_COUNT__ Contacts)</h3>
        </div>
        <button onclick="closeWhatsAppModal()" class="text-slate-400 hover:text-white p-1 rounded-lg hover:bg-slate-800">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
        </button>
      </div>

      <div class="p-4 border-b border-white/5 bg-slate-950/40">
        <input 
          id="modalSearchInput" 
          type="text" 
          placeholder="Search name, phone number (e.g. 9963128065), or Shaadi ID..." 
          oninput="filterModalDirectory()"
          class="w-full bg-slate-900 border border-white/10 rounded-lg px-3 py-2 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500"
        >
      </div>

      <div id="modalDirectoryList" class="p-4 space-y-2 overflow-y-auto custom-scrollbar flex-1">
        <!-- Rendered by JS -->
      </div>

      <div class="px-5 py-3 border-t border-white/10 bg-slate-900/40 flex items-center justify-between text-xs text-slate-400">
        <span>Click any phone number to copy or click "Chat on WhatsApp" to message.</span>
        <button onclick="closeWhatsAppModal()" class="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-white font-medium">Close</button>
      </div>
    </div>
  </div>

  <!-- JAVASCRIPT LOGIC -->
  <script>
    const PHONE_DIRECTORY = __PHONE_DIR_JSON__;
    const TUNNEL_URL = "https://prostores-housing-maintains-pine.trycloudflare.com";

    const TABS_CONFIG = {
      'elite180': {
        title: 'Elite 180 Review',
        file: 'Shaadi_180_Elite_33_Gunas_Review.html',
        type: 'iframe'
      },
      'beacon': {
        title: 'Visitor Beacon Radar',
        file: 'Shaadi_Visitor_Beacon_Tracker.html',
        type: 'iframe'
      },
      'crm': {
        title: 'Master CRM & Funnel',
        file: 'Shaadi_Live_Dashboard.html',
        type: 'iframe'
      },
      'beforebatch': {
        title: 'Before-Batch Outreach',
        file: 'Shaadi_Before_Batch_Dashboard.html',
        type: 'iframe'
      },
      'whatsapp': {
        title: 'Verified WhatsApp CRM',
        file: 'native:view-whatsapp',
        type: 'native'
      },
      'deck': {
        title: 'Visual Curation Deck',
        file: 'Shaadi_Visual_Curation_Deck.html',
        type: 'iframe'
      },
      'queue': {
        title: 'Next 200 Pipeline',
        file: 'Shaadi_Next_200_Queue.html',
        type: 'iframe'
      }
    };

    


    let currentTabId = 'elite180';

    function switchTab(tabId) {
      if (!TABS_CONFIG[tabId]) return;
      currentTabId = tabId;

      // Update button styles
      document.querySelectorAll('#tabBar .tab-btn').forEach(btn => {
        btn.classList.remove('active');
      });
      const activeBtn = document.getElementById('tab-btn-' + tabId);
      if (activeBtn) activeBtn.classList.add('active');

      // Update Tab Context text
      document.getElementById('activeTabBadge').innerText = TABS_CONFIG[tabId].title;
      document.getElementById('tabUrlDisplay').innerText = TABS_CONFIG[tabId].file;

      // Update view frames
      document.querySelectorAll('.tab-frame').forEach(el => el.classList.remove('active'));

      if (TABS_CONFIG[tabId].type === 'iframe') {
        const frame = document.getElementById('frame-' + tabId);
        if (frame) {
          // Lazy load if data-src present and no src
          if (!frame.src || frame.src === 'about:blank' || !frame.getAttribute('src')) {
            const dataSrc = frame.getAttribute('data-src');
            if (dataSrc) frame.src = dataSrc;
          }
          frame.classList.add('active');
        }
      } else if (TABS_CONFIG[tabId].type === 'native') {
        const nativeView = document.getElementById('view-whatsapp');
        if (nativeView) {
          nativeView.classList.add('active');
          renderWhatsAppCards();
        }
      }

      // Persist in hash
      window.location.hash = tabId;
      localStorage.setItem('shaadi_active_tab', tabId);
    }

    function refreshActiveTab() {
      const tab = TABS_CONFIG[currentTabId];
      if (tab.type === 'iframe') {
        const frame = document.getElementById('frame-' + currentTabId);
        if (frame) frame.contentWindow.location.reload();
      } else {
        renderWhatsAppCards();
      }
    }

    function openTabInNewWindow() {
      const tab = TABS_CONFIG[currentTabId];
      if (tab.type === 'iframe') {
        window.open(tab.file, '_blank');
      } else {
        window.open('#' + currentTabId, '_blank');
      }
    }

    function copyPublicTunnelLink() {
      navigator.clipboard.writeText(TUNNEL_URL).then(() => {
        alert('Copied Cloudflare Public URL to clipboard:\\n' + TUNNEL_URL);
      }).catch(() => {
        prompt('Copy Cloudflare Public URL:', TUNNEL_URL);
      });
    }

    // WHATSAPP CARDS RENDERING (TAB 5)
    function renderWhatsAppCards(filter = '') {
      const grid = document.getElementById('waCardsGrid');
      if (!grid) return;

      const normFilter = filter.toLowerCase().trim();
      const cleanDigits = normFilter.replace(/[^0-9]/g, '');

      let html = '';
      const list = Object.values(PHONE_DIRECTORY);

      const filtered = list.filter(c => {
        if (!normFilter) return true;
        if (cleanDigits && c.phone && c.phone.includes(cleanDigits)) return true;
        return (c.name && c.name.toLowerCase().includes(normFilter)) ||
               (c.pid && c.pid.toLowerCase().includes(normFilter)) ||
               (c.email && c.email.toLowerCase().includes(normFilter));
      });

      if (filtered.length === 0) {
        grid.innerHTML = '<div class="col-span-full py-12 text-center text-slate-500">No candidates match your search filter.</div>';
        return;
      }

      filtered.forEach(c => {
        html += `
          <div class="p-4 rounded-xl bg-slate-900/80 border border-white/10 hover:border-emerald-500/40 transition shadow-lg flex flex-col justify-between group">
            <div>
              <div class="flex items-start justify-between gap-2">
                <div>
                  <h3 class="text-sm font-bold text-white group-hover:text-emerald-300 transition">${c.name}</h3>
                  <span class="text-[11px] font-mono text-slate-400">${c.pid}</span>
                </div>
                <span class="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                  ${c.source || 'Verified'}
                </span>
              </div>

              <div class="mt-3 space-y-1.5 text-xs">
                <div class="flex items-center justify-between p-2 rounded-lg bg-black/40 border border-white/5">
                  <span class="text-slate-400 font-mono">📱 +91 ${c.phone}</span>
                  <button onclick="copyToClipboard('${c.phone}')" class="text-[10px] text-emerald-400 hover:underline">Copy</button>
                </div>
                ${c.email ? `<div class="text-[11px] text-slate-400 truncate">✉️ ${c.email}</div>` : ''}
              </div>
            </div>

            <div class="mt-4 pt-3 border-t border-white/10 flex items-center gap-2">
              <a href="https://wa.me/91${c.phone}" target="_blank" class="flex-1 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-semibold text-xs flex items-center justify-center gap-1.5 transition shadow">
                <span>💬 WhatsApp</span>
              </a>
              <a href="${c.profile_url}" target="_blank" class="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-white/10 transition">
                Profile ↗
              </a>
            </div>
          </div>
        `;
      });

      grid.innerHTML = html;
    }

    function filterWhatsAppCards() {
      const query = document.getElementById('waLocalSearch').value;
      renderWhatsAppCards(query);
    }

    function copyAllPhones() {
      const phones = Object.values(PHONE_DIRECTORY).map(c => `+91 ${c.phone} (${c.name} - ${c.pid})`).join('\\n');
      navigator.clipboard.writeText(phones).then(() => {
        alert('Copied 11 phone contacts to clipboard!');
      });
    }

    function copyToClipboard(text) {
      navigator.clipboard.writeText(text).then(() => {
        alert('Copied: ' + text);
      });
    }

    // MODAL DIRECTORY LOGIC
    function openWhatsAppModal() {
      document.getElementById('whatsAppModal').classList.remove('hidden');
      renderModalDirectory();
    }

    function closeWhatsAppModal() {
      document.getElementById('whatsAppModal').classList.add('hidden');
    }

    function renderModalDirectory(filter = '') {
      const listContainer = document.getElementById('modalDirectoryList');
      const norm = filter.toLowerCase().trim();
      const cleanDigits = norm.replace(/[^0-9]/g, '');

      let html = '';
      Object.values(PHONE_DIRECTORY).forEach(c => {
        let match = !norm ||
          (cleanDigits && c.phone && c.phone.includes(cleanDigits)) ||
          (c.name && c.name.toLowerCase().includes(norm)) ||
          (c.pid && c.pid.toLowerCase().includes(norm));

        if (match) {
          html += `
            <div class="p-3 rounded-xl bg-slate-900 border border-white/5 hover:border-emerald-500/30 flex items-center justify-between gap-3 transition">
              <div class="flex items-center gap-3">
                <div class="w-8 h-8 rounded-full bg-emerald-500/20 text-emerald-300 font-bold flex items-center justify-center text-xs">
                  ${c.name.charAt(0)}
                </div>
                <div>
                  <div class="text-xs font-bold text-white">${c.name} <span class="font-mono text-slate-400 font-normal">(${c.pid})</span></div>
                  <div class="text-[11px] text-emerald-400 font-mono cursor-pointer" onclick="copyToClipboard('${c.phone}')">📱 +91 ${c.phone} (click to copy)</div>
                </div>
              </div>
              <div class="flex items-center gap-2">
                <a href="https://wa.me/91${c.phone}" target="_blank" class="px-2.5 py-1 rounded bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold">
                  💬 Chat
                </a>
                <a href="${c.profile_url}" target="_blank" class="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs">
                  Profile
                </a>
              </div>
            </div>
          `;
        }
      });

      listContainer.innerHTML = html || '<div class="py-6 text-center text-slate-500 text-xs">No matching contacts.</div>';
    }

    function filterModalDirectory() {
      const q = document.getElementById('modalSearchInput').value;
      renderModalDirectory(q);
    }

    // GLOBAL SEARCH LOGIC
    const searchInput = document.getElementById('globalSearchInput');
    const searchDropdown = document.getElementById('searchDropdown');
    const searchResultsList = document.getElementById('searchResultsList');

    searchInput.addEventListener('input', (e) => {
      const query = e.target.value.trim().toLowerCase();
      const cleanDigits = query.replace(/[^0-9]/g, '');

      if (!query) {
        searchDropdown.classList.add('hidden');
        return;
      }

      let matches = [];

      // Check phone directory
      Object.values(PHONE_DIRECTORY).forEach(c => {
        if ((cleanDigits && c.phone && c.phone.includes(cleanDigits)) ||
            (c.name && c.name.toLowerCase().includes(query)) ||
            (c.pid && c.pid.toLowerCase().includes(query))) {
          matches.push({
            name: c.name,
            pid: c.pid,
            phone: c.phone,
            url: c.profile_url,
            type: 'WhatsApp Contact'
          });
        }
      });

      if (matches.length === 0) {
        searchResultsList.innerHTML = `
          <div class="p-3 text-xs text-slate-400 text-center">
            No contacts found matching "<strong>${query}</strong>". Press Enter to search within current dashboard.
          </div>
        `;
      } else {
        let html = '';
        matches.forEach(m => {
          html += `
            <div class="p-2.5 rounded-lg bg-slate-900/90 border border-white/5 hover:border-emerald-500/40 flex items-center justify-between gap-3">
              <div>
                <div class="text-xs font-bold text-white">${m.name} <span class="font-mono text-slate-400 font-normal">(${m.pid})</span></div>
                <div class="text-[11px] text-emerald-400 font-mono">📱 +91 ${m.phone}</div>
              </div>
              <div class="flex items-center gap-1.5">
                <a href="https://wa.me/91${m.phone}" target="_blank" class="px-2 py-1 rounded bg-emerald-600 hover:bg-emerald-500 text-white text-[11px] font-semibold">
                  💬 WhatsApp
                </a>
                <a href="${m.url}" target="_blank" class="px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 text-[11px]">
                  Shaadi ↗
                </a>
              </div>
            </div>
          `;
        });
        searchResultsList.innerHTML = html;
      }

      searchDropdown.classList.remove('hidden');
    });

    // Close search dropdown on click outside
    document.addEventListener('click', (e) => {
      if (!searchInput.contains(e.target) && !searchDropdown.contains(e.target)) {
        searchDropdown.classList.add('hidden');
      }
    });

    // Global keyboard shortcut: Ctrl+K or / to focus search
    document.addEventListener('keydown', (e) => {
      if ((e.ctrlKey && e.key === 'k') || (e.key === '/' && document.activeElement !== searchInput)) {
        e.preventDefault();
        searchInput.focus();
        searchInput.select();
      }
    });

    searchInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        const query = searchInput.value.trim();
        searchDropdown.classList.add('hidden');
        if (currentTabId === 'whatsapp') {
          renderWhatsAppCards(query);
        } else {
          const frame = document.getElementById('frame-' + currentTabId);
          if (frame && frame.contentDocument) {
            try {
              const innerInput = frame.contentDocument.getElementById('search-input') || 
                                 frame.contentDocument.getElementById('searchInput') || 
                                 frame.contentDocument.querySelector('input[type="text"]');
              if (innerInput) {
                innerInput.value = query;
                innerInput.dispatchEvent(new Event('input', { bubbles: true }));
                innerInput.dispatchEvent(new Event('change', { bubbles: true }));
              }
            } catch (err) {}
          }
        }
      }
    });

    // Listen for hash changes for back/forward browser navigation
    window.addEventListener('hashchange', () => {
      const hash = window.location.hash.replace('#', '');
      if (hash && TABS_CONFIG[hash] && hash !== currentTabId) {
        switchTab(hash);
      }
    });

    // Initialize from URL hash or localStorage
    window.addEventListener('DOMContentLoaded', () => {
      renderWhatsAppCards();

      const hash = window.location.hash.replace('#', '');
      const savedTab = localStorage.getItem('shaadi_active_tab');

      if (hash && TABS_CONFIG[hash]) {
        switchTab(hash);
      } else if (savedTab && TABS_CONFIG[savedTab]) {
        switchTab(savedTab);
      } else {
        switchTab('elite180');
      }
    });
  </script>
</body>
</html>"""

    html = template.replace("__PHONE_DIR_JSON__", phone_dir_json)
    html = html.replace("__PHONE_COUNT__", str(phone_count))
    return html

def main():
    import shutil
    phone_dir, whatsapp_dispatched, auto_replies = load_data()
    portal_html = generate_portal_html(phone_dir, whatsapp_dispatched, auto_replies)

    docs_dir = os.path.expanduser("~/Documents")
    dash_dir = os.path.join(WORKSPACE_DIR, "src/apps/shaadi-profile-toolkit/dashboard")

    targets = [
        os.path.join(WORKSPACE_DIR, "index.html"),
        os.path.join(WORKSPACE_DIR, "Shaadi_Suite_Portal.html"),
        os.path.join(dash_dir, "index.html"),
        os.path.join(dash_dir, "Shaadi_Suite_Portal.html"),
        os.path.join(docs_dir, "Shaadi_Suite_Portal.html")
    ]

    for target in targets:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            f.write(portal_html)
        print(f"Generated Portal: {target} ({len(portal_html)} bytes)")

    # Ensure all companion dashboard files exist in both src/apps/shaadi-profile-toolkit/dashboard and ~/Documents
    companion_files = [
        "Shaadi_180_Elite_33_Gunas_Review.html",
        "Shaadi_Visitor_Beacon_Tracker.html",
        "Shaadi_Live_Dashboard.html",
        "Shaadi_Before_Batch_Dashboard.html",
        "Shaadi_Visual_Curation_Deck.html",
        "Shaadi_Next_200_Queue.html",
        "dashboard.html",
        "shaadi_app_icon.png",
        "shaadi_app_icon_192.png"
    ]

    for cfile in companion_files:
        src = os.path.join(WORKSPACE_DIR, cfile)
        if os.path.exists(src):
            dst_dash = os.path.join(dash_dir, cfile)
            shutil.copy2(src, dst_dash)
            dst_docs = os.path.join(docs_dir, cfile)
            try:
                shutil.copy2(src, dst_docs)
            except shutil.SameFileError:
                pass
            print(f"Synced companion: {cfile} -> dashboard/ & Documents/")

if __name__ == "__main__":
    main()
