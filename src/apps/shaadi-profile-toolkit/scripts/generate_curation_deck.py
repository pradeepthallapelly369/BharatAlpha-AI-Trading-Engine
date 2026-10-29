#!/usr/bin/env python3
"""
Generates the Interactive Visual Curation Deck (Shaadi_Visual_Curation_Deck.html)
Allows Pradeep to visually inspect photos, height, location, caste, and career,
and tap '❤️ Approve' on candidates he finds attractive.
"""

import os
import json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data/tall_elite_candidates.json')
OUT_HTML = os.path.join(BASE_DIR, 'Shaadi_Visual_Curation_Deck.html')
DOCS_HTML = os.path.expanduser('~/Documents/Shaadi_Visual_Curation_Deck.html')

with open(DATA_FILE, 'r', encoding='utf-8') as f:
    candidates = json.load(f)

print(f"Loaded {len(candidates)} tall elite candidates.")

# Generate HTML
html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <!-- Mobile Web App & PWA App Icons -->
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="apple-mobile-web-app-title" content="Shaadi Live">
  <meta name="application-name" content="Shaadi Live">
  <meta name="theme-color" content="#0b0f19">
  
  <link rel="icon" type="image/png" sizes="32x32" href="favicon.png">
  <link rel="icon" type="image/png" sizes="192x192" href="shaadi_app_icon_192.png">
  <link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
  <link rel="apple-touch-icon" href="shaadi_app_icon.png">
  <link rel="manifest" href="manifest.json">
  <title>Shaadi.com Tall Elite Visual Curation Deck (5'7" - 5'11")</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #090d16;
      --card-bg: rgba(18, 24, 38, 0.85);
      --card-border: rgba(255, 255, 255, 0.08);
      --primary: #38bdf8;
      --pink: #ec4899;
      --emerald: #10b981;
      --amber: #f59e0b;
      --text: #f8fafc;
      --text-muted: #94a3b8;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Plus Jakarta Sans', sans-serif;
      background: radial-gradient(circle at 10% 20%, #0d1322 0%, #080c14 100%);
      color: var(--text);
      min-height: 100vh;
      padding: 24px;
      padding-bottom: 120px;
    }}
    .nav-tabs {{
      display: flex;
      gap: 12px;
      margin-bottom: 24px;
      border-bottom: 1px solid var(--card-border);
      padding-bottom: 12px;
    }}
    .nav-tab {{
      color: var(--text-muted);
      text-decoration: none;
      padding: 8px 16px;
      border-radius: 8px;
      font-size: 14px;
      font-weight: 500;
      transition: all 0.2s;
    }}
    .nav-tab:hover {{
      color: var(--text);
      background: rgba(255, 255, 255, 0.05);
    }}
    .nav-tab.active {{
      color: #fff;
      background: rgba(56, 189, 248, 0.15);
      border: 1px solid rgba(56, 189, 248, 0.3);
    }}
    .header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 28px;
    }}
    h1 {{
      font-family: 'Outfit', sans-serif;
      font-size: 28px;
      font-weight: 800;
      background: linear-gradient(135deg, #fff 0%, #cbd5e1 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      letter-spacing: -0.5px;
    }}
    .subtitle {{
      color: var(--text-muted);
      font-size: 14px;
      margin-top: 4px;
    }}
    .kpi-row {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }}
    .kpi-card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 16px 20px;
      backdrop-filter: blur(10px);
    }}
    .kpi-label {{
      font-size: 12px;
      font-weight: 600;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }}
    .kpi-val {{
      font-size: 28px;
      font-weight: 800;
      margin-top: 4px;
      font-family: 'Outfit', sans-serif;
    }}

    .filters-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: center;
      margin-bottom: 28px;
      background: var(--card-bg);
      padding: 16px;
      border-radius: 14px;
      border: 1px solid var(--card-border);
    }}
    .search-input {{
      flex: 1;
      min-width: 250px;
      background: rgba(15, 23, 42, 0.6);
      border: 1px solid var(--card-border);
      color: #fff;
      padding: 10px 16px;
      border-radius: 8px;
      font-size: 14px;
      outline: none;
      transition: border-color 0.2s;
    }}
    .search-input:focus {{
      border-color: var(--primary);
    }}
    .pill-btn {{
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid var(--card-border);
      color: var(--text-muted);
      padding: 8px 14px;
      border-radius: 20px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.2s;
    }}
    .pill-btn:hover {{
      color: #fff;
      background: rgba(255, 255, 255, 0.1);
    }}
    .pill-btn.active {{
      background: var(--primary);
      color: #000;
      border-color: var(--primary);
    }}

    .deck-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
      gap: 24px;
    }}

    .candidate-card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 16px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      position: relative;
      transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s;
      backdrop-filter: blur(12px);
    }}
    .candidate-card:hover {{
      transform: translateY(-4px);
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.5);
      border-color: rgba(56, 189, 248, 0.3);
    }}
    .candidate-card.is-approved {{
      border: 2px solid var(--emerald);
      box-shadow: 0 0 20px rgba(16, 185, 129, 0.25);
    }}
    .candidate-card.is-passed {{
      opacity: 0.35;
      filter: grayscale(80%);
    }}

    .photo-container {{
      position: relative;
      width: 100%;
      height: 440px;
      background: #0b0f19;
      overflow: hidden;
    }}
    .main-photo {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: top center;
      transition: transform 0.3s;
    }}
    .photo-btn {{
      position: absolute;
      top: 50%;
      transform: translateY(-50%);
      background: rgba(0, 0, 0, 0.6);
      border: 1px solid rgba(255, 255, 255, 0.2);
      color: #fff;
      width: 38px;
      height: 38px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      font-size: 18px;
      z-index: 5;
      backdrop-filter: blur(4px);
      transition: background 0.2s;
    }}
    .photo-btn:hover {{
      background: rgba(0, 0, 0, 0.85);
    }}
    .photo-btn.prev {{ left: 12px; }}
    .photo-btn.next {{ right: 12px; }}
    
    .photo-badge {{
      position: absolute;
      bottom: 12px;
      right: 12px;
      background: rgba(0, 0, 0, 0.7);
      border: 1px solid rgba(255, 255, 255, 0.2);
      padding: 4px 10px;
      border-radius: 12px;
      font-size: 12px;
      font-weight: 600;
      color: #fff;
      backdrop-filter: blur(4px);
    }}
    .height-badge {{
      position: absolute;
      top: 12px;
      left: 12px;
      background: linear-gradient(135deg, #ec4899 0%, #db2777 100%);
      color: #fff;
      font-weight: 800;
      font-size: 13px;
      padding: 6px 12px;
      border-radius: 20px;
      box-shadow: 0 4px 12px rgba(236, 72, 153, 0.4);
      display: flex;
      align-items: center;
      gap: 4px;
    }}
    .photo-nav {{
      position: absolute;
      bottom: 12px;
      left: 12px;
      display: flex;
      gap: 6px;
    }}
    .photo-dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.4);
      cursor: pointer;
      transition: all 0.2s;
    }}
    .photo-dot.active {{
      background: var(--primary);
      width: 20px;
      border-radius: 4px;
    }}

    .card-body {{
      padding: 20px;
      display: flex;
      flex-direction: column;
      flex: 1;
    }}
    .name-row {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      margin-bottom: 8px;
    }}
    .candidate-name {{
      font-family: 'Outfit', sans-serif;
      font-size: 20px;
      font-weight: 700;
      color: #fff;
    }}
    .candidate-age {{
      font-size: 14px;
      font-weight: 600;
      color: var(--text-muted);
    }}
    .detail-tag-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-bottom: 14px;
    }}
    .tag {{
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid var(--card-border);
      padding: 4px 10px;
      border-radius: 6px;
      font-size: 12px;
      color: #cbd5e1;
    }}
    .tag-astro {{
      background: rgba(245, 158, 11, 0.15);
      border-color: rgba(245, 158, 11, 0.3);
      color: #fbbf24;
      font-weight: 700;
    }}
    .tag-income {{
      background: rgba(16, 185, 129, 0.15);
      border-color: rgba(16, 185, 129, 0.3);
      color: #34d399;
      font-weight: 700;
    }}
    .tag-career {{
      background: rgba(56, 189, 248, 0.15);
      border-color: rgba(56, 189, 248, 0.3);
      color: #38bdf8;
    }}
    .bio-snippet {{
      font-size: 13px;
      color: #94a3b8;
      line-height: 1.5;
      margin-bottom: 16px;
      display: -webkit-box;
      -webkit-line-clamp: 3;
      -webkit-box-orient: vertical;
      overflow: hidden;
      font-style: italic;
    }}

    .actions-row {{
      margin-top: auto;
      display: flex;
      gap: 10px;
    }}
    .btn-approve {{
      flex: 1;
      background: linear-gradient(135deg, #10b981 0%, #059669 100%);
      color: #fff;
      border: none;
      padding: 12px;
      border-radius: 10px;
      font-weight: 700;
      font-size: 14px;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: transform 0.15s, box-shadow 0.15s;
    }}
    .btn-approve:hover {{
      transform: scale(1.02);
      box-shadow: 0 4px 16px rgba(16, 185, 129, 0.4);
    }}
    .btn-pass {{
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid var(--card-border);
      color: var(--text-muted);
      padding: 12px 16px;
      border-radius: 10px;
      font-weight: 600;
      font-size: 14px;
      cursor: pointer;
      transition: background 0.15s;
    }}
    .btn-pass:hover {{
      background: rgba(239, 68, 68, 0.2);
      color: #f87171;
    }}
    .btn-profile {{
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid var(--card-border);
      color: #fff;
      padding: 12px 14px;
      border-radius: 10px;
      text-decoration: none;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 14px;
      transition: background 0.15s;
    }}
    .btn-profile:hover {{
      background: rgba(255, 255, 255, 0.15);
    }}

    .sticky-bar {{
      position: fixed;
      bottom: 24px;
      left: 50%;
      transform: translateX(-50%);
      background: rgba(15, 23, 42, 0.95);
      border: 1px solid rgba(255, 255, 255, 0.15);
      padding: 14px 28px;
      border-radius: 40px;
      display: flex;
      align-items: center;
      gap: 24px;
      box-shadow: 0 10px 40px rgba(0, 0, 0, 0.8);
      backdrop-filter: blur(16px);
      z-index: 100;
    }}
    .sticky-count {{
      font-size: 15px;
      font-weight: 600;
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .count-pill {{
      background: var(--emerald);
      color: #000;
      padding: 4px 12px;
      border-radius: 12px;
      font-weight: 800;
      font-size: 14px;
    }}
    .sticky-btn {{
      background: linear-gradient(135deg, #38bdf8 0%, #0284c7 100%);
      color: #000;
      border: none;
      padding: 10px 22px;
      border-radius: 20px;
      font-weight: 800;
      font-size: 14px;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 8px;
      transition: transform 0.2s, box-shadow 0.2s;
    }}
    .sticky-btn:hover {{ transform: scale(1.03); box-shadow: 0 4px 20px rgba(56, 189, 248, 0.4); }}
  </style>
</head>
<body>

  <div class="nav-tabs">
    <a href="Shaadi_Live_Dashboard.html" class="nav-tab">⚡ Batch 1-5 Live Dashboard</a>
    <a href="Shaadi_Before_Batch_Dashboard.html" class="nav-tab">📜 Before-Batch Manual Outreach</a>
    <a href="Shaadi_Visual_Curation_Deck.html" class="nav-tab active">👑 Visual Curation Deck (5'7" - 5'11")</a>
  </div>

  <div class="header">
    <div>
      <h1>Tall Elite Visual Curation Deck</h1>
      <p class="subtitle">Reviewing <strong>{len(candidates)}</strong> Pan-India candidates (Height 5'7"–5'11", Non-SC, Income ≥15LPA or Corporate/Undisclosed)</p>
    </div>
    <div style="text-align: right; font-size: 13px; color: var(--text-muted);">
      <div>Curated for: <strong>Pradeep Thallapelly (6'0", Senior Data Engineer)</strong></div>
      <div>Scouted: <strong>{datetime.now().strftime('%Y-%m-%d %H:%M:%S IST')}</strong></div>
    </div>
  </div>

  <div class="kpi-row">
    <div class="kpi-card">
      <div class="kpi-label">Candidates Harvested</div>
      <div class="kpi-val" style="color: var(--primary);">{len(candidates)}</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Height 5'7" - 5'11"</div>
      <div class="kpi-val" style="color: var(--pink);">100%</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Top Kundali (≥28 Gunas)</div>
      <div class="kpi-val" style="color: var(--amber);">{sum(1 for c in candidates if c['kundali_score'] >= 28)}</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">❤️ Currently Approved</div>
      <div class="kpi-val" id="approvedKpi" style="color: var(--emerald);">0</div>
    </div>
  </div>

  <div class="filters-bar">
    <input type="text" id="searchInput" class="search-input" placeholder="Search by name, city, caste, company, college, profession..." oninput="filterCards()">
    
    <div style="display: flex; gap: 6px; flex-wrap: wrap;">
      <button class="pill-btn active" onclick="setRegionFilter('all', this)">All Regions</button>
      <button class="pill-btn" onclick="setRegionFilter('North', this)">North</button>
      <button class="pill-btn" onclick="setRegionFilter('West', this)">West</button>
      <button class="pill-btn" onclick="setRegionFilter('South', this)">South</button>
      <button class="pill-btn" onclick="setRegionFilter('East', this)">East</button>
      <button class="pill-btn" onclick="setRegionFilter('Abroad', this)">Abroad</button>
    </div>

    <div style="display: flex; gap: 6px; flex-wrap: wrap;">
      <button class="pill-btn active" onclick="setIncomeFilter('all', this)">All Incomes</button>
      <button class="pill-btn" onclick="setIncomeFilter('disclosed', this)">💰 Disclosed (≥15L)</button>
      <button class="pill-btn" onclick="setIncomeFilter('undisclosed', this)">🔒 Undisclosed</button>
    </div>

    <div style="display: flex; gap: 6px; flex-wrap: wrap;">
      <button class="pill-btn active" onclick="setAstroFilter('all', this)">All Scores</button>
      <button class="pill-btn" onclick="setAstroFilter('uttama', this)">🪐 Uttama (≥28)</button>
    </div>

    <div style="display: flex; gap: 6px; flex-wrap: wrap;">
      <button class="pill-btn" onclick="setStatusFilter('approved', this)">❤️ Approved (<span id="btnApprovedCount">0</span>)</button>
      <button class="pill-btn" onclick="setStatusFilter('pending', this)">⏳ Pending</button>
    </div>
  </div>

  <div class="deck-grid" id="deckContainer"></div>

  <div class="sticky-bar">
    <div class="sticky-count">
      <span>Curated Selection:</span>
      <span class="count-pill" id="stickyCount">0 Candidates Approved</span>
    </div>
    <button class="sticky-btn" onclick="exportApprovedBatch()">
      <span>🚀 Save & Prepare Approved Batch</span>
    </button>
  </div>

  <script>
    const candidates = {json.dumps(candidates, ensure_ascii=False)};
    
    // Load existing approved from localStorage if any
    let approvedPids = new Set(JSON.parse(localStorage.getItem('shaadi_approved_pids') || '[]'));
    let passedPids = new Set(JSON.parse(localStorage.getItem('shaadi_passed_pids') || '[]'));
    let currentPhotoIndices = {{}};

    let regionFilter = 'all';
    let incomeFilter = 'all';
    let astroFilter = 'all';
    let statusFilter = 'all';

    function renderDeck() {{
      const container = document.getElementById('deckContainer');
      const search = document.getElementById('searchInput').value.toLowerCase().trim();

      const filtered = candidates.filter(c => {{
        if (regionFilter !== 'all' && c.region_tag !== regionFilter) return false;
        if (astroFilter === 'uttama' && c.kundali_score < 28) return false;
        
        if (incomeFilter === 'disclosed' && c.income.includes('Undisclosed')) return false;
        if (incomeFilter === 'undisclosed' && !c.income.includes('Undisclosed')) return false;

        const isApp = approvedPids.has(c.profile_id);
        const isPass = passedPids.has(c.profile_id);
        
        if (statusFilter === 'approved' && !isApp) return false;
        if (statusFilter === 'pending' && (isApp || isPass)) return false;

        if (search) {{
          const txt = `${{c.full_name}} ${{c.city}} ${{c.state}} ${{c.caste}} ${{c.occupation}} ${{c.education}} ${{c.company}} ${{c.college}} ${{c.height_str}}`.toLowerCase();
          return txt.includes(search);
        }}
        return true;
      }});

      if (!filtered.length) {{
        container.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 60px; color: #64748b; font-size: 16px;">No candidates match your selected filters.</div>';
        updateCounts();
        return;
      }}

      container.innerHTML = filtered.map(c => {{
        const pid = c.profile_id;
        const photos = c.photo_urls;
        if (currentPhotoIndices[pid] === undefined) currentPhotoIndices[pid] = 0;
        const curIdx = currentPhotoIndices[pid];
        const curPhoto = photos[curIdx] || c.primary_photo;
        const isApp = approvedPids.has(pid);
        const isPass = passedPids.has(pid);

        return `
          <div class="candidate-card ${{isApp ? 'is-approved' : ''}} ${{isPass ? 'is-passed' : ''}}" id="card-${{pid}}">
            <div class="photo-container">
              <img src="${{curPhoto}}" class="main-photo" id="photo-${{pid}}" alt="${{c.full_name}}">
              
              <div class="photo-badge">
                📷 ${{curIdx + 1}} / ${{photos.length}}
              </div>

              <div class="height-badge">
                📏 ${{c.height_str}}
              </div>

              ${{photos.length > 1 ? `
                <button class="photo-btn prev" onclick="prevPhoto('${{pid}}', event)">‹</button>
                <button class="photo-btn next" onclick="nextPhoto('${{pid}}', event)">›</button>
                <div class="photo-nav">
                  ${{photos.map((_, i) => `<div class="photo-dot ${{i === curIdx ? 'active' : ''}}" onclick="goToPhoto('${{pid}}', ${{i}}, event)"></div>`).join('')}}
                </div>
              ` : ''}}
            </div>

            <div class="card-body">
              <div class="name-row">
                <span class="candidate-name">${{c.full_name}}</span>
                <span class="candidate-age">${{c.age}} yrs</span>
              </div>

              <div class="detail-tag-row">
                <span class="tag" style="background: rgba(236, 72, 153, 0.15); color: #f472b6; font-weight: 700;">📍 ${{c.city || 'India'}} (${{c.region_tag}})</span>
                <span class="tag">🧬 ${{c.caste}}</span>
                <span class="tag tag-astro">🪐 ${{c.kundali_score}}/36 (${{c.astro_tier}})</span>
                <span class="tag tag-career">💼 ${{c.occupation}}</span>
                ${{c.company ? `<span class="tag" style="background: rgba(56, 189, 248, 0.15); color: #38bdf8;">🏢 ${{c.company}}</span>` : ''}}
                <span class="tag tag-income">💰 ${{c.income}}</span>
                ${{c.education ? `<span class="tag">🎓 ${{c.education}}</span>` : ''}}
                ${{c.college ? `<span class="tag">🏫 ${{c.college}}</span>` : ''}}
              </div>

              ${{c.about ? `<div class="bio-snippet">"${{c.about}}"</div>` : ''}}

              <div class="actions-row">
                <button class="btn-approve" onclick="toggleApprove('${{pid}}')">
                  ${{isApp ? '✅ Approved' : '❤️ Approve'}}
                </button>
                <button class="btn-pass" onclick="togglePass('${{pid}}')">
                  ${{isPass ? 'Undo' : '✕ Pass'}}
                </button>
                <a href="${{c.profile_url}}" target="_blank" class="btn-profile" title="View on Shaadi.com">👤</a>
              </div>
            </div>
          </div>
        `;
      }}).join('');

      updateCounts();
    }}

    function prevPhoto(pid, e) {{
      e.stopPropagation();
      const cand = candidates.find(c => c.profile_id === pid);
      if (!cand) return;
      const total = cand.photo_urls.length;
      currentPhotoIndices[pid] = (currentPhotoIndices[pid] - 1 + total) % total;
      updatePhoto(pid);
    }}

    function nextPhoto(pid, e) {{
      e.stopPropagation();
      const cand = candidates.find(c => c.profile_id === pid);
      if (!cand) return;
      const total = cand.photo_urls.length;
      currentPhotoIndices[pid] = (currentPhotoIndices[pid] + 1) % total;
      updatePhoto(pid);
    }}

    function goToPhoto(pid, idx, e) {{
      e.stopPropagation();
      currentPhotoIndices[pid] = idx;
      updatePhoto(pid);
    }}

    function updatePhoto(pid) {{
      const cand = candidates.find(c => c.profile_id === pid);
      if (!cand) return;
      const img = document.getElementById(`photo-${{pid}}`);
      if (img) img.src = cand.photo_urls[currentPhotoIndices[pid]];
      renderDeck();
    }}

    function toggleApprove(pid) {{
      if (approvedPids.has(pid)) {{
        approvedPids.delete(pid);
      }} else {{
        approvedPids.add(pid);
        passedPids.delete(pid);
      }}
      saveState();
      renderDeck();
    }}

    function togglePass(pid) {{
      if (passedPids.has(pid)) {{
        passedPids.delete(pid);
      }} else {{
        passedPids.add(pid);
        approvedPids.delete(pid);
      }}
      saveState();
      renderDeck();
    }}

    function saveState() {{
      localStorage.setItem('shaadi_approved_pids', JSON.stringify([...approvedPids]));
      localStorage.setItem('shaadi_passed_pids', JSON.stringify([...passedPids]));
      updateCounts();
    }}

    function updateCounts() {{
      const count = approvedPids.size;
      document.getElementById('approvedKpi').innerText = count;
      document.getElementById('btnApprovedCount').innerText = count;
      document.getElementById('stickyCount').innerText = `${{count}} Candidates Approved`;
    }}

    function setRegionFilter(reg, btn) {{
      regionFilter = reg;
      document.querySelectorAll('.filters-bar .pill-btn').forEach(b => {{
        if (b.innerText.includes('North') || b.innerText.includes('West') || b.innerText.includes('South') || b.innerText.includes('East') || b.innerText.includes('Abroad') || b.innerText === 'All Regions') {{
          b.classList.remove('active');
        }}
      }});
      btn.classList.add('active');
      renderDeck();
    }}

    function setIncomeFilter(inc, btn) {{
      incomeFilter = inc;
      btn.parentElement.querySelectorAll('.pill-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      renderDeck();
    }}

    function setAstroFilter(ast, btn) {{
      astroFilter = ast;
      btn.parentElement.querySelectorAll('.pill-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      renderDeck();
    }}

    function setStatusFilter(stat, btn) {{
      statusFilter = statusFilter === stat ? 'all' : stat;
      btn.parentElement.querySelectorAll('.pill-btn').forEach(b => b.classList.remove('active'));
      if (statusFilter !== 'all') btn.classList.add('active');
      renderDeck();
    }}

    function filterCards() {{
      renderDeck();
    }}

    function exportApprovedBatch() {{
      const approvedList = candidates.filter(c => approvedPids.has(c.profile_id));
      if (!approvedList.length) {{
        alert("Please tap '❤️ Approve' on at least one candidate before exporting!");
        return;
      }}
      
      const jsonStr = JSON.stringify(approvedList, null, 2);
      const blob = new Blob([jsonStr], {{ type: 'application/json' }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `shaadi_approved_batch_${{new Date().toISOString().slice(0,10)}}.json`;
      a.click();

      alert(`✅ ${{approvedList.length}} candidates saved! You can now notify Antigravity to dispatch invitations to this curated batch.`);
    }}

    renderDeck();
  </script>
</body>
</html>
"""

with open(OUT_HTML, 'w', encoding='utf-8') as f:
    f.write(html)
with open(DOCS_HTML, 'w', encoding='utf-8') as f:
    f.write(html)

print(f"Generated Visual Curation Deck at:")
print(f"  1. {OUT_HTML}")
print(f"  2. {DOCS_HTML}")
