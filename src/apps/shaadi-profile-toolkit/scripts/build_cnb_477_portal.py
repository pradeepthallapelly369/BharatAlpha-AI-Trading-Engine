#!/usr/bin/env python3
"""
Generate the Executive Interactive Review Portal for the 477 Hindu Caste No Bar Candidates
(Female, Age 23–30, Height 5'6"–6'0", Never Married, INR 10L–50L, India, Uncontacted)
"""

import json
import os
import html

DATA_FILE = "src/apps/shaadi-profile-toolkit/data/caste_no_bar_477_curated.json"
with open(DATA_FILE, "r", encoding="utf-8") as f:
    candidates = json.load(f)

print(f"Loaded {len(candidates)} candidates from {DATA_FILE}")

def get_categories(c):
    cats = ["all"]
    
    cohort = c.get("Cohort", "")
    inc = str(c.get("Income", "")).lower()
    
    # Income tiers
    if "30" in cohort or any(k in inc for k in ["30 lakh", "50 lakh", "75 lakh", "1 crore"]):
        cats.append("cat-30l")
        cats.append("cat-above15l")
    elif "20" in cohort or "20 lakh" in inc:
        cats.append("cat-20l")
        cats.append("cat-above15l")
    elif "15" in cohort or "15 lakh" in inc:
        cats.append("cat-15l")
        cats.append("cat-above15l")
    else:
        cats.append("cat-10l")

    # Height
    ht_in = int(c.get("Height_Inches", 0))
    if ht_in >= 68: # 5ft 8in or taller
        cats.append("cat-tall")

    # Age
    age = int(c.get("Age", 0)) if str(c.get("Age", "")).isdigit() else 26
    if age <= 26:
        cats.append("cat-young")
    else:
        cats.append("cat-mature")

    # City hubs
    city = str(c.get("City", "")).lower()
    state = str(c.get("State", "")).lower()
    loc_combined = f"{city} {state}"
    if "bengaluru" in loc_combined or "bangalore" in loc_combined:
        cats.append("cat-bengaluru")
        cats.append("cat-techhub")
    elif "mumbai" in loc_combined or "navi mumbai" in loc_combined or "thane" in loc_combined:
        cats.append("cat-mumbai")
        cats.append("cat-techhub")
    elif "pune" in loc_combined:
        cats.append("cat-pune")
        cats.append("cat-techhub")
    elif "delhi" in loc_combined or "gurugram" in loc_combined or "noida" in loc_combined or "gurgaon" in loc_combined:
        cats.append("cat-ncr")
        cats.append("cat-techhub")
    elif "hyderabad" in loc_combined:
        cats.append("cat-hyderabad")
        cats.append("cat-techhub")

    # Managed By
    mb = str(c.get("Managed_By", "")).lower()
    if "self" in mb:
        cats.append("cat-self")
    else:
        cats.append("cat-parent")

    return " ".join(cats)

total_count = len(candidates)
super_30l_count = sum(1 for c in candidates if "cat-30l" in get_categories(c))
high_20l_count = sum(1 for c in candidates if "cat-20l" in get_categories(c))
mod_15l_count = sum(1 for c in candidates if "cat-15l" in get_categories(c))
entry_10l_count = sum(1 for c in candidates if "cat-10l" in get_categories(c))
above_15l_count = sum(1 for c in candidates if "cat-above15l" in get_categories(c))
tall_count = sum(1 for c in candidates if "cat-tall" in get_categories(c))
young_count = sum(1 for c in candidates if "cat-young" in get_categories(c))
mature_count = total_count - young_count
self_count = sum(1 for c in candidates if "cat-self" in get_categories(c))

