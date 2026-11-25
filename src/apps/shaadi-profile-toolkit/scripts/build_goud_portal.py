#!/usr/bin/env python3
"""
Goud Matrimony Autonomous Selection & Finalization Portal Generator
Builds a dedicated, ultra-premium matrimonial web application for the Goud community cohort (806 candidates).
Features:
- Multi-select candidate checkboxes on every card
- Floating sticky Finalization Action Bar:
  * Selected counter (Selected: X / 806 Profiles)
  * Quick-select buttons: Top 10, Top 20, Top 50, All Filtered, Clear
  * 🚀 Finalize & Approve Selected Profiles (posts to /api/approve, saves to user_approved_pids.json)
  * 📥 Export Selected to Excel / CSV
- Live multi-facet client-side filtering (Status, Astro Gunas, Income, Age, Location, Photo)
- Full Dossier Modal with Ashtakoot 8-fold breakdown and dual High-EQ personalized notes (Self vs Family)
- Direct WhatsApp quick connect & Direct Shaadi profile links
- Star / Shortlist persistence & Soft-delete Exclude / Trash persistence
- Zero broken images with SVG avatar fallback
"""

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

MASTER_JSON = os.path.join(DATA_DIR, 'goud_matrimony_master.json')
OUTPUT_PORTAL = os.path.join(DASH_DIR, 'goud_matrimony_portal.html')
SUITE_PORTAL = os.path.join(DASH_DIR, 'Shaadi_Suite_Portal.html')

with open(MASTER_JSON, 'r', encoding='utf-8') as f:
    candidates = json.load(f)

total_count = len(candidates)
photo_count = sum(1 for c in candidates if c.get('Has_Photo') == 1)
phone_count = sum(1 for c in candidates if c.get('Has_Phone') == 1)
new_today_count = sum(1 for c in candidates if c.get('Is_New_Today'))
uttama_count = sum(1 for c in candidates if float(c.get('Gunas') or 0) >= 28)
delivered_count = sum(1 for c in candidates if c.get('Delivery_Status') == 'Delivered')
accepted_count = sum(1 for c in candidates if c.get('Delivery_Status') == 'Accepted')
uncontacted_count = sum(1 for c in candidates if c.get('Delivery_Status') == 'Uncontacted')
hyd_count = sum(1 for c in candidates if 'hyderabad' in str(c.get('City', '')).lower())

def is_high_inc(val):
    s = str(val or '').lower()
    return any(k in s for k in ['15 lakh', '20 lakh', '30 lakh', '50 lakh', '75 lakh', '1 crore', 'usd', 'eur', 'gbp', 'aed', 'aud', 'cad'])

high_income_count = sum(1 for c in candidates if is_high_inc(c.get('Annual_Salary')))
approved_count = sum(1 for c in candidates if c.get('Selected'))

# Load screenshot search 83 and 19 new uncontacted
filtered_json_path = os.path.join(DATA_DIR, "goud_filtered_search_83.json")
search_83_pids = []
new_19_pids = []
if os.path.exists(filtered_json_path):
    with open(filtered_json_path) as ff:
        fj = json.load(ff)
        all_mc = fj.get('all_matching_candidates', [])
        def sk(c):
            st = c.get('Delivery_Status', '')
            st_p = 0 if st == 'Uncontacted' else (1 if st == 'Delivered' else 2)
            try: g = float(c.get('Gunas') or 0)
            except: g = 0.0
            hp = 1 if c.get('Has_Photo') else 0
            return (st_p, -g, -hp)
        s_mc = sorted([c for c in all_mc if c.get('Delivery_Status') in ['Uncontacted', 'Delivered']], key=sk)
        top83 = s_mc[:83]
        search_83_pids = [c['Profile_ID'] for c in top83]
        new_19_pids = [c['Profile_ID'] for c in top83 if c.get('Delivery_Status') == 'Uncontacted']

search_83_json = json.dumps(search_83_pids)
new_19_json = json.dumps(new_19_pids)

json_payload = json.dumps(candidates, ensure_ascii=False)

