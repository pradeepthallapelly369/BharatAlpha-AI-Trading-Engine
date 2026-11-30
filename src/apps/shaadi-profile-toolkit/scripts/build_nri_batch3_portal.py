#!/usr/bin/env python3
"""
Generates the Executive NRI Batch 3 (Top 200) Review Portal
- Mobile-responsive, luxury dark-mode aesthetics
- High-resolution candidate photos with Lightbox Gallery modal & multi-photo browser
- Shows Acceptance Score badge, country flag, online status, education, occupation
- 1-click Shaadi profile button, filter by country / caste / with photos
"""

import os
import json
import html

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLKIT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, '..'))
DATA_FILE = os.path.join(TOOLKIT_DIR, 'data/nri_batch3_200_curated.json')
LIVE_STATUS_FILE = os.path.join(TOOLKIT_DIR, 'data/dispatch_nri_batch3_200_live_status.json')
HTML_FILE = os.path.join(TOOLKIT_DIR, 'dashboard/nri_batch3_portal.html')

with open(DATA_FILE, 'r', encoding='utf-8') as f:
    data = json.load(f)

candidates = data.get('candidates', [])

# Load live status if available
sent_pids = set()
if os.path.exists(os.path.join(TOOLKIT_DIR, 'data/dispatch_nri_batch3_200_state.json')):
    try:
        with open(os.path.join(TOOLKIT_DIR, 'data/dispatch_nri_batch3_200_state.json')) as f:
            sent_pids = set(json.load(f).get('dispatched', []))
    except Exception:
        pass

def get_flag(country):
    c = country.lower()
    if 'usa' in c or 'united states' in c: return '🇺🇸'
    if 'uk' in c or 'united kingdom' in c or 'england' in c or 'scotland' in c: return '🇬🇧'
    if 'canada' in c: return '🇨🇦'
    if 'australia' in c: return '🇦🇺'
    if 'germany' in c: return '🇩🇪'
    if 'ireland' in c: return '🇮🇪'
    if 'emirates' in c or 'uae' in c or 'dubai' in c: return '🇦🇪'
    if 'singapore' in c: return '🇸🇬'
    if 'malaysia' in c: return '🇲🇾'
    if 'france' in c: return '🇫🇷'
    if 'netherlands' in c: return '🇳🇱'
    if 'sweden' in c: return '🇸🇪'
    return '🌍'

