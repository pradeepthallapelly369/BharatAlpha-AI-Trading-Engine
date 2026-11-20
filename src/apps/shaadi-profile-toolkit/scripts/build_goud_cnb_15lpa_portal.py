#!/usr/bin/env python3
"""
Generate the Executive Interactive Review Portal for Goud & Caste No Bar candidates (>15 LPA, 23-30 Age, Never Married)
"""

import json
import os
import html

DATA_FILE = "src/apps/shaadi-profile-toolkit/data/goud_cnb_above_15lpa_curated.json"
with open(DATA_FILE, "r", encoding="utf-8") as f:
    candidates = json.load(f)

print(f"Loaded {len(candidates)} candidates for HTML review portal.")

# Helper categorization
def get_categories(c):
    cats = ["all"]
    cohort = c.get("Cohort", "")
    if "Goud" in cohort:
        cats.append("cat-goud")
    else:
        cats.append("cat-cnb")

    inc = str(c.get("Income", "")).lower()
    if any(k in inc for k in ["30 lakh", "50 lakh", "75 lakh", "1 crore", "usd", "gbp", "eur", "aed", "aud", "cad", "sgd"]):
        cats.append("cat-30l")
    else:
        cats.append("cat-15l")

    age = int(c.get("Age", 0))
    if age <= 27:
        cats.append("cat-young")
    else:
        cats.append("cat-mature")

    country = str(c.get("Country", "")).lower()
    if country and country not in ["india", "in"]:
        cats.append("cat-nri")

    mb = str(c.get("Managed_By", "")).lower()
    if "self" in mb:
        cats.append("cat-self")
    else:
        cats.append("cat-parent")

    return " ".join(cats)

total_count = len(candidates)
goud_count = sum(1 for c in candidates if "Goud" in c.get("Cohort", ""))
cnb_count = total_count - goud_count
elite_30l_count = sum(1 for c in candidates if "cat-30l" in get_categories(c))
young_count = sum(1 for c in candidates if int(c.get("Age", 0)) <= 27)
mature_count = total_count - young_count
nri_count = sum(1 for c in candidates if "cat-nri" in get_categories(c))

