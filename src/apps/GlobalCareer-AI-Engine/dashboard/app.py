"""
Web Dashboard — FastAPI-powered job tracking dashboard.
"""

import os
import sys
import json
import logging
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from engine.application_tracker import get_all_applications, get_stats, get_scan_history, update_status
from config.portals import get_portal_stats

logger = logging.getLogger("GlobalCareer")

app = FastAPI(title="GlobalCareer AI Engine", version="2.0")

SCAN_STATE = {
    "is_running": False,
    "status": "idle",
    "phase": "Ready",
    "scanned": 0,
    "matched": 0,
    "saved": 0,
    "error": None,
    "started_at": None,
    "completed_at": None
}


@app.get("/", response_class=HTMLResponse)
async def dashboard():
    stats = get_stats()
    applications = get_all_applications(limit=200)
    scan_history = get_scan_history(limit=10)
    portal_info = get_portal_stats()

    # Build job rows
    now = datetime.now()
    job_rows = ""
    apps_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "applications")
    for job in applications:
        created_str = job.get("created_at") or ""
        days_old = 0
        formatted_date = "Recent"
        if created_str:
            try:
                c_date = datetime.strptime(created_str[:10], "%Y-%m-%d")
                days_old = (now - c_date).days
                if days_old == 0:
                    formatted_date = "Today"
                elif days_old == 1:
                    formatted_date = "Yesterday"
                else:
                    formatted_date = f"{c_date.strftime('%b %d')} ({days_old}d ago)"
            except Exception:
                formatted_date = created_str[:10]

        if days_old > 45:
            continue

        score = job.get("match_score", 0)
        score_class = "high" if score >= 80 else "medium" if score >= 60 else "low"
        status = job.get("status", "Discovered")
        status_class = status.lower().replace(" ", "-")
        date_class = "date-fresh" if days_old <= 7 else "date-recent" if days_old <= 30 else "date-older"

        tailored_link = ""
        job_id = job.get("id", "")
        company = job.get("company", "")
        if os.path.exists(apps_dir):
            for d in os.listdir(apps_dir):
                if (job_id and job_id[:8] in d) or (company and len(company) > 2 and company.lower() in d.lower()):
                    tailored_link = f""" <a href="/api/tailored/{job_id or d}" target="_blank" class="apply-btn" style="background:var(--accent-purple);margin-left:4px;">View CV 📄</a>"""
                    break

        job_rows += f"""
        <tr class="job-row" data-score="{score}" data-status="{status}" data-days="{days_old}">
            <td><span class="score-badge {score_class}">{score}%</span></td>
            <td>
                <div class="job-title">{job.get('title', 'N/A')}</div>
                <div class="job-company">{job.get('company', 'N/A')}</div>
            </td>
            <td><span class="date-tag {date_class}">{formatted_date}</span></td>
            <td>{job.get('location', 'Remote')}</td>
            <td>{job.get('region', 'Global')}</td>
            <td>{job.get('salary', '-') or '-'}</td>
            <td><span class="source-tag">{job.get('source', 'N/A')}</span></td>
            <td><span class="status-badge {status_class}">{status}</span></td>
            <td>
                <a href="{job.get('url', '#')}" target="_blank" class="apply-btn">Apply →</a>{tailored_link}
            </td>
        </tr>"""

    # Scan history rows
    scan_rows = ""
    for scan in scan_history:
        scan_rows += f"""
        <tr>
            <td>{scan.get('scan_time', '')}</td>
            <td>{scan.get('total_scanned', 0)}</td>
            <td>{scan.get('total_matched', 0)}</td>
            <td>{scan.get('portals_active', 0)}</td>
            <td>{scan.get('duration_seconds', 0):.1f}s</td>
        </tr>"""

    # Region distribution for chart
    regions = stats.get("by_region", {})
    region_labels = json.dumps(list(regions.keys())[:15])
    region_data = json.dumps(list(regions.values())[:15])

    # Pre-compute values for f-string (avoid dict-in-fstring issues)
    applied_count = stats.get('by_status', {}).get('Applied', 0)
    portal_category_html = "".join(
        f'<div class="portal-stat"><div class="portal-stat-value">{v}</div><div class="portal-stat-label">{k}</div></div>'
        for k, v in portal_info.get('by_category', {}).items()
    )
    regions_list_html = "  ·  ".join(portal_info.get('regions', []))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GlobalCareer AI Engine — Dashboard</title>
    <meta name="description" content="AI-powered global job search engine tracking 300+ portals across 80+ countries">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-primary: #0a0e1a;
            --bg-secondary: #111827;
            --bg-card: #1a1f35;
            --bg-card-hover: #1e2444;
            --border-color: #2d3555;
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --text-muted: #64748b;
            --accent-blue: #3b82f6;
            --accent-purple: #8b5cf6;
            --accent-pink: #ec4899;
            --accent-green: #22c55e;
            --accent-amber: #f59e0b;
            --accent-red: #ef4444;
            --accent-cyan: #06b6d4;
            --gradient-main: linear-gradient(135deg, #1e40af, #7c3aed, #ec4899);
            --gradient-card: linear-gradient(135deg, rgba(59,130,246,0.1), rgba(139,92,246,0.05));
            --shadow-glow: 0 0 40px rgba(59,130,246,0.15);
        }}

        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background: var(--bg-primary);
            color: var(--text-primary);
            min-height: 100vh;
            overflow-x: hidden;
        }}

        /* Animated background */
        body::before {{
            content: '';
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background:
                radial-gradient(circle at 20% 20%, rgba(59,130,246,0.08) 0%, transparent 50%),
                radial-gradient(circle at 80% 80%, rgba(139,92,246,0.06) 0%, transparent 50%),
                radial-gradient(circle at 50% 50%, rgba(236,72,153,0.04) 0%, transparent 50%);
            pointer-events: none;
            z-index: 0;
        }}

        .container {{
            max-width: 1440px;
            margin: 0 auto;
            padding: 24px;
            position: relative;
            z-index: 1;
        }}

        /* Header */
        .header {{
            background: var(--gradient-main);
            border-radius: 20px;
            padding: 36px 40px;
            margin-bottom: 28px;
            position: relative;
            overflow: hidden;
            box-shadow: var(--shadow-glow);
        }}
        .header::after {{
            content: '';
            position: absolute;
            top: -50%; right: -20%;
            width: 60%; height: 200%;
            background: radial-gradient(ellipse, rgba(255,255,255,0.1) 0%, transparent 70%);
            pointer-events: none;
        }}
        .header h1 {{
            font-size: 32px;
            font-weight: 900;
            letter-spacing: -0.5px;
            margin-bottom: 4px;
        }}
        .header p {{
            opacity: 0.85;
            font-size: 14px;
            font-weight: 400;
        }}
        .header-actions {{
            display: flex;
            gap: 12px;
            margin-top: 16px;
        }}
        .header-btn {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: rgba(255,255,255,0.15);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.2);
            color: white;
            padding: 10px 20px;
            border-radius: 10px;
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            text-decoration: none;
        }}
        .header-btn:hover {{
            background: rgba(255,255,255,0.25);
            transform: translateY(-2px);
        }}

        /* Stats Grid */
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-bottom: 28px;
        }}
        .stat-card {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 24px;
            position: relative;
            overflow: hidden;
            transition: all 0.3s;
        }}
        .stat-card:hover {{
            border-color: var(--accent-blue);
            transform: translateY(-3px);
            box-shadow: 0 8px 30px rgba(59,130,246,0.15);
        }}
        .stat-card::before {{
            content: '';
            position: absolute;
            top: 0; left: 0; right: 0;
            height: 3px;
            background: var(--gradient-main);
            border-radius: 16px 16px 0 0;
        }}
        .stat-value {{
            font-size: 36px;
            font-weight: 900;
            background: var(--gradient-main);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}
        .stat-label {{
            font-size: 12px;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-top: 4px;
        }}

        /* Tab system */
        .tabs {{
            display: flex;
            gap: 4px;
            margin-bottom: 20px;
            background: var(--bg-secondary);
            padding: 4px;
            border-radius: 12px;
            border: 1px solid var(--border-color);
        }}
        .tab {{
            padding: 10px 20px;
            border-radius: 8px;
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
            color: var(--text-secondary);
            border: none;
            background: none;
        }}
        .tab.active {{
            background: var(--accent-blue);
            color: white;
        }}
        .tab:hover:not(.active) {{
            color: var(--text-primary);
            background: var(--bg-card);
        }}
        .tab-content {{ display: none; }}
        .tab-content.active {{ display: block; }}

        /* Table */
        .table-container {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            overflow: hidden;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        th {{
            text-align: left;
            padding: 14px 16px;
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: var(--text-muted);
            background: var(--bg-secondary);
            border-bottom: 1px solid var(--border-color);
        }}
        td {{
            padding: 14px 16px;
            font-size: 13px;
            border-bottom: 1px solid rgba(45,53,85,0.5);
            vertical-align: middle;
        }}
        .job-row {{
            transition: background 0.2s;
        }}
        .job-row:hover {{
            background: var(--bg-card-hover);
        }}
        .job-title {{
            font-weight: 600;
            color: var(--text-primary);
            font-size: 14px;
        }}
        .job-company {{
            color: var(--text-secondary);
            font-size: 12px;
            margin-top: 2px;
        }}

        /* Badges */
        .score-badge {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 48px;
            height: 28px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 700;
        }}
        .score-badge.high {{ background: rgba(34,197,94,0.15); color: var(--accent-green); }}
        .score-badge.medium {{ background: rgba(245,158,11,0.15); color: var(--accent-amber); }}
        .score-badge.low {{ background: rgba(239,68,68,0.15); color: var(--accent-red); }}

        .status-badge {{
            display: inline-block;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 600;
        }}
        .status-badge.discovered {{ background: rgba(59,130,246,0.15); color: var(--accent-blue); }}
        .status-badge.applied {{ background: rgba(34,197,94,0.15); color: var(--accent-green); }}
        .status-badge.interview {{ background: rgba(139,92,246,0.15); color: var(--accent-purple); }}
        .status-badge.rejected {{ background: rgba(239,68,68,0.15); color: var(--accent-red); }}

        .source-tag {{
            display: inline-block;
            padding: 3px 8px;
            border-radius: 4px;
            font-size: 10px;
            font-weight: 500;
            background: rgba(6,182,212,0.1);
            color: var(--accent-cyan);
            max-width: 140px;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }}

        .apply-btn {{
            display: inline-block;
            padding: 6px 14px;
            background: var(--accent-blue);
            color: white;
            border-radius: 6px;
            text-decoration: none;
            font-size: 12px;
            font-weight: 600;
            transition: all 0.2s;
            white-space: nowrap;
        }}
        .apply-btn:hover {{
            background: #2563eb;
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(59,130,246,0.3);
        }}

        /* Search & Filter */
        .controls {{
            display: flex;
            gap: 12px;
            margin-bottom: 16px;
            flex-wrap: wrap;
        }}
        .search-input {{
            flex: 1;
            min-width: 200px;
            padding: 10px 16px;
            border-radius: 10px;
            border: 1px solid var(--border-color);
            background: var(--bg-secondary);
            color: var(--text-primary);
            font-size: 13px;
            outline: none;
            transition: border-color 0.2s;
        }}
        .search-input:focus {{
            border-color: var(--accent-blue);
        }}
        .filter-select {{
            padding: 10px 16px;
            border-radius: 10px;
            border: 1px solid var(--border-color);
            background: var(--bg-secondary);
            color: var(--text-primary);
            font-size: 13px;
            outline: none;
            cursor: pointer;
        }}

        /* Portal coverage */
        .portal-info {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 20px;
        }}
        .portal-info h3 {{
            font-size: 16px;
            margin-bottom: 12px;
            color: var(--text-primary);
        }}
        .portal-stats {{
            display: flex;
            gap: 20px;
            flex-wrap: wrap;
        }}
        .portal-stat {{
            text-align: center;
        }}
        .portal-stat-value {{
            font-size: 24px;
            font-weight: 800;
            color: var(--accent-cyan);
        }}
        .portal-stat-label {{
            font-size: 11px;
            color: var(--text-muted);
            text-transform: uppercase;
        }}

        /* Responsive */
        @media (max-width: 768px) {{
            .container {{ padding: 12px; }}
            .header {{ padding: 24px; }}
            .header h1 {{ font-size: 22px; }}
            .stats-grid {{ grid-template-columns: repeat(2, 1fr); }}
            .table-container {{ overflow-x: auto; }}
            table {{ min-width: 800px; }}
        }}

        /* Animations */
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        .stat-card, .table-container, .portal-info {{
            animation: fadeIn 0.5s ease-out forwards;
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <h1>🌍 GlobalCareer AI Engine</h1>
            <p>Autonomous Job Intelligence — {portal_info['total_portals']} Portals · {portal_info['unique_regions']} Regions · Scanning 4x Daily</p>
            <div class="header-actions">
                <button onclick="triggerScan()" class="header-btn" id="scan-btn" style="cursor:pointer;border:none;">🔍 Run Scan Now</button>
                <a href="/api/stats" class="header-btn">📊 API Stats</a>
                <a href="/api/jobs" class="header-btn">📋 Jobs API</a>
            </div>
        </div>

        <!-- Live Scan Banner -->
        <div id="scan-banner" style="display:none;align-items:center;justify-content:space-between;padding:14px 20px;border-radius:12px;margin-bottom:24px;border:1px solid rgba(56,189,248,0.4);background:rgba(56,189,248,0.12);font-size:13px;font-weight:600;box-shadow:0 4px 20px rgba(0,0,0,0.2);">
            <div style="display:flex;align-items:center;gap:12px;">
                <span id="scan-spinner" style="font-size:18px;">🔄</span>
                <span id="scan-banner-text">Global scan running across 149 portals...</span>
            </div>
            <span style="font-size:11px;color:var(--text-secondary);background:rgba(255,255,255,0.06);padding:4px 8px;border-radius:4px;">Automated Intelligence</span>
        </div>

        <!-- Stats -->
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">{stats.get('total_jobs', 0)}</div>
                <div class="stat-label">Total Jobs Tracked</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{stats.get('avg_match_score', 0):.0f}%</div>
                <div class="stat-label">Avg Match Score</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{stats.get('total_scans', 0)}</div>
                <div class="stat-label">Total Scans</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{portal_info['total_portals']}</div>
                <div class="stat-label">Portals Configured</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{portal_info['unique_regions']}</div>
                <div class="stat-label">Countries/Regions</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{applied_count}</div>
                <div class="stat-label">Applied</div>
            </div>
        </div>

        <!-- Tabs -->
        <div class="tabs">
            <button class="tab active" onclick="showTab('jobs', this)">🎯 Jobs ({stats.get('total_jobs', 0)})</button>
            <button class="tab" onclick="showTab('scans', this)">📡 Scan History</button>
            <button class="tab" onclick="showTab('portals', this)">🌐 Portal Coverage</button>
            <button class="tab" onclick="showTab('linkedin-copilot', this)" style="background:rgba(56,189,248,0.15);color:var(--accent-cyan);border:1px solid rgba(56,189,248,0.3);">💼 LinkedIn Remote USD Hub</button>
        </div>

        <!-- Jobs Tab -->
        <div id="tab-jobs" class="tab-content active">
            <div class="controls">
                <input type="text" class="search-input" id="search" placeholder="Search jobs by title, company, or location..." oninput="filterJobs()">
                <select class="filter-select" id="date-filter" onchange="filterJobs()">
                    <option value="45">📅 Max 45 Days</option>
                    <option value="30">📅 Past 30 Days</option>
                    <option value="14">📅 Past 14 Days</option>
                    <option value="7">📅 Past 7 Days (Fresh)</option>
                    <option value="all">All Loaded</option>
                </select>
                <select class="filter-select" id="score-filter" onchange="filterJobs()">
                    <option value="all">All Scores</option>
                    <option value="80">80%+ Only</option>
                    <option value="60">60%+ Only</option>
                </select>
                <select class="filter-select" id="status-filter" onchange="filterJobs()">
                    <option value="all">All Status</option>
                    <option value="Discovered">Discovered</option>
                    <option value="Applied">Applied</option>
                    <option value="Interview">Interview</option>
                </select>
            </div>
            <div class="table-container">
                <table id="jobs-table">
                    <thead>
                        <tr>
                            <th>Score</th>
                            <th>Job</th>
                            <th>Date</th>
                            <th>Location</th>
                            <th>Region</th>
                            <th>Salary</th>
                            <th>Source</th>
                            <th>Status</th>
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody>{job_rows}</tbody>
                </table>
            </div>
        </div>

        <!-- Scans Tab -->
        <div id="tab-scans" class="tab-content">
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Scan Time</th>
                            <th>Scanned</th>
                            <th>Matched</th>
                            <th>Portals</th>
                            <th>Duration</th>
                        </tr>
                    </thead>
                    <tbody>{scan_rows}</tbody>
                </table>
            </div>
        </div>

        <!-- Portals Tab -->
        <div id="tab-portals" class="tab-content">
            <div class="portal-info">
                <h3>🌐 Portal Coverage Overview</h3>
                <div class="portal-stats">
                    {portal_category_html}
                </div>
            </div>
            <div class="portal-info">
                <h3>🗺️ Regions Covered</h3>
                <p style="color:var(--text-secondary);font-size:13px;line-height:2;">
                    {regions_list_html}
                </p>
            </div>
        </div>

        <!-- LinkedIn Remote USD Hub Tab -->
        <div id="tab-linkedin-copilot" class="tab-content">
            <div class="portal-info" style="background:linear-gradient(135deg, rgba(15,23,42,0.95), rgba(30,41,59,0.95));border:1px solid rgba(56,189,248,0.3);box-shadow:0 8px 32px rgba(0,0,0,0.3);">
                <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:16px;">
                    <div>
                        <h2 style="font-size:22px;font-weight:700;color:var(--text-primary);margin-bottom:6px;display:flex;align-items:center;gap:10px;">
                            💼 LinkedIn Automation & Foreign Currency (USD/EUR) Career Engine
                        </h2>
                        <p style="color:var(--text-secondary);font-size:13.5px;max-width:850px;line-height:1.5;">
                            Autonomous sourcing & conversion system for <strong>Senior Data Engineer & BI Technical Lead</strong> roles.
                            Equipped with <strong>11 Claude agent skills</strong>, the <strong>Humanizer (5-check detector panel)</strong>,
                            <strong>Google X-Ray Boolean hunters</strong>, and <strong>foreign B2B contract rate calculators</strong>.
                        </p>
                    </div>
                    <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
                        <button onclick="triggerAutopilotNow()" class="apply-btn" style="background:#10b981;font-size:12px;padding:8px 16px;">
                            🚀 Run Daily Autopilot (Scout + Cold Email + Outlook)
                        </button>
                        <button onclick="triggerNetworkerNow()" class="apply-btn" style="background:#8b5cf6;font-size:12px;padding:8px 16px;">
                            🤝 Run Decision-Maker Networker
                        </button>
                    </div>
                </div>
            </div>

            <!-- 4 Grid Sections -->
            <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(340px, 1fr));gap:20px;margin-bottom:24px;">
                
                <!-- Card 1: Live Boolean & Google X-Ray Radar -->
                <div class="portal-info" style="margin-bottom:0;">
                    <h3 style="color:var(--accent-cyan);display:flex;align-items:center;gap:8px;font-size:16px;">
                        📡 1. Live Job & Recruiter Radar (USD/EUR)
                    </h3>
                    <p style="font-size:12.5px;color:var(--text-secondary);margin-bottom:14px;">
                        Click to launch live unindexed queries that bypass LinkedIn's geographic restrictions:
                    </p>
                    <div style="display:flex;flex-direction:column;gap:10px;">
                        <a href="https://www.google.com/search?q=site%3Alinkedin.com/jobs%20%22remote%22%20%28%22worldwide%22%20OR%20%22anywhere%22%20OR%20%22global%22%29%20%28%22USD%22%20OR%20%22%24100k%22%20OR%20%22%24120k%22%20OR%20%22%24150k%22%29%20%28%22Data%20Engineer%22%20OR%20%22Databricks%22%20OR%20%22dbt%22%29" target="_blank" class="apply-btn" style="background:#0284c7;text-align:center;">
                            🚀 USD Remote Data Roles (00k-80k)
                        </a>
                        <a href="https://www.linkedin.com/search/results/content/?keywords=%28%22Deel%22%20OR%20%22Remote.com%22%20OR%20%22Oyster%22%20OR%20%22B2B%20contractor%22%29%20%28%22Data%20Engineer%22%20OR%20%22BI%20Architect%22%20OR%20%22Databricks%22%29%20%22remote%22" target="_blank" class="apply-btn" style="background:#0d9488;text-align:center;">
                            💼 Startups Hiring via Deel / Remote.com
                        </a>
                        <a href="https://www.google.com/search?q=site%3Alinkedin.com/jobs%20%22remote%22%20%28%22Europe%22%20OR%20%22UK%22%20OR%20%22CET%22%20OR%20%22GMT%22%29%20%28%22EUR%22%20OR%20%22GBP%22%20OR%20%22competitive%22%29%20%28%22Data%20Engineer%22%20OR%20%22Qlik%22%20OR%20%22dbt%22%29" target="_blank" class="apply-btn" style="background:#4f46e5;text-align:center;">
                            🇪🇺 UK & Europe Remote (EUR €70k-€140k)
                        </a>
                        <a href="https://www.google.com/search?q=site%3Alinkedin.com/in%20%28%22Technical%20Recruiter%22%20OR%20%22Head%20of%20Talent%22%20OR%20%22Talent%20Partner%22%29%20%28%22remote%22%20OR%20%22global%20hiring%22%29%20%28%22Data%22%20OR%20%22Engineering%22%29%20%28%22US%22%20OR%20%22UK%22%20OR%20%22Europe%22%29" target="_blank" class="apply-btn" style="background:#9333ea;text-align:center;">
                            🎯 Global Tech Recruiters (US/UK/EU)
                        </a>
                    </div>
                </div>

                <!-- Card 2: B2B Foreign Currency Rate & Tax Calculator -->
                <div class="portal-info" style="margin-bottom:0;">
                    <h3 style="color:var(--accent-green);display:flex;align-items:center;gap:8px;font-size:16px;">
                        💰 2. USD/EUR Rate & Tax Benchmark
                    </h3>
                    <p style="font-size:12.5px;color:var(--text-secondary);margin-bottom:12px;">
                        Calculate annual earnings, Indian export incentives & net in-hand:
                    </p>
                    <div style="display:flex;align-items:center;gap:12px;margin-bottom:12px;">
                        <label style="font-size:13px;font-weight:600;color:var(--text-primary);">Hourly Rate (USD):</label>
                        <input id="calc-usd-input" type="number" value="75" min="40" max="150" step="5" oninput="recalcRate(this.value)" style="width:90px;padding:6px 10px;border-radius:6px;border:1px solid var(--border-color);background:var(--bg-secondary);color:var(--text-primary);font-weight:bold;font-size:14px;">
                    </div>
                    <div id="rate-metrics-box" style="background:rgba(0,0,0,0.3);padding:12px;border-radius:8px;font-size:12.5px;line-height:1.7;color:var(--text-secondary);border:1px solid var(--border-color);">
                        • Annual USD: <strong id="m-usd" style="color:#38bdf8;">50,000 / yr</strong><br>
                        • Gross INR: <strong id="m-inr" style="color:#34d399;">₹130.50 Lakhs / yr</strong> (₹10.88L/mo)<br>
                        • GST Rate: <strong style="color:#a7f3d0;">0% (Export of Services with LUT)</strong><br>
                        • Sec 44ADA Taxable: <strong id="m-taxable" style="color:#fcd34d;">₹65.25 Lakhs (50% Tax Relief)</strong><br>
                        • Approx Net In-Hand: <strong id="m-net" style="color:#4ade80;">₹113.8 Lakhs / yr</strong>
                    </div>
                </div>

            </div>

            <!-- Interactive Cold Outreach Generator -->
            <div class="portal-info" style="margin-bottom:24px;">
                <h3 style="color:var(--accent-blue);display:flex;align-items:center;gap:8px;font-size:16px;margin-bottom:14px;">
                    🎯 3. High-Converting Recruiter Cold Pitch Generator
                </h3>
                <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(220px, 1fr));gap:12px;margin-bottom:14px;">
                    <div>
                        <label style="font-size:11px;color:var(--text-secondary);display:block;margin-bottom:4px;">Target Company</label>
                        <input id="pitch-company" type="text" value="Fintech Corp" class="search-input" style="width:100%;box-sizing:border-box;">
                    </div>
                    <div>
                        <label style="font-size:11px;color:var(--text-secondary);display:block;margin-bottom:4px;">Role Title</label>
                        <input id="pitch-role" type="text" value="Senior Data Engineer" class="search-input" style="width:100%;box-sizing:border-box;">
                    </div>
                    <div>
                        <label style="font-size:11px;color:var(--text-secondary);display:block;margin-bottom:4px;">Recruiter / Lead Name</label>
                        <input id="pitch-name" type="text" value="Alex" class="search-input" style="width:100%;box-sizing:border-box;">
                    </div>
                    <div>
                        <label style="font-size:11px;color:var(--text-secondary);display:block;margin-bottom:4px;">Core Tech Focus</label>
                        <input id="pitch-tech" type="text" value="Databricks & dbt" class="search-input" style="width:100%;box-sizing:border-box;">
                    </div>
                </div>
                <button onclick="generatePitchUI()" class="apply-btn" style="padding:10px 20px;font-size:13px;margin-bottom:16px;">
                    ⚡ Generate 200-Char Note & Value DMs
                </button>

                <div id="pitch-results-box" style="display:grid;grid-template-columns:repeat(auto-fit, minmax(320px, 1fr));gap:16px;">
                    <!-- Note box -->
                    <div style="background:rgba(0,0,0,0.3);padding:14px;border-radius:10px;border:1px solid var(--border-color);">
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                            <span style="font-size:12px;font-weight:700;color:var(--accent-cyan);">📌 200-Char Invite Note</span>
                            <span id="pitch-char-badge" style="font-size:10px;padding:2px 6px;border-radius:4px;background:rgba(52,211,153,0.2);color:#34d399;">172/200</span>
                        </div>
                        <p id="pitch-note-text" style="font-size:12px;color:var(--text-primary);line-height:1.5;background:var(--bg-secondary);padding:10px;border-radius:6px;">
                            Saw your search for a Senior Data Engineer at Fintech Corp. Cut query latency by 30% migrating Qlik to Databricks & dbt for a UK bank. Would love to connect and follow along.
                        </p>
                        <button onclick="copyContent('pitch-note-text')" class="apply-btn" style="padding:4px 10px;font-size:11px;margin-top:8px;background:var(--border-color);">
                            📋 Copy Note
                        </button>
                    </div>

                    <!-- DM box -->
                    <div style="background:rgba(0,0,0,0.3);padding:14px;border-radius:10px;border:1px solid var(--border-color);">
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                            <span style="font-size:12px;font-weight:700;color:var(--accent-green);">💬 First Value-First DM (Post-Accept)</span>
                        </div>
                        <div id="pitch-dm-text" style="font-size:11.5px;color:var(--text-primary);line-height:1.5;background:var(--bg-secondary);padding:10px;border-radius:6px;max-height:130px;overflow-y:auto;white-space:pre-wrap;">Hi Alex,

