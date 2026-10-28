#!/usr/bin/env python3
"""
Generates the Interactive Visual Curation Deck (Shaadi_Visual_Curation_Deck.html)
Features:
- Tier 1: High Profiles First (>15 LPA Salary & Working)
- Tier 2: Balanced Working Professionals (10-15 LPA or Corporate Undisclosed)
- Tier 3: Visual & Cultural Gems (The Pratyusha Exception - Visual Score >= 85)
- Neural Visual AI Scoring (YuNet facial detection, smile warmth, sharpness, lighting)
- Interactive Photo Carousel, WhatsApp Biodata Pitch Generator, 1-Click Approve/Pass
"""

import os
import json
import shutil
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data/high_profile_visual_matches.json')
FALLBACK_DATA = os.path.join(BASE_DIR, 'src/apps/shaadi-profile-toolkit/data/tall_elite_candidates.json')
OUT_HTML = os.path.join(BASE_DIR, 'Shaadi_Visual_Curation_Deck.html')
DOCS_HTML = os.path.expanduser('~/Documents/Shaadi_Visual_Curation_Deck.html')

if os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        candidates = json.load(f)
else:
    with open(FALLBACK_DATA, 'r', encoding='utf-8') as f:
        candidates = json.load(f)

# Compute KPIs
total_count = len(candidates)
t1_count = sum(1 for c in candidates if c.get('tier_rank') == 1)
t2_count = sum(1 for c in candidates if c.get('tier_rank') == 2)
t3_count = sum(1 for c in candidates if c.get('tier_rank') == 3)
tall_count = sum(1 for c in candidates if c.get('is_tall') or c.get('height_inches', 0) >= 67)
top_astro_count = sum(1 for c in candidates if c.get('kundali_score', 0) >= 28.0)
radiant_vis_count = sum(1 for c in candidates if c.get('visual_score', 0) >= 85)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
  <meta name="apple-mobile-web-app-title" content="Shaadi Visual Deck">
  <meta name="theme-color" content="#0b0f19">
  
  <link rel="icon" type="image/png" sizes="32x32" href="favicon.png">
  <link rel="icon" type="image/png" sizes="192x192" href="shaadi_app_icon_192.png">
  <link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
  <title>Shaadi.com High-Profile Visual AI Curation Deck</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #090d16;
      --card-bg: rgba(18, 24, 38, 0.92);
      --card-border: rgba(255, 255, 255, 0.08);
      --primary: #38bdf8;
      --pink: #ec4899;
      --emerald: #10b981;
      --amber: #f59e0b;
      --purple: #a855f7;
      --text: #f8fafc;
      --text-muted: #94a3b8;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Plus Jakarta Sans', sans-serif;
      background: radial-gradient(circle at 10% 20%, #0d1322 0%, #080c14 100%);
      color: var(--text);
      min-height: 100vh;
      padding: 20px;
      padding-bottom: 120px;
    }}
    .nav-tabs {{
      display: flex;
      gap: 12px;
      margin-bottom: 24px;
      border-bottom: 1px solid var(--card-border);
      padding-bottom: 12px;
      flex-wrap: wrap;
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
      margin-bottom: 24px;
      flex-wrap: wrap;
      gap: 16px;
    }}
    h1 {{
      font-family: 'Outfit', sans-serif;
      font-size: 26px;
      font-weight: 800;
      background: linear-gradient(135deg, #fff 0%, #38bdf8 60%, #ec4899 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      margin-bottom: 6px;
    }}
    .subtitle {{
      color: var(--text-muted);
      font-size: 14px;
    }}
    .kpi-row {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px;
      margin-bottom: 24px;
    }}
    .kpi-card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      padding: 16px;
      border-radius: 12px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.2);
      backdrop-filter: blur(10px);
      position: relative;
      overflow: hidden;
    }}
    .kpi-card::before {{
      content: '';
      position: absolute;
      top: 0; left: 0; right: 0; height: 3px;
      background: linear-gradient(90deg, #38bdf8, #a855f7);
    }}
    .kpi-label {{
      font-size: 12px;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.5px;
      margin-bottom: 6px;
    }}
    .kpi-val {{
      font-family: 'Outfit', sans-serif;
      font-size: 26px;
      font-weight: 800;
    }}

    .filters-bar {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      padding: 16px;
      border-radius: 14px;
      margin-bottom: 28px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }}
    .search-input {{
      width: 100%;
      background: rgba(11, 15, 25, 0.8);
      border: 1px solid rgba(255, 255, 255, 0.12);
      color: #fff;
      padding: 12px 18px;
      border-radius: 10px;
      font-size: 14px;
      outline: none;
      transition: border-color 0.2s;
    }}
    .search-input:focus {{
      border-color: var(--primary);
    }}
    .pill-btn {{
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid rgba(255, 255, 255, 0.08);
      color: var(--text-muted);
      padding: 6px 14px;
      border-radius: 20px;
      font-size: 13px;
      cursor: pointer;
      transition: all 0.2s;
      font-weight: 500;
    }}
    .pill-btn:hover {{
      background: rgba(255, 255, 255, 0.1);
      color: #fff;
    }}
    .pill-btn.active {{
      background: rgba(56, 189, 248, 0.2);
      border-color: var(--primary);
      color: #fff;
      font-weight: 600;
    }}
    .pill-btn.active-t1 {{
      background: rgba(245, 158, 11, 0.25);
      border-color: var(--amber);
      color: #fde68a;
    }}
    .pill-btn.active-t2 {{
      background: rgba(56, 189, 248, 0.25);
      border-color: var(--primary);
      color: #bae6fd;
    }}
    .pill-btn.active-t3 {{
      background: rgba(236, 72, 153, 0.25);
      border-color: var(--pink);
      color: #fbcfe8;
    }}

    .deck-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
      gap: 24px;
    }}
    .candidate-card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 18px;
      overflow: hidden;
      box-shadow: 0 10px 30px rgba(0,0,0,0.3);
      display: flex;
      flex-direction: column;
      position: relative;
      transition: transform 0.25s, box-shadow 0.25s, border-color 0.25s;
    }}
    .candidate-card:hover {{
      transform: translateY(-4px);
      box-shadow: 0 16px 40px rgba(0,0,0,0.5);
      border-color: rgba(56, 189, 248, 0.35);
    }}
    .candidate-card.is-t1 {{
      border: 1px solid rgba(245, 158, 11, 0.4);
    }}
    .candidate-card.is-t3 {{
      border: 1px solid rgba(236, 72, 153, 0.35);
    }}
    .card-photo-box {{
      width: 100%;
      height: 440px;
      background: #060911;
      position: relative;
      overflow: hidden;
    }}
    .card-img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center 20%;
      cursor: pointer;
      transition: transform 0.3s ease;
    }}
    .card-img:hover {{
      transform: scale(1.03);
    }}
    .photo-overlay {{
      position: absolute;
      top: 0; left: 0; right: 0;
      padding: 12px 14px;
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      background: linear-gradient(180deg, rgba(0,0,0,0.7) 0%, transparent 100%);
      pointer-events: none;
    }}
    .badge-stack {{
      display: flex;
      flex-direction: column;
      gap: 6px;
      pointer-events: auto;
    }}
    .tier-badge {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 12px;
      border-radius: 20px;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      backdrop-filter: blur(8px);
    }}
    .tier-badge.t1 {{
      background: linear-gradient(135deg, rgba(245, 158, 11, 0.95), rgba(217, 119, 6, 0.95));
      color: #fff;
      box-shadow: 0 2px 10px rgba(245, 158, 11, 0.4);
    }}
    .tier-badge.t2 {{
      background: linear-gradient(135deg, rgba(56, 189, 248, 0.9), rgba(14, 165, 233, 0.9));
      color: #fff;
      box-shadow: 0 2px 10px rgba(56, 189, 248, 0.3);
    }}
    .tier-badge.t3 {{
      background: linear-gradient(135deg, rgba(236, 72, 153, 0.95), rgba(168, 85, 247, 0.95));
      color: #fff;
      box-shadow: 0 2px 10px rgba(236, 72, 153, 0.4);
    }}
    .visual-score-badge {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      background: rgba(15, 23, 42, 0.85);
      border: 1px solid rgba(255, 255, 255, 0.2);
      padding: 4px 10px;
      border-radius: 16px;
      font-size: 12px;
      font-weight: 700;
      color: #f8fafc;
      backdrop-filter: blur(8px);
    }}
    .tall-badge {{
      background: linear-gradient(135deg, #10b981, #059669);
      color: #fff;
      padding: 4px 10px;
      border-radius: 16px;
      font-size: 11px;
      font-weight: 700;
    }}
    .salary-badge {{
      background: rgba(16, 185, 129, 0.2);
      border: 1px solid rgba(16, 185, 129, 0.5);
      color: #6ee7b7;
      padding: 4px 10px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 700;
    }}

    .photo-nav {{
      position: absolute;
      bottom: 12px;
      left: 12px; right: 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      pointer-events: none;
    }}
    .photo-nav button {{
      pointer-events: auto;
      background: rgba(15, 23, 42, 0.8);
      border: 1px solid rgba(255, 255, 255, 0.2);
      color: #fff;
      width: 32px; height: 32px;
      border-radius: 50%;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: all 0.2s;
    }}
    .photo-nav button:hover {{
      background: var(--primary);
      color: #090d16;
    }}
    .photo-counter {{
      background: rgba(15, 23, 42, 0.85);
      padding: 3px 8px;
      border-radius: 10px;
      font-size: 11px;
      color: #fff;
      border: 1px solid rgba(255, 255, 255, 0.15);
    }}

    .card-body {{
      padding: 18px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      flex-grow: 1;
    }}
    .name-row {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
    }}
    .candidate-name {{
      font-family: 'Outfit', sans-serif;
      font-size: 20px;
      font-weight: 700;
      color: #fff;
    }}
    .candidate-meta {{
      font-size: 13px;
      color: var(--text-muted);
    }}
    .info-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      background: rgba(255, 255, 255, 0.02);
      border: 1px solid rgba(255, 255, 255, 0.05);
      padding: 12px;
      border-radius: 10px;
      font-size: 12px;
    }}
    .info-item span:first-child {{
      color: var(--text-muted);
      display: block;
      margin-bottom: 2px;
      font-size: 11px;
    }}
    .info-item span:last-child {{
      color: #fff;
      font-weight: 600;
    }}
    .astro-pill {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: rgba(168, 85, 247, 0.12);
      border: 1px solid rgba(168, 85, 247, 0.3);
      padding: 8px 12px;
      border-radius: 10px;
      font-size: 12px;
    }}
    .astro-gunas {{
      font-weight: 700;
      color: #d8b4fe;
    }}
    .card-actions {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
      margin-top: auto;
      padding-top: 10px;
    }}
    .btn-action {{
      padding: 10px 14px;
      border-radius: 10px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: all 0.2s;
      border: none;
      text-decoration: none;
    }}
    .btn-approve {{
      background: rgba(16, 185, 129, 0.2);
      border: 1px solid rgba(16, 185, 129, 0.4);
      color: #34d399;
    }}
    .btn-approve:hover, .btn-approve.approved {{
      background: var(--emerald);
      color: #fff;
      border-color: var(--emerald);
      box-shadow: 0 4px 15px rgba(16, 185, 129, 0.4);
    }}
    .btn-pitch {{
      background: rgba(56, 189, 248, 0.15);
      border: 1px solid rgba(56, 189, 248, 0.35);
      color: #7dd3fc;
    }}
    .btn-pitch:hover {{
      background: var(--primary);
      color: #090d16;
    }}

    .sticky-bar {{
      position: fixed;
      bottom: 20px;
      left: 50%;
      transform: translateX(-50%);
      background: rgba(15, 23, 42, 0.95);
      border: 1px solid rgba(56, 189, 248, 0.4);
      backdrop-filter: blur(16px);
      padding: 14px 28px;
      border-radius: 40px;
      display: flex;
      align-items: center;
      gap: 24px;
      box-shadow: 0 10px 40px rgba(0,0,0,0.6);
      z-index: 1000;
    }}
    .sticky-btn {{
      background: linear-gradient(135deg, #10b981, #059669);
      border: none;
      color: #fff;
      padding: 10px 22px;
      border-radius: 20px;
      font-size: 14px;
      font-weight: 700;
      cursor: pointer;
      transition: all 0.2s;
    }}
    .sticky-btn:hover {{
      transform: scale(1.03);
      box-shadow: 0 4px 20px rgba(16, 185, 129, 0.5);
    }}

    /* Modal for Full Resolution & WhatsApp Pitch */
    .modal-overlay {{
      display: none;
      position: fixed;
      top: 0; left: 0; right: 0; bottom: 0;
      background: rgba(0,0,0,0.85);
      backdrop-filter: blur(8px);
      z-index: 2000;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }}
    .modal-box {{
      background: #111827;
      border: 1px solid rgba(255,255,255,0.15);
      border-radius: 18px;
      max-width: 650px;
      width: 100%;
      padding: 24px;
      box-shadow: 0 20px 50px rgba(0,0,0,0.7);
      position: relative;
    }}
    .modal-close {{
      position: absolute;
      top: 18px; right: 20px;
      background: transparent;
      border: none;
      color: var(--text-muted);
      font-size: 24px;
      cursor: pointer;
    }}
    .pitch-textarea {{
      width: 100%;
      height: 240px;
      background: #090d16;
      border: 1px solid rgba(255,255,255,0.1);
      color: #f8fafc;
      padding: 14px;
      border-radius: 10px;
      font-family: inherit;
      font-size: 13px;
      line-height: 1.5;
      resize: vertical;
      margin: 16px 0;
    }}
  </style>
</head>
<body>

  <!-- Navigation -->
  <div class="nav-tabs">
    <a href="Shaadi_Next_200_Queue.html" class="nav-tab">🚀 Next 200 Queue (Validate & Replace)</a>
    <a href="Shaadi_Visual_Curation_Deck.html" class="nav-tab active">🌟 High-Profile Visual Curation Deck</a>
    <a href="Shaadi_Live_Dashboard.html" class="nav-tab">⚡ Live Outreach Tracker (289 Sent)</a>
    <a href="Shaadi_180_Elite_33_Gunas_Review.html" class="nav-tab" style="color: #f59e0b; font-weight: bold;">⭐ Elite 180 (33.0 Gunas)</a>
    <a href="Shaadi_Before_Batch_Dashboard.html" class="nav-tab">📋 Manual Before-Batch (421 Candidates)</a>
    <a href="dashboard.html" class="nav-tab">📊 Executive Analytics</a>
  </div>

  <!-- Header -->
  <div class="header">
    <div>
      <h1>High-Profile Visual AI Curation Deck</h1>
      <div class="subtitle">AI Looks Scoring (YuNet Neural Face Detection) + High Profiles First (>15 LPA & Working) + Fallback Gems</div>
    </div>
  </div>

  <!-- KPI Cards -->
  <div class="kpi-row">
    <div class="kpi-card">
      <div class="kpi-label">⭐ Tier 1: High Profiles (>15 LPA & Working)</div>
      <div class="kpi-val" style="color: var(--amber);">{t1_count} Candidates</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">✨ Tier 2: Balanced Working</div>
      <div class="kpi-val" style="color: var(--primary);">{t2_count} Candidates</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">🌸 Tier 3: Visual & Cultural Gems</div>
      <div class="kpi-val" style="color: var(--pink);">{t3_count} Candidates</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">👑 Tall Candidates (5'7"+)</div>
      <div class="kpi-val" style="color: var(--emerald);">{tall_count} Profiles</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">❤️ Approved by You</div>
      <div class="kpi-val" id="approvedKpi" style="color: #34d399;">0</div>
    </div>
  </div>

  <!-- Filter Controls -->
  <div class="filters-bar">
    <input type="text" id="searchInput" class="search-input" placeholder="Search by name, profession, company, salary, caste, city..." oninput="applyFilters()">
    
    <div style="display: flex; gap: 8px; flex-wrap: wrap;">
      <button class="pill-btn active" id="btnTierAll" onclick="setTierFilter('all', this)">All Profiles ({total_count})</button>
      <button class="pill-btn" id="btnTier1" onclick="setTierFilter(1, this)">⭐ Tier 1: High Profiles ({t1_count})</button>
      <button class="pill-btn" id="btnTier2" onclick="setTierFilter(2, this)">✨ Tier 2: Balanced Working ({t2_count})</button>
      <button class="pill-btn" id="btnTier3" onclick="setTierFilter(3, this)">🌸 Tier 3: Visual Gems ({t3_count})</button>
      <button class="pill-btn" id="btnTall" onclick="toggleTallFilter(this)">👑 Tall Only (5'7"+)</button>
      <button class="pill-btn" id="btnAstro" onclick="toggleAstroFilter(this)">🪐 Uttama Kundali (≥28)</button>
      <button class="pill-btn" id="btnApprovedOnly" onclick="toggleApprovedFilter(this)">❤️ Approved Only (<span id="btnApprovedCount">0</span>)</button>
    </div>
  </div>

  <!-- Cards Grid -->
  <div class="deck-grid" id="cardsContainer"></div>

  <!-- Sticky Footer Action -->
  <div class="sticky-bar">
    <div>
      <span style="color: var(--text-muted); font-size: 13px;">Selected for Connection: </span>
      <strong id="stickyApprovedCount" style="color: #34d399; font-size: 16px;">0 Approved</strong>
    </div>
    <button class="sticky-btn" onclick="exportApprovedProfiles()">
      🚀 Queue Approved for Batch Outreach
    </button>
  </div>

  <!-- WhatsApp Outreach Modal -->
  <div class="modal-overlay" id="pitchModal">
    <div class="modal-box">
      <button class="modal-close" onclick="closePitchModal()">&times;</button>
      <h3 style="font-family: 'Outfit'; font-size: 20px; color: #fff; margin-bottom: 6px;">WhatsApp / Biodata Pitch Generator</h3>
      <p style="color: var(--text-muted); font-size: 13px;" id="pitchRecipient"></p>
      <textarea class="pitch-textarea" id="pitchContent"></textarea>
      <div style="display: flex; justify-content: flex-end; gap: 10px;">
        <button class="btn-action" style="background: rgba(255,255,255,0.1); color: #fff;" onclick="copyPitch()">📋 Copy Message</button>
        <button class="btn-action" style="background: var(--emerald); color: #fff;" onclick="openShaadiProfile()">🌐 Open Shaadi Profile</button>
      </div>
    </div>
  </div>

  <script>
    const candidates = {json.dumps(candidates, ensure_ascii=False)};
    let approvedPids = new Set(JSON.parse(localStorage.getItem('shaadi_visual_approved') || '[]'));
    let currentPhotoIndices = {{}};
    let activeTier = 'all';
    let filterTallOnly = false;
    let filterAstroOnly = false;
    let filterApprovedOnly = false;
    let activeProfileForModal = null;

    function renderCards() {{
      const container = document.getElementById('cardsContainer');
      const search = document.getElementById('searchInput').value.toLowerCase().trim();
      
      const filtered = candidates.filter(c => {{
        if (activeTier !== 'all' && c.tier_rank !== activeTier) return false;
        if (filterTallOnly && !c.is_tall && c.height_inches < 67) return false;
        if (filterAstroOnly && c.kundali_score < 28.0) return false;
        if (filterApprovedOnly && !approvedPids.has(c.profile_id)) return false;
        
        if (search) {{
          const text = `${{c.full_name}} ${{c.occupation}} ${{c.company}} ${{c.income}} ${{c.caste}} ${{c.city}} ${{c.state}} ${{c.education}}`.toLowerCase();
          if (!text.includes(search)) return false;
        }}
        return true;
      }});

      if (filtered.length === 0) {{
        container.innerHTML = `
          <div style="grid-column: 1/-1; text-align: center; padding: 60px 20px; color: var(--text-muted);">
            <h3>No profiles match the active filter criteria.</h3>
            <p style="margin-top: 8px;">Try clearing filters or switching tiers above.</p>
          </div>
        `;
        return;
      }}

      container.innerHTML = filtered.map(c => {{
        const pid = c.profile_id;
        const photos = c.photo_urls && c.photo_urls.length > 0 ? c.photo_urls : [c.primary_photo];
        const curIdx = currentPhotoIndices[pid] || 0;
        const curPhoto = photos[curIdx] || photos[0];
        const isApproved = approvedPids.has(pid);
        
        let tierClass = c.tier_rank === 1 ? 'is-t1' : (c.tier_rank === 3 ? 'is-t3' : '');
        let tierBadgeClass = c.tier_rank === 1 ? 't1' : (c.tier_rank === 2 ? 't2' : 't3');
        let tierLabel = c.tier_rank === 1 ? '⭐ Tier 1: High Profile' : (c.tier_rank === 2 ? '✨ Tier 2: Balanced Working' : '🌸 Tier 3: Visual Gem');

        return `
          <div class="candidate-card ${{tierClass}}" id="card-${{pid}}">
            <div class="card-photo-box">
              <img src="${{curPhoto}}" class="card-img" alt="${{c.full_name}}" onclick="openPhotoDirect('${{curPhoto}}')" onerror="this.src='shaadi_app_icon.png'">
              
              <div class="photo-overlay">
                <div class="badge-stack">
                  <span class="tier-badge ${{tierBadgeClass}}">${{tierLabel}}</span>
                  <span class="visual-score-badge">👁️ Visual: ${{c.visual_score}}/100</span>
                </div>
                <div class="badge-stack" style="align-items: flex-end;">
                  ${{c.is_tall ? `<span class="tall-badge">👑 Tall ${{c.height_str}}</span>` : `<span class="visual-score-badge" style="font-size:11px;">📏 ${{c.height_str}}</span>`}}
                  <span class="salary-badge">${{c.income}}</span>
                </div>
              </div>

              ${{photos.length > 1 ? `
                <div class="photo-nav">
                  <button onclick="prevPhoto('${{pid}}', event)">&lsaquo;</button>
                  <span class="photo-counter">${{curIdx + 1}} / ${{photos.length}}</span>
                  <button onclick="nextPhoto('${{pid}}', event)">&rsaquo;</button>
                </div>
              ` : ''}}
            </div>

            <div class="card-body">
              <div class="name-row">
                <div class="candidate-name">${{c.full_name}}</div>
                <div class="candidate-meta">${{c.age}} yrs &bull; ${{c.mother_tongue}}</div>
              </div>

              <div class="info-grid">
                <div class="info-item">
                  <span>Profession</span>
                  <span>${{c.occupation || 'Employed'}}</span>
                </div>
                <div class="info-item">
                  <span>Company</span>
                  <span>${{c.company || 'Corporate'}}</span>
                </div>
                <div class="info-item">
                  <span>Education</span>
                  <span>${{c.education || 'Graduate'}}</span>
                </div>
                <div class="info-item">
                  <span>Location</span>
                  <span>${{c.city}}, ${{c.state}}</span>
                </div>
              </div>

              <div class="astro-pill">
                <span>🪐 Kundali Ashtakoot:</span>
                <span class="astro-gunas">${{c.kundali_score}} / 36 Gunas &bull; ${{c.astro_tier}}</span>
              </div>

              <div class="card-actions">
                <button class="btn-action btn-approve ${{isApproved ? 'approved' : ''}}" onclick="toggleApprove('${{pid}}')">
                  ${{isApproved ? '❤️ Shortlisted' : '🤍 Shortlist'}}
                </button>
                <button class="btn-action btn-pitch" onclick="openPitchModal('${{pid}}')">
                  💬 Message Pitch
                </button>
              </div>
            </div>
          </div>
        `;
      }}).join('');

      updateCounters();
    }}

    function prevPhoto(pid, e) {{
      e.stopPropagation();
      const cand = candidates.find(c => c.profile_id === pid);
      if (!cand || !cand.photo_urls) return;
      let idx = currentPhotoIndices[pid] || 0;
      idx = (idx - 1 + cand.photo_urls.length) % cand.photo_urls.length;
      currentPhotoIndices[pid] = idx;
      renderCards();
    }}

    function nextPhoto(pid, e) {{
      e.stopPropagation();
      const cand = candidates.find(c => c.profile_id === pid);
      if (!cand || !cand.photo_urls) return;
      let idx = currentPhotoIndices[pid] || 0;
      idx = (idx + 1) % cand.photo_urls.length;
      currentPhotoIndices[pid] = idx;
      renderCards();
    }}

    function openPhotoDirect(url) {{
      window.open(url, '_blank');
    }}

    function toggleApprove(pid) {{
      if (approvedPids.has(pid)) {{
        approvedPids.delete(pid);
      }} else {{
        approvedPids.add(pid);
      }}
      localStorage.setItem('shaadi_visual_approved', JSON.stringify([...approvedPids]));
      renderCards();
    }}

    function updateCounters() {{
      const count = approvedPids.size;
      document.getElementById('approvedKpi').innerText = count;
      document.getElementById('btnApprovedCount').innerText = count;
      document.getElementById('stickyApprovedCount').innerText = `${{count}} Approved`;
    }}

    function setTierFilter(tier, btn) {{
      activeTier = tier;
      document.querySelectorAll('#btnTierAll, #btnTier1, #btnTier2, #btnTier3').forEach(b => b.classList.remove('active', 'active-t1', 'active-t2', 'active-t3'));
      if (tier === 1) btn.classList.add('active', 'active-t1');
      else if (tier === 2) btn.classList.add('active', 'active-t2');
      else if (tier === 3) btn.classList.add('active', 'active-t3');
      else btn.classList.add('active');
      renderCards();
    }}

    function toggleTallFilter(btn) {{
      filterTallOnly = !filterTallOnly;
      btn.classList.toggle('active', filterTallOnly);
      renderCards();
    }}

    function toggleAstroFilter(btn) {{
      filterAstroOnly = !filterAstroOnly;
      btn.classList.toggle('active', filterAstroOnly);
      renderCards();
    }}

    function toggleApprovedFilter(btn) {{
      filterApprovedOnly = !filterApprovedOnly;
      btn.classList.toggle('active', filterApprovedOnly);
      renderCards();
    }}

    function applyFilters() {{
      renderCards();
    }}

    function openPitchModal(pid) {{
      const cand = candidates.find(c => c.profile_id === pid);
      if (!cand) return;
      activeProfileForModal = cand;

      const pitch = `Namaste Uncle & Aunty,

I came across ${{cand.full_name}}'s profile on Shaadi.com and was very glad to read about her background and education in ${{cand.education || 'Engineering'}}.

A few details about my background:
• Coming from neighboring Warangal with family roots in Hyderabad, I work as a Senior Data Engineer (remote) with an enterprise technology firm.
• With our families sharing traditional values, we hold deep respect for close family bonds, mutual encouragement, and simplicity in lifestyle.
• Astrologically, our horoscopes align at a high ${{cand.kundali_score}} / 36 Gunas with zero doshas.

We would be delighted to connect and share complete family biodatas and horoscopes to take the conversation forward. Wishing your family peace and happiness!

— Pradeep Thallapelly
+91-8886551138`;

      document.getElementById('pitchRecipient').innerText = `To: Parents of ${{cand.full_name}} (${{cand.profile_id}}) &bull; ${{cand.city}}, ${{cand.state}}`;
      document.getElementById('pitchContent').value = pitch;
      document.getElementById('pitchModal').style.display = 'flex';
    }}

    function closePitchModal() {{
      document.getElementById('pitchModal').style.display = 'none';
    }}

    function copyPitch() {{
      const text = document.getElementById('pitchContent').value;
      navigator.clipboard.writeText(text);
      alert('Message pitch copied to clipboard!');
    }}

    function openShaadiProfile() {{
      if (activeProfileForModal) {{
        window.open(activeProfileForModal.profile_url, '_blank');
      }}
    }}

    function exportApprovedProfiles() {{
      const approvedList = candidates.filter(c => approvedPids.has(c.profile_id));
      if (approvedList.length === 0) {{
        alert('Please shortlist at least 1 candidate first by clicking the ❤️ Shortlist button.');
        return;
      }}
      const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(approvedList, null, 2));
      const downloadAnchor = document.createElement('a');
      downloadAnchor.setAttribute("href", dataStr);
      downloadAnchor.setAttribute("download", `shaadi_curated_batch_${{new Date().toISOString().slice(0,10)}}.json`);
      document.body.appendChild(downloadAnchor);
      downloadAnchor.click();
      downloadAnchor.remove();
      alert(`Exported ${{approvedList.length}} approved profiles for next outreach run!`);
    }}

    // Initial render
    renderCards();
  </script>
</body>
</html>
"""

with open(OUT_HTML, 'w', encoding='utf-8') as f:
    f.write(html)
print(f"Generated {OUT_HTML} ({len(html)} bytes)")

try:
    shutil.copy2(OUT_HTML, DOCS_HTML)
    print(f"Copied to {DOCS_HTML}")
except Exception as e:
    print(f"Docs copy note: {e}")
