#!/usr/bin/env python3
"""
Generates the Executive NRI Top 200 Review Portal
- Mobile-responsive, luxury dark-mode aesthetics
- Shows candidate photo, Acceptance Score badge, country flag, online status, education, occupation
- 1-click Shaadi profile button, filter by country / caste / online status
"""

import os
import json
import html

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
DATA_FILE = os.path.join(TOOLKIT_DIR, 'data/nri_top200_curated.json')
HTML_FILE = os.path.join(TOOLKIT_DIR, 'dashboard/nri_top200_portal.html')

with open(DATA_FILE, 'r', encoding='utf-8') as f:
    data = json.load(f)

candidates = data.get('candidates', [])

def get_flag(country):
    c = country.lower()
    if 'usa' in c or 'united states' in c: return '🇺🇸'
    if 'uk' in c or 'united kingdom' in c or 'england' in c or 'scotland' in c: return '🇬🇧'
    if 'canada' in c: return '🇨🇦'
    if 'australia' in c: return '🇦🇺'
    if 'emirates' in c or 'uae' in c or 'dubai' in c: return '🇦🇪'
    if 'germany' in c: return '🇩🇪'
    if 'singapore' in c: return '🇸🇬'
    if 'ireland' in c: return '🇮🇪'
    if 'netherlands' in c: return '🇳🇱'
    if 'zealand' in c: return '🇳🇿'
    return '🌍'

cards_html = []
for idx, c in enumerate(candidates, 1):
    pid = c['Profile_ID']
    name = html.escape(c['Name'])
    age = c['Age']
    country = html.escape(c['Country'])
    city = html.escape(c['City'])
    caste = html.escape(c['Caste'])
    occ = html.escape(c['Occupation'])
    edu = html.escape(c['Education'])
    employer = html.escape(c['Employer'] or 'Corporate Enterprise')
    score = c['Acceptance_Score']
    photo = c['Main_Photo']
    last_online = html.escape(c['Last_Online'])
    is_online = 'online' in last_online.lower() or 'min' in last_online.lower()
    is_goud = c['Is_Goud']
    flag = get_flag(c['Country'])
    note = html.escape(c['Personalized_Note'])
    shaadi_url = c['Shaadi_URL']

    online_badge = f'<span class="badge badge-online">🟢 {last_online}</span>' if is_online else f'<span class="badge badge-activity">⏱️ {last_online}</span>'
    goud_badge = '<span class="badge badge-goud">👑 GOUD COMMUNITY</span>' if is_goud else '<span class="badge badge-caste">🤝 ' + caste + '</span>'

    card = f"""
    <div class="profile-card" id="card-{pid}" data-country="{country}" data-goud="{str(is_goud).lower()}" data-online="{str(is_online).lower()}">
        <div class="card-header">
            <span class="rank-tag">#{idx}</span>
            <span class="score-pill">🔥 Match Score: {score}</span>
        </div>
        <div class="photo-wrapper">
            <img src="{photo}" alt="{name}" class="profile-img" loading="lazy" onerror="this.src='https://img2.shaadi.com/imgs/profiles/450-photo-request-female.png'">
            <div class="country-tag">{flag} {country}</div>
        </div>
        <div class="card-body">
            <h3 class="candidate-name">{name} <span class="age-pill">{age} yrs</span></h3>
            <div class="location-text">📍 {city}, {country}</div>
            
            <div class="badges-row">
                {goud_badge}
                {online_badge}
            </div>

            <div class="detail-row">
                <span class="detail-label">💼 Career:</span>
                <span class="detail-val">{occ}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">🎓 Education:</span>
                <span class="detail-val">{edu}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">🏢 Employer:</span>
                <span class="detail-val">{employer}</span>
            </div>

            <div class="note-box">
                <div class="note-header">📝 Personalized High-EQ Note:</div>
                <div class="note-text">{note}</div>
            </div>

            <div class="action-buttons">
                <a href="{shaadi_url}" target="_blank" class="btn btn-view">👁️ View on Shaadi</a>
                <button onclick="copyNote('{pid}')" class="btn btn-copy" id="btn-copy-{pid}">📋 Copy Note</button>
            </div>
        </div>
    </div>
    """
    cards_html.append(card)