Thanks for connecting! Noticed Fintech Corp is scaling its Databricks & dbt & data platform stack.

When teams scale modern data pipelines, legacy SQL conversion and data validation usually burn 25-30% of engineering bandwidth. On my recent engagement for a Tier-1 UK banking client, we migrated 100+ legacy models to Databricks & dbt and dbt Core, cutting query latency by 30% and using automated AI reconciliation agents to prevent schema drift.

I partner with global teams via direct B2B contracting (USD/EUR, seamless via Wise or Deel with zero tax/visa friction on your side) and maintain 4-5 hours daily overlap with US Eastern (or full UK/CET).

If you are looking for senior hands to accelerate your data pipeline deliverables, happy to send over our migration architecture breakdown. Worth a quick look?

Best,
Pradeep Thallapelly</div>
                        <button onclick="copyContent('pitch-dm-text')" class="apply-btn" style="padding:4px 10px;font-size:11px;margin-top:8px;background:var(--border-color);">
                            📋 Copy First DM
                        </button>
                    </div>
                </div>
            </div>

            <!-- Installed Agent Skills Cheatsheet -->
            <div class="portal-info">
                <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:12px;">
                    <h3 style="color:var(--accent-purple);font-size:16px;">
                        🤖 4. Installed Claude & Antigravity Agent Skills (14 Modular Tools)
                    </h3>
                    <a href="/api/linkedin/download-carousel" class="apply-btn" style="background:#10b981;font-size:11.5px;padding:6px 12px;">
                        📥 Download Qlik-to-Databricks PDF Carousel
                    </a>
                </div>
                <p style="font-size:12.5px;color:var(--text-secondary);margin-bottom:14px;">
                    Run these commands anytime in <strong>Claude Code CLI</strong> or in this IDE chat:
                </p>
                <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(260px, 1fr));gap:12px;font-size:12px;">
                    <div style="background:rgba(0,0,0,0.25);padding:10px;border-radius:8px;border:1px solid var(--border-color);">
                        <strong style="color:#38bdf8;">/li-post [idea]</strong><br>
                        <span style="color:var(--text-secondary);">Writes posts using 21 proven hook formulas + humanizes before showing.</span>
                    </div>
                    <div style="background:rgba(0,0,0,0.25);padding:10px;border-radius:8px;border:1px solid var(--border-color);">
                        <strong style="color:#34d399;">/li-remote-hunt</strong><br>
                        <span style="color:var(--text-secondary);">Generates Google X-Ray & Boolean queries for USD/EUR remote contracts.</span>
                    </div>
                    <div style="background:rgba(0,0,0,0.25);padding:10px;border-radius:8px;border:1px solid var(--border-color);">
                        <strong style="color:#f472b6;">/li-recruiter-pitch</strong><br>
                        <span style="color:var(--text-secondary);">Generates 200-char notes, first value DMs, and 2-step follow-ups.</span>
                    </div>
                    <div style="background:rgba(0,0,0,0.25);padding:10px;border-radius:8px;border:1px solid var(--border-color);">
                        <strong style="color:#fbbf24;">/li-human</strong><br>
                        <span style="color:var(--text-secondary);">5-check detection panel (Burstiness, Specificity, Slop Density, Fingerprint, Voice).</span>
                    </div>
                    <div style="background:rgba(0,0,0,0.25);padding:10px;border-radius:8px;border:1px solid var(--border-color);">
                        <strong style="color:#a78bfa;">/li-carousel-builder</strong><br>
                        <span style="color:var(--text-secondary);">Generates 1080x1080 dark-mode PDF document slides for high LinkedIn dwell time.</span>
                    </div>
                    <div style="background:rgba(0,0,0,0.25);padding:10px;border-radius:8px;border:1px solid var(--border-color);">
                        <strong style="color:#38bdf8;">/li-rate-negotiator</strong><br>
                        <span style="color:var(--text-secondary);">Converts hourly USD/EUR to INR, applies Section 44ADA, and handles recruiter lowballs.</span>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        function recalcRate(usd) {{
            usd = parseFloat(usd) || 75;
            const annual_usd = usd * 2000;
            const annual_inr_lakhs = (annual_usd * 87.0) / 100000;
            const monthly_inr_lakhs = annual_inr_lakhs / 12;
            const taxable_lakhs = annual_inr_lakhs * 0.5;
            const approx_tax_lakhs = (taxable_lakhs - 15) * 0.3 + 1.5;
            const net_in_hand = annual_inr_lakhs - (approx_tax_lakhs > 0 ? approx_tax_lakhs : 0);

            document.getElementById('m-usd').innerText = '$' + annual_usd.toLocaleString() + ' / yr';
            document.getElementById('m-inr').innerText = '₹' + annual_inr_lakhs.toFixed(2) + ' Lakhs / yr (₹' + monthly_inr_lakhs.toFixed(2) + 'L/mo)';
            document.getElementById('m-taxable').innerText = '₹' + taxable_lakhs.toFixed(2) + ' Lakhs (50% Tax Relief)';
            document.getElementById('m-net').innerText = '₹' + net_in_hand.toFixed(2) + ' Lakhs / yr';
        }}

        function generatePitchUI() {{
            const company = document.getElementById('pitch-company').value || 'Target Company';
            const role = document.getElementById('pitch-role').value || 'Senior Data Engineer';
            const name = document.getElementById('pitch-name').value || 'Hiring Manager';
            const tech = document.getElementById('pitch-tech').value || 'Databricks & dbt';

            const note = 'Saw your search for a ' + role + ' at ' + company + '. Cut query latency by 30% migrating Qlik to ' + tech + ' for a UK bank. Would love to connect and follow along.';
            document.getElementById('pitch-note-text').innerText = note;
            document.getElementById('pitch-char-badge').innerText = note.length + '/200';

            const dmLines = [
                'Hi ' + name + ',',
                '',
                'Thanks for connecting! Noticed ' + company + ' is scaling its ' + tech + ' & data platform stack.',
                '',
                'When teams scale modern data pipelines, legacy SQL conversion and data validation usually burn 25-30% of engineering bandwidth. On my recent engagement for a Tier-1 UK banking client, we migrated 100+ legacy models to ' + tech + ' and dbt Core, cutting query latency by 30% and using automated AI reconciliation agents to prevent schema drift.',
                '',
                'I partner with global teams via direct B2B contracting (USD/EUR, seamless via Wise or Deel with zero tax/visa friction on your side) and maintain 4-5 hours daily overlap with US Eastern (or full UK/CET).',
                '',
                'If you are looking for senior hands to accelerate your data pipeline deliverables, happy to send over our migration architecture breakdown. Worth a quick look?',
                '',
                'Best,',
                'Pradeep Thallapelly'
            ];
            document.getElementById('pitch-dm-text').innerText = dmLines.join(String.fromCharCode(10));
            showToast('⚡ Note and DM generated successfully!');
        }}

        function copyContent(elemId) {{
            const el = document.getElementById(elemId);
            if (!el) return;
            const text = el.innerText || el.value || '';
            if (navigator.clipboard && navigator.clipboard.writeText) {{
                navigator.clipboard.writeText(text).then(() => {{
                    showToast('📋 Copied to clipboard!');
                }}).catch(() => {{
                    fallbackCopy(text);
                }});
            }} else {{
                fallbackCopy(text);
            }}
        }}

        function fallbackCopy(text) {{
            const ta = document.createElement('textarea');
            ta.value = text;
            ta.style.position = 'fixed';
            ta.style.opacity = '0';
            document.body.appendChild(ta);
            ta.select();
            document.execCommand('copy');
            document.body.removeChild(ta);
            showToast('📋 Copied to clipboard!');
        }}

        function showToast(msg, isError = false) {{
            let toast = document.getElementById('app-toast');
            if (!toast) {{
                toast = document.createElement('div');
                toast.id = 'app-toast';
                toast.style.cssText = 'position:fixed;bottom:24px;right:24px;background:#1e293b;color:#f8fafc;padding:12px 20px;border-radius:10px;border:1px solid #38bdf8;box-shadow:0 8px 30px rgba(0,0,0,0.5);font-size:13px;font-weight:600;z-index:99999;transition:all 0.3s ease;display:flex;align-items:center;gap:10px;';
                document.body.appendChild(toast);
            }}
            toast.style.borderColor = isError ? '#ef4444' : '#38bdf8';
            toast.innerText = msg;
            toast.style.opacity = '1';
            toast.style.transform = 'translateY(0)';
            setTimeout(() => {{
                toast.style.opacity = '0';
                toast.style.transform = 'translateY(10px)';
            }}, 3500);
        }}

        async function triggerAutopilotNow() {{
            showToast('🚀 Launching Daily Autopilot in background...');
            try {{
                const res = await fetch('/api/trigger-autopilot');
                const data = await res.json();
                showToast('🚀 ' + data.status + ': ' + data.message);
            }} catch(e) {{
                showToast('❌ Autopilot trigger failed: ' + e, true);
            }}
        }}

        async function triggerNetworkerNow() {{
            showToast('🤝 Launching LinkedIn Networker in background...');
            try {{
                const res = await fetch('/api/trigger-networker');
                const data = await res.json();
                showToast('🤝 ' + data.status + ': ' + data.message);
            }} catch(e) {{
                showToast('❌ Networker trigger failed: ' + e, true);
            }}
        }}

        function showTab(name, btn) {{
            document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            const target = document.getElementById('tab-' + name);
            if (target) target.classList.add('active');
            if (btn) {{
                btn.classList.add('active');
            }} else if (window.event && window.event.target) {{
                const el = window.event.target.closest('.tab') || window.event.target;
                el.classList.add('active');
            }}
        }}

        let scanPollTimer = null;

        async function triggerScan() {{
            const btn = document.getElementById('scan-btn');
            btn.innerText = '⏳ Initializing...';
            btn.style.opacity = '0.7';
            btn.disabled = true;

            const banner = document.getElementById('scan-banner');
            const bannerText = document.getElementById('scan-banner-text');
            banner.style.display = 'flex';
            banner.style.background = 'rgba(56, 189, 248, 0.12)';
            banner.style.borderColor = 'rgba(56, 189, 248, 0.4)';
            bannerText.innerText = '🚀 Global scan starting across 149 portals...';

            try {{
                const res = await fetch('/api/trigger-scan');
                const data = await res.json();
                if (data.status === 'already_running') {{
                    showToast('⚠️ ' + data.message);
                }} else {{
                    showToast('🔍 Scan active! Evaluating portals & matching remote roles...');
                }}
                startScanPolling();
            }} catch(e) {{
                showToast('❌ Error starting scan: ' + e, true);
                resetScanButton();
            }}
        }}

        function startScanPolling() {{
            if (scanPollTimer) clearInterval(scanPollTimer);
            scanPollTimer = setInterval(async () => {{
                try {{
                    const res = await fetch('/api/scan-status');
                    const state = await res.json();
                    const banner = document.getElementById('scan-banner');
                    const bannerText = document.getElementById('scan-banner-text');
                    const btn = document.getElementById('scan-btn');

                    if (state.is_running) {{
                        banner.style.display = 'flex';
                        bannerText.innerText = '🔄 ' + state.phase + (state.started_at ? ' (Started ' + state.started_at + ')' : '');
                        btn.innerText = '⏳ Scanning...';
                        btn.disabled = true;
                    }} else if (state.status === 'completed') {{
                        clearInterval(scanPollTimer);
                        banner.style.background = 'rgba(52, 211, 153, 0.15)';
                        banner.style.borderColor = 'rgba(52, 211, 153, 0.4)';
                        bannerText.innerText = '✅ Scan Complete at ' + (state.completed_at || '') + '! Scanned: ' + state.scanned + ' | Matched: ' + state.matched + '. Refreshing jobs...';
                        resetScanButton();
                        showToast('🎉 Scan complete! Reloading new jobs...');
                        setTimeout(() => {{
                            window.location.reload();
                        }}, 2000);
                    }} else if (state.status === 'error') {{
                        clearInterval(scanPollTimer);
                        banner.style.background = 'rgba(239, 68, 68, 0.15)';
                        banner.style.borderColor = 'rgba(239, 68, 68, 0.4)';
                        bannerText.innerText = '❌ Scan error: ' + state.error;
                        resetScanButton();
                        showToast('❌ Scan failed: ' + state.error, true);
                    }} else {{
                        clearInterval(scanPollTimer);
                        resetScanButton();
                    }}
                }} catch(err) {{
                    console.error('Scan poll error', err);
                }}
            }}, 2000);
        }}

        function resetScanButton() {{
            const btn = document.getElementById('scan-btn');
            if (btn) {{
                btn.innerText = '🔍 Run Scan Now';
                btn.style.opacity = '1';
                btn.disabled = false;
            }}
        }}

        function filterJobs() {{
            const search = document.getElementById('search').value.toLowerCase();
            const scoreFilter = document.getElementById('score-filter').value;
            const statusFilter = document.getElementById('status-filter').value;
            const dateFilter = document.getElementById('date-filter') ? document.getElementById('date-filter').value : 'all';

            document.querySelectorAll('.job-row').forEach(row => {{
                const text = row.textContent.toLowerCase();
                const score = parseInt(row.dataset.score) || 0;
                const status = row.dataset.status || '';
                const days = parseInt(row.dataset.days) || 0;

                let show = text.includes(search);
                if (scoreFilter !== 'all') show = show && score >= parseInt(scoreFilter);
                if (statusFilter !== 'all') show = show && status === statusFilter;
                if (dateFilter !== 'all') show = show && days <= parseInt(dateFilter);

                row.style.display = show ? '' : 'none';
            }});
        }}    </script>