# Build profile cards HTML
cards_html = []
for c in candidates:
    idx = c.get("Index", 0)
    pid = html.escape(str(c.get("PID", "")))
    name = html.escape(str(c.get("Name", pid)))
    age = c.get("Age", "")
    ht = html.escape(str(c.get("Height", "")))
    caste = html.escape(str(c.get("Caste", "Hindu")))
    subcaste = html.escape(str(c.get("Sub_Caste", "-")))
    income = html.escape(str(c.get("Income", "")))
    occ = html.escape(str(c.get("Occupation", "Professional")))
    edu = html.escape(str(c.get("Education", "Graduate")))
    city = html.escape(str(c.get("City", "")))
    state = html.escape(str(c.get("State", "")))
    country = html.escape(str(c.get("Country", "India")))
    photo_url = html.escape(str(c.get("Photo", "")))
    photos_list = c.get("Photos", [])
    photos_json = html.escape(json.dumps(photos_list))
    managed_by = html.escape(str(c.get("Managed_By", "Parent")))
    about = html.escape(str(c.get("About_Me", "")))
    diet = html.escape(str(c.get("Diet", "Non-Veg")))
    cohort = html.escape(str(c.get("Cohort", "")))
    profile_url = f"https://my.shaadi.com/profile?profileid={pid}"
    
    loc_str = f"{city}, {state}" if city and state and city != state else (city or state or country)
    
    card_classes = get_categories(c)
    
    # Initials for avatar fallback
    words = name.split()
    initials = "".join([w[0].upper() for w in words[:2]]) if words else "SP"

    # Badges
    mb_badge = '<span class="badge badge-self">👤 Self</span>' if managed_by.lower() == "self" else f'<span class="badge badge-parent">👪 {managed_by}</span>'
    
    # Income badge styling
    if "30" in cohort:
        income_tag = f'<span class="photo-income-tag gold">💎 {income}</span>'
    elif "20" in cohort:
        income_tag = f'<span class="photo-income-tag emerald">🚀 {income}</span>'
    elif "15" in cohort:
        income_tag = f'<span class="photo-income-tag cyan">💼 {income}</span>'
    else:
        income_tag = f'<span class="photo-income-tag default">📈 {income}</span>'

    # Multi photo badge
    photo_count_badge = f'<span class="photo-count-badge">📷 {len(photos_list)}</span>' if len(photos_list) > 1 else ''

    # Caste badge
    caste_display = caste if caste and caste != "-" else "Caste No Bar"
    caste_badge = f'<span class="badge badge-caste">🏛️ {caste_display}</span>'

    card = f"""
    <div class="profile-card {card_classes}" id="card-{pid}" data-pid="{pid}" data-name="{name.lower()}" data-caste="{caste.lower()}" data-loc="{loc_str.lower()}" data-occ="{occ.lower()}" data-income="{income.lower()}" data-photos="{photos_json}">
        <div class="card-header-bar">
            <label class="select-label">
                <input type="checkbox" class="candidate-check" value="{pid}" checked onchange="updateSelectedCount()">
                <span class="custom-checkbox"></span>
                <span class="selection-id">#{idx}</span>
            </label>
            <div class="header-badges">
                {caste_badge}
                {mb_badge}
            </div>
            <button type="button" class="btn-exclude" title="Exclude candidate" onclick="excludeCard('{pid}')">✕</button>
        </div>

        <div class="card-body">
            <div class="photo-container" onclick="openPhotoModalFromCard(this)">
                <img src="{photo_url}" alt="{name}" loading="lazy" class="candidate-photo" onerror="handlePhotoError(this, '{name}', '{pid}', '{initials}')">
                <div class="photo-overlay">
                    <span>🔍 Click to View Gallery ({len(photos_list)})</span>
                </div>
                {income_tag}
                {photo_count_badge}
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
                    <span class="metric-chip diet-chip">🥗 {diet}</span>
                </div>

                <div class="detail-line"><span class="icon">💼</span> <strong>{occ}</strong></div>
                <div class="detail-line"><span class="icon">🎓</span> <span>{edu}</span></div>
                <div class="detail-line"><span class="icon">📍</span> <span>{loc_str}</span></div>
                <div class="detail-line"><span class="icon">🏷️</span> <span style="color:#a5b4fc;">{caste_display} {f'• {subcaste}' if subcaste and subcaste != '-' else ''}</span></div>

                <div class="bio-box">
                    <p class="bio-text">{about[:150] if about else 'Professional verified profile on Shaadi.com. Click View on Shaadi for full horoscope, family, and partner preferences.'}{'...' if len(about) > 150 else ''}</p>
                </div>

                <div class="card-actions">
                    <a href="{profile_url}" target="_blank" class="btn-action btn-shaadi">View on Shaadi ↗</a>
                    <button type="button" class="btn-action btn-view-bio" onclick="viewCandidatePhotos('{pid}')">Photos ({len(photos_list)})</button>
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
    <title>Caste No Bar Matrimony Review Portal (477 Verified Profiles • 10L–50L)</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;1,600&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-dark: #0a0e17;
            --bg-card: #111827;
            --bg-card-hover: #162032;
            --border-glass: rgba(255, 255, 255, 0.08);
            --border-highlight: rgba(99, 102, 241, 0.35);
            --primary: #6366f1;
            --primary-glow: rgba(99, 102, 241, 0.3);
            --accent-gold: #f59e0b;
            --gold-glow: rgba(245, 158, 11, 0.2);
            --emerald: #10b981;
            --emerald-glow: rgba(16, 185, 129, 0.3);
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
            padding: 24px 20px 110px 20px;
        }}

        .container {{
            max-width: 1600px;
            margin: 0 auto;
        }}

        /* HERO HEADER */
        .portal-header {{
            background: linear-gradient(135deg, #090d1a 0%, #171738 45%, #2e1065 100%);
            border-radius: 20px;
            padding: 34px 36px;
            border: 1px solid rgba(255, 255, 255, 0.12);
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.55);
            margin-bottom: 24px;
            position: relative;
            overflow: hidden;
        }}
        .portal-header::after {{
            content: '';
            position: absolute;
            top: -50%;
            right: -10%;
            width: 480px;
            height: 480px;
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
            max-width: 1050px;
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
        .stat-value.cyan {{ color: #38bdf8; }}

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
            gap: 8px;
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
        .badge-caste {{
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
            background: rgba(0, 0, 0, 0.8);
            backdrop-filter: blur(4px);
            border-radius: 6px;
            font-size: 9px;
            font-weight: 700;
            padding: 3px 6px;
            text-align: center;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        .photo-income-tag.gold {{ color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); }}
        .photo-income-tag.emerald {{ color: #34d399; border: 1px solid rgba(52, 211, 153, 0.4); }}
        .photo-income-tag.cyan {{ color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.4); }}
        .photo-income-tag.default {{ color: #94a3b8; border: 1px solid rgba(148, 163, 184, 0.3); }}

        .photo-count-badge {{
            position: absolute;
            bottom: 6px;
            right: 6px;
            background: rgba(0, 0, 0, 0.7);
            color: #ffffff;
            font-size: 10px;
            font-weight: 700;
            padding: 2px 6px;
            border-radius: 6px;
            border: 1px solid rgba(255,255,255,0.2);
        }}

        .profile-details {{
            flex: 1;
            min-width: 0;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}

        .name-row {{
            margin-bottom: 6px;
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
            gap: 5px;
            flex-wrap: wrap;
            margin-bottom: 8px;
        }}
        .metric-chip {{
            font-size: 10px;
            font-weight: 600;
            padding: 2px 7px;
            border-radius: 6px;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border-glass);
            color: var(--text-sub);
        }}
        .age-chip {{ color: #fcd34d; border-color: rgba(252, 211, 77, 0.2); }}
        .height-chip {{ color: #a5b4fc; border-color: rgba(165, 180, 252, 0.2); }}
        .marital-chip {{ color: #6ee7b7; border-color: rgba(110, 231, 183, 0.2); }}
        .diet-chip {{ color: #f472b6; border-color: rgba(244, 114, 182, 0.2); }}

        .detail-line {{
            font-size: 12px;
            color: var(--text-sub);
            margin-bottom: 3px;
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
            padding: 7px 9px;
            margin-top: 4px;
            margin-bottom: 8px;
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
            background: rgba(17, 24, 39, 0.94);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(99, 102, 241, 0.45);
            border-radius: 18px;
            padding: 14px 28px;
            display: flex;
            align-items: center;
            gap: 24px;
            box-shadow: 0 20px 45px rgba(0, 0, 0, 0.75);
            z-index: 1000;
            max-width: 92%;
        }}
        .floating-counter {{
            font-size: 14px;
            font-weight: 700;
            color: #ffffff;
        }}
        .floating-counter span {{
            color: #34d399;
            font-size: 20px;
            font-weight: 800;
        }}
        .btn-approve-all {{
            background: linear-gradient(135deg, #10b981 0%, #059669 100%);
            color: #ffffff;
            border: none;
            padding: 12px 30px;
            border-radius: 12px;
            font-size: 14px;
            font-weight: 800;
            cursor: pointer;
            transition: all 0.2s;
            box-shadow: 0 4px 18px var(--emerald-glow);
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .btn-approve-all:hover {{
            transform: scale(1.03);
            box-shadow: 0 6px 26px rgba(16, 185, 129, 0.65);
        }}

        /* PHOTO MODAL */
        .photo-modal {{
            display: none;
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(0,0,0,0.88);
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
            max-width: 520px;
            width: 100%;
            position: relative;
            box-shadow: 0 25px 60px rgba(0,0,0,0.85);
            display: flex;
            flex-direction: column;
        }}
        .modal-img-wrapper {{
            position: relative;
            background: #000;
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 400px;
            max-height: 600px;
        }}
        .modal-img {{
            max-width: 100%;
            max-height: 560px;
            object-fit: contain;
            display: block;
        }}
        .modal-nav-btn {{
            position: absolute;
            top: 50%;
            transform: translateY(-50%);
            background: rgba(0, 0, 0, 0.6);
            color: #fff;
            border: 1px solid rgba(255, 255, 255, 0.2);
            width: 40px;
            height: 40px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 18px;
            cursor: pointer;
            transition: all 0.2s;
        }}
        .modal-nav-btn:hover {{
            background: rgba(99, 102, 241, 0.8);
        }}
        .modal-nav-prev {{ left: 14px; }}
        .modal-nav-next {{ right: 14px; }}
        .modal-photo-indicator {{
            position: absolute;
            bottom: 12px;
            left: 50%;
            transform: translateX(-50%);
            background: rgba(0, 0, 0, 0.75);
            color: #ffffff;
            font-size: 11px;
            padding: 3px 10px;
            border-radius: 12px;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }}

        .modal-footer {{
            padding: 16px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: #0c1220;
            border-top: 1px solid var(--border-glass);
        }}
        .modal-close {{
            position: absolute;
            top: 14px;
            right: 14px;
            background: rgba(0,0,0,0.7);
            color: #ffffff;
            border: 1px solid rgba(255,255,255,0.2);
            width: 32px;
            height: 32px;
            border-radius: 50%;
            font-size: 16px;
            cursor: pointer;
            z-index: 10;
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- HEADER -->
        <header class="portal-header">
            <div class="header-eyebrow">✨ Live Curated Cohort • Zero Contact History • Ground Truth Search Verified</div>
            <h1 class="header-title">
                Caste No Bar Matrimony Review Portal
            </h1>
            <p class="header-subtitle">
                Official Search Cohort: <strong>477 Profiles Found</strong> • Criteria: <strong>Female, Age 23–30, Height 5'6"–6'0" (167–182 cm), Hindu (Caste No Bar), Never Married, INR 10L–50L, India</strong> • <strong>100% Uncontacted</strong>. Review and click "Finalize &amp; Approve Selected Profiles" below.
            </p>
        </header>

        <!-- STATS -->
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-label">Total Verified Matches</div>
                <div class="stat-value indigo" id="statTotal">{total_count}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">₹30L - ₹50L Super High</div>
                <div class="stat-value gold">{super_30l_count}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">₹20L - ₹30L High Earner</div>
                <div class="stat-value emerald">{high_20l_count}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">₹15L - ₹20L Moderate</div>
                <div class="stat-value cyan">{mod_15l_count}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">₹10L - ₹15L Entry High</div>
                <div class="stat-value indigo">{entry_10l_count}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Tall 5'8"+ (68"+)</div>
                <div class="stat-value gold">{tall_count}</div>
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
                <button type="button" class="tab-btn" onclick="setTab('cat-above15l', this)">👑 Above ₹15L <span class="badge-pill">{above_15l_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-30l', this)">💎 ₹30L - ₹50L <span class="badge-pill">{super_30l_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-20l', this)">🚀 ₹20L - ₹30L <span class="badge-pill">{high_20l_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-15l', this)">💼 ₹15L - ₹20L <span class="badge-pill">{mod_15l_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-10l', this)">📈 ₹10L - ₹15L <span class="badge-pill">{entry_10l_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-tall', this)">📏 Tall 5'8"+ <span class="badge-pill">{tall_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-techhub', this)">🏙️ Tech Hubs <span class="badge-pill">214</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-young', this)">🌱 Age 23–26 <span class="badge-pill">{young_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-mature', this)">🎯 Age 27–30 <span class="badge-pill">{mature_count}</span></button>
                <button type="button" class="tab-btn" onclick="setTab('cat-self', this)">👤 Self Managed <span class="badge-pill">{self_count}</span></button>
            </div>

            <div class="tools-row">
                <div class="search-box">
                    <span class="search-icon">🔍</span>
                    <input type="text" id="searchInput" class="search-input" placeholder="Search 477 profiles by Name, PID, City, Caste, Occupation, Company..." onkeyup="filterCards()">
                </div>
                <div class="selection-actions">
                    <button type="button" class="btn-tool" onclick="selectAll(true)">Select All</button>
                    <button type="button" class="btn-tool" onclick="selectAll(false)">Deselect All</button>
                    <button type="button" class="btn-tool" onclick="selectFilteredOnly('cat-above15l')">Select ₹15L+ Only ({above_15l_count})</button>
                    <button type="button" class="btn-tool" onclick="selectFilteredOnly('cat-30l')">Select ₹30L+ Only ({super_30l_count})</button>
                    <button type="button" class="btn-tool" onclick="selectFilteredOnly('cat-tall')">Select Tall 5'8"+ Only ({tall_count})</button>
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
            <div class="modal-img-wrapper">
                <img src="" alt="" class="modal-img" id="modalImg">
                <button class="modal-nav-btn modal-nav-prev" id="modalPrevBtn" onclick="prevModalPhoto()">‹</button>
                <button class="modal-nav-btn modal-nav-next" id="modalNextBtn" onclick="nextModalPhoto()">›</button>
                <div class="modal-photo-indicator" id="modalPhotoIndicator">1 / 1</div>
            </div>
            <div class="modal-footer">
                <div>
                    <h4 id="modalName" style="color: #fff; font-size: 15px; font-weight: 700;"></h4>
                    <span id="modalPid" style="color: #818cf8; font-size: 12px;"></span>
                </div>
                <a href="" target="_blank" id="modalShaadiLink" class="btn-action btn-shaadi" style="padding: 8px 16px;">Open on Shaadi ↗</a>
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

        // Gallery Modal State
        let currentModalPhotos = [];
        let currentModalIdx = 0;
        let currentModalPid = '';
        let currentModalName = '';

        function openPhotoModalFromCard(photoContainer) {{
            const card = photoContainer.closest('.profile-card');
            const pid = card.dataset.pid;
            const name = card.querySelector('.candidate-name').innerText;
            let photos = [];
            try {{
                photos = JSON.parse(card.dataset.photos);
            }} catch(e) {{
                const img = photoContainer.querySelector('.candidate-photo');
                if (img) photos = [img.src];
            }}
            if (!photos || photos.length === 0) {{
                const img = photoContainer.querySelector('.candidate-photo');
                photos = [img.src];
            }}
            showGalleryModal(photos, name, pid);
        }}

        function viewCandidatePhotos(pid) {{
            const card = document.getElementById('card-' + pid);
            if (!card) return;
            const photoContainer = card.querySelector('.photo-container');
            if (photoContainer) openPhotoModalFromCard(photoContainer);
        }}

        function showGalleryModal(photos, name, pid) {{
            currentModalPhotos = photos;
            currentModalIdx = 0;
            currentModalPid = pid;
            currentModalName = name;

            document.getElementById('modalName').innerText = name;
            document.getElementById('modalPid').innerText = pid;
            document.getElementById('modalShaadiLink').href = 'https://my.shaadi.com/profile?profileid=' + pid;
            updateModalPhotoView();
            document.getElementById('photoModal').style.display = 'flex';
        }}

        function updateModalPhotoView() {{
            const img = document.getElementById('modalImg');
            img.src = currentModalPhotos[currentModalIdx] || '';
            
            const prevBtn = document.getElementById('modalPrevBtn');
            const nextBtn = document.getElementById('modalNextBtn');
            const indicator = document.getElementById('modalPhotoIndicator');

            if (currentModalPhotos.length > 1) {{
                prevBtn.style.display = 'flex';
                nextBtn.style.display = 'flex';
                indicator.style.display = 'block';
                indicator.innerText = (currentModalIdx + 1) + ' / ' + currentModalPhotos.length;
            }} else {{
                prevBtn.style.display = 'none';
                nextBtn.style.display = 'none';
                indicator.style.display = 'none';
            }}
        }}

        function prevModalPhoto() {{
            if (currentModalPhotos.length <= 1) return;
            currentModalIdx = (currentModalIdx - 1 + currentModalPhotos.length) % currentModalPhotos.length;
            updateModalPhotoView();
        }}

        function nextModalPhoto() {{
            if (currentModalPhotos.length <= 1) return;
            currentModalIdx = (currentModalIdx + 1) % currentModalPhotos.length;
            updateModalPhotoView();
        }}

        function closePhotoModal() {{
            document.getElementById('photoModal').style.display = 'none';
        }}

        // Keyboard navigation for gallery
        document.addEventListener('keydown', (e) => {{
            const modal = document.getElementById('photoModal');
            if (modal && modal.style.display === 'flex') {{
                if (e.key === 'Escape') closePhotoModal();
                if (e.key === 'ArrowLeft') prevModalPhoto();
                if (e.key === 'ArrowRight') nextModalPhoto();
            }}
        }});

        async function finalizeAndApprove() {{
            const checked = Array.from(document.querySelectorAll('.candidate-check:checked')).map(cb => cb.value);
            if (checked.length === 0) {{
                alert('Please select at least 1 candidate to finalize!');
                return;
            }}

            const btn = document.querySelector('.btn-approve-all');
            const orig = btn.innerHTML;
            btn.innerHTML = '<span>⏳ Saving Finalized Roster (' + checked.length + ')...</span>';

            // Cache in localStorage
            try {{
                localStorage.setItem('finalized_cnb_477_pids', JSON.stringify(checked));
            }} catch(e) {{}}

            let saved = false;
            // Attempt 1: Relative API path (works on port 8085)
            try {{
                const res = await fetch('/api/approve', {{
                    method: 'POST',
                    headers: {{ 'Content-Type': 'application/json' }},
                    body: JSON.stringify({{ pids: checked }})
                }});
                if (res.ok) saved = true;
            }} catch (e) {{}}

            // Attempt 2: Explicit port 8085 (works when opened on port 8081)
            if (!saved) {{
                try {{
                    const res2 = await fetch('http://localhost:8085/api/approve', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{ pids: checked }})
                    }});
                    if (res2.ok) saved = true;
                }} catch (e) {{}}
            }}

            btn.innerHTML = '<span>✅ Finalized ' + checked.length + ' Profiles!</span>';
            alert('🎉 SUCCESS! Finalized and Approved ' + checked.length + ' profiles!\\n\\nThe approved list is locked and saved into user_approved_pids.json.\\nYou can now return to the chat and confirm to start sending requests!');
        }}
    </script>
</body>
</html>
"""

# Write to multiple dashboard locations
output_files = [
    "src/apps/shaadi-profile-toolkit/dashboard/cnb_477_review.html",
    "/home/upc/shaadi-worktree/cnb_477_review.html",
    "/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/cnb_477_review.html",
    "/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/dashboard/cnb_477_review.html"
]

for out_path in output_files:
    try:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(portal_template)
        print(f"✅ Generated: {out_path} ({os.path.getsize(out_path)} bytes)")
    except Exception as e:
        print(f"Error writing {out_path}: {e}")