full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Top 200 NRI Matches (Age 22-30) — High Acceptance Engine</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-dark: #0a0e17;
            --card-bg: #111827;
            --border: #1f2937;
            --text-main: #f9fafb;
            --text-muted: #9ca3af;
            --accent: #3b82f6;
            --gold: #fbbf24;
            --green: #10b981;
            --pink: #ec4899;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            background: var(--bg-dark);
            color: var(--text-main);
            font-family: 'Plus Jakarta Sans', sans-serif;
            padding: 24px 16px;
        }}
        .header {{
            max-width: 1400px;
            margin: 0 auto 24px;
            background: linear-gradient(135deg, #1e1b4b 0%, #0f172a 100%);
            border: 1px solid #312e81;
            border-radius: 16px;
            padding: 28px 24px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.5);
        }}
        .header h1 {{
            font-size: 26px;
            font-weight: 800;
            margin-bottom: 8px;
            background: linear-gradient(90deg, #60a5fa, #c084fc);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .header p {{
            color: var(--text-muted);
            font-size: 14px;
            margin-bottom: 20px;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
            gap: 12px;
            margin-bottom: 20px;
        }}
        .stat-card {{
            background: rgba(255,255,255,0.05);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 12px;
            padding: 12px 14px;
            text-align: center;
        }}
        .stat-num {{ font-size: 20px; font-weight: 800; color: #fff; }}
        .stat-lbl {{ font-size: 11px; color: var(--text-muted); margin-top: 4px; }}
        .filter-bar {{
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            align-items: center;
            background: rgba(0,0,0,0.3);
            padding: 12px 16px;
            border-radius: 10px;
        }}
        .filter-btn {{
            background: #1f2937;
            border: 1px solid #374151;
            color: #d1d5db;
            padding: 6px 14px;
            border-radius: 8px;
            font-size: 12px;
            cursor: pointer;
            transition: all 0.2s;
        }}
        .filter-btn.active {{
            background: #3b82f6;
            color: #fff;
            border-color: #60a5fa;
        }}
        .cards-grid {{
            max-width: 1400px;
            margin: 0 auto;
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
            gap: 20px;
        }}
        .profile-card {{
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 16px;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        .profile-card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 12px 30px rgba(0,0,0,0.6);
            border-color: #3b82f6;
        }}
        .card-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 14px;
            background: rgba(0,0,0,0.4);
            border-bottom: 1px solid var(--border);
        }}
        .rank-tag {{ font-weight: 800; color: #9ca3af; font-size: 12px; }}
        .score-pill {{
            background: rgba(236, 72, 153, 0.15);
            color: #f472b6;
            padding: 3px 10px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 700;
            border: 1px solid rgba(236, 72, 153, 0.3);
        }}
        .photo-wrapper {{
            position: relative;
            width: 100%;
            height: 280px;
            background: #1e293b;
        }}
        .profile-img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: top;
        }}
        .country-tag {{
            position: absolute;
            bottom: 10px;
            right: 10px;
            background: rgba(0,0,0,0.8);
            backdrop-filter: blur(8px);
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 700;
            border: 1px solid rgba(255,255,255,0.2);
        }}
        .card-body {{
            padding: 16px;
            display: flex;
            flex-direction: column;
            flex-grow: 1;
        }}
        .candidate-name {{
            font-size: 17px;
            font-weight: 700;
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 4px;
        }}
        .age-pill {{
            font-size: 12px;
            background: #374151;
            padding: 2px 8px;
            border-radius: 6px;
            color: #e5e7eb;
        }}
        .location-text {{ font-size: 12px; color: var(--text-muted); margin-bottom: 12px; }}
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
        .badge-goud {{ background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); }}
        .badge-caste {{ background: #1e293b; color: #cbd5e1; border: 1px solid #334155; }}
        .badge-online {{ background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4); }}
        .badge-activity {{ background: #1e293b; color: #94a3b8; border: 1px solid #334155; }}
        .detail-row {{
            display: flex;
            font-size: 12px;
            margin-bottom: 6px;
        }}
        .detail-label {{ width: 85px; color: var(--text-muted); flex-shrink: 0; }}
        .detail-val {{ color: #e5e7eb; font-weight: 500; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
        .note-box {{
            background: #0f172a;
            border: 1px solid #1e293b;
            border-radius: 10px;
            padding: 10px;
            margin-top: 12px;
            margin-bottom: 14px;
        }}
        .note-header {{ font-size: 11px; font-weight: 700; color: #60a5fa; margin-bottom: 4px; }}
        .note-text {{
            font-size: 11px;
            color: #94a3b8;
            max-height: 70px;
            overflow-y: auto;
            white-space: pre-wrap;
            line-height: 1.4;
        }}
        .action-buttons {{
            display: flex;
            gap: 8px;
            margin-top: auto;
        }}
        .btn {{
            flex: 1;
            text-align: center;
            padding: 8px 10px;
            border-radius: 8px;
            font-size: 12px;
            font-weight: 600;
            text-decoration: none;
            cursor: pointer;
            transition: all 0.2s;
            border: none;
        }}
        .btn-view {{ background: #2563eb; color: #fff; }}
        .btn-view:hover {{ background: #1d4ed8; }}
        .btn-copy {{ background: #374151; color: #e5e7eb; }}
        .btn-copy:hover {{ background: #4b5563; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🌍 Top 200 NRI Matches (Age 22-30) — High Acceptance Engine</h1>
        <p>Curated for Pradeep Thallapelly (Senior Data Architect). Ranked by AI Acceptance Probability (Online status, Goud community, Telugu alignment, High-income tech/MS/MBA living abroad).</p>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-num">200</div>
                <div class="stat-lbl">Total Candidates</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #60a5fa;">61</div>
                <div class="stat-lbl">USA 🇺🇸</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #c084fc;">33</div>
                <div class="stat-lbl">United Kingdom 🇬🇧</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #34d399;">29</div>
                <div class="stat-lbl">UAE / Dubai 🇦🇪</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #f472b6;">29</div>
                <div class="stat-lbl">Australia 🇦🇺</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #38bdf8;">25</div>
                <div class="stat-lbl">Canada 🇨🇦</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #fbbf24;">15</div>
                <div class="stat-lbl">Gouds Abroad 👑</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #10b981;">18</div>
                <div class="stat-lbl">Online Now 🟢</div>
            </div>
        </div>

        <div class="filter-bar">
            <span style="font-size: 12px; font-weight: 700; color: #9ca3af;">Filter by:</span>
            <button class="filter-btn active" onclick="filterCards('all')">All 200</button>
            <button class="filter-btn" onclick="filterCards('online')">🟢 Online / Active Today (18)</button>
            <button class="filter-btn" onclick="filterCards('goud')">👑 Goud Community (15)</button>
            <button class="filter-btn" onclick="filterCards('usa')">🇺🇸 USA (61)</button>
            <button class="filter-btn" onclick="filterCards('uk')">🇬🇧 UK (33)</button>
            <button class="filter-btn" onclick="filterCards('uae')">🇦🇪 UAE (29)</button>
            <button class="filter-btn" onclick="filterCards('aus')">🇦🇺 Australia (29)</button>
            <button class="filter-btn" onclick="filterCards('can')">🇨🇦 Canada (25)</button>
        </div>
    </div>

    <div class="cards-grid" id="cardsGrid">
        {''.join(cards_html)}
    </div>

    <script>
        function filterCards(type) {{
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            event.target.classList.add('active');

            const cards = document.querySelectorAll('.profile-card');
            cards.forEach(c => {{
                const country = c.getAttribute('data-country').toLowerCase();
                const isGoud = c.getAttribute('data-goud') === 'true';
                const isOnline = c.getAttribute('data-online') === 'true';

                if (type === 'all') c.style.display = 'flex';
                else if (type === 'online') c.style.display = isOnline ? 'flex' : 'none';
                else if (type === 'goud') c.style.display = isGoud ? 'flex' : 'none';
                else if (type === 'usa') c.style.display = country.includes('usa') || country.includes('united states') ? 'flex' : 'none';
                else if (type === 'uk') c.style.display = country.includes('kingdom') || country.includes('uk') ? 'flex' : 'none';
                else if (type === 'uae') c.style.display = country.includes('emirates') || country.includes('uae') || country.includes('dubai') ? 'flex' : 'none';
                else if (type === 'aus') c.style.display = country.includes('australia') ? 'flex' : 'none';
                else if (type === 'can') c.style.display = country.includes('canada') ? 'flex' : 'none';
            }});
        }}

        function copyNote(pid) {{
            const card = document.getElementById('card-' + pid);
            const noteText = card.querySelector('.note-text').innerText;
            navigator.clipboard.writeText(noteText);
            const btn = document.getElementById('btn-copy-' + pid);
            btn.innerText = '✅ Copied!';
            setTimeout(() => btn.innerText = '📋 Copy Note', 2000);
        }}
    </script>
</body>
</html>
"""

with open(HTML_FILE, 'w', encoding='utf-8') as f:
    f.write(full_html)

# Mirror to portals
for m_dir in ['/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard', '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/dashboard']:
    try:
        with open(os.path.join(m_dir, 'nri_top200_portal.html'), 'w', encoding='utf-8') as f:
            f.write(full_html)
    except Exception:
        pass

print(f"✅ Generated NRI Top 200 Portal: {HTML_FILE}")
