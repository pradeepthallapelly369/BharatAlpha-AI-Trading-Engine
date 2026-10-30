#!/usr/bin/env python3
import json
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')):
    TOOLKIT_DIR = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit')
else:
    TOOLKIT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))

DATA_DIR = os.path.join(TOOLKIT_DIR, 'data')
DASH_DIR = os.path.join(TOOLKIT_DIR, 'dashboard')
os.makedirs(DASH_DIR, exist_ok=True)

CURATED_FILE = os.path.join(DATA_DIR, 'goud_242_curated.json')
with open(CURATED_FILE, 'r', encoding='utf-8') as f:
    candidates = json.load(f)

total_count = len(candidates)
uttama_count = len([c for c in candidates if c.get('Gunas', 0) >= 28])
veg_count = len([c for c in candidates if c.get('Is_Veg', False)])
self_count = len([c for c in candidates if c.get('Managed_By') == 'Self'])
hyd_count = len([c for c in candidates if 'hyderabad' in c.get('City', '').lower()])

json_payload = json.dumps(candidates, ensure_ascii=False)

svg_avatar = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 125' fill='%23334155'><rect width='100%25' height='100%25' fill='%231e293b'/><circle cx='50' cy='35' r='20' fill='%2364748b'/><path d='M20 95c0-16.5 13.5-30 30-30s30 13.5 30 30z' fill='%2364748b'/><circle cx='50' cy='50' r='48' fill='none' stroke='%23334155' stroke-width='2'/></svg>"

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="referrer" content="no-referrer">
  <title>Telugu Goud Cohort (242 Candidates) • Interactive Review & Validation</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;1,600&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg-dark: #07090e;
      --bg-card: rgba(18, 22, 34, 0.85);
      --border-card: rgba(255, 255, 255, 0.08);
      --accent-gold: #f59e0b;
      --accent-emerald: #10b981;
      --accent-cyan: #06b6d4;
      --accent-purple: #8b5cf6;
      --accent-red: #ef4444;
      --text-main: #f8fafc;
      --text-muted: #94a3b8;
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}

    body {{
      background-color: var(--bg-dark);
      background-image: 
        radial-gradient(at 0% 0%, rgba(245, 158, 11, 0.09) 0px, transparent 50%),
        radial-gradient(at 100% 0%, rgba(16, 185, 129, 0.08) 0px, transparent 50%),
        radial-gradient(at 50% 100%, rgba(6, 182, 212, 0.06) 0px, transparent 50%);
      background-attachment: fixed;
      color: var(--text-main);
      font-family: 'Plus Jakarta Sans', sans-serif;
      min-height: 100vh;
      padding: 24px;
      line-height: 1.5;
    }}

    .container {{
      max-width: 1560px;
      margin: 0 auto;
    }}

    /* Header Banner */
    .header-banner {{
      background: linear-gradient(135deg, rgba(30, 41, 59, 0.75) 0%, rgba(15, 23, 42, 0.95) 100%);
      border: 1px solid var(--border-card);
      border-radius: 20px;
      padding: 24px 32px;
      margin-bottom: 24px;
      backdrop-filter: blur(16px);
      box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.5);
    }}

    .title-row {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
      margin-bottom: 16px;
    }}

    .title-area h1 {{
      font-family: 'Playfair Display', serif;
      font-size: 28px;
      font-weight: 700;
      color: #fff;
      display: flex;
      align-items: center;
      gap: 12px;
      letter-spacing: -0.5px;
    }}

    .badge-criteria {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: rgba(245, 158, 11, 0.15);
      border: 1px solid rgba(245, 158, 11, 0.35);
      color: #fbbf24;
      font-size: 11px;
      font-weight: 600;
      padding: 4px 10px;
      border-radius: 9999px;
      margin-top: 6px;
    }}

    .header-actions {{
      display: flex;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
    }}

    .btn {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 9px 18px;
      border-radius: 10px;
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
      transition: all 0.2s ease;
      text-decoration: none;
      border: none;
    }}

    .btn-portal {{
      background: rgba(255, 255, 255, 0.08);
      color: #cbd5e1;
      border: 1px solid rgba(255, 255, 255, 0.12);
    }}

    .btn-portal:hover {{
      background: rgba(255, 255, 255, 0.14);
      color: #fff;
      transform: translateY(-1px);
    }}

    .btn-primary {{
      background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
      color: #000;
      font-weight: 800;
      box-shadow: 0 4px 14px rgba(245, 158, 11, 0.4);
    }}

    .btn-primary:hover {{
      transform: translateY(-1px);
      box-shadow: 0 6px 20px rgba(245, 158, 11, 0.6);
    }}

    /* Metrics Bar */
    .metrics-bar {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px;
      margin-top: 18px;
    }}

    .metric-card {{
      background: rgba(0, 0, 0, 0.35);
      border: 1px solid rgba(255, 255, 255, 0.06);
      border-radius: 14px;
      padding: 16px 20px;
      backdrop-filter: blur(12px);
    }}

    .metric-val {{
      font-size: 26px;
      font-weight: 800;
      color: #fff;
      line-height: 1.1;
      margin-bottom: 4px;
    }}

    .metric-label {{
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.8px;
      font-weight: 600;
      color: var(--text-muted);
    }}

    /* Controls Bar */
    .controls-bar {{
      background: var(--bg-card);
      border: 1px solid var(--border-card);
      border-radius: 16px;
      padding: 16px 20px;
      margin-bottom: 24px;
      display: flex;
      flex-direction: column;
      gap: 14px;
      backdrop-filter: blur(12px);
    }}

    .search-row {{
      display: flex;
      align-items: center;
      gap: 14px;
      flex-wrap: wrap;
    }}

    .search-box {{
      flex: 1;
      min-width: 280px;
      position: relative;
    }}

    .search-box input {{
      width: 100%;
      background: rgba(0, 0, 0, 0.4);
      border: 1px solid rgba(255, 255, 255, 0.12);
      border-radius: 10px;
      padding: 10px 14px 10px 38px;
      color: #fff;
      font-size: 13px;
      font-family: inherit;
      outline: none;
      transition: border-color 0.2s ease;
    }}

    .search-box input:focus {{
      border-color: var(--accent-gold);
      box-shadow: 0 0 0 2px rgba(245, 158, 11, 0.2);
    }}

    .search-icon {{
      position: absolute;
      left: 12px;
      top: 50%;
      transform: translateY(-50%);
      color: var(--text-muted);
      font-size: 14px;
    }}

    .batch-actions {{
      display: flex;
      align-items: center;
      gap: 8px;
    }}

    .btn-sm {{
      padding: 7px 12px;
      font-size: 11px;
      border-radius: 8px;
      font-weight: 600;
      cursor: pointer;
      background: rgba(255, 255, 255, 0.06);
      border: 1px solid rgba(255, 255, 255, 0.1);
      color: var(--text-muted);
      transition: all 0.15s ease;
    }}

    .btn-sm:hover {{
      background: rgba(255, 255, 255, 0.12);
      color: #fff;
    }}

    .btn-sm.active {{
      background: rgba(245, 158, 11, 0.2);
      border-color: var(--accent-gold);
      color: #fbbf24;
    }}

    .filters-row {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      border-top: 1px solid rgba(255, 255, 255, 0.06);
      padding-top: 12px;
    }}

    .filter-chip {{
      padding: 5px 12px;
      border-radius: 20px;
      font-size: 11px;
      font-weight: 600;
      cursor: pointer;
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid rgba(255, 255, 255, 0.08);
      color: var(--text-muted);
      transition: all 0.15s ease;
    }}

    .filter-chip:hover {{
      background: rgba(255, 255, 255, 0.1);
      color: #fff;
    }}

    .filter-chip.active {{
      background: rgba(245, 158, 11, 0.2);
      border-color: var(--accent-gold);
      color: #fbbf24;
    }}

    /* Candidates Grid */
    .candidates-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(460px, 1fr));
      gap: 20px;
    }}

    @media (max-width: 640px) {{
      .candidates-grid {{
        grid-template-columns: 1fr;
      }}
    }}

    .candidate-card {{
      background: var(--bg-card);
      border: 1px solid var(--border-card);
      border-radius: 18px;
      padding: 20px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      transition: all 0.2s ease;
      backdrop-filter: blur(12px);
      position: relative;
    }}

    .candidate-card:hover {{
      border-color: rgba(245, 158, 11, 0.35);
      transform: translateY(-2px);
      box-shadow: 0 12px 30px -10px rgba(0, 0, 0, 0.6);
    }}

    .candidate-card.card-excluded {{
      opacity: 0.45;
      filter: grayscale(80%);
      background: rgba(15, 23, 42, 0.4);
    }}

    .card-top {{
      display: flex;
      gap: 16px;
      margin-bottom: 16px;
    }}

    .photo-col {{
      width: 110px;
      height: 140px;
      flex-shrink: 0;
      border-radius: 12px;
      overflow: hidden;
      background: #0f172a;
      border: 1px solid rgba(255, 255, 255, 0.1);
      position: relative;
    }}

    .photo-col img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
    }}

    .photo-count {{
      position: absolute;
      bottom: 6px;
      right: 6px;
      background: rgba(0, 0, 0, 0.75);
      color: #fff;
      font-size: 10px;
      font-weight: 700;
      padding: 2px 6px;
      border-radius: 6px;
      backdrop-filter: blur(4px);
    }}

    .details-col {{
      flex: 1;
      min-width: 0;
    }}

    .name-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 6px;
    }}

    .name-title {{
      font-family: 'Playfair Display', serif;
      font-size: 18px;
      font-weight: 700;
      color: #fff;
      text-decoration: none;
      transition: color 0.15s ease;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}

    .name-title:hover {{
      color: var(--accent-gold);
    }}

    .pid-tag {{
      font-family: monospace;
      font-size: 11px;
      color: var(--text-muted);
      background: rgba(255, 255, 255, 0.05);
      padding: 2px 6px;
      border-radius: 6px;
    }}

    .badges-row {{
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
      margin-bottom: 10px;
    }}

    .badge {{
      font-size: 10px;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 6px;
      text-transform: uppercase;
      letter-spacing: 0.4px;
    }}

    .badge-gunas-uttama {{
      background: rgba(245, 158, 11, 0.18);
      color: #fbbf24;
      border: 1px solid rgba(245, 158, 11, 0.35);
    }}

    .badge-gunas-madhyama {{
      background: rgba(16, 185, 129, 0.15);
      color: #34d399;
      border: 1px solid rgba(16, 185, 129, 0.3);
    }}

    .badge-caste {{
      background: rgba(139, 92, 246, 0.15);
      color: #c084fc;
      border: 1px solid rgba(139, 92, 246, 0.3);
    }}

    .badge-veg {{
      background: rgba(34, 197, 94, 0.15);
      color: #4ade80;
      border: 1px solid rgba(34, 197, 94, 0.3);
    }}

    .badge-managed {{
      background: rgba(255, 255, 255, 0.08);
      color: #cbd5e1;
      border: 1px solid rgba(255, 255, 255, 0.12);
    }}

    .info-list {{
      display: flex;
      flex-direction: column;
      gap: 4px;
      font-size: 12px;
      color: #cbd5e1;
    }}

    .info-item {{
      display: flex;
      align-items: center;
      gap: 6px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}

    .info-icon {{
      font-size: 12px;
      width: 16px;
      flex-shrink: 0;
      color: var(--text-muted);
    }}

    /* Message Box */
    .card-message-section {{
      background: rgba(0, 0, 0, 0.45);
      border: 1px solid rgba(255, 255, 255, 0.06);
      border-radius: 12px;
      padding: 12px 14px;
      margin-top: 10px;
    }}

    .message-tabs {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 8px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.06);
      padding-bottom: 6px;
    }}

    .tab-pills {{
      display: flex;
      gap: 6px;
    }}

    .tab-pill {{
      font-size: 10px;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 6px;
      cursor: pointer;
      background: transparent;
      border: 1px solid transparent;
      color: var(--text-muted);
      transition: all 0.15s ease;
    }}

    .tab-pill.active {{
      background: rgba(245, 158, 11, 0.15);
      color: #fbbf24;
      border-color: rgba(245, 158, 11, 0.3);
    }}

    .copy-btn {{
      font-size: 10px;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 6px;
      cursor: pointer;
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.12);
      color: #cbd5e1;
      transition: all 0.15s ease;
    }}

    .copy-btn:hover {{
      background: rgba(245, 158, 11, 0.2);
      color: #fbbf24;
      border-color: var(--accent-gold);
    }}

    .message-text {{
      font-size: 11.5px;
      color: #94a3b8;
      line-height: 1.5;
      white-space: pre-line;
      max-height: 120px;
      overflow-y: auto;
      padding-right: 4px;
    }}

    .card-footer {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-top: 14px;
      padding-top: 12px;
      border-top: 1px solid rgba(255, 255, 255, 0.06);
    }}

    .toggle-btn {{
      padding: 6px 12px;
      font-size: 11px;
      font-weight: 700;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.15s ease;
      border: none;
    }}

    .btn-approve {{
      background: rgba(16, 185, 129, 0.15);
      color: #34d399;
      border: 1px solid rgba(16, 185, 129, 0.3);
    }}

    .btn-approve:hover {{
      background: rgba(16, 185, 129, 0.25);
    }}

    .btn-exclude {{
      background: rgba(239, 68, 68, 0.15);
      color: #f87171;
      border: 1px solid rgba(239, 68, 68, 0.3);
    }}

    .btn-exclude:hover {{
      background: rgba(239, 68, 68, 0.25);
    }}

    .profile-link-btn {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      font-size: 11px;
      font-weight: 700;
      color: #38bdf8;
      text-decoration: none;
      padding: 4px 8px;
      border-radius: 6px;
      background: rgba(56, 189, 248, 0.1);
      border: 1px solid rgba(56, 189, 248, 0.2);
    }}

    .profile-link-btn:hover {{
      background: rgba(56, 189, 248, 0.2);
    }}

    /* Toast */
    .toast {{
      position: fixed;
      bottom: 24px;
      right: 24px;
      background: #10b981;
      color: #000;
      font-weight: 800;
      padding: 12px 20px;
      border-radius: 10px;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
      display: none;
      z-index: 1000;
    }}
  </style>
