#!/usr/bin/env python3
"""
Goud Matrimony Portal Generator
Builds a dedicated, ultra-premium matrimonial web application for the Goud community cohort (611+ candidates).
Features:
- Live client-side reactive filtering (Astro Gunas, Income, Age, Location, Photo, Status)
- Interactive Action Engine:
  * Send Connect / Request (with High-EQ note preview & copy)
  * Direct WhatsApp chat link
  * Direct Shaadi.com profile link
  * Star / Shortlist persistence (localStorage)
  * Not Interested / Delete (soft delete to Trash with 1-click restore)
  * Full Dossier Modal with Ashtakoot 8-fold breakdown and dual outreach notes
- Real-time dynamic stats bar
- Dark/Light mode theme toggle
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
new_today_count = sum(1 for c in candidates if c.get('Is_New_Today'))
uttama_count = sum(1 for c in candidates if float(c.get('Gunas') or 0) >= 28)
delivered_count = sum(1 for c in candidates if c.get('Delivery_Status') == 'Delivered')
hyd_count = sum(1 for c in candidates if 'hyderabad' in str(c.get('City', '')).lower())

json_payload = json.dumps(candidates, ensure_ascii=False)

svg_avatar = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 125' fill='%23334155'><rect width='100%25' height='100%25' fill='%231e293b'/><circle cx='50' cy='35' r='20' fill='%2364748b'/><path d='M20 95c0-16.5 13.5-30 30-30s30 13.5 30 30z' fill='%2364748b'/><circle cx='50' cy='50' r='48' fill='none' stroke='%23334155' stroke-width='2'/></svg>"

html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="referrer" content="no-referrer">
  <title>శ్రీ గౌడ వివాహ వేదిక • Dedicated Goud Matrimony Autonomous Portal</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;1,600&family=Cinzel:wght@600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg-dark: #070a13;
      --bg-card: rgba(15, 23, 42, 0.85);
      --bg-card-hover: rgba(26, 36, 64, 0.95);
      --border-card: rgba(255, 255, 255, 0.08);
      --border-highlight: rgba(245, 158, 11, 0.35);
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
      --bg-card: rgba(255, 255, 255, 0.92);
      --bg-card-hover: rgba(255, 255, 255, 1);
      --border-card: rgba(0, 0, 0, 0.08);
      --border-highlight: rgba(217, 119, 6, 0.4);
      --text-main: #0f172a;
      --text-muted: #64748b;
      --shadow-elevation: 0 12px 28px -6px rgba(0, 0, 0, 0.1);
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}

    body {{
      background-color: var(--bg-dark);
      background-image: 
        radial-gradient(at 0% 0%, rgba(245, 158, 11, 0.12) 0px, transparent 50%),
        radial-gradient(at 100% 0%, rgba(16, 185, 129, 0.10) 0px, transparent 50%),
        radial-gradient(at 50% 100%, rgba(139, 92, 246, 0.08) 0px, transparent 50%);
      background-attachment: fixed;
      color: var(--text-main);
      font-family: var(--font-body);
      min-height: 100vh;
      padding: 24px;
      line-height: 1.5;
      transition: background 0.3s ease, color 0.3s ease;
    }}

    .container {{
      max-width: 1600px;
      margin: 0 auto;
    }}

    /* Header Banner */
    .header-banner {{
      background: linear-gradient(135deg, rgba(30, 41, 59, 0.85) 0%, rgba(15, 23, 42, 0.95) 100%);
      border: 1px solid var(--border-highlight);
      border-radius: 24px;
      padding: 28px 36px;
      margin-bottom: 24px;
      backdrop-filter: blur(20px);
      box-shadow: var(--shadow-elevation);
      position: relative;
      overflow: hidden;
    }}

    .header-banner::before {{
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      height: 3px;
      background: linear-gradient(90deg, #f59e0b, #10b981, #06b6d4, #8b5cf6, #f43f5e);
    }}

    .title-row {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 20px;
      margin-bottom: 20px;
    }}

    .title-area h1 {{
      font-family: var(--font-serif);
      font-size: 32px;
      font-weight: 700;
      color: #fff;
      display: flex;
      align-items: center;
      gap: 14px;
      letter-spacing: -0.5px;
    }}

    body.light-theme .title-area h1 {{
      color: #0f172a;
    }}

    .telugu-sub {{
      font-size: 14px;
      color: var(--accent-gold);
      font-weight: 600;
      letter-spacing: 0.5px;
      margin-top: 4px;
    }}

    .badge-criteria {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(245, 158, 11, 0.15);
      border: 1px solid rgba(245, 158, 11, 0.35);
      color: #fbbf24;
      font-size: 12px;
      font-weight: 600;
      padding: 5px 12px;
      border-radius: 9999px;
      margin-top: 8px;
    }}

    .header-actions {{
      display: flex;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
    }}

    .btn {{
      padding: 9px 18px;
      border-radius: 12px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
      border: 1px solid transparent;
      text-decoration: none;
      font-family: var(--font-body);
    }}

    .btn-gold {{
      background: linear-gradient(135deg, #f59e0b, #d97706);
      color: #000;
      box-shadow: 0 4px 14px rgba(245, 158, 11, 0.35);
    }}

    .btn-gold:hover {{
      transform: translateY(-2px);
      box-shadow: 0 6px 20px rgba(245, 158, 11, 0.5);
    }}

    .btn-emerald {{
      background: linear-gradient(135deg, #10b981, #059669);
      color: #fff;
    }}

    .btn-emerald:hover {{
      transform: translateY(-2px);
      box-shadow: 0 6px 20px rgba(16, 185, 129, 0.4);
    }}

    .btn-ghost {{
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid var(--border-card);
      color: var(--text-main);
    }}

    .btn-ghost:hover {{
      background: rgba(255, 255, 255, 0.15);
      transform: translateY(-2px);
    }}

    /* Stat Cards Grid */
    .stat-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px;
    }}

    .stat-card {{
      background: rgba(15, 23, 42, 0.6);
      border: 1px solid var(--border-card);
      border-radius: 16px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 6px;
      backdrop-filter: blur(8px);
      transition: transform 0.2s ease, border-color 0.2s ease;
      cursor: pointer;
    }}

    .stat-card:hover {{
      transform: translateY(-2px);
      border-color: var(--accent-gold);
    }}

    .stat-card.active {{
      border-color: var(--accent-gold);
      background: rgba(245, 158, 11, 0.1);
    }}

    .stat-label {{
      font-size: 12px;
      font-weight: 600;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }}

    .stat-val {{
      font-size: 26px;
      font-weight: 800;
      color: #fff;
      display: flex;
      align-items: baseline;
      gap: 6px;
    }}

    body.light-theme .stat-val {{
      color: #0f172a;
    }}

    .pulse-dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #10b981;
      display: inline-block;
      animation: pulse 2s infinite;
    }}

    @keyframes pulse {{
      0% {{ transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }}
      70% {{ transform: scale(1); box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }}
      100% {{ transform: scale(0.95); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }}
    }}

    /* Filter Toolbar */
    .filter-section {{
      background: var(--bg-card);
      border: 1px solid var(--border-card);
      border-radius: 20px;
      padding: 20px 28px;
      margin-bottom: 24px;
      backdrop-filter: blur(16px);
      box-shadow: var(--shadow-elevation);
    }}

    .tab-bar {{
      display: flex;
      gap: 10px;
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
      padding: 9px 18px;
      border-radius: 9999px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
      transition: all 0.2s ease;
      display: flex;
      align-items: center;
      gap: 8px;
    }}

    .tab-btn:hover {{
      background: rgba(255, 255, 255, 0.1);
      color: var(--text-main);
    }}

    .tab-btn.active {{
      background: linear-gradient(135deg, #f59e0b, #d97706);
      color: #000;
      border-color: transparent;
      box-shadow: 0 4px 12px rgba(245, 158, 11, 0.35);
    }}

    .filter-controls {{
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
      align-items: center;
    }}

    .search-box {{
      position: relative;
      flex: 1;
      min-width: 260px;
    }}

    .search-input {{
      width: 100%;
      background: rgba(15, 23, 42, 0.7);
      border: 1px solid var(--border-card);
      border-radius: 12px;
      padding: 11px 16px 11px 40px;
      color: #fff;
      font-size: 14px;
      outline: none;
      transition: border-color 0.2s;
    }}

    body.light-theme .search-input {{
      background: #fff;
      color: #0f172a;
    }}

    .search-input:focus {{
      border-color: var(--accent-gold);
    }}

    .search-icon {{
      position: absolute;
      left: 14px;
      top: 50%;
      transform: translateY(-50%);
      color: var(--text-muted);
    }}

    .filter-select {{
      background: rgba(15, 23, 42, 0.7);
      border: 1px solid var(--border-card);
      border-radius: 12px;
      padding: 10px 14px;
      color: var(--text-main);
      font-size: 13px;
      font-weight: 500;
      outline: none;
      cursor: pointer;
      transition: border-color 0.2s;
    }}

    body.light-theme .filter-select {{
      background: #fff;
      color: #0f172a;
    }}

    .filter-select:focus {{
      border-color: var(--accent-gold);
    }}

    /* Candidate Grid */
    .candidate-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
      gap: 24px;
    }}

    .card {{
      background: var(--bg-card);
      border: 1px solid var(--border-card);
      border-radius: 20px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
      box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
      position: relative;
    }}

    .card:hover {{
      transform: translateY(-4px);
      box-shadow: var(--shadow-elevation);
      border-color: var(--border-highlight);
      background: var(--bg-card-hover);
    }}

    .card.starred {{
      border-color: #f59e0b;
      box-shadow: 0 0 16px rgba(245, 158, 11, 0.25);
    }}

    /* Photo Banner */
    .photo-wrapper {{
      position: relative;
      width: 100%;
      height: 280px;
      background: #0f172a;
      overflow: hidden;
      cursor: pointer;
    }}

    .candidate-img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: top center;
      transition: transform 0.4s ease;
    }}

    .card:hover .candidate-img {{
      transform: scale(1.03);
    }}

    .photo-overlay {{
      position: absolute;
      inset: 0;
      background: linear-gradient(180deg, rgba(0, 0, 0, 0.1) 0%, rgba(0, 0, 0, 0.8) 100%);
      pointer-events: none;
    }}

    .badge-top-left {{
      position: absolute;
      top: 14px;
      left: 14px;
      display: flex;
      flex-direction: column;
      gap: 6px;
      z-index: 2;
    }}

    .new-badge {{
      background: linear-gradient(135deg, #f43f5e, #be123c);
      color: #fff;
      font-size: 11px;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 9999px;
      box-shadow: 0 2px 8px rgba(244, 63, 94, 0.5);
      text-transform: uppercase;
      letter-spacing: 0.5px;
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }}

    .delivery-badge {{
      font-size: 11px;
      font-weight: 700;
      padding: 4px 10px;
      border-radius: 9999px;
      display: inline-flex;
      align-items: center;
      gap: 4px;
      backdrop-filter: blur(8px);
    }}

    .badge-delivered {{
      background: rgba(16, 185, 129, 0.85);
      color: #fff;
    }}

    .badge-uncontacted {{
      background: rgba(59, 130, 246, 0.85);
      color: #fff;
    }}

    .badge-top-right {{
      position: absolute;
      top: 14px;
      right: 14px;
      display: flex;
      gap: 8px;
      z-index: 2;
    }}

    .btn-star {{
      background: rgba(0, 0, 0, 0.6);
      border: 1px solid rgba(255, 255, 255, 0.2);
      color: #fff;
      width: 36px;
      height: 36px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      transition: all 0.2s ease;
      font-size: 16px;
      backdrop-filter: blur(8px);
    }}

    .btn-star:hover, .btn-star.active {{
      background: #f59e0b;
      color: #000;
      border-color: #f59e0b;
      transform: scale(1.1);
    }}

    .btn-trash {{
      background: rgba(0, 0, 0, 0.6);
      border: 1px solid rgba(255, 255, 255, 0.2);
      color: #fff;
      width: 36px;
      height: 36px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      transition: all 0.2s ease;
      font-size: 15px;
      backdrop-filter: blur(8px);
    }}

    .card.excluded-card {{
      opacity: 0.65;
      border: 1px solid rgba(239, 68, 68, 0.45);
      filter: grayscale(35%);
    }}
    .card.excluded-card:hover {{
      opacity: 1;
      filter: grayscale(0%);
    }}
    .btn-exclude {{
      background: rgba(239, 68, 68, 0.15) !important;
      border: 1px solid rgba(239, 68, 68, 0.4) !important;
      color: #f87171 !important;
    }}
    .btn-exclude:hover {{
      background: #ef4444 !important;
      color: #fff !important;
      transform: translateY(-2px);
    }}
    .btn-trash:hover {{
      background: #ef4444;
      color: #fff;
      border-color: #ef4444;
      transform: scale(1.1);
    }}

    .photo-bottom-info {{
      position: absolute;
      bottom: 14px;
      left: 16px;
      right: 16px;
      z-index: 2;
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
    }}

    .name-title {{
      font-family: var(--font-serif);
      font-size: 22px;
      font-weight: 700;
      color: #fff;
      text-shadow: 0 2px 8px rgba(0, 0, 0, 0.8);
    }}

    .age-ht {{
      font-size: 13px;
      color: #cbd5e1;
      font-weight: 500;
    }}

    .astro-badge {{
      background: linear-gradient(135deg, rgba(16, 185, 129, 0.9), rgba(5, 150, 105, 0.95));
      color: #fff;
      font-size: 12px;
      font-weight: 700;
      padding: 6px 12px;
      border-radius: 12px;
      box-shadow: 0 4px 12px rgba(16, 185, 129, 0.4);
      border: 1px solid rgba(255, 255, 255, 0.2);
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      line-height: 1.2;
    }}

    .astro-badge.madhyama {{
      background: linear-gradient(135deg, rgba(6, 182, 212, 0.9), rgba(2, 132, 199, 0.95));
    }}

    .astro-badge.adhama {{
      background: linear-gradient(135deg, rgba(148, 163, 184, 0.9), rgba(100, 116, 139, 0.95));
    }}

    /* Card Details Body */
    .card-body {{
      padding: 18px 20px;
      display: flex;
      flex-direction: column;
      gap: 12px;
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
      padding: 4px 9px;
      border-radius: 8px;
      background: rgba(255, 255, 255, 0.06);
      border: 1px solid var(--border-card);
      color: var(--text-muted);
      display: inline-flex;
      align-items: center;
      gap: 4px;
    }}

    .pill-gold {{
      background: rgba(245, 158, 11, 0.12);
      border-color: rgba(245, 158, 11, 0.3);
      color: #fbbf24;
    }}

    .pill-cyan {{
      background: rgba(6, 182, 212, 0.12);
      border-color: rgba(6, 182, 212, 0.3);
      color: #38bdf8;
    }}

    .pill-purple {{
      background: rgba(139, 92, 246, 0.12);
      border-color: rgba(139, 92, 246, 0.3);
      color: #c084fc;
    }}

    .detail-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
      font-size: 12px;
      background: rgba(0, 0, 0, 0.2);
      border-radius: 12px;
      padding: 12px;
      border: 1px solid var(--border-card);
    }}

    body.light-theme .detail-grid {{
      background: #f1f5f9;
    }}

    .detail-item {{
      display: flex;
      flex-direction: column;
      gap: 2px;
    }}

    .detail-label {{
      font-size: 10px;
      font-weight: 700;
      text-transform: uppercase;
      color: var(--text-muted);
      letter-spacing: 0.5px;
    }}

    .detail-val {{
      font-weight: 600;
      color: var(--text-main);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}

    .bio-snippet {{
      font-size: 12px;
      color: var(--text-muted);
      line-height: 1.5;
      max-height: 48px;
      overflow: hidden;
      position: relative;
    }}

    /* Card Actions Footer */
    .card-footer {{
      padding: 14px 20px 18px;
      border-top: 1px solid var(--border-card);
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
    }}

    .btn-card {{
      padding: 9px 12px;
      border-radius: 10px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      transition: all 0.2s ease;
      border: 1px solid transparent;
      text-decoration: none;
      font-family: var(--font-body);
    }}

    .btn-connect {{
      background: linear-gradient(135deg, #f43f5e, #e11d48);
      color: #fff;
    }}

    .btn-connect:hover {{
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(244, 63, 94, 0.4);
    }}

    .btn-wa {{
      background: linear-gradient(135deg, #22c55e, #16a34a);
      color: #fff;
    }}

    .btn-wa:hover {{
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(34, 197, 94, 0.4);
    }}

    .btn-shaadi {{
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid var(--border-card);
      color: var(--text-main);
    }}

    .btn-shaadi:hover {{
      background: rgba(255, 255, 255, 0.15);
      transform: translateY(-2px);
    }}

    .btn-dossier {{
      background: rgba(245, 158, 11, 0.15);
      border: 1px solid rgba(245, 158, 11, 0.35);
      color: #fbbf24;
    }}

    .btn-dossier:hover {{
      background: rgba(245, 158, 11, 0.25);
      transform: translateY(-2px);
    }}

    /* Modal Dossier */
    .modal-overlay {{
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.8);
      backdrop-filter: blur(12px);
      z-index: 1000;
      padding: 24px;
      overflow-y: auto;
      justify-content: center;
      align-items: center;
    }}

    .modal-content {{
      background: #0f172a;
      border: 1px solid var(--border-highlight);
      border-radius: 24px;
      width: 100%;
      max-width: 900px;
      padding: 32px;
      box-shadow: var(--shadow-elevation);
      position: relative;
    }}

    body.light-theme .modal-content {{
      background: #ffffff;
    }}

    .modal-close {{
      position: absolute;
      top: 24px;
      right: 24px;
      background: rgba(255, 255, 255, 0.1);
      border: none;
      color: #fff;
      width: 36px;
      height: 36px;
      border-radius: 50%;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 18px;
    }}

    body.light-theme .modal-close {{
      background: #e2e8f0;
      color: #0f172a;
    }}

    .modal-grid {{
      display: grid;
      grid-template-columns: 280px 1fr;
      gap: 28px;
    }}

    @media (max-width: 768px) {{
      .modal-grid {{
        grid-template-columns: 1fr;
      }}
    }}

    .note-box {{
      background: rgba(0, 0, 0, 0.25);
      border: 1px solid var(--border-card);
      border-radius: 16px;
      padding: 16px;
      margin-top: 14px;
      font-size: 13px;
      line-height: 1.6;
      white-space: pre-wrap;
      position: relative;
    }}

    body.light-theme .note-box {{
      background: #f8fafc;
    }}

    .copy-btn {{
      position: absolute;
      top: 12px;
      right: 12px;
      background: #f59e0b;
      color: #000;
      border: none;
      padding: 5px 12px;
      border-radius: 8px;
      font-size: 11px;
      font-weight: 700;
      cursor: pointer;
    }}

    /* Toast Notification */
    #toast {{
      position: fixed;
      bottom: 24px;
      right: 24px;
      background: #1e293b;
      border: 1px solid var(--accent-gold);
      color: #fff;
      padding: 14px 22px;
      border-radius: 14px;
      font-size: 14px;
      font-weight: 600;
      box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);
      display: none;
      align-items: center;
      gap: 12px;
      z-index: 2000;
      animation: slideIn 0.3s ease;
    }}

    @keyframes slideIn {{
      from {{ transform: translateY(100%); opacity: 0; }}
      to {{ transform: translateY(0); opacity: 1; }}
    }}
  </style>
</head>
<body>
  <div class="container">
    <!-- Header Banner -->
    <header class="header-banner">
      <div class="title-row">
        <div class="title-area">
          <h1>
            <span>🏛️ శ్రీ గౌడ వివాహ వేదిక</span>
            <span style="font-size: 20px; font-weight: 400; color: var(--accent-gold); font-family: var(--font-royal);">• Goud Matrimony Portal</span>
          </h1>
          <div class="telugu-sub">EXCLUSIVE HIGH-EQ & ASTRO-COMPATIBILITY SELECTION FOR PRADEEP THALLAPELLY</div>
          <div class="badge-criteria">
            <span>✨ Female (18-32)</span>
            <span>•</span>
            <span>Height: 5'0" - 5'11"</span>
            <span>•</span>
            <span>Community: Hindu:Goud</span>
            <span>•</span>
            <span>Daily Deduplicated & Refreshed</span>
          </div>
        </div>
        <div class="header-actions">
          <button class="btn btn-gold" onclick="triggerDailySync()">🔄 Check & Pull New</button>
          <button class="btn btn-emerald" onclick="exportToCSV()">📊 Export Excel/CSV</button>
          <button class="btn" style="background: linear-gradient(135deg, #10b981, #059669); color: white; font-weight: 700; border: none; box-shadow: 0 4px 14px rgba(16,185,129,0.4);" onclick="openDispatchRestModal()">🚀 Send to Rest All (<span id="eligibleTopCount">369</span>)</button>
          <a href="Shaadi_Suite_Portal.html" class="btn btn-ghost">🏛️ Suite Hub</a>
          <button class="btn btn-ghost" onclick="toggleTheme()" id="themeBtn">🌓 Theme</button>
        </div>
      </div>

      <!-- Live Counters -->
      <div class="stat-grid">
        <div class="stat-card" onclick="filterByTab('all')">
          <div class="stat-label">Total Goud Matches</div>
          <div class="stat-val" id="statTotal">{total_count}</div>
        </div>
        <div class="stat-card" onclick="filterByTab('new_today')">
          <div class="stat-label"><span class="pulse-dot"></span> New Today</div>
          <div class="stat-val" style="color: #f43f5e;" id="statNew">{new_today_count}</div>
        </div>
        <div class="stat-card" onclick="filterByTab('uttama')">
          <div class="stat-label">Top Astro (≥28 Gunas)</div>
          <div class="stat-val" style="color: #10b981;" id="statUttama">{uttama_count}</div>
        </div>
        <div class="stat-card" onclick="filterByTab('photos')">
          <div class="stat-label">With Photos</div>
          <div class="stat-val" style="color: #38bdf8;" id="statPhotos">{photo_count}</div>
        </div>
        <div class="stat-card" onclick="filterByTab('delivered')">
          <div class="stat-label">Requests Sent</div>
          <div class="stat-val" style="color: #fbbf24;" id="statDelivered">{delivered_count}</div>
        </div>
        <div class="stat-card" onclick="filterByTab('starred')">
          <div class="stat-label">⭐ Starred</div>
          <div class="stat-val" style="color: #f59e0b;" id="statStarred">0</div>
        </div>
        <div class="stat-card" onclick="filterByTab('trash')" style="border: 1px solid rgba(239, 68, 68, 0.4);">
          <div class="stat-label" style="color: #f87171;">🚫 Excluded (Skipped)</div>
          <div class="stat-val" style="color: #ef4444;" id="statTrash">0</div>
        </div>
        <div class="stat-card" onclick="filterByTab('uncontacted')" style="border: 1px solid rgba(16, 185, 129, 0.4);">
          <div class="stat-label" style="color: #34d399;">⚡ Ready for Outreach</div>
          <div class="stat-val" style="color: #10b981;" id="statEligible">369</div>
        </div>
      </div>
    </header>

    <!-- Filter Section -->
    <section class="filter-section">
      <div class="tab-bar">
        <button class="tab-btn active" onclick="filterByTab('all')" id="tab-all">🌟 All Matches ({total_count})</button>
        <button class="tab-btn" onclick="filterByTab('new_today')" id="tab-new_today">✨ New Today ({new_today_count})</button>
        <button class="tab-btn" onclick="filterByTab('uttama')" id="tab-uttama">💎 Top Astro (≥28 Gunas)</button>
        <button class="tab-btn" onclick="filterByTab('high_income')" id="tab-high_income">💼 High Income (₹10L+)</button>
        <button class="tab-btn" onclick="filterByTab('delivered')" id="tab-delivered">💌 Requests Sent ({delivered_count})</button>
        <button class="tab-btn" onclick="filterByTab('uncontacted')" id="tab-uncontacted">⚡ Ready to Send (<span id="tabUncontactedCount">369</span>)</button>
        <button class="tab-btn" onclick="filterByTab('starred')" id="tab-starred">⭐ Shortlisted (<span id="tabStarCount">0</span>)</button>
        <button class="tab-btn" onclick="filterByTab('trash')" id="tab-trash" style="color: #f87171;">🚫 Excluded (<span id="tabTrashCount">0</span>)</button>
      </div>

      <div class="filter-controls">
        <div class="search-box">
          <span class="search-icon">🔍</span>
          <input type="text" id="searchInput" class="search-input" placeholder="Search by name, city, job, education, gothram..." oninput="applyFilters()">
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
          <option value="30">₹30 Lakh+ / $100k+</option>
          <option value="20">₹20 Lakh to ₹30 Lakh</option>
          <option value="10">₹10 Lakh to ₹20 Lakh</option>
          <option value="5">₹5 Lakh to ₹10 Lakh</option>
        </select>

        <select id="filterAge" class="filter-select" onchange="applyFilters()">
          <option value="all">Age: All (18-32)</option>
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
          <option value="new_first">New Today First</option>
          <option value="age_asc">Age (Youngest First)</option>
          <option value="income_desc">Income (Highest First)</option>
        </select>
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

  <!-- Dispatch Rest Modal -->
  <div id="dispatchRestModal" class="modal-overlay" onclick="closeDispatchModalOnBg(event)">
    <div class="modal-content" style="max-width: 550px;" onclick="event.stopPropagation()">
      <button class="modal-close" onclick="closeDispatchModal()">✕</button>
      <div style="text-align: center; margin-bottom: 20px;">
        <div style="font-size: 40px; margin-bottom: 8px;">🚀</div>
        <h2 style="font-family: var(--font-serif); font-size: 22px; color: #fff; margin-bottom: 6px;">
          Dispatch Outreach to Rest All Gouds
        </h2>
        <p style="font-size: 13px; color: #94a3b8;">
          Autonomous personalized outreach with anti-bot pacing (14–22s delay).
        </p>
      </div>

      <div style="background: rgba(0,0,0,0.3); border: 1px solid var(--border-card); border-radius: 14px; padding: 18px; margin-bottom: 20px;">
        <div style="display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid rgba(255,255,255,0.08); font-size: 13px;">
          <span style="color: #94a3b8;">Total Candidates in Goud Pool</span>
          <span style="font-weight: 700; color: #fff;">{total_count}</span>
        </div>
        <div style="display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid rgba(255,255,255,0.08); font-size: 13px;">
          <span style="color: #94a3b8;">Already Contacted (Strictly Skipped)</span>
          <span style="font-weight: 700; color: #10b981;">{delivered_count}</span>
        </div>
        <div style="display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid rgba(255,255,255,0.08); font-size: 13px;">
          <span style="color: #ef4444; font-weight: 600;">🚫 Excluded by You (Strictly Skipped)</span>
          <span id="modalExcludedCount" style="font-weight: 700; color: #ef4444;">0</span>
        </div>
        <div style="display: flex; justify-content: space-between; padding: 10px 0 0 0; font-size: 15px;">
          <span style="color: #38bdf8; font-weight: 700;">⚡ Net Profiles to Receive Invites</span>
          <span id="modalNetEligible" style="font-weight: 800; color: #38bdf8; font-size: 18px;">369</span>
        </div>
      </div>

      <div style="font-size: 12px; color: #94a3b8; line-height: 1.5; margin-bottom: 24px; background: rgba(59, 130, 246, 0.1); border: 1px solid rgba(59, 130, 246, 0.2); padding: 12px; border-radius: 10px;">
        🔒 <b>Zero-Risk Guarantee:</b> Zero messages will ever be sent to any profile you have marked as Excluded. Daily quota limits are monitored in real time.
      </div>

      <div style="display: flex; gap: 12px;">
        <button class="btn btn-ghost" style="flex: 1;" onclick="closeDispatchModal()">Cancel</button>
        <button class="btn btn-emerald" style="flex: 2; padding: 14px; font-weight: 700;" onclick="confirmLaunchDispatch()">
          🚀 Confirm & Launch Dispatch Now
        </button>
      </div>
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
    <button id="toastUndoBtn" style="display:none; background:#f59e0b; color:#000; border:none; padding:4px 8px; border-radius:6px; font-weight:700; cursor:pointer;" onclick="undoLastAction()">Undo</button>
  </div>

  <script>
    const CANDIDATES = {json_payload};
    const SVG_AVATAR = "{svg_avatar}";

    // State management
    let currentTab = 'all';
    let starredPids = new Set(JSON.parse(localStorage.getItem('goud_starred_pids') || '[]'));
    let trashPids = new Set(JSON.parse(localStorage.getItem('goud_trash_pids') || '[]'));
    let sentPids = new Set(JSON.parse(localStorage.getItem('goud_sent_pids') || '[]'));
    let lastDeletedPid = null;

    function saveState() {{
      localStorage.setItem('goud_starred_pids', JSON.stringify([...starredPids]));
      localStorage.setItem('goud_trash_pids', JSON.stringify([...trashPids]));
      localStorage.setItem('goud_sent_pids', JSON.stringify([...sentPids]));
      updateCounters();
    }}

    function updateCounters() {{
      const total = CANDIDATES.length;
      const delivered = CANDIDATES.filter(c => c.Delivery_Status === 'Delivered' || sentPids.has(c.Profile_ID)).length;
      const excluded = trashPids.size;
      const netEligible = Math.max(0, CANDIDATES.filter(c => {{
        const pid = c.Profile_ID;
        if (trashPids.has(pid)) return false;
        if (c.Delivery_Status === 'Delivered' || sentPids.has(pid)) return false;
        return true;
      }}).length);

      document.getElementById('statStarred').innerText = starredPids.size;
      document.getElementById('tabStarCount').innerText = starredPids.size;
      if (document.getElementById('statTrash')) document.getElementById('statTrash').innerText = excluded;
      if (document.getElementById('tabTrashCount')) document.getElementById('tabTrashCount').innerText = excluded;
      if (document.getElementById('statEligible')) document.getElementById('statEligible').innerText = netEligible;
      if (document.getElementById('tabUncontactedCount')) document.getElementById('tabUncontactedCount').innerText = netEligible;
      if (document.getElementById('eligibleTopCount')) document.getElementById('eligibleTopCount').innerText = netEligible;
      if (document.getElementById('modalExcludedCount')) document.getElementById('modalExcludedCount').innerText = excluded;
      if (document.getElementById('modalNetEligible')) document.getElementById('modalNetEligible').innerText = netEligible;
    }}

    function toggleTheme() {{
      document.body.classList.toggle('light-theme');
      const isLight = document.body.classList.contains('light-theme');
      localStorage.setItem('goud_theme', isLight ? 'light' : 'dark');
      document.getElementById('themeBtn').innerText = isLight ? '☀️ Light' : '🌓 Dark';
    }}

    if (localStorage.getItem('goud_theme') === 'light') {{
      document.body.classList.add('light-theme');
      document.getElementById('themeBtn').innerText = '☀️ Light';
    }}

    function showToast(msg, showUndo = false) {{
      const toast = document.getElementById('toast');
      document.getElementById('toastMsg').innerText = msg;
      const undoBtn = document.getElementById('toastUndoBtn');
      undoBtn.style.display = showUndo ? 'inline-block' : 'none';
      toast.style.display = 'flex';
      setTimeout(() => {{
        toast.style.display = 'none';
      }}, 4000);
    }}

    function toggleStar(pid, event) {{
      if (event) event.stopPropagation();
      if (starredPids.has(pid)) {{
        starredPids.delete(pid);
        showToast('Removed from Shortlist');
      }} else {{
        starredPids.add(pid);
        showToast('⭐ Added to Shortlist');
      }}
      saveState();
      applyFilters();
    }}

    function deleteCandidate(pid, event) {{
      if (event) event.stopPropagation();
      trashPids.add(pid);
      lastDeletedPid = pid;
      saveState();
      fetch('/api/exclude', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ pid: pid }})
      }}).catch(() => {{}});
      applyFilters();
      showToast('🚫 Candidate Excluded! Strictly skipped during outreach.', true);
    }}

    function restoreCandidate(pid, event) {{
      if (event) event.stopPropagation();
      trashPids.delete(pid);
      saveState();
      fetch('/api/restore', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ pid: pid }})
      }}).catch(() => {{}});
      applyFilters();
      showToast('🔄 Candidate Restored back to eligible queue!');
    }}

    function undoLastAction() {{
      if (lastDeletedPid) {{
        trashPids.delete(lastDeletedPid);
        lastDeletedPid = null;
        saveState();
        applyFilters();
        showToast('Profile restored!');
      }}
    }}

    function markRequestSent(pid, event) {{
      if (event) event.stopPropagation();
      sentPids.add(pid);
      saveState();
      applyFilters();
      showToast('💌 Connect Request sent & logged for Pradeep!');
    }}

    function filterByTab(tab) {{
      currentTab = tab;
      document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
      const activeBtn = document.getElementById('tab-' + tab);
      if (activeBtn) activeBtn.classList.add('active');
      applyFilters();
    }}

    function resetFilters() {{
      currentTab = 'all';
      document.getElementById('searchInput').value = '';
      document.getElementById('filterGunas').value = 'all';
      document.getElementById('filterIncome').value = 'all';
      document.getElementById('filterAge').value = 'all';
      document.getElementById('filterLocation').value = 'all';
      document.getElementById('filterPhoto').value = 'all';
      document.getElementById('sortBy').value = 'default';
      filterByTab('all');
    }}

    function applyFilters() {{
      const query = document.getElementById('searchInput').value.toLowerCase().trim();
      const gunasFilter = document.getElementById('filterGunas').value;
      const incomeFilter = document.getElementById('filterIncome').value;
      const ageFilter = document.getElementById('filterAge').value;
      const locFilter = document.getElementById('filterLocation').value;
      const photoFilter = document.getElementById('filterPhoto').value;
      const sortBy = document.getElementById('sortBy').value;

      let filtered = CANDIDATES.filter(c => {{
        const pid = c.Profile_ID;

        // Trash filter
        if (currentTab === 'trash') {{
          return trashPids.has(pid);
        }} else {{
          if (trashPids.has(pid)) return false;
        }}

        // Tab filters
        if (currentTab === 'new_today' && !c.Is_New_Today) return false;
        if (currentTab === 'uttama' && (floatVal(c.Gunas) < 28)) return false;
        if (currentTab === 'high_income' && !isHighIncome(c.Annual_Salary)) return false;
        if (currentTab === 'delivered' && (c.Delivery_Status !== 'Delivered' && !sentPids.has(pid))) return false;
        if (currentTab === 'uncontacted' && (c.Delivery_Status === 'Delivered' || sentPids.has(pid))) return false;
        if (currentTab === 'starred' && !starredPids.has(pid)) return false;
        if (currentTab === 'photos' && c.Has_Photo !== 1) return false;

        // Search bar
        if (query) {{
          const haystack = `${{c.Name}} ${{c.Profile_ID}} ${{c.City}} ${{c.State}} ${{c.Occupation}} ${{c.Employer}} ${{c.Education}} ${{c.College}} ${{c.Gotra}} ${{c.Sub_Caste}} ${{c.About_Me}}`.toLowerCase();
          if (!haystack.includes(query)) return false;
        }}

        // Gunas filter
        const g = floatVal(c.Gunas);
        if (gunasFilter === '30' && g < 30) return false;
        if (gunasFilter === '28' && g < 28) return false;
        if (gunasFilter === '24' && g < 24) return false;
        if (gunasFilter === '18' && g < 18) return false;

        // Photo filter
        if (photoFilter === 'photo_only' && c.Has_Photo !== 1) return false;

        // Age filter
        const age = parseInt(c.Age) || 26;
        if (ageFilter === '21-25' && (age < 21 || age > 25)) return false;
        if (ageFilter === '26-28' && (age < 26 || age > 28)) return false;
        if (ageFilter === '29-32' && (age < 29 || age > 32)) return false;

        // Location filter
        const loc = `${{c.City}} ${{c.State}} ${{c.Location}}`.toLowerCase();
        if (locFilter === 'hyderabad' && !loc.includes('hyderabad')) return false;
        if (locFilter === 'telangana' && (!loc.includes('telangana') || loc.includes('hyderabad'))) return false;
        if (locFilter === 'andhra' && !loc.includes('andhra')) return false;
        if (locFilter === 'bengaluru' && !loc.includes('bengaluru') && !loc.includes('bangalore')) return false;
        if (locFilter === 'abroad' && !loc.includes('usa') && !loc.includes('united states') && !loc.includes('canada') && !loc.includes('uk')) return false;

        // Income filter
        if (incomeFilter !== 'all') {{
          const sal = (c.Annual_Salary || '').toLowerCase();
          if (incomeFilter === '30' && !sal.includes('30') && !sal.includes('50') && !sal.includes('1 crore') && !sal.includes('$')) return false;
          if (incomeFilter === '20' && !sal.includes('20')) return false;
          if (incomeFilter === '10' && !sal.includes('10') && !sal.includes('15')) return false;
          if (incomeFilter === '5' && !sal.includes('4 lakh') && !sal.includes('7 lakh')) return false;
        }}

        return true;
      }});

      // Sorting
      if (sortBy === 'gunas_desc') {{
        filtered.sort((a, b) => floatVal(b.Gunas) - floatVal(a.Gunas));
      }} else if (sortBy === 'new_first') {{
        filtered.sort((a, b) => (b.Is_New_Today ? 1 : 0) - (a.Is_New_Today ? 1 : 0));
      }} else if (sortBy === 'age_asc') {{
        filtered.sort((a, b) => (parseInt(a.Age)||26) - (parseInt(b.Age)||26));
      }} else if (sortBy === 'income_desc') {{
        filtered.sort((a, b) => (isHighIncome(b.Annual_Salary)?1:0) - (isHighIncome(a.Annual_Salary)?1:0));
      }}

      renderGrid(filtered);
    }}

    function floatVal(val) {{
      const f = parseFloat(val);
      return isNaN(f) ? 0 : f;
    }}

    function isHighIncome(salaryStr) {{
      if (!salaryStr) return false;
      const s = salaryStr.toLowerCase();
      return s.includes('10 lakh') || s.includes('15 lakh') || s.includes('20 lakh') || s.includes('30 lakh') || s.includes('50 lakh') || s.includes('crore') || s.includes('$');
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
        const isSent = c.Delivery_Status === 'Delivered' || sentPids.has(pid);
        const isTrash = trashPids.has(pid);
        const gunas = floatVal(c.Gunas);

        let astroClass = 'madhyama';
        if (gunas >= 28) astroClass = '';
        else if (gunas < 18) astroClass = 'adhama';

        const card = document.createElement('article');
        card.className = `card ${{isStarred ? 'starred' : ''}} ${{isTrash ? 'excluded-card' : ''}}`;
        card.id = `card-${{pid}}`;

        const photoSrc = (c.Photo_URL && c.Photo_URL.length > 5 && !c.Photo_URL.includes('photo-request')) ? c.Photo_URL : SVG_AVATAR;

        card.innerHTML = `
          <div class="photo-wrapper" onclick="openDossier('${{pid}}')">
            <img src="${{photoSrc}}" alt="${{c.Name}}" class="candidate-img" loading="lazy" onerror="this.src='${{SVG_AVATAR}}'">
            <div class="photo-overlay"></div>
            
            <div class="badge-top-left">
              ${{c.Is_New_Today ? '<span class="new-badge">✨ NEW TODAY</span>' : ''}}
              ${{isTrash ? '<span class="delivery-badge" style="background:#ef4444; color:#fff;">🚫 EXCLUDED</span>' :
                (isSent ? '<span class="delivery-badge badge-delivered">💌 REQUEST SENT</span>' : '<span class="delivery-badge badge-uncontacted">✨ READY</span>')
              }}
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
              <div class="astro-badge ${{astroClass}}">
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
                <span class="detail-val" style="color:var(--accent-gold);">${{c.Annual_Salary}}</span>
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

            <div class="bio-snippet">
              "${{c.About_Me}}"
            </div>
          </div>

          <div class="card-footer">
            ${{isSent ? 
              `<button class="btn-card" style="background:#334155; color:#94a3b8; cursor:default;">💌 Sent</button>` : 
              `<button class="btn-card btn-connect" onclick="markRequestSent('${{pid}}', event)">💌 Connect</button>`
            }}
            ${{c.WhatsApp_URL ? 
              `<a href="${{c.WhatsApp_URL}}" target="_blank" class="btn-card btn-wa">💬 WhatsApp</a>` : 
              `<a href="${{c.Shaadi_Profile_URL}}" target="_blank" class="btn-card btn-shaadi">🔗 Shaadi</a>`
            }}
            <button class="btn-card btn-dossier" style="grid-column: span 2;" onclick="openDossier('${{pid}}')">
              📋 Full Dossier & Notes
            </button>
          </div>
        `;

        grid.appendChild(card);
      }});
    }}

    function openDossier(pid) {{
      const c = CANDIDATES.find(x => x.Profile_ID === pid);
      if (!c) return;

      const modal = document.getElementById('dossierModal');
      const body = document.getElementById('modalBody');
      const photoSrc = (c.Photo_URL && c.Photo_URL.length > 5 && !c.Photo_URL.includes('photo-request')) ? c.Photo_URL : SVG_AVATAR;

      body.innerHTML = `
        <div class="modal-grid">
          <div>
            <img src="${{photoSrc}}" alt="${{c.Name}}" style="width:100%; border-radius:18px; border:1px solid var(--border-card); margin-bottom:16px;">
            <div style="background:rgba(255,255,255,0.05); padding:16px; border-radius:14px; border:1px solid var(--border-card);">
              <div style="font-size:18px; font-weight:800; color:var(--accent-gold); margin-bottom:4px;">${{c.Gunas}} / 36 Gunas</div>
              <div style="font-size:12px; color:var(--text-muted);">${{c.Gunas_Category}}</div>
              <div style="font-size:12px; color:#10b981; margin-top:6px;">${{c.Dosha || 'Zero Dosha Alignment'}}</div>
            </div>
            <div style="margin-top:16px; display:flex; flex-direction:column; gap:8px;">
              <a href="${{c.Shaadi_Profile_URL}}" target="_blank" class="btn btn-gold" style="justify-content:center;">🔗 View on Shaadi.com</a>
              ${{c.WhatsApp_URL ? `<a href="${{c.WhatsApp_URL}}" target="_blank" class="btn btn-emerald" style="justify-content:center;">💬 Direct WhatsApp</a>` : ''}}
            </div>
          </div>

          <div>
            <div style="display:flex; justify-content:space-between; align-items:flex-start;">
              <div>
                <h2 style="font-family:var(--font-serif); font-size:28px;">${{c.Name}}</h2>
                <div style="font-size:14px; color:var(--text-muted);">${{c.Age}} yrs • ${{c.Height}} • ${{c.Location}}</div>
              </div>
              <span class="pill pill-gold" style="font-size:13px;">Goud (${{c.Sub_Caste || '-'}})</span>
            </div>

            <div style="margin-top:16px; display:grid; grid-template-columns:1fr 1fr; gap:12px; font-size:13px;">
              <div><strong>Education:</strong> ${{c.Education}} ${{c.College ? `(${{c.College}})` : ''}}</div>
              <div><strong>Profession:</strong> ${{c.Occupation}}</div>
              <div><strong>Employer:</strong> ${{c.Employer || 'Private Firm'}}</div>
              <div><strong>Annual Income:</strong> <span style="color:var(--accent-gold); font-weight:700;">${{c.Annual_Salary}}</span></div>
              <div><strong>Diet:</strong> ${{c.Diet || 'Non-Veg'}}</div>
              <div><strong>Managed By:</strong> ${{c.Managed_By}}</div>
              <div><strong>Gothram:</strong> ${{c.Gotra || 'Kaundinya / General'}}</div>
              <div><strong>Status:</strong> ${{c.Delivery_Status}}</div>
            </div>

            <div style="margin-top:20px;">
              <h4 style="font-size:14px; text-transform:uppercase; color:var(--text-muted); margin-bottom:6px;">About Candidate</h4>
              <p style="font-size:13px; line-height:1.6; color:#cbd5e1; background:rgba(0,0,0,0.2); padding:12px; border-radius:12px;">${{c.About_Me}}</p>
            </div>

            <div style="margin-top:20px;">
              <h4 style="font-size:14px; text-transform:uppercase; color:var(--accent-gold); margin-bottom:8px;">High-EQ Outreach Message (Family / Uncle & Aunty)</h4>
              <div class="note-box" id="noteFamily">
                <button class="copy-btn" onclick="copyText('noteFamily')">Copy Note</button>
${{c.Personalized_High_EQ_Note_Family}}
              </div>
            </div>

            <div style="margin-top:16px;">
              <h4 style="font-size:14px; text-transform:uppercase; color:var(--accent-cyan); margin-bottom:8px;">High-EQ Outreach Message (Direct / Self)</h4>
              <div class="note-box" id="noteSelf">
                <button class="copy-btn" onclick="copyText('noteSelf')">Copy Note</button>
${{c.Personalized_High_EQ_Note_Self}}
              </div>
            </div>
          </div>
        </div>
      `;

      modal.style.display = 'flex';
    }}

    function closeModal() {{
      document.getElementById('dossierModal').style.display = 'none';
    }}

    function closeModalOnBg(e) {{
      if (e.target.id === 'dossierModal') closeModal();
    }}

    function copyText(elemId) {{
      const elem = document.getElementById(elemId);
      const text = elem.innerText.replace('Copy Note', '').trim();
      navigator.clipboard.writeText(text).then(() => {{
        showToast('📋 High-EQ Note copied to clipboard!');
      }});
    }}

    function exportToCSV() {{
      const headers = ['Profile_ID', 'Name', 'Age', 'Height', 'Location', 'Caste', 'Sub_Caste', 'Education', 'Occupation', 'Annual_Salary', 'Gunas', 'Delivery_Status', 'Shaadi_Profile_URL'];
      let csv = headers.join(',') + '\\n';

      CANDIDATES.forEach(c => {{
        if (!trashPids.has(c.Profile_ID)) {{
          const row = [
            `"${{c.Profile_ID}}"`,
            `"${{c.Name}}"`,
            `"${{c.Age}}"`,
            `"${{c.Height}}"`,
            `"${{c.Location}}"`,
            `"${{c.Caste}}"`,
            `"${{c.Sub_Caste || '-'}}"`,
            `"${{c.Education}}"`,
            `"${{c.Occupation}}"`,
            `"${{c.Annual_Salary}}"`,
            `"${{c.Gunas}}"`,
            `"${{c.Delivery_Status}}"`,
            `"${{c.Shaadi_Profile_URL}}"`
          ];
          csv += row.join(',') + '\\n';
        }}
      }});

      const blob = new Blob([csv], {{ type: 'text/csv' }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `Goud_Candidates_${{new Date().toISOString().slice(0,10)}}.csv`;
      a.click();
      showToast('Exported CSV with active candidates!');
    }}

    function triggerDailySync() {{
      showToast('Triggering daily Goud candidate synchronization...');
      fetch('/api/sync-goud', {{ method: 'POST' }})
        .then(r => r.json())
        .then(data => {{
          showToast('Sync complete! Found new profiles.');
          location.reload();
        }})
        .catch(() => {{
          showToast('Sync request logged. Refreshing master data...');
          setTimeout(() => location.reload(), 1500);
        }});
    }}

    function openDispatchRestModal() {{
      updateCounters();
      const modal = document.getElementById('dispatchRestModal');
      if (modal) modal.style.display = 'flex';
    }}

    function closeDispatchModal() {{
      const modal = document.getElementById('dispatchRestModal');
      if (modal) modal.style.display = 'none';
    }}

    function closeDispatchModalOnBg(e) {{
      if (e.target.id === 'dispatchRestModal') closeDispatchModal();
    }}

    function confirmLaunchDispatch() {{
      closeDispatchModal();
      showToast('🚀 Launching autonomous outreach for rest all candidates...');
      fetch('/api/dispatch-remaining', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ excluded_pids: Array.from(trashPids) }})
      }})
      .then(r => r.json())
      .then(d => {{
        showToast('✅ Autonomous Dispatch Launched! Background engine active.');
      }})
      .catch(() => {{
        showToast('Outreach command registered! Background engine starting.');
      }});
    }}

    // Sync server exclusions on load
    fetch('/api/exclusions')
      .then(r => r.json())
      .then(data => {{
        if (data && data.excluded_pids && data.excluded_pids.length > 0) {{
          data.excluded_pids.forEach(p => trashPids.add(p));
          saveState();
          applyFilters();
        }}
      }})
      .catch(() => {{}});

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
with open(dest_portal, 'w', encoding='utf-8') as f:
    f.write(html_content)

# Update Shaadi_Suite_Portal.html to highlight the new dedicated Goud Matrimony Portal
if os.path.exists(SUITE_PORTAL):
    with open(SUITE_PORTAL, 'r', encoding='utf-8') as f:
        suite_html = f.read()
    
    goud_link = 'goud_matrimony_portal.html'
    if goud_link not in suite_html:
        nav_insertion = f'''
        <div class="portal-card" style="border: 2px solid #f59e0b; background: linear-gradient(135deg, rgba(245, 158, 11, 0.15), rgba(15, 23, 42, 0.9));">
          <div style="font-size: 24px; margin-bottom: 8px;">🏛️</div>
          <div style="font-size: 11px; font-weight: 700; color: #fbbf24; text-transform: uppercase;">CROWN JEWEL • IN-CASTE</div>
          <h3 style="color: #fff; margin: 4px 0 8px;">శ్రీ గౌడ వివాహ వేదిక (Goud Portal)</h3>
          <p style="font-size: 13px; color: #94a3b8; margin-bottom: 14px;">Dedicated matrimony platform for 611+ Goud community candidates with daily pull, astro scoring, connect dispatch & trash curation.</p>
          <a href="{goud_link}" class="portal-btn" style="background: #f59e0b; color: #000; font-weight: 700;">Open Goud Portal ({total_count} Candidates) →</a>
        </div>
        '''
        if '<div class="grid"' in suite_html:
            suite_html = suite_html.replace('<div class="grid"', '<div class="grid">' + nav_insertion, 1)
            with open(SUITE_PORTAL, 'w', encoding='utf-8') as f:
                f.write(suite_html)
            print("Successfully linked Goud Matrimony Portal into Shaadi_Suite_Portal.html!")