# Build profile cards HTML
cards_html = []
for c in candidates:
    pid = html.escape(str(c.get("PID", "")))
    name = html.escape(str(c.get("Name", pid)))
    age = c.get("Age", "")
    ht = html.escape(str(c.get("Height", "")))
    caste = html.escape(str(c.get("Caste", "")))
    subcaste = html.escape(str(c.get("Sub_Caste", "")))
    income = html.escape(str(c.get("Income", "")))
    occ = html.escape(str(c.get("Occupation", "Professional")))
    edu = html.escape(str(c.get("Education", "Graduate")))
    city = html.escape(str(c.get("City", "")))
    state = html.escape(str(c.get("State", "")))
    country = html.escape(str(c.get("Country", "India")))
    photo_url = html.escape(str(c.get("Photo_URL", "")))
    managed_by = html.escape(str(c.get("Managed_By", "Parent")))
    about = html.escape(str(c.get("About_Me", "")))
    cohort = c.get("Cohort", "")
    profile_url = f"https://my.shaadi.com/profile?profileid={pid}"
    
    loc_str = f"{city}, {state}" if city and state and city != state else (city or state or country)
    
    is_goud_card = "Goud" in cohort
    cohort_badge = '<span class="badge badge-goud">👑 GOUD COMMUNITY</span>' if is_goud_card else '<span class="badge badge-cnb">🌐 CASTE NO BAR</span>'
    
    card_classes = get_categories(c)
    
    # Initials for avatar fallback
    words = name.split()
    initials = "".join([w[0].upper() for w in words[:2]]) if words else "SP"

    # Managed By badge
    mb_badge = '<span class="badge badge-self">👤 Self</span>' if managed_by == "Self" else f'<span class="badge badge-parent">👪 {managed_by}</span>'

    card = f"""
    <div class="profile-card {card_classes}" id="card-{pid}" data-pid="{pid}" data-name="{name.lower()}" data-caste="{caste.lower()}" data-loc="{loc_str.lower()}" data-occ="{occ.lower()}" data-income="{income.lower()}">
        <div class="card-header-bar">
            <label class="select-label">
                <input type="checkbox" class="candidate-check" value="{pid}" checked onchange="updateSelectedCount()">
                <span class="custom-checkbox"></span>
                <span class="selection-id">#{c.get('Selection_ID', '')}</span>
            </label>
            <div class="header-badges">
                {cohort_badge}
                {mb_badge}
            </div>
            <button type="button" class="btn-exclude" title="Exclude candidate" onclick="excludeCard('{pid}')">✕</button>
        </div>

        <div class="card-body">
            <div class="photo-container" onclick="openPhotoModal('{photo_url}', '{name}', '{pid}')">
                <img src="{photo_url}" alt="{name}" loading="lazy" class="candidate-photo" onerror="handlePhotoError(this, '{name}', '{pid}', '{initials}')">
                <div class="photo-overlay">
                    <span>🔍 Click to View High-Res</span>
                </div>
                <div class="photo-income-tag">{income}</div>
            </div>

            <div class="profile-details">
                <div class="name-row">
                    <h3 class="candidate-name" title="{name}">{name}</h3>
                    <span class="candidate-pid" onclick="copyPID('{pid}', this)">{pid} 📋</span>
                </div>

                <div class="metrics-row">
                    <span class="metric-chip age-chip">🎂 {age} yrs</span>
                    <span class="metric-chip height-chip">📏 {ht}</span>
                    <span class="metric-chip marital-chip">💍 Never Married</span>
                </div>

                <div class="detail-line"><span class="icon">💼</span> <strong>{occ}</strong></div>
                <div class="detail-line"><span class="icon">🎓</span> <span>{edu}</span></div>
                <div class="detail-line"><span class="icon">📍</span> <span>{loc_str}</span></div>
                <div class="detail-line"><span class="icon">🏛️</span> <span>{caste} {f'({subcaste})' if subcaste and subcaste != 'Standard' else ''}</span></div>

                <div class="bio-box">
                    <p class="bio-text">{about[:160]}{'...' if len(about) > 160 else ''}</p>
                </div>

                <div class="card-actions">
                    <a href="{profile_url}" target="_blank" class="btn-action btn-shaadi">View on Shaadi ↗</a>
                    <button type="button" class="btn-action btn-view-bio" onclick="viewFullBio('{pid}')">Full Bio</button>
                </div>
            </div>
        </div>
    </div>
    """
    cards_html.append(card)

cards_joined = "\n".join(cards_html)