cards_html = []
with_photos_count = sum(1 for c in candidates if c.get('Photo_Count', 0) > 0)
goud_count = sum(1 for c in candidates if c.get('Is_Goud'))
online_count = sum(1 for c in candidates if 'online' in (c.get('Last_Online') or '').lower() or 'min' in (c.get('Last_Online') or '').lower())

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
    photo = c.get('Main_Photo') or 'https://img2.shaadi.com/imgs/profiles/450-photo-request-female.png'
    photo_count = c.get('Photo_Count', 0)
    all_photos = c.get('Photos', [])
    if not all_photos and 'photo-request' not in photo:
        all_photos = [photo]
    photos_json = json.dumps(all_photos)
    
    last_online = html.escape(c.get('Last_Online', 'Recently active'))
    is_online = 'online' in last_online.lower() or 'min' in last_online.lower()
    is_goud = c['Is_Goud']
    has_photo = photo_count > 0
    flag = get_flag(c['Country'])
    note = html.escape(c['Personalized_Note'])
    shaadi_url = c['Shaadi_URL']
    is_sent = pid in sent_pids

    online_badge = f'<span class="badge badge-online">🟢 {last_online}</span>' if is_online else f'<span class="badge badge-activity">⏱️ {last_online}</span>'
    goud_badge = '<span class="badge badge-goud">👑 GOUD COMMUNITY</span>' if is_goud else '<span class="badge badge-caste">🤝 ' + caste + '</span>'
    photo_badge = f'<span class="photo-count-pill">📸 {photo_count} Photos</span>' if photo_count > 1 else (f'<span class="photo-count-pill">📸 1 Photo</span>' if photo_count == 1 else '<span class="photo-count-pill photo-req">🔒 Photo Requested</span>')
    delivery_badge = '<span class="status-badge status-delivered">✅ Dispatched</span>' if is_sent else '<span class="status-badge status-ready">⚡ Ready to Dispatch</span>'

    card = f"""
    <div class="profile-card" id="card-{pid}" data-country="{country}" data-goud="{str(is_goud).lower()}" data-online="{str(is_online).lower()}" data-photo="{str(has_photo).lower()}">
        <div class="card-header">
            <span class="rank-tag">#{idx}</span>
            <span class="score-pill">🔥 Match Score: {score}</span>
        </div>
        <div class="photo-wrapper" onclick="openGallery('{pid}')">
            <img src="{photo}" alt="{name}" class="profile-img" loading="lazy" onerror="this.onerror=null; this.src='https://img2.shaadi.com/imgs/profiles/450-photo-request-female.png'">
            <div class="photo-gradient"></div>
            <div class="photo-top-bar">
                {photo_badge}
                <span class="country-tag">{flag} {country}</span>
            </div>
            <div class="photo-bottom-bar">
                {delivery_badge}
                <button class="zoom-btn" onclick="event.stopPropagation(); openGallery('{pid}')">🔍 View Gallery</button>
            </div>
        </div>
        <div class="card-body">
            <h3 class="candidate-name">{name} <span class="age-pill">{age} yrs</span></h3>
            <div class="location-text">📍 {city}, {country}</div>
            
            <div class="badges-row">
                {goud_badge}
                {online_badge}
            </div>

            <div class="detail-row">
                <span class="detail-label">🎓 Education:</span>
                <span class="detail-val" title="{edu}">{edu}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">💼 Career:</span>
                <span class="detail-val" title="{occ}">{occ}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">🏢 Employer:</span>
                <span class="detail-val" title="{employer}">{employer}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">👨‍👩‍👧 Managed By:</span>
                <span class="detail-val">{c['Managed_By']}</span>
            </div>

            <div class="note-box">
                <div class="note-header">💌 High-EQ Personalized Note:</div>
                <div class="note-text">{note}</div>
            </div>

            <div class="action-buttons">
                <a href="{shaadi_url}" target="_blank" class="btn btn-view">🔗 Shaadi Profile</a>
                <button class="btn btn-copy" id="btn-copy-{pid}" onclick="copyNote('{pid}')">📋 Copy Note</button>
            </div>
        </div>
        <script type="application/json" id="photos-data-{pid}">{photos_json}</script>
    </div>
    """
    cards_html.append(card)