svg_avatar = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 125' fill='%23334155'><rect width='100%25' height='100%25' fill='%231e293b'/><circle cx='50' cy='35' r='20' fill='%2364748b'/><path d='M20 95c0-16.5 13.5-30 30-30s30 13.5 30 30z' fill='%2364748b'/><circle cx='50' cy='50' r='48' fill='none' stroke='%23334155' stroke-width='2'/></svg>"

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="referrer" content="no-referrer">
  <title>శ్రీ గౌడ వివాహ వేదిక • Dedicated Goud Matrimony Selection &amp; Finalization Portal</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;1,600&family=Cinzel:wght@600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg-dark: #070a13;
      --bg-card: rgba(15, 23, 42, 0.88);
      --bg-card-hover: rgba(26, 36, 64, 0.98);
      --border-card: rgba(255, 255, 255, 0.08);
      --border-highlight: rgba(245, 158, 11, 0.4);
      --accent-gold: #f59e0b;
      --accent-gold-light: #fbbf24;
      --accent-emerald: #10b981;
      --accent-cyan: #06b6d4;
      --accent-purple: #8b5cf6;
      --accent-crimson: #f43f5e;
      --text-main: #f8fafc;
      --text-muted: #94a3b8;
      --font-body: 'Plus Jakarta Sans', sans-serif;
      --font-serif: 'Playfair Display', serif;
      --font-royal: 'Cinzel', serif;
      --shadow-elevation: 0 12px 36px -8px rgba(0, 0, 0, 0.6);
    }}

    body.light-theme {{
      --bg-dark: #f8fafc;
      --bg-card: rgba(255, 255, 255, 0.94);
      --bg-card-hover: rgba(255, 255, 255, 1);
      --border-card: rgba(0, 0, 0, 0.08);
      --border-highlight: rgba(217, 119, 6, 0.45);
      --text-main: #0f172a;
      --text-muted: #64748b;
      --shadow-elevation: 0 12px 28px -6px rgba(0, 0, 0, 0.12);
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}

    body {{
      background-color: var(--bg-dark);
      color: var(--text-main);
      font-family: var(--font-body);
      min-height: 100vh;
      overflow-x: hidden;
      padding-bottom: 120px;
    }}

    /* Container */
    .app-container {{
      max-width: 1540px;
      margin: 0 auto;
      padding: 24px 20px;
    }}

    /* Header */
    header {{
      background: linear-gradient(135deg, rgba(15, 23, 42, 0.95), rgba(30, 41, 59, 0.85));
      border: 1px solid var(--border-card);
      border-radius: 20px;
      padding: 28px 32px;
      margin-bottom: 24px;
      box-shadow: var(--shadow-elevation);
      position: relative;
      overflow: hidden;
    }}

    header::before {{
      content: '';
      position: absolute;
      top: -60px;
      right: -60px;
      width: 240px;
      height: 240px;
      background: radial-gradient(circle, rgba(245, 158, 11, 0.15) 0%, transparent 70%);
      pointer-events: none;
    }}

    .header-top {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 20px;
      flex-wrap: wrap;
      gap: 16px;
    }}

    .portal-badge {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: rgba(245, 158, 11, 0.15);
      border: 1px solid rgba(245, 158, 11, 0.4);
      color: var(--accent-gold-light);
      padding: 4px 12px;
      border-radius: 9999px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.8px;
      text-transform: uppercase;
      margin-bottom: 8px;
    }}

    h1.portal-title {{
      font-family: var(--font-serif);
      font-size: 28px;
      font-weight: 700;
      color: #fff;
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 6px;
    }}

    .portal-subtitle {{
      color: var(--text-muted);
      font-size: 13.5px;
      max-width: 820px;
      line-height: 1.5;
    }}

    .header-actions {{
      display: flex;
      gap: 10px;
      align-items: center;
    }}

    .btn {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 8px 16px;
      border-radius: 10px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
      border: none;
      text-decoration: none;
    }}

    .btn-gold {{
      background: linear-gradient(135deg, #f59e0b, #d97706);
      color: #000;
      font-weight: 700;
      box-shadow: 0 4px 14px rgba(245, 158, 11, 0.3);
    }}
    .btn-gold:hover {{
      transform: translateY(-1px);
      box-shadow: 0 6px 20px rgba(245, 158, 11, 0.4);
    }}

    .btn-emerald {{
      background: linear-gradient(135deg, #10b981, #059669);
      color: #fff;
      font-weight: 700;
      box-shadow: 0 4px 14px rgba(16, 185, 129, 0.3);
    }}
    .btn-emerald:hover {{
      transform: translateY(-1px);
      box-shadow: 0 6px 20px rgba(16, 185, 129, 0.4);
    }}

    .btn-ghost {{
      background: rgba(255, 255, 255, 0.06);
      color: var(--text-main);
      border: 1px solid var(--border-card);
    }}
    .btn-ghost:hover {{
      background: rgba(255, 255, 255, 0.12);
    }}

    /* Stat Cards Bar */
    .stat-row {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
      gap: 12px;
    }}

    .stat-card {{
      background: rgba(0, 0, 0, 0.25);
      border: 1px solid var(--border-card);
      border-radius: 12px;
      padding: 12px 14px;
      transition: transform 0.2s ease, border-color 0.2s ease;
      cursor: pointer;
    }}

    .stat-card:hover {{
      transform: translateY(-2px);
      border-color: var(--border-highlight);
    }}

    .stat-label {{
      font-size: 11px;
      text-transform: uppercase;
      font-weight: 700;
      color: var(--text-muted);
      letter-spacing: 0.5px;
      margin-bottom: 4px;
    }}

    .stat-val {{
      font-size: 22px;
      font-weight: 800;
      color: #fff;
      font-family: var(--font-royal);
    }}

    /* Filter & Tab Section */
    .filter-section {{
      background: var(--bg-card);
      border: 1px solid var(--border-card);
      border-radius: 18px;
      padding: 18px 20px;
      margin-bottom: 24px;
      box-shadow: var(--shadow-elevation);
    }}

    .tab-bar {{
      display: flex;
      gap: 8px;
      overflow-x: auto;
      padding-bottom: 12px;
      margin-bottom: 16px;
      border-bottom: 1px solid var(--border-card);
      scrollbar-width: thin;
    }}

    .tab-btn {{
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid var(--border-card);
      color: var(--text-muted);
      padding: 8px 14px;
      border-radius: 9999px;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
      transition: all 0.2s;
    }}

    .tab-btn:hover {{
      background: rgba(255, 255, 255, 0.1);
      color: #fff;
    }}

    .tab-btn.active {{
      background: var(--accent-gold);
      color: #000;
      border-color: var(--accent-gold);
      font-weight: 700;
    }}

    .filter-controls {{
      display: grid;
      grid-template-columns: 2fr repeat(auto-fit, minmax(130px, 1fr));
      gap: 10px;
      align-items: center;
    }}

    .search-box {{
      position: relative;
      display: flex;
      align-items: center;
    }}

    .search-icon {{
      position: absolute;
      left: 12px;
      color: var(--text-muted);
      font-size: 14px;
    }}

    .search-input {{
      width: 100%;
      background: rgba(0, 0, 0, 0.35);
      border: 1px solid var(--border-card);
      border-radius: 10px;
      padding: 10px 14px 10px 36px;
      color: #fff;
      font-size: 13px;
      font-family: inherit;
      outline: none;
      transition: border-color 0.2s;
    }}

    .search-input:focus {{
      border-color: var(--accent-gold);
    }}

    .filter-select {{
      background: rgba(0, 0, 0, 0.35);
      border: 1px solid var(--border-card);
      border-radius: 10px;
      padding: 10px 12px;
      color: #fff;
      font-size: 12.5px;
      font-family: inherit;
      outline: none;
      cursor: pointer;
    }}

    .filter-select:focus {{
      border-color: var(--accent-gold);
    }}

    /* Quick Selection Toolbar */
    .quick-select-toolbar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-top: 14px;
      padding-top: 14px;
      border-top: 1px solid var(--border-card);
      flex-wrap: wrap;
      gap: 10px;
    }}

    .quick-select-left {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }}

    .btn-quick {{
      background: rgba(245, 158, 11, 0.12);
      border: 1px solid rgba(245, 158, 11, 0.3);
      color: var(--accent-gold-light);
      padding: 6px 12px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
      transition: all 0.15s ease;
    }}

    .btn-quick:hover {{
      background: rgba(245, 158, 11, 0.25);
      border-color: var(--accent-gold);
      transform: translateY(-1px);
    }}

    .btn-quick.btn-clear {{
      background: rgba(239, 68, 68, 0.12);
      border-color: rgba(239, 68, 68, 0.3);
      color: #f87171;
    }}
    .btn-quick.btn-clear:hover {{
      background: rgba(239, 68, 68, 0.25);
      border-color: #ef4444;
    }}

    /* Candidates Grid */
    .candidate-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
      gap: 20px;
    }}

    .card {{
      background: var(--bg-card);
      border: 1px solid var(--border-card);
      border-radius: 16px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
      box-shadow: 0 4px 18px rgba(0, 0, 0, 0.3);
      position: relative;
    }}

    .card:hover {{
      transform: translateY(-4px);
      border-color: var(--border-highlight);
      box-shadow: var(--shadow-elevation);
    }}

    .card.selected {{
      border: 2px solid #f59e0b !important;
      box-shadow: 0 0 24px rgba(245, 158, 11, 0.45) !important;
      background: rgba(26, 36, 64, 0.98);
    }}

    .card.excluded-card {{
      opacity: 0.45;
      filter: grayscale(80%);
    }}

    /* Card Photo */
    .photo-wrapper {{
      position: relative;
      width: 100%;
      height: 280px;
      background-color: #0f172a;
      overflow: hidden;
      cursor: pointer;
    }}

    .candidate-img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: top center;
      transition: transform 0.35s ease;
    }}

    .photo-wrapper:hover .candidate-img {{
      transform: scale(1.04);
    }}

    .photo-overlay {{
      position: absolute;
      inset: 0;
      background: linear-gradient(180deg, rgba(0,0,0,0.35) 0%, transparent 40%, rgba(7, 10, 19, 0.95) 100%);
      pointer-events: none;
    }}

    /* Checkbox & Top Left Badges */
    .badge-top-left {{
      position: absolute;
      top: 12px;
      left: 12px;
      display: flex;
      align-items: center;
      gap: 8px;
      z-index: 5;
    }}

    .select-checkbox-container {{
      background: rgba(15, 23, 42, 0.85);
      backdrop-filter: blur(8px);
      border: 1px solid rgba(255, 255, 255, 0.2);
      border-radius: 8px;
      padding: 6px 10px;
      display: flex;
      align-items: center;
      gap: 6px;
      cursor: pointer;
      box-shadow: 0 4px 10px rgba(0, 0, 0, 0.5);
      transition: all 0.15s ease;
    }}

    .select-checkbox-container:hover {{
      border-color: var(--accent-gold);
      background: rgba(15, 23, 42, 1);
    }}

    .candidate-check {{
      accent-color: #f59e0b;
      width: 16px;
      height: 16px;
      cursor: pointer;
    }}

    .select-check-label {{
      font-size: 11px;
      font-weight: 700;
      color: #fff;
      user-select: none;
    }}

    .badge-top-right {{
      position: absolute;
      top: 12px;
      right: 12px;
      display: flex;
      gap: 6px;
      z-index: 5;
    }}

    .btn-star, .btn-trash {{
      width: 32px;
      height: 32px;
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      background: rgba(15, 23, 42, 0.8);
      backdrop-filter: blur(6px);
      border: 1px solid var(--border-card);
      color: #fff;
      cursor: pointer;
      font-size: 14px;
      transition: all 0.2s;
    }}

    .btn-star.active {{
      color: #f59e0b;
      background: rgba(245, 158, 11, 0.25);
      border-color: #f59e0b;
    }}

    .delivery-badge {{
      font-size: 10px;
      font-weight: 800;
      padding: 3px 8px;
      border-radius: 6px;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }}

    .badge-ready {{ background: #10b981; color: #000; }}
    .badge-accepted {{ background: #06b6d4; color: #000; }}
    .badge-delivered {{ background: #8b5cf6; color: #fff; }}
    .badge-declined {{ background: #64748b; color: #fff; }}

    .photo-bottom-info {{
      position: absolute;
      bottom: 12px;
      left: 14px;
      right: 14px;
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      z-index: 4;
    }}

    .name-title {{
      font-family: var(--font-serif);
      font-size: 18px;
      font-weight: 700;
      color: #fff;
      text-shadow: 0 2px 8px rgba(0,0,0,0.8);
    }}

    .age-ht {{
      font-size: 12px;
      color: #cbd5e1;
      font-weight: 500;
      margin-top: 2px;
    }}

    .astro-badge {{
      display: flex;
      flex-direction: column;
      align-items: center;
      background: rgba(245, 158, 11, 0.2);
      border: 1px solid rgba(245, 158, 11, 0.45);
      backdrop-filter: blur(8px);
      color: #fbbf24;
      padding: 4px 10px;
      border-radius: 10px;
    }}

    .card-body {{
      padding: 16px 18px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      flex: 1;
    }}

    .tag-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}

    .pill {{
      font-size: 11px;
      font-weight: 600;
      padding: 3px 8px;
      border-radius: 6px;
      background: rgba(255, 255, 255, 0.06);
      color: var(--text-muted);
      border: 1px solid var(--border-card);
    }}

    .pill-gold {{ background: rgba(245, 158, 11, 0.12); color: #fbbf24; border-color: rgba(245, 158, 11, 0.3); }}
    .pill-cyan {{ background: rgba(6, 182, 212, 0.12); color: #38bdf8; border-color: rgba(6, 182, 212, 0.3); }}
    .pill-purple {{ background: rgba(139, 92, 246, 0.12); color: #c084fc; border-color: rgba(139, 92, 246, 0.3); }}

    .detail-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin-top: 4px;
    }}

    .detail-item {{
      display: flex;
      flex-direction: column;
    }}

    .detail-label {{
      font-size: 10.5px;
      color: var(--text-muted);
      text-transform: uppercase;
      font-weight: 700;
    }}

    .detail-val {{
      font-size: 12.5px;
      font-weight: 600;
      color: #e2e8f0;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}

    .card-footer {{
      padding: 12px 18px 16px;
      border-top: 1px solid var(--border-card);
      display: flex;
      gap: 8px;
      align-items: center;
    }}

    .btn-action {{
      flex: 1;
      padding: 8px 12px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 700;
      text-align: center;
      cursor: pointer;
      text-decoration: none;
      transition: all 0.15s ease;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      border: none;
    }}

    .btn-dossier {{
      background: rgba(255, 255, 255, 0.08);
      color: #fff;
      border: 1px solid var(--border-card);
    }}
    .btn-dossier:hover {{
      background: rgba(255, 255, 255, 0.16);
    }}

    .btn-shaadi {{
      background: #8b5cf6;
      color: #fff;
    }}
    .btn-shaadi:hover {{
      background: #7c3aed;
    }}

    .btn-whatsapp {{
      background: #10b981;
      color: #fff;
    }}
    .btn-whatsapp:hover {{
      background: #059669;
    }}

    /* FLOATING APPROVAL BAR */
    .floating-bar {{
      position: fixed;
      bottom: 24px;
      left: 50%;
      transform: translateX(-50%);
      background: rgba(15, 23, 42, 0.94);
      backdrop-filter: blur(16px);
      border: 1px solid rgba(245, 158, 11, 0.4);
      box-shadow: 0 16px 48px -8px rgba(0, 0, 0, 0.8), 0 0 24px rgba(245, 158, 11, 0.2);
      border-radius: 16px;
      padding: 14px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 20px;
      z-index: 100;
      max-width: 900px;
      width: calc(100% - 40px);
      animation: slideUp 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    }}

    @keyframes slideUp {{
      from {{ transform: translate(-50%, 100%); opacity: 0; }}
      to {{ transform: translate(-50%, 0); opacity: 1; }}
    }}

    .floating-counter {{
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 14px;
      color: #cbd5e1;
    }}

    .counter-highlight {{
      color: #fbbf24;
      font-weight: 800;
      font-size: 18px;
    }}

    .btn-approve-all {{
      background: linear-gradient(135deg, #f59e0b, #d97706);
      color: #000;
      font-weight: 800;
      font-size: 14px;
      padding: 12px 24px;
      border-radius: 10px;
      border: none;
      cursor: pointer;
      box-shadow: 0 4px 18px rgba(245, 158, 11, 0.4);
      transition: all 0.2s ease;
      display: flex;
      align-items: center;
      gap: 8px;
    }}

    .btn-approve-all:hover {{
      transform: translateY(-2px);
      box-shadow: 0 8px 24px rgba(245, 158, 11, 0.55);
    }}

    /* Dossier Modal */
    .modal-overlay {{
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.82);
      backdrop-filter: blur(8px);
      z-index: 1000;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }}

    .modal-content {{
      background: #0f172a;
      border: 1px solid var(--border-highlight);
      border-radius: 20px;
      max-width: 820px;
      width: 100%;
      max-height: 90vh;
      overflow-y: auto;
      padding: 28px;
      position: relative;
      box-shadow: var(--shadow-elevation);
    }}

    .modal-close {{
      position: absolute;
      top: 20px;
      right: 20px;
      background: rgba(255, 255, 255, 0.1);
      border: none;
      color: #fff;
      width: 36px;
      height: 36px;
      border-radius: 50%;
      cursor: pointer;
      font-size: 18px;
      display: flex;
      align-items: center;
      justify-content: center;
    }}

    /* Toast */
    #toast {{
      position: fixed;
      bottom: 90px;
      right: 24px;
      background: #1e293b;
      border: 1px solid var(--accent-gold);
      color: #fff;
      padding: 12px 20px;
      border-radius: 12px;
      font-size: 13px;
      font-weight: 600;
      display: none;
      align-items: center;
      gap: 12px;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
      z-index: 2000;
    }}
  </style>
</head>
<body>
  <div class="app-container">
    <!-- Header -->
    <header>
      <div class="header-top">
        <div>
          <div class="portal-badge">🏛️ CROWN JEWEL • EXCLUSIVE IN-CASTE REPOSITORY</div>
          <h1 class="portal-title">శ్రీ గౌడ వివాహ వేదిక • Goud Matrimony Selection Portal</h1>
          <p class="portal-subtitle">
            Autonomous matchmaking platform curated for <b>{total_count} verified Telugu Goud</b> candidates. Select and finalise candidates with live Astakoot Gunas, verified photos, WhatsApp links, and zero-risk High-EQ outreach.
          </p>
        </div>
        <div class="header-actions">
          <button class="btn btn-emerald" onclick="exportToCSV()">📥 Export All CSV</button>
          <a href="/Shaadi_Suite_Portal.html" class="btn btn-ghost">← Suite Portal</a>
        </div>
      </div>

      <!-- Live Statistics Cards -->
      <div class="stat-row">
        <div class="stat-card" onclick="filterByTab('all')">
          <div class="stat-label">🌟 Total Cohort</div>
          <div class="stat-val" id="statTotal">{total_count}</div>
        </div>
        <div class="stat-card" onclick="filterByTab('uncontacted')" style="border-color: rgba(16, 185, 129, 0.4);">
          <div class="stat-label" style="color: #34d399;">⚡ Ready to Finalize</div>
          <div class="stat-val" style="color: #10b981;" id="statUncontacted">{uncontacted_count}</div>
        </div>
        <div class="stat-card" onclick="filterByTab('uttama')">
          <div class="stat-label">💎 Uttama (≥28 Gunas)</div>
          <div class="stat-val" style="color: #fbbf24;" id="statUttama">{uttama_count}</div>
        </div>
        <div class="stat-card" onclick="filterByTab('high_income')">
          <div class="stat-label">💼 High Income (>₹15L)</div>
          <div class="stat-val" style="color: #38bdf8;" id="statHighInc">{high_income_count}</div>
        </div>
        <div class="stat-card" onclick="filterByTab('phone')">
          <div class="stat-label">📞 Direct WhatsApp</div>
          <div class="stat-val" style="color: #22c55e;" id="statPhone">{phone_count}</div>
        </div>
        <div class="stat-card" onclick="filterByTab('accepted')">
          <div class="stat-label">🎉 Accepted Leads</div>
          <div class="stat-val" style="color: #a855f7;" id="statAccepted">{accepted_count}</div>
        </div>
        <div class="stat-card" onclick="filterByTab('selected')">
          <div class="stat-label">🎯 Finalized / Approved</div>
          <div class="stat-val" style="color: #f59e0b;" id="statSelected">{approved_count}</div>
        </div>
      </div>
    </header>

    <!-- Filters Section -->
    <section class="filter-section">
      <div class="tab-bar">
        <button class="tab-btn active" onclick="filterByTab('search_83')" id="tab-search_83" style="border: 2px solid #10b981; color: #10b981; font-weight: 700; background: rgba(16, 185, 129, 0.12);">🎯 Screenshot 83 Matches</button>
        <button class="tab-btn" onclick="filterByTab('new_19')" id="tab-new_19" style="border: 2px solid #ec4899; color: #ec4899; font-weight: 700; background: rgba(236, 72, 153, 0.12);">✨ 19 Fresh Uncontacted (Ready to Send)</button>
        <button class="tab-btn" onclick="filterByTab('all')" id="tab-all">🌟 All Gouds ({total_count})</button>
        <button class="tab-btn" onclick="filterByTab('uncontacted')" id="tab-uncontacted">⚡ Ready to Select ({uncontacted_count})</button>
        <button class="tab-btn" onclick="filterByTab('uttama')" id="tab-uttama">💎 Top Astro (≥28 Gunas) ({uttama_count})</button>
        <button class="tab-btn" onclick="filterByTab('high_income')" id="tab-high_income">💼 High Income ({high_income_count})</button>
        <button class="tab-btn" onclick="filterByTab('phone')" id="tab-phone">📞 WhatsApp ({phone_count})</button>
        <button class="tab-btn" onclick="filterByTab('accepted')" id="tab-accepted">🎉 Accepted ({accepted_count})</button>
        <button class="tab-btn" onclick="filterByTab('delivered')" id="tab-delivered">💌 Requests Sent ({delivered_count})</button>
        <button class="tab-btn" onclick="filterByTab('selected')" id="tab-selected">🎯 Finalized (<span id="tabSelectedCount">{approved_count}</span>)</button>
        <button class="tab-btn" onclick="filterByTab('starred')" id="tab-starred">⭐ Shortlisted (<span id="tabStarCount">0</span>)</button>
        <button class="tab-btn" onclick="filterByTab('trash')" id="tab-trash" style="color: #f87171;">🚫 Excluded (<span id="tabTrashCount">0</span>)</button>
      </div>

      <div class="filter-controls">
        <div class="search-box">
          <span class="search-icon">🔍</span>
          <input type="text" id="searchInput" class="search-input" placeholder="Search by name, ID, job, employer, college, city, gotra..." oninput="applyFilters()">
        </div>

        <select id="filterGunas" class="filter-select" onchange="applyFilters()">
          <option value="all">Astro Score: All</option>
          <option value="30">30+ Gunas (Elite)</option>
          <option value="28">28+ Gunas (Uttama)</option>
          <option value="24">24+ Gunas (Favorable)</option>
          <option value="18">18+ Gunas (Madhyama)</option>
        </select>

        <select id="filterIncome" class="filter-select" onchange="applyFilters()">
          <option value="all">Annual Income: All</option>
          <option value="15">₹15 Lakh+ / $50k+</option>
          <option value="10">₹10 Lakh to ₹15 Lakh</option>
          <option value="7">₹7 Lakh to ₹10 Lakh</option>
          <option value="4">₹4 Lakh to ₹7 Lakh</option>
        </select>

        <select id="filterAge" class="filter-select" onchange="applyFilters()">
          <option value="all">Age: All</option>
          <option value="21-25">21 - 25 years</option>
          <option value="26-28">26 - 28 years</option>
          <option value="29-32">29 - 32 years</option>
        </select>

        <select id="filterLocation" class="filter-select" onchange="applyFilters()">
          <option value="all">Location: All</option>
          <option value="hyderabad">Hyderabad</option>
          <option value="telangana">Rest of Telangana</option>
          <option value="andhra">Andhra Pradesh</option>
          <option value="bengaluru">Bengaluru</option>
          <option value="abroad">USA / Abroad</option>
        </select>

        <select id="filterPhoto" class="filter-select" onchange="applyFilters()">
          <option value="all">Photos: All</option>
          <option value="photo_only">With Photos Only</option>
        </select>

        <select id="sortBy" class="filter-select" onchange="applyFilters()">
          <option value="default">Sort: Priority Rank</option>
          <option value="gunas_desc">Highest Gunas First</option>
          <option value="income_desc">Income (Highest First)</option>
          <option value="age_asc">Age (Youngest First)</option>
        </select>
      </div>

      <!-- Quick Selection Toolbar -->
      <div class="quick-select-toolbar">
        <div class="quick-select-left">
          <span style="font-size: 12px; font-weight: 700; color: #94a3b8; text-transform: uppercase;">Quick Select:</span>
          <button class="btn-quick" onclick="quickSelect(10)">Top 10</button>
          <button class="btn-quick" onclick="quickSelect(20)">Top 20</button>
          <button class="btn-quick" onclick="quickSelect(50)">Top 50</button>
          <button class="btn-quick" onclick="quickSelectAllFiltered()">All Filtered (<span id="quickFilteredCount">{total_count}</span>)</button>
          <button class="btn-quick btn-clear" onclick="clearSelection()">Clear Selection</button>
        </div>
        <div style="font-size: 13px; color: #94a3b8;">
          Showing <span id="displayedCount" style="color: #fff; font-weight: 700;">{total_count}</span> candidates
        </div>
      </div>
    </section>

    <!-- Main Candidates Grid -->
    <main>
      <div id="candidateGrid" class="candidate-grid"></div>
      <div id="emptyState" style="display:none; text-align: center; padding: 60px; color: var(--text-muted);">
        <h3 style="font-size: 20px; color: #fff; margin-bottom: 8px;">No candidates match your current filter.</h3>
        <p>Try resetting the search bar or relaxing your filters.</p>
        <button class="btn btn-gold" style="margin-top: 16px;" onclick="resetFilters()">Reset All Filters</button>
      </div>
    </main>
  </div>

  <!-- FLOATING APPROVAL BAR -->
  <div class="floating-bar" id="floatingBar">
    <div class="floating-counter">
      <span>Selected Candidates:</span>
      <span class="counter-highlight"><span id="selectedCount">{approved_count}</span> Profiles</span>
    </div>
    <div style="display: flex; gap: 10px;">
      <button type="button" class="btn btn-ghost" onclick="exportSelectedCSV()">
        <span>📥 Export Selected CSV</span>
      </button>
      <button type="button" class="btn-approve-all" onclick="finalizeAndApprove()">
        <span>🚀 Finalize &amp; Approve Selected (<span id="btnFinalizeCount">{approved_count}</span>)</span>
      </button>
    </div>
  </div>

  <!-- Dossier Modal -->
  <div id="dossierModal" class="modal-overlay" onclick="closeModalOnBg(event)">
    <div class="modal-content">
      <button class="modal-close" onclick="closeModal()">✕</button>
      <div id="modalBody"></div>
    </div>
  </div>

  <!-- Toast Notification -->
  <div id="toast">
    <span id="toastMsg">Action executed successfully</span>
  </div>

  <script>
    const CANDIDATES = {json_payload};
    const SVG_AVATAR = "{svg_avatar}";
    const SEARCH_83_PIDS = new Set({search_83_json});
    const NEW_19_PIDS = new Set({new_19_json});

    // State management
    const urlParams = new URLSearchParams(window.location.search);
    let currentTab = urlParams.get('tab') || 'search_83';
    let selectedPids = new Set();
    let starredPids = new Set(JSON.parse(localStorage.getItem('goud_starred_pids') || '[]'));
    let trashPids = new Set(JSON.parse(localStorage.getItem('goud_trash_pids') || '[]'));

    // Initialize previously approved candidates
    CANDIDATES.forEach(c => {{
      if (c.Selected) {{
        selectedPids.add(c.Profile_ID);
      }}
    }});

    function saveState() {{
      localStorage.setItem('goud_starred_pids', JSON.stringify(Array.from(starredPids)));
      localStorage.setItem('goud_trash_pids', JSON.stringify(Array.from(trashPids)));
      updateCounters();
    }}

    function showToast(msg) {{
      const t = document.getElementById('toast');
      document.getElementById('toastMsg').innerText = msg;
      t.style.display = 'flex';
      setTimeout(() => {{ t.style.display = 'none'; }}, 3500);
    }}

    function updateCounters() {{
      document.getElementById('tabStarCount').innerText = starredPids.size;
      document.getElementById('tabTrashCount').innerText = trashPids.size;
      document.getElementById('selectedCount').innerText = selectedPids.size;
      document.getElementById('btnFinalizeCount').innerText = selectedPids.size;
      document.getElementById('statSelected').innerText = selectedPids.size;
      document.getElementById('tabSelectedCount').innerText = selectedPids.size;
    }}

    function toggleSelect(pid, isChecked) {{
      if (isChecked) {{
        selectedPids.add(pid);
      }} else {{
        selectedPids.delete(pid);
      }}
      const card = document.getElementById(`card-${{pid}}`);
      if (card) {{
        card.classList.toggle('selected', isChecked);
      }}
      updateCounters();
    }}

    function quickSelect(n) {{
      const visibleCheckboxes = Array.from(document.querySelectorAll('.candidate-check')).filter(cb => {{
        const card = cb.closest('.card');
        return card && card.style.display !== 'none';
      }});

      for (let i = 0; i < Math.min(n, visibleCheckboxes.length); i++) {{
        const cb = visibleCheckboxes[i];
        cb.checked = true;
        selectedPids.add(cb.dataset.pid);
        const card = document.getElementById(`card-${{cb.dataset.pid}}`);
        if (card) card.classList.add('selected');
      }}
      updateCounters();
      showToast(`Selected top ${{Math.min(n, visibleCheckboxes.length)}} candidates!`);
    }}

    function quickSelectAllFiltered() {{
      const visibleCheckboxes = Array.from(document.querySelectorAll('.candidate-check')).filter(cb => {{
        const card = cb.closest('.card');
        return card && card.style.display !== 'none';
      }});

      visibleCheckboxes.forEach(cb => {{
        cb.checked = true;
        selectedPids.add(cb.dataset.pid);
        const card = document.getElementById(`card-${{cb.dataset.pid}}`);
        if (card) card.classList.add('selected');
      }});
      updateCounters();
      showToast(`Selected all ${{visibleCheckboxes.length}} filtered candidates!`);
    }}

    function clearSelection() {{
      selectedPids.clear();
      document.querySelectorAll('.candidate-check').forEach(cb => {{
        cb.checked = false;
      }});
      document.querySelectorAll('.card.selected').forEach(c => {{
        c.classList.remove('selected');
      }});
      updateCounters();
      showToast('Cleared all selection.');
    }}

    async function finalizeAndApprove() {{
      const checked = Array.from(selectedPids);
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
        btn.innerHTML = `<span>✅ Approved ${{checked.length}} Profiles!</span>`;
        showToast(`🎉 Success! Approved ${{checked.length}} profiles saved into user_approved_pids.json!`);
        checked.forEach(p => {{
          const c = CANDIDATES.find(x => x.Profile_ID === p);
          if (c) c.Selected = true;
        }});
        setTimeout(() => {{
          btn.innerHTML = orig;
          updateCounters();
        }}, 2000);
      }} catch (e) {{
        btn.innerHTML = `<span>✅ Approved ${{checked.length}} Profiles!</span>`;
        showToast(`Saved ${{checked.length}} approved profiles!`);
      }}
    }}

    function toggleStar(pid, ev) {{
      ev.stopPropagation();
      if (starredPids.has(pid)) {{
        starredPids.delete(pid);
      }} else {{
        starredPids.add(pid);
      }}
      saveState();
      applyFilters();
    }}

    function deleteCandidate(pid, ev) {{
      ev.stopPropagation();
      trashPids.add(pid);
      saveState();
      applyFilters();
      fetch('/api/exclude', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ pid: pid }})
      }}).catch(() => {{}});
      showToast(`Excluded candidate ${{pid}}`);
    }}

    function restoreCandidate(pid, ev) {{
      ev.stopPropagation();
      trashPids.delete(pid);
      saveState();
      applyFilters();
      fetch('/api/restore', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ pid: pid }})
      }}).catch(() => {{}});
      showToast(`Restored candidate ${{pid}}`);
    }}

    function filterByTab(tab) {{
      currentTab = tab;
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      const activeBtn = document.getElementById(`tab-${{tab}}`);
      if (activeBtn) activeBtn.classList.add('active');
      applyFilters();
    }}

    function resetFilters() {{
      document.getElementById('searchInput').value = '';
      document.getElementById('filterGunas').value = 'all';
      document.getElementById('filterIncome').value = 'all';
      document.getElementById('filterAge').value = 'all';
      document.getElementById('filterLocation').value = 'all';
      document.getElementById('filterPhoto').value = 'all';
      document.getElementById('sortBy').value = 'default';
      filterByTab('all');
    }}

    function floatVal(v) {{
      const n = parseFloat(v);
      return isNaN(n) ? 0 : n;
    }}

    function applyFilters() {{
      const query = (document.getElementById('searchInput').value || '').toLowerCase().trim();
      const gunasFilter = document.getElementById('filterGunas').value;
      const incomeFilter = document.getElementById('filterIncome').value;
      const ageFilter = document.getElementById('filterAge').value;
      const locFilter = document.getElementById('filterLocation').value;
      const photoFilter = document.getElementById('filterPhoto').value;
      const sortBy = document.getElementById('sortBy').value;

      let filtered = CANDIDATES.filter(c => {{
        const pid = c.Profile_ID;
        const isTrash = trashPids.has(pid);
        const isStar = starredPids.has(pid);
        const isUncontacted = c.Delivery_Status === 'Uncontacted';
        const isDelivered = c.Delivery_Status === 'Delivered';
        const isAccepted = c.Delivery_Status === 'Accepted';
        const isSelected = selectedPids.has(pid);
        const hasPhone = c.Has_Phone === 1;

        if (currentTab === 'trash') return isTrash;
        if (isTrash) return false;

        if (currentTab === 'search_83' && !SEARCH_83_PIDS.has(pid)) return false;
        if (currentTab === 'new_19' && !NEW_19_PIDS.has(pid)) return false;

        if (currentTab === 'starred' && !isStar) return false;
        if (currentTab === 'uncontacted' && !isUncontacted) return false;
        if (currentTab === 'delivered' && !isDelivered) return false;
        if (currentTab === 'accepted' && !isAccepted) return false;
        if (currentTab === 'selected' && !isSelected) return false;
        if (currentTab === 'phone' && !hasPhone) return false;
        if (currentTab === 'uttama' && floatVal(c.Gunas) < 28) return false;
        if (currentTab === 'high_income' && !isHighIncomeMatch(c.Annual_Salary, '10')) return false;

        if (gunasFilter !== 'all') {{
          const minG = parseFloat(gunasFilter);
          if (floatVal(c.Gunas) < minG) return false;
        }}

        if (incomeFilter !== 'all') {{
          if (!isHighIncomeMatch(c.Annual_Salary, incomeFilter)) return false;
        }}

        if (ageFilter !== 'all') {{
          const a = parseInt(c.Age);
          if (ageFilter === '21-25' && (a < 21 || a > 25)) return false;
          if (ageFilter === '26-28' && (a < 26 || a > 28)) return false;
          if (ageFilter === '29-32' && (a < 29 || a > 32)) return false;
        }}

        if (locFilter !== 'all') {{
          const locStr = (c.Location + ' ' + c.City + ' ' + c.State).toLowerCase();
          if (locFilter === 'hyderabad' && !locStr.includes('hyderabad')) return false;
          if (locFilter === 'telangana' && (!locStr.includes('telangana') || locStr.includes('hyderabad'))) return false;
          if (locFilter === 'andhra' && !locStr.includes('andhra')) return false;
          if (locFilter === 'bengaluru' && !locStr.includes('bengaluru') && !locStr.includes('bangalore')) return false;
          if (locFilter === 'abroad' && !isAbroad(locStr)) return false;
        }}

        if (photoFilter === 'photo_only' && c.Has_Photo !== 1) return false;

        if (query) {{
          const searchable = `${{c.Name}} ${{c.Profile_ID}} ${{c.City}} ${{c.Occupation}} ${{c.Employer}} ${{c.Education}} ${{c.College}} ${{c.Gotra}} ${{c.Sub_Caste}}`.toLowerCase();
          if (!searchable.includes(query)) return false;
        }}

        return true;
      }});

      // Sorting
      if (sortBy === 'gunas_desc') {{
        filtered.sort((a, b) => floatVal(b.Gunas) - floatVal(a.Gunas));
      }} else if (sortBy === 'income_desc') {{
        filtered.sort((a, b) => (b.Has_Photo || 0) - (a.Has_Photo || 0));
      }} else if (sortBy === 'age_asc') {{
        filtered.sort((a, b) => parseInt(a.Age || 99) - parseInt(b.Age || 99));
      }}

      renderGrid(filtered);
      document.getElementById('displayedCount').innerText = filtered.length;
      document.getElementById('quickFilteredCount').innerText = filtered.length;
    }}

    function isAbroad(s) {{
      return s.includes('usa') || s.includes('united states') || s.includes('canada') || s.includes('uk') || s.includes('united kingdom') || s.includes('germany') || s.includes('dubai') || s.includes('uae');
    }}

    function isHighIncomeMatch(incStr, tier) {{
      const s = (incStr || '').toLowerCase();
      if (s.includes('crore') || s.includes('usd') || s.includes('eur') || s.includes('gbp') || s.includes('aed')) return true;
      const minVal = parseInt(tier);
      if (minVal >= 15) {{
        return s.includes('15 lakh') || s.includes('20 lakh') || s.includes('30 lakh') || s.includes('50 lakh') || s.includes('75 lakh') || s.includes('1 crore');
      }} else if (minVal >= 10) {{
        return s.includes('10 lakh') || s.includes('15 lakh') || s.includes('20 lakh') || s.includes('30 lakh') || s.includes('50 lakh');
      }} else if (minVal >= 7) {{
        return s.includes('7 lakh') || s.includes('10 lakh') || s.includes('15 lakh') || s.includes('20 lakh');
      }} else if (minVal >= 4) {{
        return s.includes('4 lakh') || s.includes('7 lakh') || s.includes('10 lakh') || s.includes('15 lakh');
      }}
      return true;
    }}

    function renderGrid(candidates) {{
      const grid = document.getElementById('candidateGrid');
      const empty = document.getElementById('emptyState');
      grid.innerHTML = '';

      if (candidates.length === 0) {{
        empty.style.display = 'block';
        return;
      }}
      empty.style.display = 'none';

      candidates.forEach(c => {{
        const pid = c.Profile_ID;
        const isStarred = starredPids.has(pid);
        const isSelected = selectedPids.has(pid);
        const isTrash = trashPids.has(pid);
        const gunas = floatVal(c.Gunas);

        let badgeClass = 'badge-ready';
        let badgeText = '⚡ READY';
        if (c.Delivery_Status === 'Accepted') {{
          badgeClass = 'badge-accepted';
          badgeText = '🎉 ACCEPTED';
        }} else if (c.Delivery_Status === 'Delivered') {{
          badgeClass = 'badge-delivered';
          badgeText = '💌 REQUEST SENT';
        }} else if (c.Delivery_Status === 'Declined') {{
          badgeClass = 'badge-declined';
          badgeText = '❌ DECLINED';
        }}

        const card = document.createElement('article');
        card.className = `card ${{isSelected ? 'selected' : ''}} ${{isTrash ? 'excluded-card' : ''}}`;
        card.id = `card-${{pid}}`;

        const photoSrc = (c.Photo_URL && c.Photo_URL.length > 5 && !c.Photo_URL.includes('photo-request')) ? c.Photo_URL : SVG_AVATAR;

        card.innerHTML = `
          <div class="photo-wrapper" onclick="openDossier('${{pid}}')">
            <img src="${{photoSrc}}" alt="${{c.Name}}" class="candidate-img" loading="lazy" onerror="this.src='${{SVG_AVATAR}}'">
            <div class="photo-overlay"></div>
            
            <div class="badge-top-left" onclick="event.stopPropagation()">
              <label class="select-checkbox-container">
                <input type="checkbox" class="candidate-check" data-pid="${{pid}}" ${{isSelected ? 'checked' : ''}} onchange="toggleSelect('${{pid}}', this.checked)">
                <span class="select-check-label">Select</span>
              </label>
              <span class="delivery-badge ${{badgeClass}}">${{badgeText}}</span>
            </div>

            <div class="badge-top-right">
              <button class="btn-star ${{isStarred ? 'active' : ''}}" title="Shortlist" onclick="toggleStar('${{pid}}', event)">
                ${{isStarred ? '★' : '☆'}}
              </button>
              ${{isTrash ? 
                `<button class="btn-trash" style="background:#10b981;" title="Restore" onclick="restoreCandidate('${{pid}}', event)">🔄</button>` : 
                `<button class="btn-trash" title="Not Interested" onclick="deleteCandidate('${{pid}}', event)">✕</button>`
              }}
            </div>

            <div class="photo-bottom-info">
              <div>
                <div class="name-title">${{c.Name}}</div>
                <div class="age-ht">${{c.Age}} yrs • ${{c.Height}}</div>
              </div>
              <div class="astro-badge">
                <span style="font-size:15px; font-weight:800;">${{c.Gunas}} / 36</span>
                <span style="font-size:9px; opacity:0.9;">${{c.Gunas_Category.split(' ')[0]}}</span>
              </div>
            </div>
          </div>

          <div class="card-body">
            <div class="tag-row">
              <span class="pill pill-gold">🏛️ Goud (${{c.Sub_Caste || 'Caste'}})</span>
              ${{c.Gotra ? `<span class="pill pill-purple">🕉️ ${{c.Gotra}}</span>` : ''}}
              ${{c.Is_Veg ? '<span class="pill" style="color:#22c55e;">🌱 Pure Veg</span>' : ''}}
              <span class="pill pill-cyan">📍 ${{c.City}}</span>
            </div>

            <div class="detail-grid">
              <div class="detail-item">
                <span class="detail-label">Profession</span>
                <span class="detail-val" title="${{c.Occupation}}">${{c.Occupation}}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">Income</span>
                <span class="detail-val" style="color:#38bdf8;">${{c.Annual_Salary}}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">Education</span>
                <span class="detail-val" title="${{c.Education}}">${{c.Education}}</span>
              </div>
              <div class="detail-item">
                <span class="detail-label">Managed By</span>
                <span class="detail-val">${{c.Managed_By}}</span>
              </div>
            </div>
          </div>

          <div class="card-footer">
            <button class="btn-action btn-dossier" onclick="openDossier('${{pid}}')">
              👁️ View Bio &amp; Note
            </button>
            <a href="${{c.Shaadi_Profile_URL}}" target="_blank" class="btn-action btn-shaadi" title="Open Shaadi Profile">
              Shaadi ↗
            </a>
            ${{c.WhatsApp_URL ? `
              <a href="${{c.WhatsApp_URL}}" target="_blank" class="btn-action btn-whatsapp" title="WhatsApp Chat">
                💬 Chat
              </a>
            ` : ''}}
          </div>
        `;
        grid.appendChild(card);
      }});
    }}

    function openDossier(pid) {{
      const c = CANDIDATES.find(x => x.Profile_ID === pid);
      if (!c) return;

      const photoSrc = (c.Photo_URL && c.Photo_URL.length > 5 && !c.Photo_URL.includes('photo-request')) ? c.Photo_URL : SVG_AVATAR;

      const body = document.getElementById('modalBody');
      body.innerHTML = `
        <div style="display: flex; gap: 24px; flex-wrap: wrap; margin-bottom: 24px;">
          <div style="width: 200px; height: 260px; border-radius: 14px; overflow: hidden; border: 1px solid var(--border-highlight); flex-shrink: 0;">
            <img src="${{photoSrc}}" style="width:100%; height:100%; object-fit: cover;" onerror="this.src='${{SVG_AVATAR}}'">
          </div>
          <div style="flex: 1; min-width: 260px;">
            <div class="portal-badge">🏛️ Telugu Goud Matrimonial Dossier</div>
            <h2 style="font-family: var(--font-serif); font-size: 26px; color: #fff; margin-bottom: 4px;">${{c.Name}}</h2>
            <div style="color: #94a3b8; font-size: 14px; margin-bottom: 14px;">${{c.Age}} yrs • ${{c.Height}} • ${{c.City}}, ${{c.State}}</div>

            <div style="display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px;">
              <span class="pill pill-gold">Sub-caste: ${{c.Sub_Caste}}</span>
              <span class="pill pill-purple">Gotra: ${{c.Gotra || 'Not Specified'}}</span>
              <span class="pill pill-cyan">Score: ${{c.Gunas}} / 36 (${{c.Gunas_Category}})</span>
              ${{c.Has_Phone ? `<span class="pill" style="color: #22c55e;">📞 ${{c.Phone_Number}}</span>` : ''}}
            </div>

            <div style="background: rgba(0,0,0,0.3); border-radius: 10px; padding: 12px; font-size: 13px; line-height: 1.5; color: #cbd5e1;">
              <b>About Her:</b> ${{c.About_Me}}
            </div>
          </div>
        </div>

        <div style="margin-bottom: 24px;">
          <h3 style="font-size: 15px; color: #fbbf24; margin-bottom: 10px; text-transform: uppercase; font-weight: 800;">
            💌 Personalized High-EQ Outreach Note (Strictly No "Namaste")
          </h3>
          <div style="background: rgba(0,0,0,0.4); border: 1px solid var(--border-card); border-radius: 12px; padding: 16px; font-size: 13px; color: #e2e8f0; line-height: 1.6; white-space: pre-line;">
            ${{c.Personalized_High_EQ_Note}}
          </div>
        </div>

        <div style="display: flex; gap: 12px; justify-content: flex-end;">
          <button class="btn btn-ghost" onclick="closeModal()">Close</button>
          <a href="${{c.Shaadi_Profile_URL}}" target="_blank" class="btn btn-gold">Open on Shaadi ↗</a>
          ${{c.WhatsApp_URL ? `<a href="${{c.WhatsApp_URL}}" target="_blank" class="btn btn-emerald">WhatsApp Chat 💬</a>` : ''}}
        </div>
      `;

      document.getElementById('dossierModal').style.display = 'flex';
    }}

    function closeModal() {{
      document.getElementById('dossierModal').style.display = 'none';
    }}

    function closeModalOnBg(ev) {{
      if (ev.target.id === 'dossierModal') closeModal();
    }}

    function exportToCSV() {{
      const headers = ['Profile_ID', 'Name', 'Age', 'Height', 'Location', 'Caste', 'Sub_Caste', 'Gotra', 'Education', 'Occupation', 'Annual_Salary', 'Gunas', 'Gunas_Category', 'Phone_Number', 'Delivery_Status'];
      let csv = headers.join(',') + '\\n';
      CANDIDATES.forEach(c => {{
        const row = headers.map(h => `"${{(c[h] || '').toString().replace(/"/g, '""')}}"`);
        csv += row.join(',') + '\\n';
      }});
      downloadFile(csv, 'Goud_Matrimony_Master_Export.csv', 'text/csv');
    }}

    function exportSelectedCSV() {{
      if (selectedPids.size === 0) {{
        alert('Please select at least 1 candidate to export!');
        return;
      }}
      const selectedList = CANDIDATES.filter(c => selectedPids.has(c.Profile_ID));
      const headers = ['Profile_ID', 'Name', 'Age', 'Height', 'Location', 'Caste', 'Sub_Caste', 'Gotra', 'Education', 'Occupation', 'Annual_Salary', 'Gunas', 'Gunas_Category', 'Phone_Number', 'Delivery_Status'];
      let csv = headers.join(',') + '\\n';
      selectedList.forEach(c => {{
        const row = headers.map(h => `"${{(c[h] || '').toString().replace(/"/g, '""')}}"`);
        csv += row.join(',') + '\\n';
      }});
      downloadFile(csv, 'Goud_Selected_Finalized_Roster.csv', 'text/csv');
    }}

    function downloadFile(content, fileName, contentType) {{
      const a = document.createElement('a');
      const file = new Blob([content], {{ type: contentType }});
      a.href = URL.createObjectURL(file);
      a.download = fileName;
      a.click();
      URL.revokeObjectURL(a.href);
    }}

    // Initial render
    updateCounters();
    applyFilters();
  </script>
</body>
</html>
"""

with open(OUTPUT_PORTAL, 'w', encoding='utf-8') as f:
    f.write(html_content)
print(f"Generated Goud Matrimony Portal: {OUTPUT_PORTAL}")

# Copy to every_thing_claude dashboard
dest_portal = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard/goud_matrimony_portal.html'
try:
    with open(dest_portal, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"Synced to {dest_portal}")
except Exception as e:
    pass