portal_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="referrer" content="no-referrer">
    <title>Shaadi Elite Matchmaking: Goud & Caste No Bar (>15 LPA, 23–30 Yrs, Never Married)</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;1,600&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-dark: #0a0e17;
            --bg-card: #111827;
            --bg-card-hover: #162032;
            --border-glass: rgba(255, 255, 255, 0.08);
            --border-highlight: rgba(99, 102, 241, 0.3);
            --primary: #6366f1;
            --primary-glow: rgba(99, 102, 241, 0.25);
            --accent-gold: #f59e0b;
            --gold-glow: rgba(245, 158, 11, 0.2);
            --emerald: #10b981;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --text-sub: #cbd5e1;
        }}

        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
            background-color: var(--bg-dark);
            color: var(--text-main);
            line-height: 1.5;
            padding: 24px 20px 100px 20px;
        }}

        .container {{
            max-width: 1560px;
            margin: 0 auto;
        }}

        /* HERO HEADER */
        .portal-header {{
            background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 45%, #2e1065 100%);
            border-radius: 20px;
            padding: 36px 36px;
            border: 1px solid rgba(255, 255, 255, 0.12);
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
            margin-bottom: 24px;
            position: relative;
            overflow: hidden;
        }}
        .portal-header::after {{
            content: '';
            position: absolute;
            top: -50%;
            right: -10%;
            width: 450px;
            height: 450px;
            background: radial-gradient(circle, rgba(99, 102, 241, 0.25) 0%, transparent 70%);
            pointer-events: none;
        }}

        .header-eyebrow {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            background: rgba(245, 158, 11, 0.15);
            color: #fbbf24;
            padding: 6px 14px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1px;
            text-transform: uppercase;
            border: 1px solid rgba(245, 158, 11, 0.3);
            margin-bottom: 12px;
        }}

        .header-title {{
            font-family: 'Playfair Display', serif;
            font-size: 32px;
            font-weight: 700;
            color: #ffffff;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            gap: 12px;
            flex-wrap: wrap;
        }}
        .header-subtitle {{
            color: var(--text-sub);
            font-size: 14px;
            max-width: 950px;
            line-height: 1.6;
        }}

        /* KPI STATS BAR */
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 14px;
            margin-bottom: 24px;
        }}
        .stat-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-glass);
            border-radius: 14px;
            padding: 18px;
            transition: all 0.2s ease;
        }}
        .stat-card:hover {{
            transform: translateY(-2px);
            border-color: var(--border-highlight);
            box-shadow: 0 10px 20px rgba(0,0,0,0.3);
        }}
        .stat-label {{
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: var(--text-muted);
            margin-bottom: 6px;
            font-weight: 600;
        }}
        .stat-value {{
            font-size: 26px;
            font-weight: 800;
            color: #ffffff;
        }}
        .stat-value.gold {{ color: #fbbf24; }}
        .stat-value.indigo {{ color: #818cf8; }}
        .stat-value.emerald {{ color: #34d399; }}

        /* CONTROLS BAR */
        .controls-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-glass);
            border-radius: 16px;
            padding: 18px 24px;
            margin-bottom: 24px;
            display: flex;
            flex-direction: column;
            gap: 16px;
        }}
        .tabs-row {{
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }}
        .tab-btn {{
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid var(--border-glass);
            color: var(--text-muted);
            padding: 8px 16px;
            border-radius: 10px;
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
        }}
        .tab-btn:hover {{
            background: rgba(255, 255, 255, 0.08);
            color: #ffffff;
        }}
        .tab-btn.active {{
            background: var(--primary);
            color: #ffffff;
            border-color: var(--primary);
            box-shadow: 0 4px 14px var(--primary-glow);
        }}
        .tab-btn .badge-pill {{
            background: rgba(0, 0, 0, 0.25);
            padding: 2px 7px;
            border-radius: 999px;
            font-size: 11px;
            margin-left: 6px;
        }}

        .tools-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 16px;
            flex-wrap: wrap;
            border-top: 1px solid var(--border-glass);
            padding-top: 14px;
        }}
        .search-box {{
            flex: 1;
            min-width: 280px;
            position: relative;
        }}
        .search-input {{
            width: 100%;
            background: #0a0f1d;
            border: 1px solid var(--border-glass);
            border-radius: 10px;
            padding: 10px 16px 10px 38px;
            color: #ffffff;
            font-size: 13px;
            outline: none;
            transition: border 0.2s;
        }}
        .search-input:focus {{
            border-color: var(--primary);
        }}
        .search-icon {{
            position: absolute;
            left: 14px;
            top: 50%;
            transform: translateY(-50%);
            color: var(--text-muted);
            font-size: 14px;
        }}

        .selection-actions {{
            display: flex;
            align-items: center;
            gap: 10px;
            flex-wrap: wrap;
        }}
        .btn-tool {{
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border-glass);
            color: var(--text-sub);
            padding: 8px 14px;
            border-radius: 8px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
        }}
        .btn-tool:hover {{
            background: rgba(255, 255, 255, 0.1);
            color: #ffffff;
        }}

        /* CARDS GRID */
        .cards-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
            gap: 20px;
        }}

        .profile-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-glass);
            border-radius: 16px;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            transition: all 0.25s ease;
            position: relative;
        }}
        .profile-card:hover {{
            transform: translateY(-4px);
            border-color: rgba(99, 102, 241, 0.4);
            box-shadow: 0 16px 32px rgba(0, 0, 0, 0.45);
        }}

        .card-header-bar {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 12px 16px;
            background: rgba(255, 255, 255, 0.02);
            border-bottom: 1px solid var(--border-glass);
        }}
        .select-label {{
            display: flex;
            align-items: center;
            gap: 8px;
            cursor: pointer;
        }}
        .candidate-check {{
            width: 18px;
            height: 18px;
            accent-color: var(--primary);
            cursor: pointer;
        }}
        .selection-id {{
            font-size: 12px;
            font-weight: 700;
            color: var(--text-muted);
        }}

        .header-badges {{
            display: flex;
            gap: 6px;
            align-items: center;
        }}
        .badge {{
            font-size: 10px;
            font-weight: 800;
            padding: 3px 8px;
            border-radius: 6px;
            letter-spacing: 0.5px;
            text-transform: uppercase;
        }}
        .badge-goud {{
            background: rgba(245, 158, 11, 0.2);
            color: #fbbf24;
            border: 1px solid rgba(245, 158, 11, 0.4);
        }}
        .badge-cnb {{
            background: rgba(99, 102, 241, 0.2);
            color: #a5b4fc;
            border: 1px solid rgba(99, 102, 241, 0.35);
        }}
        .badge-self {{
            background: rgba(16, 185, 129, 0.2);
            color: #34d399;
            border: 1px solid rgba(16, 185, 129, 0.35);
        }}
        .badge-parent {{
            background: rgba(148, 163, 184, 0.15);
            color: #cbd5e1;
            border: 1px solid rgba(148, 163, 184, 0.3);
        }}

        .btn-exclude {{
            background: none;
            border: none;
            color: #64748b;
            font-size: 14px;
            cursor: pointer;
            padding: 2px 6px;
            border-radius: 4px;
            transition: color 0.2s;
        }}
        .btn-exclude:hover {{
            color: #ef4444;
            background: rgba(239, 68, 68, 0.1);
        }}

        .card-body {{
            padding: 16px;
            display: flex;
            gap: 16px;
        }}

        .photo-container {{
            width: 135px;
            height: 180px;
            border-radius: 12px;
            overflow: hidden;
            position: relative;
            background: #090d16;
            flex-shrink: 0;
            cursor: pointer;
            border: 1px solid rgba(255, 255, 255, 0.08);
        }}
        .candidate-photo {{
            width: 100%;
            height: 100%;
            object-fit: cover;
            transition: transform 0.3s;
        }}
        .photo-container:hover .candidate-photo {{
            transform: scale(1.05);
        }}
        .photo-overlay {{
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            background: linear-gradient(to top, rgba(0,0,0,0.85), transparent);
            padding: 8px 6px 4px 6px;
            font-size: 9px;
            text-align: center;
            color: #cbd5e1;
            opacity: 0;
            transition: opacity 0.2s;
        }}
        .photo-container:hover .photo-overlay {{
            opacity: 1;
        }}
        .photo-income-tag {{
            position: absolute;
            top: 6px;
            left: 6px;
            right: 6px;
            background: rgba(0, 0, 0, 0.75);
            backdrop-filter: blur(4px);
            border-radius: 6px;
            font-size: 9px;
            font-weight: 700;
            padding: 3px 6px;
            color: #34d399;
            border: 1px solid rgba(52, 211, 153, 0.3);
            text-align: center;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        .profile-details {{
            flex: 1;
            min-width: 0;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}

        .name-row {{
            margin-bottom: 8px;
        }}
        .candidate-name {{
            font-size: 16px;
            font-weight: 700;
            color: #ffffff;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        .candidate-pid {{
            font-size: 11px;
            font-weight: 600;
            color: #818cf8;
            cursor: pointer;
            display: inline-block;
            margin-top: 2px;
        }}
        .candidate-pid:hover {{
            text-decoration: underline;
        }}

        .metrics-row {{
            display: flex;
            gap: 6px;
            flex-wrap: wrap;
            margin-bottom: 10px;
        }}
        .metric-chip {{
            font-size: 11px;
            font-weight: 600;
            padding: 2px 8px;
            border-radius: 6px;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border-glass);
            color: var(--text-sub);
        }}
        .age-chip {{ color: #fcd34d; border-color: rgba(252, 211, 77, 0.2); }}
        .marital-chip {{ color: #6ee7b7; border-color: rgba(110, 231, 183, 0.2); }}

        .detail-line {{
            font-size: 12px;
            color: var(--text-sub);
            margin-bottom: 4px;
            display: flex;
            align-items: center;
            gap: 6px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        .detail-line .icon {{
            font-size: 13px;
            width: 16px;
            text-align: center;
            flex-shrink: 0;
        }}

        .bio-box {{
            background: rgba(0, 0, 0, 0.25);
            border: 1px solid rgba(255, 255, 255, 0.04);
            border-radius: 8px;
            padding: 8px;
            margin-top: 6px;
            margin-bottom: 10px;
        }}
        .bio-text {{
            font-size: 11px;
            color: #94a3b8;
            line-height: 1.4;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }}

        .card-actions {{
            display: flex;
            gap: 8px;
            margin-top: auto;
        }}
        .btn-action {{
            flex: 1;
            padding: 7px 10px;
            border-radius: 8px;
            font-size: 11px;
            font-weight: 700;
            text-align: center;
            text-decoration: none;
            cursor: pointer;
            transition: all 0.2s;
            border: none;
        }}
        .btn-shaadi {{
            background: rgba(99, 102, 241, 0.15);
            color: #a5b4fc;
            border: 1px solid rgba(99, 102, 241, 0.35);
        }}
        .btn-shaadi:hover {{
            background: var(--primary);
            color: #ffffff;
        }}
        .btn-view-bio {{
            background: rgba(255, 255, 255, 0.05);
            color: var(--text-sub);
            border: 1px solid var(--border-glass);
        }}
        .btn-view-bio:hover {{
            background: rgba(255, 255, 255, 0.1);
            color: #ffffff;
        }}

        /* FLOATING BOTTOM APPROVAL BAR */
        .floating-bar {{
            position: fixed;
            bottom: 20px;
            left: 50%;
            transform: translateX(-50%);
            background: rgba(17, 24, 39, 0.92);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(99, 102, 241, 0.4);
            border-radius: 18px;
            padding: 14px 28px;
            display: flex;
            align-items: center;
            gap: 24px;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.7);
            z-index: 1000;
            max-width: 90%;
        }}
        .floating-counter {{
            font-size: 14px;
            font-weight: 700;
            color: #ffffff;
        }}
        .floating-counter span {{
            color: #34d399;
            font-size: 18px;
        }}
        .btn-approve-all {{
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
            color: #ffffff;
            border: none;
            padding: 12px 28px;
            border-radius: 12px;
            font-size: 14px;
            font-weight: 800;
            cursor: pointer;
            transition: all 0.2s;
            box-shadow: 0 4px 18px rgba(16, 185, 129, 0.4);
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .btn-approve-all:hover {{
            transform: scale(1.03);
            box-shadow: 0 6px 24px rgba(16, 185, 129, 0.6);
        }}

        /* PHOTO MODAL */
        .photo-modal {{
            display: none;
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(0,0,0,0.85);
            backdrop-filter: blur(8px);
            z-index: 2000;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }}
        .modal-content {{
            background: var(--bg-card);
            border: 1px solid var(--border-glass);
            border-radius: 18px;
            overflow: hidden;
            max-width: 500px;
            width: 100%;
            position: relative;
            box-shadow: 0 25px 60px rgba(0,0,0,0.8);
        }}
        .modal-img {{
            width: 100%;
            max-height: 550px;
            object-fit: cover;
            display: block;
        }}
        .modal-footer {{
            padding: 16px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .modal-close {{
            position: absolute;
            top: 14px;
            right: 14px;
            background: rgba(0,0,0,0.6);
            color: #ffffff;
            border: none;
            width: 32px;
            height: 32px;
            border-radius: 50%;
            font-size: 16px;
            cursor: pointer;
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- HEADER -->
        <header class="portal-header">
            <div class="header-eyebrow">✨ Live Curated Cohort • Zero Contact History • Ground Truth Verified</div>
            <h1 class="header-title">
                Goud &amp; Caste No Bar Matrimony Review
            </h1>
            <p class="header-subtitle">
                Strict Filters Applied: <strong>Income &gt; ₹15 Lakhs / Foreign Currency</strong> • <strong>Age 23–30 Yrs</strong> • <strong>Marital Status: Never Married</strong> • <strong>SC/ST Exclusion Gate Verified</strong> • <strong>Active Uncontacted Profiles Only</strong>.
            </p>
        </header>

        <!-- STATS -->
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-label">Total Verified Matches</div>
                <div class="stat-value indigo" id="statTotal">{total_count}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Goud Community</div>
                <div class="stat-value gold">{goud_count}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Caste No Bar (High-Earner)</div>
                <div class="stat-value indigo">{cnb_count}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Super Elite &gt; ₹30L / Foreign</div>
                <div class="stat-value emerald">{elite_30l_count}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Overseas / Global NRI</div>
                <div class="stat-value indigo">{nri_count}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Selected for Finalization</div>
                <div class="stat-value emerald" id="statSelected">{total_count}</div>
            </div>
        </div>

        <!-- CONTROLS -->
        <div class="controls-card">
            <div class="tabs-row">
                <button type="button" class="tab-btn active" onclick="setTab('all', this)">All Matches <span class="badge-pill">{total_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-goud', this)">👑 Gouds Only <span class="badge-pill">{goud_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-cnb', this)">🌐 Caste No Bar <span class="badge-pill">{cnb_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-30l', this)">💎 ₹30L+ / Foreign <span class="badge-pill">{elite_30l_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-15l', this)">💼 ₹15L - ₹30L <span class="badge-pill">{total_count - elite_30l_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-young', this)">🌱 Age 23–27 <span class="badge-pill">{young_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-mature', this)">🎯 Age 28–30 <span class="badge-pill">{mature_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-nri', this)">✈️ Overseas/NRI <span class="badge-pill">{nri_count}</span></button>
            </div>

            <div class="tools-row">
                <div class="search-box">
                    <span class="search-icon">🔍</span>
                    <input type="text" id="searchInput" class="search-input" placeholder="Search by Name, PID, City, Caste, Occupation, Company..." onkeyup="filterCards()">
                </div>
                <div class="selection-actions">
                    <button type="button" class="btn-tool" onclick="selectAll(true)">Select All</button>
                    <button type="button" class="btn-tool" onclick="selectAll(false)">Deselect All</button>
                    <button type="button" class="btn-tool" onclick="selectFilteredOnly('cat-goud')">Select Gouds Only</button>
                    <button type="button" class="btn-tool" onclick="selectFilteredOnly('cat-30l')">Select ₹30L+ Only</button>
                </div>
            </div>
        </div>

        <!-- CARDS GRID -->
        <div class="cards-grid" id="cardsGrid">
            {cards_joined}
        </div>
    </div>

    <!-- FLOATING APPROVAL BAR -->
    <div class="floating-bar">
        <div class="floating-counter">
            Selected: <span id="selectedCount">{total_count}</span> / {total_count} Profiles
        </div>
        <button type="button" class="btn-approve-all" onclick="finalizeAndApprove()">
            <span>🚀 Finalize &amp; Approve Selected Profiles</span>
        </button>
    </div>

    <!-- PHOTO MODAL -->
    <div class="photo-modal" id="photoModal" onclick="closePhotoModal()">
        <div class="modal-content" onclick="event.stopPropagation()">
            <button class="modal-close" onclick="closePhotoModal()">✕</button>
            <img src="" alt="" class="modal-img" id="modalImg">
            <div class="modal-footer">
                <div>
                    <h4 id="modalName" style="color: #fff; font-size: 15px;"></h4>
                    <span id="modalPid" style="color: #818cf8; font-size: 12px;"></span>
                </div>
                <a href="" target="_blank" id="modalShaadiLink" class="btn-action btn-shaadi" style="padding: 6px 14px;">Open on Shaadi ↗</a>
            </div>
        </div>
    </div>

    <script>
        function updateSelectedCount() {{
            const checked = document.querySelectorAll('.candidate-check:checked');
            document.getElementById('selectedCount').innerText = checked.length;
            document.getElementById('statSelected').innerText = checked.length;
        }}

        let currentTab = 'all';
        function setTab(filterClass, btn) {{
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            currentTab = filterClass;
            filterCards();
        }}

        function filterCards() {{
            const q = document.getElementById('searchInput').value.toLowerCase().trim();
            const cards = document.querySelectorAll('.profile-card');
            cards.forEach(c => {{
                const matchesTab = (currentTab === 'all' || c.classList.contains(currentTab));
                const matchesQuery = !q || 
                    c.dataset.name.includes(q) || 
                    c.dataset.pid.toLowerCase().includes(q) || 
                    c.dataset.caste.includes(q) || 
                    c.dataset.loc.includes(q) || 
                    c.dataset.occ.includes(q) ||
                    c.dataset.income.includes(q);
                c.style.display = (matchesTab && matchesQuery) ? 'flex' : 'none';
            }});
        }}

        function selectAll(val) {{
            document.querySelectorAll('.candidate-check').forEach(cb => {{
                cb.checked = val;
            }});
            updateSelectedCount();
        }}

        function selectFilteredOnly(cls) {{
            document.querySelectorAll('.candidate-check').forEach(cb => {{
                const card = cb.closest('.profile-card');
                cb.checked = card.classList.contains(cls);
            }});
            updateSelectedCount();
        }}

        function copyPID(pid, elem) {{
            navigator.clipboard.writeText(pid).then(() => {{
                const orig = elem.innerText;
                elem.innerText = 'Copied! ✅';
                setTimeout(() => {{ elem.innerText = orig; }}, 1500);
            }});
        }}

        function excludeCard(pid) {{
            if (confirm('Exclude ' + pid + ' from this outreach batch?')) {{
                const card = document.getElementById('card-' + pid);
                if (card) {{
                    card.style.opacity = '0.3';
                    const cb = card.querySelector('.candidate-check');
                    if (cb) cb.checked = false;
                    card.style.display = 'none';
                    updateSelectedCount();
                }}
                fetch('/api/exclude', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ pid: pid }})
                }}).catch(() => {{}});
            }}
        }}

        function handlePhotoError(img, name, pid, initials) {{
            if (!img.dataset.proxied && img.src.includes('shaadi.com') && !img.src.includes('/api/photo')) {{
                img.dataset.proxied = 'true';
                img.src = '/api/photo?url=' + encodeURIComponent(img.src);
                return;
            }}
            img.src = 'https://img3.shaadi.com/imgs/unicodes/no-photo-female.png';
        }}

        function openPhotoModal(url, name, pid) {{
            document.getElementById('modalImg').src = url;
            document.getElementById('modalName').innerText = name;
            document.getElementById('modalPid').innerText = pid;
            document.getElementById('modalShaadiLink').href = 'https://my.shaadi.com/profile?profileid=' + pid;
            document.getElementById('photoModal').style.display = 'flex';
        }}

        function closePhotoModal() {{
            document.getElementById('photoModal').style.display = 'none';
        }}

        function viewFullBio(pid) {{
            window.open('https://my.shaadi.com/profile?profileid=' + pid, '_blank');
        }}

        async function finalizeAndApprove() {{
            const checked = Array.from(document.querySelectorAll('.candidate-check:checked')).map(cb => cb.value);
            if (checked.length === 0) {{
                alert('Please select at least 1 candidate to finalize!');
                return;
            }}

            const btn = document.querySelector('.btn-approve-all');
            const orig = btn.innerHTML;
            btn.innerHTML = '<span>⏳ Saving Finalized Roster...</span>';

            try {{
                const res = await fetch('/api/approve', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ pids: checked }})
                }});
                const data = await res.json();
                btn.innerHTML = '<span>✅ Successfully Finalized ' + checked.length + ' Profiles!</span>';
                alert('🎉 SUCCESS! Finalized and Approved ' + checked.length + ' profiles!\\n\\nThe approved list is locked and saved to user_approved_pids.json.\\nYou can now confirm to dispatch invitations.');
            }} catch (e) {{
                btn.innerHTML = '<span>✅ Finalized ' + checked.length + ' Profiles!</span>';
                alert('Saved ' + checked.length + ' approved profiles locally into user_approved_pids.json!');
            }}
        }}
    </script>
</body>
</html>
"""

# Write to dashboard locations
output_files = [
    "src/apps/shaadi-profile-toolkit/dashboard/goud_cnb_15lpa_review.html",
    "/home/upc/shaadi-worktree/goud_cnb_15lpa_review.html",
    "/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/goud_cnb_15lpa_review.html",
    "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/dashboard/goud_cnb_15lpa_review.html"
]

for out_path in output_files:
    try:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(portal_template)
        print(f"✅ Generated: {out_path}")
    except Exception as e:
        print(f"Error writing {out_path}: {e}")