</body>
</html>"""
    return html

@app.get("/api/stats")
async def api_stats():
    return get_stats()

@app.get("/api/jobs")
async def api_jobs(limit: int = 100):
    return get_all_applications(limit=limit)

@app.get("/api/scans")
async def api_scans():
    return get_scan_history()

@app.get("/api/portals")
async def api_portals():
    return get_portal_stats()

@app.post("/api/status/{job_id}")
async def api_update_status(job_id: str, request: Request):
    data = await request.json()
    update_status(job_id, data.get("status", "Applied"), data.get("notes", ""))
    return {"ok": True}

@app.get("/api/trigger-autopilot")
async def api_trigger_autopilot():
    """Triggers the full daily autopilot (scout, apply >=65%, cold email HRs, send Outlook digest)."""
    import threading
    def _run():
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
        from engine.daily_autopilot import run_daily_autopilot
        run_daily_autopilot(easy_apply_limit=5, dry_run=False)
    t = threading.Thread(target=_run, daemon=True)
    t.start()
    return {"status": "Autopilot Started", "message": "Scouting >=65% match roles, auto-applying, emailing HRs, and sending digest to Outlook!"}

@app.get("/api/trigger-networker")
async def api_trigger_networker():
    """Triggers the LinkedIn Decision-Maker Networker agent."""
    import threading
    def _run():
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
        from engine.linkedin_networker import run_networker
        run_networker(daily_limit=10, headless=True, dry_run=False)
    t = threading.Thread(target=_run, daemon=True)
    t.start()
    return {"status": "Networker Started", "message": "Sourcing and connecting to Decision-Makers on LinkedIn (safe limit: 10)."}

@app.get("/api/linkedin/download-carousel")
async def download_carousel():
    from fastapi.responses import FileResponse
    pdf_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "qlik_to_databricks_carousel.pdf")
    if os.path.exists(pdf_path):
        return FileResponse(pdf_path, media_type="application/pdf", filename="Qlik_to_Databricks_Migration_Carousel.pdf")
    return {"error": "Carousel PDF not found."}

@app.get("/api/scan-status")
async def api_scan_status():
    global SCAN_STATE
    return SCAN_STATE

@app.get("/api/trigger-scan")
async def api_trigger_scan():
    """Trigger a manual scan with real-time state tracking."""
    global SCAN_STATE
    if SCAN_STATE["is_running"]:
        return {
            "status": "already_running",
            "message": "Scan already in progress! Please wait for completion.",
            "phase": SCAN_STATE["phase"]
        }

    SCAN_STATE["is_running"] = True
    SCAN_STATE["status"] = "running"
    SCAN_STATE["phase"] = "Initializing global portal scan..."
    SCAN_STATE["scanned"] = 0
    SCAN_STATE["matched"] = 0
    SCAN_STATE["saved"] = 0
    SCAN_STATE["error"] = None
    SCAN_STATE["started_at"] = datetime.now().strftime("%H:%M:%S")

    import threading
    def _scan():
        global SCAN_STATE
        try:
            import sys
            sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
            SCAN_STATE["phase"] = "Scraping 149 portals in parallel..."
            from main import run_scan
            res = run_scan()
            SCAN_STATE["status"] = "completed"
            SCAN_STATE["phase"] = "Scan Complete"
            SCAN_STATE["completed_at"] = datetime.now().strftime("%H:%M:%S")
            if isinstance(res, dict):
                SCAN_STATE["matched"] = res.get("matched", 0)
                SCAN_STATE["scanned"] = res.get("total_scanned", 0)
                SCAN_STATE["saved"] = res.get("saved", 0)
        except Exception as e:
            logger.error(f"Scan failed: {e}", exc_info=True)
            SCAN_STATE["status"] = "error"
            SCAN_STATE["phase"] = f"Error: {e}"
            SCAN_STATE["error"] = str(e)
        finally:
            SCAN_STATE["is_running"] = False

    thread = threading.Thread(target=_scan, daemon=True)
    thread.start()
    return {"status": "started", "message": "Global scan started across 149 portals."}

@app.get("/api/tailored/{job_id}", response_class=HTMLResponse)
async def view_tailored_job(job_id: str):
    apps_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "applications")
    target_dir = None
    if os.path.exists(apps_dir):
        for d in os.listdir(apps_dir):
            if (job_id and job_id[:8] in d) or job_id == d:
                target_dir = os.path.join(apps_dir, d)
                break
    
    resume_content = "No tailored resume found for this job yet."
    cover_content = "No tailored cover letter found."
    company_name = "Application"
    if target_dir:
        company_name = os.path.basename(target_dir).split("_")[0]
        res_path = os.path.join(target_dir, "Tailored_Resume.md")
        if os.path.exists(res_path):
            with open(res_path, "r", encoding="utf-8") as f:
                resume_content = f.read()
        cov_path = os.path.join(target_dir, "Cover_Letter.md")
        if os.path.exists(cov_path):
            with open(cov_path, "r", encoding="utf-8") as f:
                cover_content = f.read()
                
    import markdown
    try:
        resume_html = markdown.markdown(resume_content, extensions=['tables', 'fenced_code'])
        cover_html = markdown.markdown(cover_content, extensions=['tables', 'fenced_code'])
    except Exception:
        resume_html = f"<pre>{resume_content}</pre>"
        cover_html = f"<pre>{cover_content}</pre>"
        
    html = f"""<!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{company_name} — Tailored Application Package</title>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
        <style>
            body {{ font-family: 'Inter', -apple-system, sans-serif; background: #0a0e1a; color: #f1f5f9; padding: 40px 20px; max-width: 900px; margin: 0 auto; line-height: 1.6; }}
            .top-bar {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }}
            .btn {{ background: #2563eb; color: white; text-decoration: none; padding: 8px 16px; border-radius: 8px; font-size: 13px; font-weight: 600; display: inline-block; }}
            .card {{ background: #1a1f35; border: 1px solid #2d3555; border-radius: 12px; padding: 28px; margin-bottom: 24px; box-shadow: 0 4px 20px rgba(0,0,0,0.3); }}
            h1, h2, h3 {{ color: #38bdf8; margin-top: 0; }}
            hr {{ border: none; border-top: 1px solid #2d3555; margin: 20px 0; }}
            ul {{ padding-left: 20px; }}
            li {{ margin-bottom: 6px; }}
            pre, code {{ background: #0f172a; padding: 2px 6px; border-radius: 4px; color: #38bdf8; }}
        </style>
    </head>
    <body>
        <div class="top-bar">
            <a href="/" class="btn">&larr; Back to Dashboard</a>
            <span style="color: #94a3b8; font-size: 13px;">Target: {company_name}</span>
        </div>
        <div class="card">
            <h2>📄 Tailored ATS Resume</h2>
            <hr>
            <div>{resume_html}</div>
        </div>
        <div class="card">
            <h2 style="color:#a78bfa;">✉️ Tailored Cover Letter</h2>
            <hr>
            <div>{cover_html}</div>
        </div>
    </body>
    </html>"""
    return html


@app.get("/bi", response_class=HTMLResponse)
async def powerbi_dashboard():
    """Interactive Executive Power BI Replica Dashboard (100% Free, Local, No Fabric Account Required)."""
    import pandas as pd
    import json
    
    candidates = [
        '/home/upc/every_thing_claude/powerbi_data',
        '/home/upc/pradeep-workspace/powerbi_data',
        os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), 'powerbi_data')
    ]
    pbi_dir = next((c for c in candidates if os.path.isdir(c)), candidates[0])
    
    # Load data
    apps_csv = os.path.join(pbi_dir, "Fact_Applications.csv")
    emails_csv = os.path.join(pbi_dir, "Fact_ColdEmails.csv")
    contacts_csv = os.path.join(pbi_dir, "Dim_Contacts.csv")
    
    df_apps = pd.read_csv(apps_csv) if os.path.exists(apps_csv) else pd.DataFrame()
    df_emails = pd.read_csv(emails_csv) if os.path.exists(emails_csv) else pd.DataFrame()
    df_contacts = pd.read_csv(contacts_csv) if os.path.exists(contacts_csv) else pd.DataFrame()
    
    # Metrics
    total_jobs = len(df_apps)
    applied_count = len(df_apps[df_apps.get("Application_Status", "") == "Applied"]) if not df_apps.empty else 0
    queued_count = len(df_apps[df_apps.get("Application_Status", "") == "Queued_Manual"]) if not df_apps.empty else 0
    cold_emails_sent = len(df_emails)
    verified_contacts = len(df_contacts)
    avg_score = round(df_apps["Match_Score"].mean(), 1) if not df_apps.empty and "Match_Score" in df_apps.columns else 0
    
    # Platform counts
    platform_counts = df_apps["Platform"].value_counts().to_dict() if not df_apps.empty and "Platform" in df_apps.columns else {}
    
    # Score bands
    score_bands = df_apps["Match_Score_Band"].value_counts().to_dict() if not df_apps.empty and "Match_Score_Band" in df_apps.columns else {}
    
    # Daily email trends
    email_trends = df_emails["Sent_Date"].value_counts().sort_index().to_dict() if not df_emails.empty and "Sent_Date" in df_emails.columns else {}
    
    # Contacts table rows
    contact_rows = ""
    if not df_contacts.empty:
        for idx, row in df_contacts.head(30).iterrows():
            comp = row.get("Company_Name", "N/A")
            email = row.get("Contact_Email", "N/A")
            title = row.get("Contact_Title", "Recruiter / Hiring Team")
            domain = row.get("Domain", "")
            contact_rows += f"""
            <tr>
                <td style="font-weight:600;color:#f8fafc;">{comp}</td>
                <td><span style="background:rgba(56,189,248,0.15);color:#38bdf8;padding:3px 8px;border-radius:4px;font-size:12px;">{title}</span></td>
                <td><a href="mailto:{email}" style="color:#a78bfa;text-decoration:none;font-weight:500;">{email}</a></td>
                <td style="color:#94a3b8;font-size:13px;">{domain}</td>
            </tr>
            """

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Power BI Executive Dashboard — Global Career AI Engine</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {{
            --bg-base: #090d16;
            --bg-card: rgba(17, 24, 39, 0.75);
            --border: rgba(255, 255, 255, 0.08);
            --text-main: #f8fafc;
            --text-sub: #94a3b8;
            --accent-cyan: #38bdf8;
            --accent-purple: #a855f7;
            --accent-green: #34d399;
            --accent-amber: #fbbf24;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            background: var(--bg-base);
            color: var(--text-main);
            font-family: 'Plus Jakarta Sans', sans-serif;
            padding: 30px;
            min-height: 100vh;
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-bottom: 24px;
            border-bottom: 1px solid var(--border);
            margin-bottom: 30px;
        }}
        .header-title h1 {{
            font-size: 26px;
            font-weight: 800;
            background: linear-gradient(135deg, #38bdf8 0%, #a855f7 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .header-title p {{
            color: var(--text-sub);
            font-size: 14px;
            margin-top: 4px;
        }}
        .badge-live {{
            background: rgba(52, 211, 153, 0.15);
            border: 1px solid rgba(52, 211, 153, 0.4);
            color: #34d399;
            font-size: 12px;
            font-weight: 600;
            padding: 6px 14px;
            border-radius: 9999px;
            display: flex;
            align-items: center;
            gap: 6px;
        }}
        .badge-live::before {{
            content: '';
            width: 8px;
            height: 8px;
            background: #34d399;
            border-radius: 50%;
            box-shadow: 0 0 10px #34d399;
        }}
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 18px;
            margin-bottom: 30px;
        }}
        .kpi-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            backdrop-filter: blur(12px);
            border-radius: 14px;
            padding: 20px;
            transition: transform 0.2s, border-color 0.2s;
        }}
        .kpi-card:hover {{
            transform: translateY(-2px);
            border-color: rgba(56, 189, 248, 0.3);
        }}
        .kpi-label {{
            font-size: 13px;
            color: var(--text-sub);
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .kpi-val {{
            font-size: 32px;
            font-weight: 800;
            margin-top: 8px;
            color: var(--text-main);
        }}
        .charts-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(440px, 1fr));
            gap: 22px;
            margin-bottom: 30px;
        }}
        .chart-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 22px;
        }}
        .chart-header {{
            font-size: 16px;
            font-weight: 700;
            color: var(--text-main);
            margin-bottom: 18px;
            display: flex;
            justify-content: space-between;
        }}
        .data-table-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 24px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
            margin-top: 14px;
        }}
        th {{
            text-align: left;
            padding: 12px 14px;
            color: var(--text-sub);
            font-weight: 600;
            border-bottom: 1px solid var(--border);
            text-transform: uppercase;
            font-size: 12px;
            letter-spacing: 0.5px;
        }}
        td {{
            padding: 12px 14px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.04);
        }}
        tr:hover td {{
            background: rgba(255, 255, 255, 0.02);
        }}
        .btn {{
            background: linear-gradient(135deg, #0284c7 0%, #7c3aed 100%);
            color: #fff;
            padding: 8px 16px;
            border-radius: 8px;
            text-decoration: none;
            font-weight: 600;
            font-size: 13px;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <div class="header-title">
            <h1>Career Intelligence & Executive BI Dashboard</h1>
            <p>Candidate: <b>Pradeep Thallapelly</b> | Senior BI Developer & Data Engineer (6.4+ YoE)</p>
        </div>
        <div style="display:flex; gap:12px; align-items:center;">
            <div class="badge-live">Live Analytics</div>
            <a href="/" class="btn" style="background:#1e293b;border:1px solid rgba(255,255,255,0.1);">Back to Job Feed 📋</a>
            <a href="/api/trigger-scan" class="btn">Trigger Scan 🚀</a>
        </div>
    </div>

    <!-- KPI Cards -->
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">Total Jobs Evaluated</div>
            <div class="kpi-val" style="color:#38bdf8;">{total_jobs}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Direct Applications Submitted</div>
            <div class="kpi-val" style="color:#34d399;">{applied_count}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Web Portals Queued</div>
            <div class="kpi-val" style="color:#fbbf24;">{queued_count}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Cold Emails Dispatched</div>
            <div class="kpi-val" style="color:#a855f7;">{cold_emails_sent}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Verified HR Leads</div>
            <div class="kpi-val" style="color:#f43f5e;">{verified_contacts}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">Average Match Score</div>
            <div class="kpi-val">{avg_score}%</div>
        </div>
    </div>

    <!-- Charts Section -->
    <div class="charts-grid">
        <div class="chart-card">
            <div class="chart-header">
                <span>Outreach & Email Timeline</span>
                <span style="font-size:12px;color:var(--text-sub);">Dispatched Volume</span>
            </div>
            <canvas id="emailTrendChart" height="200"></canvas>
        </div>
        <div class="chart-card">
            <div class="chart-header">
                <span>Match Score Distribution</span>
                <span style="font-size:12px;color:var(--text-sub);">Candidate Alignment</span>
            </div>
            <canvas id="scoreDistChart" height="200"></canvas>
        </div>
        <div class="chart-card">
            <div class="chart-header">
                <span>Application Sourcing Funnel</span>
                <span style="font-size:12px;color:var(--text-sub);">Stages</span>
            </div>
            <canvas id="funnelChart" height="200"></canvas>
        </div>
        <div class="chart-card">
            <div class="chart-header">
                <span>Platform Distribution</span>
                <span style="font-size:12px;color:var(--text-sub);">Channel Share</span>
            </div>
            <canvas id="platformChart" height="200"></canvas>
        </div>
    </div>

    <!-- Recruiter Directory Table -->
    <div class="data-table-card">
        <div class="chart-header">
            <span>Verified Recruiter & Talent Acquisition Directory</span>
            <span style="font-size:13px;color:var(--text-sub);">{verified_contacts} Verified Contacts</span>
        </div>
        <table>
            <thead>
                <tr>
                    <th>Company</th>
                    <th>Role / Contact Title</th>
                    <th>Verified Direct Email</th>
                    <th>Domain</th>
                </tr>
            </thead>
            <tbody>
                {contact_rows}
            </tbody>
        </table>
    </div>

    <script>
        const chartColors = {{
            cyan: '#38bdf8',
            purple: '#a855f7',
            green: '#34d399',
            amber: '#fbbf24',
            pink: '#f43f5e',
            grid: 'rgba(255, 255, 255, 0.05)'
        }};

        // 1. Email Trend
        new Chart(document.getElementById('emailTrendChart'), {{
            type: 'line',
            data: {{
                labels: {json.dumps(list(email_trends.keys()))},
                datasets: [{{
                    label: 'Cold Emails Sent',
                    data: {json.dumps(list(email_trends.values()))},
                    borderColor: chartColors.purple,
                    backgroundColor: 'rgba(168, 85, 247, 0.15)',
                    fill: true,
                    tension: 0.35,
                    borderWidth: 3,
                    pointBackgroundColor: chartColors.purple
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{ legend: {{ display: false }} }},
                scales: {{
                    x: {{ grid: {{ color: chartColors.grid }}, ticks: {{ color: '#94a3b8' }} }},
                    y: {{ grid: {{ color: chartColors.grid }}, ticks: {{ color: '#94a3b8', stepSize: 5 }} }}
                }}
            }}
        }});

        // 2. Score Distribution
        new Chart(document.getElementById('scoreDistChart'), {{
            type: 'bar',
            data: {{
                labels: {json.dumps(list(score_bands.keys()))},
                datasets: [{{
                    data: {json.dumps(list(score_bands.values()))},
                    backgroundColor: [chartColors.green, chartColors.cyan, chartColors.amber, '#64748b'],
                    borderRadius: 6
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{ legend: {{ display: false }} }},
                scales: {{
                    x: {{ grid: {{ display: false }}, ticks: {{ color: '#94a3b8' }} }},
                    y: {{ grid: {{ color: chartColors.grid }}, ticks: {{ color: '#94a3b8' }} }}
                }}
            }}
        }});

        // 3. Funnel
        new Chart(document.getElementById('funnelChart'), {{
            type: 'bar',
            data: {{
                labels: ['Sourced', 'Shortlisted', 'Web Queued', 'Cold Dispatched', 'Applied'],
                datasets: [{{
                    data: [{total_jobs}, {len(df_apps[df_apps.get("Match_Score", 0) >= 40]) if not df_apps.empty else 0}, {queued_count}, {cold_emails_sent}, {applied_count}],
                    backgroundColor: [chartColors.cyan, chartColors.purple, chartColors.amber, chartColors.pink, chartColors.green],
                    borderRadius: 6
                }}]
            }},
            options: {{
                indexAxis: 'y',
                responsive: true,
                plugins: {{ legend: {{ display: false }} }},
                scales: {{
                    x: {{ grid: {{ color: chartColors.grid }}, ticks: {{ color: '#94a3b8' }} }},
                    y: {{ grid: {{ display: false }}, ticks: {{ color: '#94a3b8' }} }}
                }}
            }}
        }});

        // 4. Platform Donut
        new Chart(document.getElementById('platformChart'), {{
            type: 'doughnut',
            data: {{
                labels: {json.dumps(list(platform_counts.keys()))},
                datasets: [{{
                    data: {json.dumps(list(platform_counts.values()))},
                    backgroundColor: ['#0284c7', '#0d9488', '#6366f1'],
                    borderColor: '#090d16',
                    borderWidth: 2
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{
                    legend: {{ position: 'bottom', labels: {{ color: '#94a3b8', font: {{ family: 'Plus Jakarta Sans' }} }} }}
                }}
            }}
        }});
    </script>
</body>
</html>"""
    return html

def start_dashboard(host="0.0.0.0", port=None):
    """Start the dashboard server."""
    if port is None:
        port = int(os.environ.get("PORT", 8888))
    
    if port == 8888:
        import threading
        def _serve_8888():
            try:
                uvicorn.run(app, host=host, port=5070, log_level="warning")
            except Exception as e:
                logger.debug(f"Port 8888 listener: {e}")
        threading.Thread(target=_serve_8888, daemon=True).start()

    print(f"🌍 GlobalCareer Dashboard starting at http://localhost:{port}")
    uvicorn.run(app, host=host, port=port)

if __name__ == "__main__":
    start_dashboard()