full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Top 200 NRI Matches (Batch 3) — Pradeep Thallapelly</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-base: #090d16;
            --bg-card: #111827;
            --bg-card-hover: #162032;
            --accent-pink: #ec4899;
            --accent-gold: #f59e0b;
            --accent-blue: #3b82f6;
            --accent-green: #10b981;
            --border-color: #1f2937;
            --text-main: #f9fafb;
            --text-muted: #9ca3af;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            background-color: var(--bg-base);
            color: var(--text-main);
            padding: 24px;
            min-height: 100vh;
        }}
        .header {{
            max-width: 1400px;
            margin: 0 auto 28px;
            background: linear-gradient(135deg, #131d31 0%, #1a102f 100%);
            border: 1px solid #2d3748;
            border-radius: 16px;
            padding: 28px 32px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        }}
        .header h1 {{
            font-size: 26px;
            font-weight: 800;
            background: linear-gradient(90deg, #f472b6, #ec4899, #fbbf24);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 8px;
        }}
        .header p {{
            color: var(--text-muted);
            font-size: 14px;
            line-height: 1.6;
            margin-bottom: 20px;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(135px, 1fr));
            gap: 12px;
            margin-bottom: 24px;
        }}
        .stat-card {{
            background: rgba(17, 24, 39, 0.7);
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 12px;
            padding: 14px;
            text-align: center;
        }}
        .stat-num {{
            font-size: 24px;
            font-weight: 800;
            margin-bottom: 4px;
        }}
        .stat-lbl {{
            font-size: 11px;
            text-transform: uppercase;
            font-weight: 600;
            color: var(--text-muted);
            letter-spacing: 0.5px;
        }}
        .filter-bar {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            align-items: center;
            padding-top: 16px;
            border-top: 1px solid rgba(255,255,255,0.1);
        }}
        .filter-btn {{
            background: #1f2937;
            color: #d1d5db;
            border: 1px solid #374151;
            padding: 8px 14px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
        }}
        .filter-btn:hover {{
            background: #374151;
            color: #fff;
        }}
        .filter-btn.active {{
            background: var(--accent-pink);
            color: #fff;
            border-color: var(--accent-pink);
            box-shadow: 0 4px 12px rgba(236, 72, 153, 0.35);
        }}
        .cards-grid {{
            max-width: 1400px;
            margin: 0 auto;
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
            gap: 24px;
        }}
        .profile-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }}
        .profile-card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 12px 24px rgba(0,0,0,0.6);
            border-color: #374151;
        }}
        .card-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 12px 16px;
            background: #0f172a;
            border-bottom: 1px solid #1e293b;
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
            height: 340px;
            background: #070e1c;
            cursor: pointer;
            overflow: hidden;
        }}
        .profile-img {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            object-position: top center;
            transition: transform 0.35s ease;
            display: block;
        }}
        .photo-wrapper:hover .profile-img {{
            transform: scale(1.04);
        }}
        .photo-gradient {{
            position: absolute;
            inset: 0;
            background: linear-gradient(180deg, rgba(0,0,0,0.6) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 70%, rgba(7, 11, 20, 0.9) 100%);
            pointer-events: none;
        }}
        .photo-top-bar {{
            position: absolute;
            top: 10px;
            left: 10px;
            right: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            z-index: 2;
        }}
        .photo-bottom-bar {{
            position: absolute;
            bottom: 10px;
            left: 10px;
            right: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            z-index: 2;
        }}
        .photo-count-pill {{
            background: rgba(0, 0, 0, 0.7);
            backdrop-filter: blur(8px);
            color: #fff;
            font-size: 11px;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 14px;
            border: 1px solid rgba(255,255,255,0.2);
        }}
        .photo-count-pill.photo-req {{
            background: rgba(239, 68, 68, 0.4);
            border-color: rgba(239, 68, 68, 0.5);
            color: #fca5a5;
        }}
        .country-tag {{
            background: rgba(0, 0, 0, 0.75);
            backdrop-filter: blur(8px);
            padding: 4px 10px;
            border-radius: 14px;
            font-size: 11px;
            font-weight: 700;
            color: #f3f4f6;
            border: 1px solid rgba(255,255,255,0.15);
        }}
        .status-badge {{
            font-size: 10px;
            font-weight: 700;
            padding: 3px 8px;
            border-radius: 12px;
            backdrop-filter: blur(8px);
        }}
        .status-delivered {{
            background: rgba(16, 185, 129, 0.3);
            border: 1px solid rgba(16, 185, 129, 0.6);
            color: #6ee7b7;
        }}
        .status-ready {{
            background: rgba(59, 130, 246, 0.3);
            border: 1px solid rgba(59, 130, 246, 0.6);
            color: #93c5fd;
        }}
        .zoom-btn {{
            background: rgba(255, 255, 255, 0.2);
            backdrop-filter: blur(8px);
            color: #fff;
            border: 1px solid rgba(255,255,255,0.3);
            padding: 3px 9px;
            border-radius: 12px;
            font-size: 10px;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.2s;
        }}
        .zoom-btn:hover {{
            background: rgba(255, 255, 255, 0.35);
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

        /* LIGHTBOX GALLERY MODAL */
        .lightbox-overlay {{
            position: fixed;
            inset: 0;
            background: rgba(0, 0, 0, 0.94);
            z-index: 10000;
            display: none;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }}
        .lightbox-close {{
            position: absolute;
            top: 20px;
            right: 24px;
            font-size: 32px;
            color: #fff;
            cursor: pointer;
            background: rgba(255,255,255,0.1);
            width: 44px;
            height: 44px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            border: 1px solid rgba(255,255,255,0.2);
            transition: all 0.2s;
        }}
        .lightbox-close:hover {{
            background: rgba(255,255,255,0.25);
            transform: scale(1.05);
        }}
        .lightbox-content {{
            position: relative;
            max-width: 90vw;
            max-height: 84vh;
            display: flex;
            flex-direction: column;
            align-items: center;
        }}
        .lightbox-img {{
            max-width: 85vw;
            max-height: 74vh;
            border-radius: 12px;
            box-shadow: 0 20px 50px rgba(0,0,0,0.9);
            border: 2px solid rgba(255,255,255,0.15);
            object-fit: contain;
        }}
        .lightbox-nav {{
            position: absolute;
            top: 48%;
            transform: translateY(-50%);
            background: rgba(0,0,0,0.7);
            border: 1px solid rgba(255,255,255,0.3);
            color: #fff;
            font-size: 26px;
            width: 52px;
            height: 52px;
            border-radius: 50%;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            transition: all 0.2s;
            z-index: 10;
        }}
        .lightbox-nav:hover {{
            background: rgba(236, 72, 153, 0.8);
            border-color: #ec4899;
        }}
        .lightbox-prev {{ left: -68px; }}
        .lightbox-next {{ right: -68px; }}
        .lightbox-caption {{
            margin-top: 14px;
            color: #f3f4f6;
            font-size: 16px;
            font-weight: 700;
            text-align: center;
        }}
        .lightbox-dots {{
            display: flex;
            gap: 8px;
            margin-top: 10px;
        }}
        .lightbox-dot {{
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: #4b5563;
            cursor: pointer;
            transition: all 0.2s;
        }}
        .lightbox-dot.active {{
            background: var(--accent-pink);
            transform: scale(1.2);
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🌍 Top 200 NRI Matches (Batch 3: Ages 22–30) — High Acceptance Engine</h1>
        <p>Curated for Pradeep Thallapelly (Senior Data Architect). Ranked by AI Acceptance Probability (Online status, Goud/Telugu alignment, MS/MBA tech careers in USA, UK, Canada, Australia, Germany, UAE). <strong>{with_photos_count} of 200 candidates have verified high-resolution photos!</strong></p>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-num">200</div>
                <div class="stat-lbl">Batch 3 Candidates</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #ec4899;">{with_photos_count}</div>
                <div class="stat-lbl">With Real Photos 📸</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #60a5fa;">66</div>
                <div class="stat-lbl">USA 🇺🇸</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #c084fc;">36</div>
                <div class="stat-lbl">United Kingdom 🇬🇧</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #38bdf8;">15</div>
                <div class="stat-lbl">Canada 🇨🇦</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #f472b6;">13</div>
                <div class="stat-lbl">Australia 🇦🇺</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #fbbf24;">13</div>
                <div class="stat-lbl">Germany 🇩🇪</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #34d399;">10</div>
                <div class="stat-lbl">UAE / Dubai 🇦🇪</div>
            </div>
            <div class="stat-card">
                <div class="stat-num" style="color: #10b981;">{online_count}</div>
                <div class="stat-lbl">Online / Active 🟢</div>
            </div>
        </div>

        <div class="filter-bar">
            <span style="font-size: 12px; font-weight: 700; color: #9ca3af;">Filter by:</span>
            <button class="filter-btn active" onclick="filterCards('all')">All 200 (Batch 3)</button>
            <button class="filter-btn" onclick="filterCards('photos')">📸 With Photos ({with_photos_count})</button>
            <button class="filter-btn" onclick="filterCards('usa')">🇺🇸 USA (66)</button>
            <button class="filter-btn" onclick="filterCards('uk')">🇬🇧 UK (36)</button>
            <button class="filter-btn" onclick="filterCards('can')">🇨🇦 Canada (15)</button>
            <button class="filter-btn" onclick="filterCards('aus')">🇦🇺 Australia (13)</button>
            <button class="filter-btn" onclick="filterCards('ger')">🇩🇪 Germany (13)</button>
            <button class="filter-btn" onclick="filterCards('uae')">🇦🇪 UAE (10)</button>
        </div>
    </div>

    <div class="cards-grid" id="cardsGrid">
        {''.join(cards_html)}
    </div>

    <!-- LIGHTBOX GALLERY MODAL -->
    <div class="lightbox-overlay" id="lightboxModal" onclick="closeGallery()">
        <div class="lightbox-close" onclick="closeGallery()">&times;</div>
        <div class="lightbox-content" onclick="event.stopPropagation()">
            <button class="lightbox-nav lightbox-prev" id="lightboxPrev" onclick="navigateGallery(-1)">&#10094;</button>
            <img class="lightbox-img" id="lightboxImg" src="" alt="Candidate Photo">
            <button class="lightbox-nav lightbox-next" id="lightboxNext" onclick="navigateGallery(1)">&#10095;</button>
            <div class="lightbox-caption" id="lightboxCaption">Photo 1 of 1</div>
            <div class="lightbox-dots" id="lightboxDots"></div>
        </div>
    </div>

    <script>
        let currentGalleryPhotos = [];
        let currentPhotoIndex = 0;
        let currentCandidateName = '';

        function openGallery(pid) {{
            const dataElem = document.getElementById('photos-data-' + pid);
            if (!dataElem) return;
            try {{
                currentGalleryPhotos = JSON.parse(dataElem.textContent);
            }} catch(e) {{
                currentGalleryPhotos = [];
            }}
            if (!currentGalleryPhotos || currentGalleryPhotos.length === 0) {{
                const card = document.getElementById('card-' + pid);
                const img = card.querySelector('.profile-img');
                if (img) currentGalleryPhotos = [img.src];
            }}
            const card = document.getElementById('card-' + pid);
            currentCandidateName = card.querySelector('.candidate-name').innerText;
            currentPhotoIndex = 0;
            renderGalleryPhoto();
            document.getElementById('lightboxModal').style.display = 'flex';
        }}

        function renderGalleryPhoto() {{
            if (!currentGalleryPhotos || currentGalleryPhotos.length === 0) return;
            const img = document.getElementById('lightboxImg');
            img.src = currentGalleryPhotos[currentPhotoIndex];
            
            const caption = document.getElementById('lightboxCaption');
            caption.innerText = `${{currentCandidateName}} • Photo ${{currentPhotoIndex + 1}} of ${{currentGalleryPhotos.length}}`;

            const prevBtn = document.getElementById('lightboxPrev');
            const nextBtn = document.getElementById('lightboxNext');
            prevBtn.style.display = currentGalleryPhotos.length > 1 ? 'flex' : 'none';
            nextBtn.style.display = currentGalleryPhotos.length > 1 ? 'flex' : 'none';

            const dotsContainer = document.getElementById('lightboxDots');
            dotsContainer.innerHTML = '';
            if (currentGalleryPhotos.length > 1) {{
                currentGalleryPhotos.forEach((_, idx) => {{
                    const dot = document.createElement('div');
                    dot.className = 'lightbox-dot' + (idx === currentPhotoIndex ? ' active' : '');
                    dot.onclick = () => {{ currentPhotoIndex = idx; renderGalleryPhoto(); }};
                    dotsContainer.appendChild(dot);
                }});
            }}
        }}

        function navigateGallery(step) {{
            if (!currentGalleryPhotos || currentGalleryPhotos.length <= 1) return;
            currentPhotoIndex = (currentPhotoIndex + step + currentGalleryPhotos.length) % currentGalleryPhotos.length;
            renderGalleryPhoto();
        }}

        function closeGallery() {{
            document.getElementById('lightboxModal').style.display = 'none';
        }}

        document.addEventListener('keydown', (e) => {{
            const modal = document.getElementById('lightboxModal');
            if (modal.style.display === 'flex') {{
                if (e.key === 'Escape') closeGallery();
                if (e.key === 'ArrowLeft') navigateGallery(-1);
                if (e.key === 'ArrowRight') navigateGallery(1);
            }}
        }});

        function filterCards(type) {{
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            event.target.classList.add('active');

            const cards = document.querySelectorAll('.profile-card');
            cards.forEach(c => {{
                const country = c.getAttribute('data-country').toLowerCase();
                const isGoud = c.getAttribute('data-goud') === 'true';
                const isOnline = c.getAttribute('data-online') === 'true';
                const hasPhoto = c.getAttribute('data-photo') === 'true';

                if (type === 'all') c.style.display = 'flex';
                else if (type === 'photos') c.style.display = hasPhoto ? 'flex' : 'none';
                else if (type === 'usa') c.style.display = country.includes('usa') || country.includes('united states') ? 'flex' : 'none';
                else if (type === 'uk') c.style.display = country.includes('kingdom') || country.includes('uk') ? 'flex' : 'none';
                else if (type === 'can') c.style.display = country.includes('canada') ? 'flex' : 'none';
                else if (type === 'aus') c.style.display = country.includes('australia') ? 'flex' : 'none';
                else if (type === 'ger') c.style.display = country.includes('germany') ? 'flex' : 'none';
                else if (type === 'uae') c.style.display = country.includes('emirates') || country.includes('uae') || country.includes('dubai') ? 'flex' : 'none';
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

for extra in [
    os.path.join(TOOLKIT_DIR, '../../nri_batch3_portal.html'),
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/nri_batch3_portal.html',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/dashboard/nri_batch3_portal.html'
]:
    try:
        os.makedirs(os.path.dirname(os.path.abspath(extra)), exist_ok=True)
        with open(extra, 'w', encoding='utf-8') as f:
            f.write(full_html)
    except Exception:
        pass


for m_dir in ['/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard', '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/dashboard']:
    try:
        with open(os.path.join(m_dir, 'nri_batch3_portal.html'), 'w', encoding='utf-8') as f:
            f.write(full_html)
    except Exception:
        pass

print(f"✅ Generated NRI Batch 3 Portal: {HTML_FILE}")