</head>
<body>
  <div class="container">
    <!-- Header -->
    <div class="header-banner">
      <div class="title-row">
        <div class="title-area">
          <h1>🏛️ Telugu Goud Matrimonial Cohort (242 Candidates)</h1>
          <div class="badge-criteria">
            ✨ Criteria: Female • 18–30 Yrs • 5'1"–6'1" • Hindu: Goud (In-Caste Match) • Never Married • India
          </div>
        </div>
        <div class="header-actions">
          <a href="Shaadi_Suite_Portal.html" class="btn btn-portal">← Return to Suite Portal</a>
          <button class="btn btn-primary" onclick="scheduleSelectedBatch()">🚀 Schedule Validated Batch</button>
        </div>
      </div>

      <!-- Metrics -->
      <div class="metrics-bar">
        <div class="metric-card">
          <div class="metric-val" id="metricTotal">{total_count}</div>
          <div class="metric-label">Total Goud Profiles</div>
        </div>
        <div class="metric-card">
          <div class="metric-val" style="color: #fbbf24;">{uttama_count}</div>
          <div class="metric-label">⭐ Uttama (28-36 Gunas)</div>
        </div>
        <div class="metric-card">
          <div class="metric-val" style="color: #34d399;">{hyd_count}</div>
          <div class="metric-label">Hyderabad & Telangana</div>
        </div>
        <div class="metric-card">
          <div class="metric-val" style="color: #4ade80;">{veg_count}</div>
          <div class="metric-label">Vegetarian / Mindful</div>
        </div>
        <div class="metric-card">
          <div class="metric-val" id="metricApproved" style="color: #38bdf8;">{total_count}</div>
          <div class="metric-label">Approved for Dispatch</div>
        </div>
      </div>
    </div>

    <!-- Controls -->
    <div class="controls-bar">
      <div class="search-row">
        <div class="search-box">
          <span class="search-icon">🔍</span>
          <input type="text" id="searchInput" placeholder="Search by Candidate Name, Profile ID, Occupation, City, College, Sub-caste..." oninput="renderCards()">
        </div>
        <div class="batch-actions">
          <button class="btn-sm" onclick="selectAll()">✅ Select All</button>
          <button class="btn-sm" onclick="deselectAll()">❌ Deselect All</button>
          <button class="btn-sm active" onclick="selectUttamaOnly()">⭐ Select Uttama (28-36) Only</button>
        </div>
      </div>

      <div class="filters-row">
        <span style="font-size: 11px; font-weight: 700; color: var(--text-muted); margin-right: 4px;">FILTERS:</span>
        <button class="filter-chip active" onclick="setFilter('all', this)">All (242)</button>
        <button class="filter-chip" onclick="setFilter('uttama', this)">⭐ Uttama (28-36 Gunas) ({uttama_count})</button>
        <button class="filter-chip" onclick="setFilter('hyd', this)">📍 Hyderabad ({hyd_count})</button>
        <button class="filter-chip" onclick="setFilter('ap', this)">🌾 Andhra Pradesh</button>
        <button class="filter-chip" onclick="setFilter('self', this)">👤 Managed by Self ({self_count})</button>
        <button class="filter-chip" onclick="setFilter('parent', this)">👨‍👩‍👧 Managed by Parents</button>
        <button class="filter-chip" onclick="setFilter('veg', this)">🥗 Vegetarian ({veg_count})</button>
      </div>
    </div>

    <!-- Grid -->
    <div class="candidates-grid" id="candidatesGrid"></div>
  </div>

  <div class="toast" id="toastMessage">Copied to clipboard!</div>

  <script id="candidatesData" type="application/json">{json_payload}</script>

  <script>
    let candidates = JSON.parse(document.getElementById('candidatesData').textContent);
    let activeFilter = 'all';
    let messageTabState = {{}};
    window.fallbackUrl = "{svg_avatar}";

    // Default message tabs based on Managed_By
    candidates.forEach((c, idx) => {{
      messageTabState[idx] = c.Managed_By === 'Self' ? 'self' : 'family';
    }});

    function updateApprovedMetric() {{
      const approved = candidates.filter(c => c.Selected).length;
      document.getElementById('metricApproved').textContent = approved;
    }}

    function setFilter(filterType, el) {{
      activeFilter = filterType;
      document.querySelectorAll('.filter-chip').forEach(btn => btn.classList.remove('active'));
      el.classList.add('active');
      renderCards();
    }}

    function setTab(idx, tabType) {{
      messageTabState[idx] = tabType;
      const card = document.getElementById(`card-${{idx}}`);
      if (!card) return;
      const pills = card.querySelectorAll('.tab-pill');
      pills.forEach(p => p.classList.remove('active'));
      if (tabType === 'self') {{
        pills[0].classList.add('active');
        card.querySelector('.message-text').textContent = candidates[idx].Personalized_High_EQ_Note_Self;
      }} else {{
        pills[1].classList.add('active');
        card.querySelector('.message-text').textContent = candidates[idx].Personalized_High_EQ_Note_Family;
      }}
    }}

    function copyMessage(idx) {{
      const currentTab = messageTabState[idx] || 'family';
      const textToCopy = currentTab === 'self' 
        ? candidates[idx].Personalized_High_EQ_Note_Self 
        : candidates[idx].Personalized_High_EQ_Note_Family;
      
      navigator.clipboard.writeText(textToCopy).then(() => {{
        showToast("✨ High-EQ Message Copied!");
      }});
    }}

    function toggleSelect(idx) {{
      candidates[idx].Selected = !candidates[idx].Selected;
      updateApprovedMetric();
      renderCards();
    }}

    function selectAll() {{
      candidates.forEach(c => c.Selected = true);
      updateApprovedMetric();
      renderCards();
      showToast("All 242 candidates selected!");
    }}

    function deselectAll() {{
      candidates.forEach(c => c.Selected = false);
      updateApprovedMetric();
      renderCards();
      showToast("Deselected all candidates");
    }}

    function selectUttamaOnly() {{
      candidates.forEach(c => c.Selected = (c.Gunas >= 28));
      updateApprovedMetric();
      renderCards();
      showToast("Selected 43 Uttama (28-36 Gunas) candidates!");
    }}

    function showToast(msg) {{
      const toast = document.getElementById('toastMessage');
      toast.textContent = msg;
      toast.style.display = 'block';
      setTimeout(() => {{ toast.style.display = 'none'; }}, 2200);
    }}

    function scheduleSelectedBatch() {{
      const approved = candidates.filter(c => c.Selected);
      if (approved.length === 0) {{
        alert("Please select at least 1 candidate to schedule.");
        return;
      }}
      
      const payload = {{
        cohort_name: "Telugu Goud 242 Batch",
        created_at: new Date().toISOString(),
        total_approved: approved.length,
        candidates: approved
      }};

      const blob = new Blob([JSON.stringify(payload, null, 2)], {{ type: 'application/json' }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `shaadi_goud_validated_${{approved.length}}_candidates.json`;
      a.click();
      URL.revokeObjectURL(url);
      
      showToast(`🎉 ${{approved.length}} Goud Candidates Validated & Ready for Batch Schedule!`);
    }}

    function renderCards() {{
      const grid = document.getElementById('candidatesGrid');
      const search = (document.getElementById('searchInput').value || '').toLowerCase().trim();
      let html = '';

      candidates.forEach((c, idx) => {{
        // Filter evaluation
        if (activeFilter === 'uttama' && c.Gunas < 28) return;
        if (activeFilter === 'hyd' && !c.City.toLowerCase().includes('hyderabad')) return;
        if (activeFilter === 'ap' && !c.Location.toLowerCase().includes('andhra') && !c.City.toLowerCase().includes('tirupati') && !c.City.toLowerCase().includes('visakhapatnam') && !c.City.toLowerCase().includes('vijayawada')) return;
        if (activeFilter === 'self' && c.Managed_By !== 'Self') return;
        if (activeFilter === 'parent' && c.Managed_By === 'Self') return;
        if (activeFilter === 'veg' && !c.Is_Veg) return;

        // Search text
        if (search) {{
          const blob = `${{c.Name}} ${{c.Profile_ID}} ${{c.Caste}} ${{c.Sub_Caste}} ${{c.Education}} ${{c.College}} ${{c.Occupation}} ${{c.Employer}} ${{c.City}} ${{c.Annual_Salary}}`.toLowerCase();
          if (!blob.includes(search)) return;
        }}

        const isApproved = c.Selected;
        const cardClass = isApproved ? 'candidate-card' : 'candidate-card card-excluded';

        const hasRealPhoto = c.Photo_URL && !c.Photo_URL.includes('photo-request') && c.Photo_Count > 0;
        const photoSrc = hasRealPhoto ? c.Photo_URL : window.fallbackUrl;
        const photoBadge = c.Photo_Count > 0 ? `📸 ${{c.Photo_Count}}` : `🔒 Private`;

        const currentTab = messageTabState[idx] || (c.Managed_By === 'Self' ? 'self' : 'family');
        const activeMessage = currentTab === 'self' ? c.Personalized_High_EQ_Note_Self : c.Personalized_High_EQ_Note_Family;

        const gunasBadge = c.Gunas >= 28 
          ? `<span class="badge badge-gunas-uttama">⭐ ${{c.Gunas}} Gunas (Uttama)</span>`
          : `<span class="badge badge-gunas-madhyama">⚡ ${{c.Gunas}} Gunas</span>`;

        const vegBadge = c.Is_Veg 
          ? `<span class="badge badge-veg">🥗 Vegetarian</span>`
          : '';

        html += `
          <div class="${{cardClass}}" id="card-${{idx}}">
            <div>
              <div class="card-top">
                <div class="photo-col">
                  <img src="${{photoSrc}}" alt="${{c.Name}}" loading="lazy" referrerpolicy="no-referrer" onerror="this.onerror=null; this.src=window.fallbackUrl;">
                  <span class="photo-count">${{photoBadge}}</span>
                </div>
                <div class="details-col">
                  <div class="name-row">
                    <a href="https://my.shaadi.com/profile?profileid=${{c.Profile_ID}}" target="_blank" class="name-title">
                      #${{c.Index}} ${{c.Name}} ↗
                    </a>
                    <span class="pid-tag">${{c.Profile_ID}}</span>
                  </div>

                  <div class="badges-row">
                    <span class="badge badge-caste">🏛️ ${{c.Caste}}</span>
                    ${{gunasBadge}}
                    <span class="badge badge-managed">${{c.Managed_By}}</span>
                    ${{vegBadge}}
                  </div>

                  <div class="info-list">
                    <div class="info-item">
                      <span class="info-icon">🎂</span>
                      <span><strong>${{c.Age}} yrs</strong> • ${{c.Height}} • 📍 ${{c.Location}}</span>
                    </div>
                    <div class="info-item">
                      <span class="info-icon">🎓</span>
                      <span><strong>${{c.Education}}</strong> ${{c.College ? '• ' + c.College : ''}}</span>
                    </div>
                    <div class="info-item">
                      <span class="info-icon">💼</span>
                      <span><strong>${{c.Occupation}}</strong> ${{c.Employer ? '• ' + c.Employer : ''}}</span>
                    </div>
                    <div class="info-item">
                      <span class="info-icon">💰</span>
                      <span>${{c.Annual_Salary}}</span>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Dual High-EQ Messages Section -->
              <div class="card-message-section">
                <div class="message-tabs">
                  <div class="tab-pills">
                    <button class="tab-pill ${{currentTab === 'self' ? 'active' : ''}}" onclick="setTab(${{idx}}, 'self')">Direct to Candidate</button>
                    <button class="tab-pill ${{currentTab === 'family' ? 'active' : ''}}" onclick="setTab(${{idx}}, 'family')">Namaste Uncle & Aunty</button>
                  </div>
                  <button class="copy-btn" onclick="copyMessage(${{idx}})">📋 Copy Note</button>
                </div>
                <div class="message-text">${{activeMessage}}</div>
              </div>
            </div>

            <!-- Footer -->
            <div class="card-footer">
              <a href="https://my.shaadi.com/profile?profileid=${{c.Profile_ID}}" target="_blank" class="profile-link-btn">
                Open Profile on Shaadi ↗
              </a>
              <button 
                class="toggle-btn ${{isApproved ? 'btn-exclude' : 'btn-approve'}}" 
                onclick="toggleSelect(${{idx}})"
              >
                ${{isApproved ? '❌ Deselect Candidate' : '✅ Approve for Batch'}}
              </button>
            </div>
          </div>
        `;
      }});

      grid.innerHTML = html;
    }}

    renderCards();
    updateApprovedMetric();
  </script>
</body>
</html>
"""

out_file = os.path.join(DASH_DIR, 'Shaadi_Goud_242_Review.html')
with open(out_file, 'w', encoding='utf-8') as f:
    f.write(html_content)
print(f"Generated dashboard at {out_file}")

etc_dash = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard'
if os.path.exists(etc_dash):
    try:
        with open(os.path.join(etc_dash, 'Shaadi_Goud_242_Review.html'), 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"Synced dashboard to {etc_dash}/Shaadi_Goud_242_Review.html")
    except Exception as e:
        print(f"Sync notice: {e}")
