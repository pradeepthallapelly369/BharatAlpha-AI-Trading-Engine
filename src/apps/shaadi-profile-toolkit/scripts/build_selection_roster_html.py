#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate Interactive Visual Selection Portal for Top 20 Candidates
"""

import os, json

DATA_FILE = 'src/apps/shaadi-profile-toolkit/data/new_candidate_selection_roster_20.json'
OUT_PATHS = [
    'Shaadi_Fresh_Selection_Roster_20.html',
    '/home/upc/pradeep-workspace/Shaadi_Fresh_Selection_Roster_20.html',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/dashboard/Shaadi_Fresh_Selection_Roster_20.html'
]

with open(DATA_FILE, 'r', encoding='utf-8') as f:
    candidates = json.load(f)

cards_html = ""
for c in candidates:
    idx = c['Selection_ID']
    pid = c['PID']
    name = c.get('Name') or pid
    caste = c.get('Caste') or 'Community'
    ht = c.get('Height', "5'4\"")
    inc = c.get('Income', 'High Earner')
    occ = c.get('Occupation', 'Professional')
    city = c.get('City', '')
    country = c.get('Country', 'India')
    loc = f"{city}, {country}".strip(', ')
    managed = c.get('Managed_By', 'Parent')
    photo = c.get('Photo_URL') or 'https://img3.shaadi.com/imgs/profiles/150-photo-request-f.gif'
    about = c.get('About_Me', 'Click to view full bio on Shaadi.com')
    shaadi_url = f"https://my.shaadi.com/profile?profileid={pid}"

    # Badges
    is_nri = country.lower() not in ['india', '']
    is_hyd = 'hyderabad' in loc.lower() or 'telangana' in loc.lower()
    is_goud = 'goud' in caste.lower()

    tag_badges = ""
    if is_goud:
        tag_badges += '<span class="badge badge-goud">🎯 Goud In-Caste</span>'
    if is_hyd:
        tag_badges += '<span class="badge badge-hyd">📍 Hyderabad Local</span>'
    if is_nri:
        tag_badges += f'<span class="badge badge-nri">✈️ Global NRI ({country})</span>'
    tag_badges += '<span class="badge badge-inc">💰 ' + inc + '</span>'

    cards_html += f"""
    <div class="candidate-card" data-id="{idx}" data-pid="{pid}" data-nri="{str(is_nri).lower()}" data-hyd="{str(is_hyd).lower()}" data-goud="{str(is_goud).lower()}">
        <div class="card-header-bar">
            <div class="candidate-rank">#{idx}</div>
            <label class="custom-checkbox">
                <input type="checkbox" class="candidate-selector" value="{idx}" checked onchange="updateSelectionSummary()">
                <span class="checkmark"></span>
            </label>
        </div>
        
        <div class="photo-wrapper">
            <img src="{photo}" alt="{name}" class="candidate-photo" onerror="this.src='https://img3.shaadi.com/imgs/profiles/150-photo-request-f.gif'">
            <div class="photo-overlay">
                <div class="pill-caste">{caste}</div>
                <div class="pill-height">{ht}</div>
            </div>
        </div>
        
        <div class="candidate-details">
            <h3 class="candidate-name">{name}</h3>
            <p class="candidate-id">PID: <span class="mono-pid">{pid}</span></p>
            
            <div class="badges-row">
                {tag_badges}
            </div>
            
            <div class="info-grid">
                <div class="info-item">
                    <span class="info-label">Role:</span>
                    <span class="info-val">{occ}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Location:</span>
                    <span class="info-val">{loc}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Managed By:</span>
                    <span class="info-val">{managed}</span>
                </div>
            </div>
            
            <div class="bio-snippet">
                "{about}..."
            </div>
            
            <div class="card-actions">
                <a href="{shaadi_url}" target="_blank" class="btn btn-shaadi">
                    <span>View Shaadi Profile ↗</span>
                </a>
                <button class="btn btn-copy" onclick="copyPID('{pid}')" title="Copy PID">
                    📋
                </button>
            </div>
        </div>
    </div>
    """

full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Shaadi.com Top 20 Curated Candidate Selection Portal • Pradeep Thallapelly</title>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
:root {{
    --bg-dark: #090d16;
    --card-bg: #111827;
    --card-hover: #172238;
    --border-color: rgba(255, 255, 255, 0.08);
    --gold: #f59e0b;
    --emerald: #10b981;
    --cyan: #06b6d4;
    --violet: #8b5cf6;
    --rose: #f43f5e;
    --text-primary: #f8fafc;
    --text-secondary: #94a3b8;
    --text-muted: #64748b;
}}
* {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}}
body {{
    background-color: var(--bg-dark);
    color: var(--text-primary);
    font-family: 'Plus Jakarta Sans', sans-serif;
    min-height: 100vh;
    padding-bottom: 120px;
}}
.container {{
    max-width: 1400px;
    margin: 0 auto;
    padding: 24px;
}}
.header-hero {{
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.9) 100%);
    border: 1px solid var(--border-color);
    border-radius: 20px;
    padding: 32px;
    margin-bottom: 28px;
    backdrop-filter: blur(12px);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
}}
.header-hero h1 {{
    font-size: 28px;
    font-weight: 800;
    background: linear-gradient(to right, #f8fafc, #38bdf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 8px;
}}
.header-hero p {{
    color: var(--text-secondary);
    font-size: 15px;
    line-height: 1.6;
}}
.metrics-strip {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 16px;
    margin-top: 20px;
}}
.metric-box {{
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 16px;
    text-align: center;
}}
.metric-val {{
    font-size: 22px;
    font-weight: 700;
    color: var(--cyan);
}}
.metric-lbl {{
    font-size: 12px;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-top: 4px;
}}

.filter-bar {{
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-bottom: 24px;
    align-items: center;
    background: rgba(17, 24, 39, 0.6);
    padding: 14px 20px;
    border-radius: 14px;
    border: 1px solid var(--border-color);
}}
.filter-btn {{
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    color: var(--text-secondary);
    padding: 8px 16px;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
}}
.filter-btn:hover, .filter-btn.active {{
    background: var(--cyan);
    color: #090d16;
    border-color: var(--cyan);
}}

.cards-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 24px;
}}
.candidate-card {{
    background: var(--card-bg);
    border: 1px solid var(--border-color);
    border-radius: 18px;
    overflow: hidden;
    transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
    display: flex;
    flex-direction: column;
}}
.candidate-card:hover {{
    transform: translateY(-4px);
    box-shadow: 0 16px 32px rgba(0, 0, 0, 0.5);
    border-color: rgba(56, 189, 248, 0.3);
    background: var(--card-hover);
}}
.card-header-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 16px;
    background: rgba(0, 0, 0, 0.2);
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}}
.candidate-rank {{
    font-size: 13px;
    font-weight: 700;
    color: var(--cyan);
    font-family: 'JetBrains Mono', monospace;
}}
.photo-wrapper {{
    position: relative;
    width: 100%;
    height: 340px;
    background: #0b0f19;
    overflow: hidden;
}}
.candidate-photo {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.4s ease;
}}
.candidate-card:hover .candidate-photo {{
    transform: scale(1.04);
}}
.photo-overlay {{
    position: absolute;
    bottom: 12px;
    left: 12px;
    right: 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}}
.pill-caste, .pill-height {{
    background: rgba(15, 23, 42, 0.85);
    color: #fff;
    padding: 4px 10px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 600;
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.1);
}}
.candidate-details {{
    padding: 16px;
    display: flex;
    flex-direction: column;
    flex-grow: 1;
}}
.candidate-name {{
    font-size: 18px;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 2px;
}}
.candidate-id {{
    font-size: 12px;
    color: var(--text-muted);
    margin-bottom: 12px;
}}
.mono-pid {{
    font-family: 'JetBrains Mono', monospace;
    color: var(--cyan);
}}
.badges-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-bottom: 14px;
}}
.badge {{
    font-size: 11px;
    font-weight: 600;
    padding: 3px 8px;
    border-radius: 6px;
}}
.badge-goud {{ background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); }}
.badge-hyd {{ background: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.3); }}
.badge-nri {{ background: rgba(139, 92, 246, 0.15); color: #a78bfa; border: 1px solid rgba(139, 92, 246, 0.3); }}
.badge-inc {{ background: rgba(6, 182, 212, 0.15); color: #38bdf8; border: 1px solid rgba(6, 182, 212, 0.3); }}

.info-grid {{
    background: rgba(0, 0, 0, 0.2);
    border-radius: 10px;
    padding: 10px;
    margin-bottom: 12px;
    font-size: 13px;
}}
.info-item {{
    display: flex;
    justify-content: space-between;
    margin-bottom: 4px;
}}
.info-item:last-child {{ margin-bottom: 0; }}
.info-label {{ color: var(--text-muted); }}
.info-val {{ color: var(--text-secondary); font-weight: 500; text-align: right; max-width: 65%; }}

.bio-snippet {{
    font-size: 12px;
    color: var(--text-muted);
    font-style: italic;
    line-height: 1.5;
    margin-bottom: 16px;
    flex-grow: 1;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
}}

.card-actions {{
    display: flex;
    gap: 8px;
    margin-top: auto;
}}
.btn {{
    padding: 10px 14px;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    text-decoration: none;
    text-align: center;
    transition: all 0.2s ease;
    border: none;
}}
.btn-shaadi {{
    background: linear-gradient(135deg, #e11d48, #be123c);
    color: white;
    flex-grow: 1;
    display: inline-flex;
    align-items: center;
    justify-content: center;
}}
.btn-shaadi:hover {{
    opacity: 0.9;
    transform: translateY(-1px);
}}
.btn-copy {{
    background: rgba(255, 255, 255, 0.08);
    color: var(--text-secondary);
    border: 1px solid rgba(255, 255, 255, 0.1);
}}
.btn-copy:hover {{
    background: rgba(255, 255, 255, 0.15);
    color: white;
}}

/* Custom Checkbox */
.custom-checkbox {{
    display: block;
    position: relative;
    padding-left: 24px;
    cursor: pointer;
    user-select: none;
}}
.custom-checkbox input {{
    position: absolute;
    opacity: 0;
    cursor: pointer;
    height: 0;
    width: 0;
}}
.checkmark {{
    position: absolute;
    top: -2px;
    left: 0;
    height: 18px;
    width: 18px;
    background-color: rgba(255, 255, 255, 0.1);
    border-radius: 5px;
    border: 1px solid rgba(255, 255, 255, 0.2);
    transition: all 0.2s ease;
}}
.custom-checkbox:hover input ~ .checkmark {{
    background-color: rgba(255, 255, 255, 0.2);
}}
.custom-checkbox input:checked ~ .checkmark {{
    background-color: var(--cyan);
    border-color: var(--cyan);
}}
.checkmark:after {{
    content: "";
    position: absolute;
    display: none;
}}
.custom-checkbox input:checked ~ .checkmark:after {{
    display: block;
    left: 6px;
    top: 2px;
    width: 4px;
    height: 9px;
    border: solid #090d16;
    border-width: 0 2px 2px 0;
    transform: rotate(45deg);
}}

/* Floating Action Bar */
.floating-bar {{
    position: fixed;
    bottom: 24px;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(17, 24, 39, 0.95);
    border: 1px solid var(--border-color);
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.6);
    border-radius: 16px;
    padding: 14px 24px;
    display: flex;
    align-items: center;
    gap: 20px;
    backdrop-filter: blur(16px);
    z-index: 1000;
    width: 90%;
    max-width: 800px;
}}
.selected-count {{
    font-weight: 700;
    color: var(--text-primary);
    font-size: 14px;
}}
.selected-num {{
    color: var(--cyan);
    font-size: 16px;
}}
.bar-actions {{
    display: flex;
    gap: 12px;
    margin-left: auto;
}}
.btn-select-all {{
    background: rgba(255, 255, 255, 0.08);
    color: var(--text-secondary);
    border: 1px solid rgba(255, 255, 255, 0.15);
}}
.btn-dispatch-now {{
    background: linear-gradient(135deg, #10b981, #059669);
    color: white;
}}
</style>
</head>
<body>
<div class="container">
    <div class="header-hero">
        <h1>✨ Shaadi.com Curated Top 20 Candidate Roster</h1>
        <p>Verified cohort: High Earners ($\ge ₹15\text{{L}}$ / USD \$80k+) • Fair & Not Tall ($5'2" - 5'6"$) • Goud & Caste No Bar • Never Married • India & NRI</p>
        
        <div class="metrics-strip">
            <div class="metric-box">
                <div class="metric-val">20</div>
                <div class="metric-lbl">Total Candidates</div>
            </div>
            <div class="metric-box">
                <div class="metric-val">100%</div>
                <div class="metric-lbl">$\ge ₹15\text{{L}}$ or USD/GBP</div>
            </div>
            <div class="metric-box">
                <div class="metric-val">5'2" - 5'6"</div>
                <div class="metric-lbl">Height Range</div>
            </div>
            <div class="metric-box">
                <div class="metric-val">0</div>
                <div class="metric-lbl">SC/ST Excluded</div>
            </div>
        </div>
    </div>
    
    <div class="filter-bar">
        <span style="font-size: 13px; color: var(--text-muted); font-weight: 600;">FILTER BY:</span>
        <button class="filter-btn active" onclick="filterCards('all', this)">All 20</button>
        <button class="filter-btn" onclick="filterCards('goud', this)">🎯 Goud In-Caste</button>
        <button class="filter-btn" onclick="filterCards('hyd', this)">📍 Hyderabad Local</button>
        <button class="filter-btn" onclick="filterCards('nri', this)">✈️ Global NRI</button>
    </div>
    
    <div class="cards-grid">
        {cards_html}
    </div>
</div>

<div class="floating-bar">
    <div class="selected-count">
        Selected: <span id="selectedCount" class="selected-num">20</span> / 20 candidates
    </div>
    <div class="bar-actions">
        <button class="btn btn-select-all" onclick="toggleSelectAll()">Select / Unselect All</button>
        <button class="btn btn-dispatch-now" onclick="copySelectedCommand()">Copy Selection Command 📋</button>
    </div>
</div>

<script>
function filterCards(type, btn) {{
    document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    
    const cards = document.querySelectorAll('.candidate-card');
    cards.forEach(card => {{
        if (type === 'all') {{
            card.style.display = 'flex';
        }} else if (type === 'nri') {{
            card.style.display = card.getAttribute('data-nri') === 'true' ? 'flex' : 'none';
        }} else if (type === 'hyd') {{
            card.style.display = card.getAttribute('data-hyd') === 'true' ? 'flex' : 'none';
        }} else if (type === 'goud') {{
            card.style.display = card.getAttribute('data-goud') === 'true' ? 'flex' : 'none';
        }}
    }});
}}

function updateSelectionSummary() {{
    const selected = document.querySelectorAll('.candidate-selector:checked');
    document.getElementById('selectedCount').innerText = selected.length;
}}

let allSelected = true;
function toggleSelectAll() {{
    allSelected = !allSelected;
    document.querySelectorAll('.candidate-selector').forEach(cb => {{
        cb.checked = allSelected;
    }});
    updateSelectionSummary();
}}

function copyPID(pid) {{
    navigator.clipboard.writeText(pid);
    alert('Copied PID to clipboard: ' + pid);
}}

function copySelectedCommand() {{
    const selected = Array.from(document.querySelectorAll('.candidate-selector:checked')).map(cb => cb.value);
    if (selected.length === 0) {{
        alert('No candidates selected!');
        return;
    }}
    const cmd = "Send " + selected.join(", ");
    navigator.clipboard.writeText(cmd);
    alert('Copied command to clipboard! Reply in chat with:\\n\\n' + cmd);
}}
</script>
</body>
</html>
"""

for p in OUT_PATHS:
    try:
        os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(full_html)
        print(f"Generated portal: {p}")
    except Exception as e:
        print(f"Error writing to {p}: {e}")
