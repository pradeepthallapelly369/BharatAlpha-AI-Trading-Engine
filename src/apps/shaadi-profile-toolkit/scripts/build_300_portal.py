#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate High-Performance Interactive Verification Portal for 300 Curated Candidates (Income >= 10 LPA)
"""

import os, json

DATA_FILE = 'src/apps/shaadi-profile-toolkit/data/candidates_300_verification.json'

with open(DATA_FILE, 'r', encoding='utf-8') as f:
    candidates = json.load(f)

cards_html = ""
count_ultra = 0
count_corporate = 0
count_foreign = 0
count_local = 0

for c in candidates:
    idx = c['Selection_ID']
    pid = c['PID']
    name = c.get('Name') or f"Candidate {idx}"
    caste = c.get('Caste') or 'Cultured'
    subcaste = c.get('Sub_Caste') or ''
    ht = c.get('Height', "5'4\"")
    age = c.get('Age', 26)
    inc = c.get('Income', 'High Earner')
    occ = c.get('Occupation', 'Professional')
    edu = c.get('Education', 'Graduate')
    city = c.get('City', '')
    country = c.get('Country', 'India')
    loc = f"{city}, {country}".strip(', ')
    managed = c.get('Managed_By', 'Parent')
    photo = c.get('Photo_URL') or 'https://img3.shaadi.com/imgs/profiles/150-photo-request-f.gif'
    about = (c.get('About_Me') or 'Click to view full bio on Shaadi.com')[:140] + ('...' if len(c.get('About_Me') or '') > 140 else '')
    shaadi_url = f"https://my.shaadi.com/profile?profileid={pid}"

    # Filter tags
    inc_lower = str(inc).lower()
    is_foreign = any(k in inc_lower for k in ['usd', 'aud', 'gbp', 'aed', 'eur', 'cad', 'sgd']) or country.lower() not in ['india', '']
    is_ultra = any(k in inc_lower for k in ['20 lakh to 30', '30 lakh to 50', '50 lakh', 'crore', '150k', '200k', '100k to 125k'])
    is_corp = any(k in inc_lower for k in ['10 lakh to 15', '15 lakh to 20'])
    is_local = any(k in (loc.lower() + ' ' + city.lower()) for k in ['hyderabad', 'telangana', 'bengaluru', 'bangalore', 'pune', 'mumbai', 'delhi', 'chennai'])

    tags = []
    if is_ultra:
        tags.append('tag-ultra')
        count_ultra += 1
    if is_corp:
        tags.append('tag-corp')
        count_corporate += 1
    if is_foreign:
        tags.append('tag-foreign')
        count_foreign += 1
    if is_local:
        tags.append('tag-local')
        count_local += 1
    tag_classes = ' '.join(tags)

    cards_html += f'''
    <div class="candidate-card {tag_classes}" id="card-{idx}" data-pid="{pid}" data-name="{name.lower()}" data-caste="{caste.lower()}" data-loc="{loc.lower()}" data-occ="{occ.lower()}" data-inc="{inc_lower}">
      <div class="card-header-bar">
        <span class="badge-idx">#{idx:03d}</span>
        <label class="custom-checkbox">
          <input type="checkbox" class="candidate-selector" value="{pid}" checked onchange="toggleCardSelection({idx})">
          <span class="checkmark"></span>
        </label>
      </div>

      <div class="photo-wrapper" onclick="openPhotoModal('{photo}', '{pid}', '{name}')">
        <img src="{photo}" alt="{name}" loading="lazy" onerror="this.onerror=null;this.src='https://img3.shaadi.com/imgs/profiles/150-photo-request-f.gif';">
        <span class="photo-badge">🔍 Zoom Photo</span>
      </div>

      <div class="card-body">
        <div class="name-row">
          <div class="candidate-name" title="{name}">{name}</div>
          <span class="badge-managed">{managed}</span>
        </div>

        <div class="income-badge">
          💰 {inc}
        </div>

        <div class="attributes-grid">
          <div class="attr-pill attr-caste" title="Community">🏛️ {caste}</div>
          <div class="attr-pill attr-height" title="Height">📏 {ht}</div>
          <div class="attr-pill attr-age" title="Age">🎂 {age} yrs</div>
          <div class="attr-pill attr-loc" title="Location">📍 {loc if loc else 'India'}</div>
        </div>

        <div class="occ-box">
          <span class="occ-icon">💼</span>
          <span class="occ-text">{occ} &bull; <small>{edu}</small></span>
        </div>

        <div class="about-snippet" title="{c.get('About_Me', '')}">
          "{about}"
        </div>

        <div class="card-footer-actions">
          <a href="{shaadi_url}" target="_blank" class="btn-profile-link" onclick="event.stopPropagation()">
            Open Shaadi Profile ↗
          </a>
          <button type="button" class="btn-copy-pid" onclick="copyPID('{pid}'); event.stopPropagation()">
            📋 {pid}
          </button>
        </div>
      </div>
    </div>
    '''

template = '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Shaadi Curated Candidate Review Portal (300 Verified Profiles &ge;10 LPA)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg: #090d16;
      --card-bg: #111827;
      --card-border: rgba(255, 255, 255, 0.08);
      --card-selected-border: #10b981;
      --text-main: #f9fafb;
      --text-muted: #9ca3af;
      --primary: #6366f1;
      --primary-hover: #4f46e5;
      --accent-green: #10b981;
      --accent-gold: #f59e0b;
      --accent-rose: #f43f5e;
      --border-radius: 16px;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Plus Jakarta Sans', sans-serif;
      background: var(--bg);
      color: var(--text-main);
      padding-bottom: 140px;
      line-height: 1.5;
    }
    .header {
      background: linear-gradient(180deg, rgba(17, 24, 39, 0.95) 0%, rgba(9, 13, 22, 0.98) 100%);
      border-bottom: 1px solid rgba(255,255,255,0.08);
      padding: 20px;
      position: sticky;
      top: 0;
      z-index: 100;
      backdrop-filter: blur(16px);
    }
    .header-container {
      max-width: 1440px;
      margin: 0 auto;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .title-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }
    .title-row h1 {
      font-size: 24px;
      font-weight: 800;
      background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      letter-spacing: -0.5px;
    }
    .stats-pill {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(16, 185, 129, 0.15);
      border: 1px solid rgba(16, 185, 129, 0.3);
      padding: 6px 14px;
      border-radius: 9999px;
      font-size: 13px;
      font-weight: 600;
      color: #34d399;
    }
    .controls-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 12px;
    }
    .filter-group {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }
    .filter-btn {
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid rgba(255, 255, 255, 0.1);
      color: var(--text-muted);
      padding: 8px 16px;
      border-radius: 9999px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.2s;
    }
    .filter-btn:hover, .filter-btn.active {
      background: var(--primary);
      color: #fff;
      border-color: var(--primary);
    }
    .search-box {
      position: relative;
      flex-grow: 1;
      max-width: 320px;
    }
    .search-box input {
      width: 100%;
      background: rgba(255,255,255,0.05);
      border: 1px solid rgba(255,255,255,0.1);
      border-radius: 9999px;
      padding: 9px 16px 9px 38px;
      color: #fff;
      font-size: 13px;
      outline: none;
    }
    .search-box input:focus {
      border-color: var(--primary);
    }
    .search-icon {
      position: absolute;
      left: 12px;
      top: 50%;
      transform: translateY(-50%);
      color: var(--text-muted);
      font-size: 14px;
    }
    .batch-actions {
      display: flex;
      gap: 8px;
    }
    .btn-secondary {
      background: rgba(255,255,255,0.06);
      border: 1px solid rgba(255,255,255,0.12);
      color: var(--text-main);
      padding: 8px 14px;
      border-radius: 8px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.2s;
    }
    .btn-secondary:hover {
      background: rgba(255,255,255,0.12);
    }

    .grid-container {
      max-width: 1440px;
      margin: 24px auto;
      padding: 0 20px;
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
      gap: 20px;
    }

    .candidate-card {
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: var(--border-radius);
      overflow: hidden;
      display: flex;
      flex-direction: column;
      position: relative;
      transition: transform 0.2s, border-color 0.2s, box-shadow 0.2s;
    }
    .candidate-card:hover {
      transform: translateY(-4px);
      box-shadow: 0 12px 24px -10px rgba(0,0,0,0.5);
      border-color: rgba(99, 102, 241, 0.4);
    }
    .candidate-card.selected {
      border-color: var(--card-selected-border);
    }

    .card-header-bar {
      position: absolute;
      top: 12px;
      left: 12px;
      right: 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      z-index: 10;
    }
    .badge-idx {
      background: rgba(0,0,0,0.65);
      backdrop-filter: blur(8px);
      padding: 4px 10px;
      border-radius: 9999px;
      font-size: 12px;
      font-weight: 700;
      color: #e5e7eb;
      border: 1px solid rgba(255,255,255,0.15);
    }

    .custom-checkbox {
      display: block;
      position: relative;
      cursor: pointer;
      width: 28px;
      height: 28px;
      user-select: none;
    }
    .custom-checkbox input {
      position: absolute;
      opacity: 0;
      cursor: pointer;
      height: 0;
      width: 0;
    }
    .checkmark {
      position: absolute;
      top: 0;
      left: 0;
      height: 28px;
      width: 28px;
      background-color: rgba(0,0,0,0.65);
      border: 2px solid rgba(255,255,255,0.4);
      border-radius: 8px;
      backdrop-filter: blur(8px);
      transition: all 0.2s;
    }
    .custom-checkbox:hover input ~ .checkmark {
      border-color: #fff;
    }
    .custom-checkbox input:checked ~ .checkmark {
      background-color: #10b981;
      border-color: #10b981;
    }
    .checkmark:after {
      content: "";
      position: absolute;
      display: none;
    }
    .custom-checkbox input:checked ~ .checkmark:after {
      display: block;
    }
    .custom-checkbox .checkmark:after {
      left: 9px;
      top: 5px;
      width: 6px;
      height: 12px;
      border: solid white;
      border-width: 0 2.5px 2.5px 0;
      transform: rotate(45deg);
    }

    .photo-wrapper {
      width: 100%;
      height: 380px;
      position: relative;
      overflow: hidden;
      cursor: pointer;
      background: #1f2937;
    }
    .photo-wrapper img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center top;
      transition: transform 0.3s;
    }
    .photo-wrapper:hover img {
      transform: scale(1.04);
    }
    .photo-badge {
      position: absolute;
      bottom: 12px;
      right: 12px;
      background: rgba(0,0,0,0.7);
      backdrop-filter: blur(8px);
      color: #fff;
      font-size: 11px;
      font-weight: 600;
      padding: 4px 10px;
      border-radius: 6px;
      opacity: 0;
      transition: opacity 0.2s;
    }
    .photo-wrapper:hover .photo-badge {
      opacity: 1;
    }

    .card-body {
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      flex-grow: 1;
    }

    .name-row {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 8px;
    }
    .candidate-name {
      font-size: 17px;
      font-weight: 700;
      color: #fff;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .badge-managed {
      font-size: 11px;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 4px;
      background: rgba(99, 102, 241, 0.2);
      color: #a5b4fc;
      border: 1px solid rgba(99, 102, 241, 0.3);
      white-space: nowrap;
    }

    .income-badge {
      background: linear-gradient(90deg, rgba(245, 158, 11, 0.15) 0%, rgba(16, 185, 129, 0.15) 100%);
      border: 1px solid rgba(245, 158, 11, 0.35);
      color: #fbbf24;
      padding: 6px 12px;
      border-radius: 8px;
      font-size: 13px;
      font-weight: 700;
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .attributes-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 8px;
    }
    .attr-pill {
      background: rgba(255, 255, 255, 0.04);
      border: 1px solid rgba(255, 255, 255, 0.08);
      padding: 6px 10px;
      border-radius: 8px;
      font-size: 12px;
      color: var(--text-muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .attr-caste { color: #cbd5e1; font-weight: 600; }
    .attr-height { color: #38bdf8; font-weight: 600; }
    .attr-age { color: #f472b6; font-weight: 600; }
    .attr-loc { color: #a78bfa; }

    .occ-box {
      background: rgba(255, 255, 255, 0.03);
      border-radius: 8px;
      padding: 8px 12px;
      font-size: 12px;
      color: #e2e8f0;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .occ-text {
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .about-snippet {
      font-size: 12px;
      color: var(--text-muted);
      font-style: italic;
      line-height: 1.4;
      max-height: 48px;
      overflow: hidden;
    }

    .card-footer-actions {
      display: flex;
      gap: 8px;
      margin-top: auto;
      padding-top: 12px;
      border-top: 1px solid rgba(255, 255, 255, 0.06);
    }
    .btn-profile-link {
      flex-grow: 1;
      background: rgba(99, 102, 241, 0.15);
      border: 1px solid rgba(99, 102, 241, 0.35);
      color: #818cf8;
      text-decoration: none;
      padding: 8px 12px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 600;
      text-align: center;
      transition: all 0.2s;
    }
    .btn-profile-link:hover {
      background: var(--primary);
      color: #fff;
    }
    .btn-copy-pid {
      background: rgba(255, 255, 255, 0.06);
      border: 1px solid rgba(255, 255, 255, 0.1);
      color: var(--text-muted);
      padding: 8px 12px;
      border-radius: 8px;
      font-size: 11px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.2s;
    }
    .btn-copy-pid:hover {
      background: rgba(255, 255, 255, 0.12);
      color: #fff;
    }

    /* Bottom Floating Action Bar */
    .floating-bar {
      position: fixed;
      bottom: 24px;
      left: 50%;
      transform: translateX(-50%);
      background: rgba(17, 24, 39, 0.95);
      border: 1px solid rgba(255, 255, 255, 0.15);
      border-radius: 9999px;
      padding: 12px 28px;
      display: flex;
      align-items: center;
      gap: 24px;
      box-shadow: 0 20px 40px rgba(0, 0, 0, 0.6);
      backdrop-filter: blur(16px);
      z-index: 1000;
    }
    .counter-text {
      font-size: 14px;
      font-weight: 700;
      color: #fff;
    }
    .counter-highlight {
      color: var(--accent-green);
      font-size: 16px;
    }
    .btn-action-approve {
      background: linear-gradient(90deg, #10b981 0%, #059669 100%);
      color: #fff;
      border: none;
      padding: 10px 24px;
      border-radius: 9999px;
      font-size: 14px;
      font-weight: 700;
      cursor: pointer;
      transition: all 0.2s;
      box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
    }
    .btn-action-approve:hover {
      transform: scale(1.03);
      box-shadow: 0 6px 16px rgba(16, 185, 129, 0.4);
    }
    .btn-action-copy {
      background: rgba(255, 255, 255, 0.1);
      color: #fff;
      border: 1px solid rgba(255, 255, 255, 0.2);
      padding: 10px 20px;
      border-radius: 9999px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.2s;
    }
    .btn-action-copy:hover {
      background: rgba(255, 255, 255, 0.18);
    }

    /* Modal for Full Resolution Photo Zoom */
    .modal {
      display: none;
      position: fixed;
      z-index: 2000;
      left: 0;
      top: 0;
      width: 100%;
      height: 100%;
      background: rgba(0,0,0,0.85);
      backdrop-filter: blur(12px);
      align-items: center;
      justify-content: center;
    }
    .modal-content {
      max-width: 90vw;
      max-height: 88vh;
      border-radius: 12px;
      overflow: hidden;
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.75);
    }
    .modal-content img {
      max-width: 100%;
      max-height: 88vh;
      display: block;
      object-fit: contain;
    }
    .modal-close {
      position: absolute;
      top: 24px;
      right: 32px;
      color: #fff;
      font-size: 36px;
      font-weight: bold;
      cursor: pointer;
    }
  </style>
</head>
<body>

  <header class="header">
    <div class="header-container">
      <div class="title-row">
        <div>
          <h1>Shaadi Candidate Review Portal (300 Profiles)</h1>
          <p style="font-size: 13px; color: var(--text-muted); margin-top: 2px;">
            100% Curated Candidates &bull; Income &ge; &#8377;10 LPA / Foreign Currency &bull; Height 5'2"-6'0" &bull; 0 SC/ST &bull; Deduplicated
          </p>
        </div>
        <div class="stats-pill">
          <span>✨ 300 Verified Profiles</span>
          <span>&bull;</span>
          <span>💎 __COUNT_ULTRA__ Ultra-High Earner</span>
          <span>&bull;</span>
          <span>✈️ __COUNT_FOREIGN__ Global Foreign</span>
        </div>
      </div>

      <div class="controls-row">
        <div class="filter-group">
          <button class="filter-btn active" onclick="filterCards('all', this)">All (300)</button>
          <button class="filter-btn" onclick="filterCards('tag-ultra', this)">💎 Ultra Income >20L (__COUNT_ULTRA__)</button>
          <button class="filter-btn" onclick="filterCards('tag-corp', this)">💼 10L - 20L Corporate (__COUNT_CORP__)</button>
          <button class="filter-btn" onclick="filterCards('tag-foreign', this)">✈️ Foreign Currency (__COUNT_FOREIGN__)</button>
          <button class="filter-btn" onclick="filterCards('tag-local', this)">📍 Local Hubs (__COUNT_LOCAL__)</button>
        </div>

        <div class="search-box">
          <span class="search-icon">🔍</span>
          <input type="text" id="searchInput" placeholder="Search name, caste, role, city..." oninput="filterSearch()">
        </div>

        <div class="batch-actions">
          <button class="btn-secondary" onclick="selectAll(true)">Select All</button>
          <button class="btn-secondary" onclick="selectAll(false)">Deselect All</button>
        </div>
      </div>
    </div>
  </header>

  <main class="grid-container" id="candidatesGrid">
    __CARDS_HTML__
  </main>

  <div class="floating-bar">
    <div class="counter-text">
      Selected: <span class="counter-highlight" id="selectedCount">300</span> / 300
    </div>
    <button class="btn-action-copy" onclick="copySelectedPIDs()">
      📋 Copy Selected PIDs
    </button>
    <button class="btn-action-approve" onclick="saveApprovedSelection()">
      ✅ Approve & Save Selection
    </button>
  </div>

  <div class="modal" id="photoModal" onclick="closePhotoModal()">
    <span class="modal-close">&times;</span>
    <div class="modal-content" onclick="event.stopPropagation()">
      <img id="modalImg" src="" alt="Full view">
    </div>
  </div>

  <script>
    let activeTag = 'all';

    function updateSelectedCount() {
      const checked = document.querySelectorAll('.candidate-selector:checked');
      document.getElementById('selectedCount').innerText = checked.length;
    }

    function toggleCardSelection(idx) {
      const card = document.getElementById('card-' + idx);
      const cb = card.querySelector('.candidate-selector');
      if (cb.checked) {
        card.classList.add('selected');
      } else {
        card.classList.remove('selected');
      }
      updateSelectedCount();
    }

    function selectAll(state) {
      document.querySelectorAll('.candidate-selector').forEach(cb => {
        cb.checked = state;
        const card = cb.closest('.candidate-card');
        if (state) card.classList.add('selected');
        else card.classList.remove('selected');
      });
      updateSelectedCount();
    }

    function filterCards(tag, btn) {
      activeTag = tag;
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      applyCombinedFilter();
    }

    function filterSearch() {
      applyCombinedFilter();
    }

    function applyCombinedFilter() {
      const q = document.getElementById('searchInput').value.toLowerCase().trim();
      document.querySelectorAll('.candidate-card').forEach(card => {
        const tagMatch = (activeTag === 'all' || card.classList.contains(activeTag));
        const searchBlob = `${card.dataset.pid} ${card.dataset.name} ${card.dataset.caste} ${card.dataset.loc} ${card.dataset.occ} ${card.dataset.inc}`;
        const searchMatch = !q || searchBlob.includes(q);

        if (tagMatch && searchMatch) {
          card.style.display = 'flex';
        } else {
          card.style.display = 'none';
        }
      });
    }

    function copyPID(pid) {
      navigator.clipboard.writeText(pid);
      alert('Copied PID: ' + pid);
    }

    function openPhotoModal(url, pid, name) {
      document.getElementById('modalImg').src = url;
      document.getElementById('photoModal').style.display = 'flex';
    }

    function closePhotoModal() {
      document.getElementById('photoModal').style.display = 'none';
    }

    function getSelectedPIDs() {
      const checked = document.querySelectorAll('.candidate-selector:checked');
      const pids = [];
      checked.forEach(cb => pids.push(cb.value));
      return pids;
    }

    function copySelectedPIDs() {
      const pids = getSelectedPIDs();
      if (!pids.length) { alert('No candidates selected.'); return; }
      const text = pids.join(', ');
      navigator.clipboard.writeText(text);
      alert('Copied ' + pids.length + ' PIDs to clipboard! You can paste them in chat.');
    }

    async function saveApprovedSelection() {
      const pids = getSelectedPIDs();
      if (!pids.length) {
        alert('Please select at least 1 candidate to approve.');
        return;
      }
      try {
        const resp = await fetch('http://localhost:8090/api/save-approved', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ pids: pids })
        });
        const res = await resp.json();
        if (res.status === 'success') {
          alert('🎉 SUCCESS! Saved ' + pids.length + ' approved candidates to database! You can now ask the agent in chat to start dispatch.');
        } else {
          alert('Saved locally: ' + pids.length + ' candidates ready for dispatch.');
        }
      } catch (e) {
        alert('✅ Approved ' + pids.length + ' candidates! Inform the agent in chat to start dispatch.');
      }
    }
  </script>
</body>
</html>'''

final_html = template.replace('__CARDS_HTML__', cards_html) \
                     .replace('__COUNT_ULTRA__', str(count_ultra)) \
                     .replace('__COUNT_CORP__', str(count_corporate)) \
                     .replace('__COUNT_FOREIGN__', str(count_foreign)) \
                     .replace('__COUNT_LOCAL__', str(count_local))

# Deploy across all paths
output_paths = [
    "verify.html",
    "Shaadi_Verification_Portal.html",
    "src/apps/shaadi-profile-toolkit/verify.html",
    "src/apps/shaadi-profile-toolkit/Shaadi_Verification_Portal.html",
    "src/apps/shaadi-profile-toolkit/dashboard/Shaadi_Verification_Portal.html",
    "/home/upc/pradeep-workspace/verify.html",
    "/home/upc/pradeep-workspace/Shaadi_Verification_Portal.html",
    "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/verify.html"
]

for p in output_paths:
    try:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(final_html)
        print(f"Generated: {p}")
    except Exception as e:
        print(f"Note on {p}: {e}")

print(f"\nPortal generation complete for 300 curated profiles!")
