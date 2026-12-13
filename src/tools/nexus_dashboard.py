#!/usr/bin/env python3
"""
Nexus Central Management Web Dashboard
Runs a standalone high-performance HTTP dashboard on port 9090.
"""

import os
import sys
import json
import http.server
import socketserver
import urllib.parse
from datetime import datetime

sys.path.insert(0, "/home/upc/every_thing_claude")
from src.tools.nexus_core import (
    get_ecosystem_status,
    load_skills_catalog,
    search_skills,
    control_service,
    sync_all_community_plugins
)

PORT = 9090

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BharatAlpha Nexus | Central Workspace Control Hub</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-base: #080c14;
            --bg-card: rgba(17, 24, 39, 0.7);
            --bg-card-hover: rgba(31, 41, 55, 0.8);
            --border-glow: rgba(59, 130, 246, 0.2);
            --border-subtle: rgba(255, 255, 255, 0.08);
            --primary: #3b82f6;
            --accent: #06b6d4;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
            --text-main: #f3f4f6;
            --text-muted: #9ca3af;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            background-color: var(--bg-base);
            background-image: 
                radial-gradient(at 0% 0%, rgba(59, 130, 246, 0.08) 0px, transparent 50%),
                radial-gradient(at 100% 100%, rgba(6, 182, 212, 0.06) 0px, transparent 50%);
            color: var(--text-main);
            font-family: 'Inter', -apple-system, sans-serif;
            min-height: 100vh;
            padding: 24px;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
        }

        /* Header */
        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 20px 24px;
            background: var(--bg-card);
            border: 1px solid var(--border-glow);
            border-radius: 16px;
            backdrop-filter: blur(12px);
            margin-bottom: 24px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 14px;
        }

        .brand-icon {
            font-size: 28px;
            background: linear-gradient(135deg, #3b82f6, #06b6d4);
            padding: 10px;
            border-radius: 12px;
            box-shadow: 0 4px 16px rgba(59, 130, 246, 0.3);
        }

        .brand h1 {
            font-size: 22px;
            font-weight: 700;
            letter-spacing: -0.5px;
        }

        .brand p {
            font-size: 13px;
            color: var(--text-muted);
        }

        .quick-actions {
            display: flex;
            gap: 12px;
        }

        .btn {
            background: rgba(255, 255, 255, 0.06);
            border: 1px solid var(--border-subtle);
            color: var(--text-main);
            padding: 8px 16px;
            border-radius: 8px;
            font-size: 13px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s ease;
            text-decoration: none;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }

        .btn:hover {
            background: rgba(255, 255, 255, 0.12);
            border-color: var(--primary);
            transform: translateY(-1px);
        }

        .btn-primary {
            background: linear-gradient(135deg, #2563eb, #0891b2);
            border: none;
        }

        .btn-primary:hover {
            background: linear-gradient(135deg, #1d4ed8, #0e7490);
        }

        /* Grid */
        .grid-2 {
            display: grid;
            grid-template-columns: 1.2fr 0.8fr;
            gap: 24px;
            margin-bottom: 24px;
        }

        @media (max-width: 1024px) {
            .grid-2 { grid-template-columns: 1fr; }
        }

        .card {
            background: var(--bg-card);
            border: 1px solid var(--border-subtle);
            border-radius: 16px;
            padding: 22px;
            backdrop-filter: blur(12px);
        }

        .card-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 18px;
        }

        .card-header h2 {
            font-size: 16px;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        /* Services List */
        .services-list {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 12px;
        }

        @media (max-width: 640px) {
            .services-list { grid-template-columns: 1fr; }
        }

        .service-item {
            background: rgba(0, 0, 0, 0.25);
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            padding: 14px;
            display: flex;
            flex-direction: column;
            gap: 8px;
            transition: border-color 0.2s;
        }

        .service-item:hover {
            border-color: rgba(59, 130, 246, 0.4);
        }

        .service-top {
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .service-name {
            font-weight: 600;
            font-size: 14px;
        }

        .badge {
            font-size: 11px;
            font-weight: 600;
            padding: 3px 8px;
            border-radius: 20px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .badge-active {
            background: rgba(16, 185, 129, 0.15);
            color: var(--success);
            border: 1px solid rgba(16, 185, 129, 0.3);
        }

        .badge-stopped {
            background: rgba(239, 68, 68, 0.15);
            color: var(--danger);
            border: 1px solid rgba(239, 68, 68, 0.3);
        }

        .service-desc {
            font-size: 12px;
            color: var(--text-muted);
            line-height: 1.4;
        }

        .service-actions {
            display: flex;
            gap: 8px;
            margin-top: 4px;
        }

        .btn-xs {
            font-size: 11px;
            padding: 4px 8px;
            border-radius: 6px;
        }

        /* Worktrees Table */
        .worktree-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }

        .worktree-table th, .worktree-table td {
            padding: 10px 12px;
            text-align: left;
            border-bottom: 1px solid var(--border-subtle);
        }

        .worktree-table th {
            color: var(--text-muted);
            font-size: 11px;
            text-transform: uppercase;
        }

        .tag-branch {
            font-family: 'JetBrains Mono', monospace;
            background: rgba(59, 130, 246, 0.15);
            color: var(--primary);
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 11px;
        }

        /* Skills Section */
        .skills-section {
            margin-top: 24px;
        }

        .skills-controls {
            display: flex;
            gap: 12px;
            margin-bottom: 16px;
            flex-wrap: wrap;
        }

        .search-box {
            flex: 1;
            min-width: 280px;
            background: rgba(0, 0, 0, 0.3);
            border: 1px solid var(--border-subtle);
            border-radius: 10px;
            padding: 10px 16px;
            color: var(--text-main);
            font-size: 14px;
            outline: none;
            transition: border-color 0.2s;
        }

        .search-box:focus {
            border-color: var(--primary);
            box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2);
        }

        .filter-pills {
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }

        .pill {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--border-subtle);
            padding: 8px 14px;
            border-radius: 20px;
            font-size: 12px;
            cursor: pointer;
            transition: all 0.2s;
            color: var(--text-muted);
        }

        .pill.active, .pill:hover {
            background: var(--primary);
            color: white;
            border-color: var(--primary);
        }

        .skills-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
            gap: 14px;
            max-height: 520px;
            overflow-y: auto;
            padding-right: 8px;
        }

        .skill-card {
            background: rgba(0, 0, 0, 0.25);
            border: 1px solid var(--border-subtle);
            border-radius: 12px;
            padding: 14px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            gap: 8px;
            transition: transform 0.15s, border-color 0.15s;
        }

        .skill-card:hover {
            transform: translateY(-2px);
            border-color: rgba(59, 130, 246, 0.4);
        }

        .skill-title {
            font-weight: 600;
            font-size: 14px;
            color: var(--text-main);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .skill-cat {
            font-size: 10px;
            padding: 2px 6px;
            border-radius: 4px;
            text-transform: uppercase;
            font-weight: 700;
        }

        .cat-core { background: rgba(239, 68, 68, 0.2); color: #f87171; }
        .cat-engineering { background: rgba(59, 130, 246, 0.2); color: #60a5fa; }
        .cat-design { background: rgba(168, 85, 247, 0.2); color: #c084fc; }
        .cat-research { background: rgba(6, 182, 212, 0.2); color: #22d3ee; }
        .cat-career { background: rgba(16, 185, 129, 0.2); color: #34d399; }
        .cat-matrimony { background: rgba(245, 158, 11, 0.2); color: #fbbf24; }
        .cat-media { background: rgba(236, 72, 153, 0.2); color: #f472b6; }
        .cat-agents { background: rgba(139, 92, 246, 0.2); color: #a78bfa; }
        .cat-general { background: rgba(156, 163, 175, 0.2); color: #9ca3af; }

        .skill-desc {
            font-size: 12px;
            color: var(--text-muted);
            line-height: 1.4;
        }

        .skill-meta {
            font-size: 11px;
            color: #6b7280;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-top: 1px solid rgba(255, 255, 255, 0.05);
            padding-top: 8px;
        }

        /* Toast */
        #toast {
            position: fixed;
            bottom: 24px;
            right: 24px;
            background: #1f2937;
            border: 1px solid var(--border-glow);
            padding: 12px 20px;
            border-radius: 8px;
            font-size: 13px;
            display: none;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.6);
            z-index: 1000;
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <header>
            <div class="brand">
                <div class="brand-icon">🌌</div>
                <div>
                    <h1>BharatAlpha Nexus</h1>
                    <p>Centralized AI Workspace, Autonomous Daemons & Skills Control Hub</p>
                </div>
            </div>
            <div class="quick-actions">
                <button class="btn" onclick="syncPlugins()">🔄 Sync 33 Plugins</button>
                <button class="btn btn-primary" onclick="refreshStatus()">⚡ Refresh Status</button>
            </div>
        </header>

        <!-- Grid -->
        <div class="grid-2">
            <!-- Services Card -->
            <div class="card">
                <div class="card-header">
                    <h2>📡 Core AI Services & Daemons</h2>
                    <span id="serviceCount" style="font-size: 12px; color: var(--text-muted);">Scanning...</span>
                </div>
                <div class="services-list" id="servicesList">
                    <!-- Loaded via JS -->
                </div>
            </div>

            <!-- Repositories & Worktrees Card -->
            <div class="card">
                <div class="card-header">
                    <h2>📁 Git Worktrees & Engines</h2>
                    <span style="font-size: 12px; color: var(--text-muted);">Isolated Sprint Trees</span>
                </div>
                <table class="worktree-table">
                    <thead>
                        <tr>
                            <th>Engine</th>
                            <th>Branch</th>
                            <th>Status</th>
                        </tr>
                    </thead>
                    <tbody id="worktreesList">
                        <!-- Loaded via JS -->
                    </tbody>
                </table>
            </div>
        </div>

        <!-- Central Skills Explorer -->
        <div class="card skills-section">
            <div class="card-header">
                <h2>🧠 Central Skills Explorer (<span id="skillsTotal">508</span> Skills Active)</h2>
                <span style="font-size: 12px; color: var(--text-muted);">Indexed from 33 Community Plugins</span>
            </div>

            <div class="skills-controls">
                <input type="text" class="search-box" id="skillSearch" placeholder="Search skills by keyword (e.g. tdd, react, osint, prompt, resume)..." oninput="filterSkills()">
                <div class="filter-pills" id="categoryPills">
                    <button class="pill active" onclick="setCategory('all')">All</button>
                    <button class="pill" onclick="setCategory('core')">Core</button>
                    <button class="pill" onclick="setCategory('engineering')">Engineering</button>
                    <button class="pill" onclick="setCategory('design')">Design</button>
                    <button class="pill" onclick="setCategory('research')">Research</button>
                    <button class="pill" onclick="setCategory('career')">Career</button>
                    <button class="pill" onclick="setCategory('matrimony')">Matrimony</button>
                    <button class="pill" onclick="setCategory('media')">Media</button>
                    <button class="pill" onclick="setCategory('agents')">Agents</button>
                </div>
            </div>

            <div class="skills-grid" id="skillsGrid">
                <!-- Loaded via JS -->
            </div>
        </div>
    </div>

    <div id="toast"></div>

    <script>
        let allSkills = [];
        let currentCategory = 'all';

        async function fetchStatus() {
            try {
                const res = await fetch('/api/status');
                const data = await res.json();
                renderServices(data.services);
                renderWorktrees(data.worktrees);
                document.getElementById('skillsTotal').innerText = data.skills_count;
            } catch (err) {
                console.error(err);
            }
        }

        async function fetchSkills() {
            try {
                const res = await fetch('/api/skills');
                allSkills = await res.json();
                filterSkills();
            } catch (err) {
                console.error(err);
            }
        }

        function renderServices(services) {
            const list = document.getElementById('servicesList');
            list.innerHTML = '';
            document.getElementById('serviceCount').innerText = `${services.filter(s => s.healthy).length}/${services.length} Active`;

            services.forEach(s => {
                const badge = s.healthy ? '<span class="badge badge-active">ACTIVE</span>' : '<span class="badge badge-stopped">STOPPED</span>';
                const port = s.port ? `:${s.port}` : '';
                const openBtn = s.url ? `<a href="${s.url}" target="_blank" class="btn btn-xs">Open</a>` : '';
                const restartBtn = s.unit ? `<button class="btn btn-xs" onclick="restartService('${s.id}')">Restart</button>` : '';

                list.innerHTML += `
                    <div class="service-item">
                        <div class="service-top">
                            <span class="service-name">${s.name} ${port ? '<small style="color:var(--accent)">' + port + '</small>' : ''}</span>
                            ${badge}
                        </div>
                        <div class="service-desc">${s.role}</div>
                        <div class="service-actions">
                            ${openBtn}
                            ${restartBtn}
                        </div>
                    </div>
                `;
            });
        }

        function renderWorktrees(worktrees) {
            const list = document.getElementById('worktreesList');
            list.innerHTML = '';
            worktrees.forEach(w => {
                const dirty = w.dirty_count > 0 ? `<span style="color:var(--warning)">⚡ ${w.dirty_count} dirty</span>` : `<span style="color:var(--success)">✓ Clean</span>`;
                list.innerHTML += `
                    <tr>
                        <td><strong>${w.name}</strong></td>
                        <td><span class="tag-branch">${w.branch || 'unknown'}</span></td>
                        <td>${dirty}</td>
                    </tr>
                `;
            });
        }

        function setCategory(cat) {
            currentCategory = cat;
            document.querySelectorAll('#categoryPills .pill').forEach(p => {
                p.classList.toggle('active', p.innerText.toLowerCase() === cat);
            });
            filterSkills();
        }

        function filterSkills() {
            const q = document.getElementById('skillSearch').value.toLowerCase().trim();
            const grid = document.getElementById('skillsGrid');
            grid.innerHTML = '';

            const filtered = allSkills.filter(s => {
                const matchesCat = (currentCategory === 'all' || s.category === currentCategory);
                const matchesQuery = (!q || s.name.toLowerCase().includes(q) || s.description.toLowerCase().includes(q));
                return matchesCat && matchesQuery;
            });

            filtered.slice(0, 90).forEach(s => {
                grid.innerHTML += `
                    <div class="skill-card">
                        <div>
                            <div class="skill-title">
                                <span>${s.name}</span>
                                <span class="skill-cat cat-${s.category}">${s.category}</span>
                            </div>
                            <div class="skill-desc">${s.description.substring(0, 110)}...</div>
                        </div>
                        <div class="skill-meta">
                            <span>Skill Trigger</span>
                            <button class="btn btn-xs" onclick="copyPrompt('Use skill ${s.name}')">📋 Copy</button>
                        </div>
                    </div>
                `;
            });
        }

        function copyPrompt(text) {
            navigator.clipboard.writeText(text);
            showToast(`Copied "${text}" to clipboard!`);
        }

        function showToast(msg) {
            const t = document.getElementById('toast');
            t.innerText = msg;
            t.style.display = 'block';
            setTimeout(() => { t.style.display = 'none'; }, 2500);
        }

        async function restartService(id) {
            showToast(`Restarting ${id}...`);
            await fetch(`/api/service/restart/${id}`);
            setTimeout(fetchStatus, 1000);
        }

        async function syncPlugins() {
            showToast('Starting batch sync of 33 plugins...');
            const res = await fetch('/api/sync');
            const data = await res.json();
            showToast('Plugins synced & skills catalog refreshed!');
            fetchSkills();
        }

        function refreshStatus() {
            fetchStatus();
            fetchSkills();
            showToast('Ecosystem status refreshed!');
        }

        // Initialize
        fetchStatus();
        fetchSkills();
    </script>
</body>
</html>
"""


class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        super().end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path in ["/", "/index.html"]:
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode('utf-8'))

        elif path == "/api/status":
            st = get_ecosystem_status()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(st).encode('utf-8'))

        elif path == "/api/skills":
            skills = load_skills_catalog()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(skills).encode('utf-8'))

        elif path == "/api/sync":
            results = sync_all_community_plugins()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(results).encode('utf-8'))

        elif path.startswith("/api/service/"):
            parts = path.split("/")
            if len(parts) >= 5:
                action = parts[3]
                svc_id = parts[4]
                success, msg = control_service(svc_id, action)
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"success": success, "message": msg}).encode('utf-8'))
            else:
                self.send_error(400)
        else:
            self.send_error(404)


def run_dashboard(port=PORT):
    # Allow address reuse
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("0.0.0.0", port), DashboardHandler) as httpd:
        print(f"🌌 BharatAlpha Nexus Dashboard live at http://localhost:{port}")
        httpd.serve_forever()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", "-p", type=int, default=PORT)
    args = parser.parse_args()
    run_dashboard(args.port)
