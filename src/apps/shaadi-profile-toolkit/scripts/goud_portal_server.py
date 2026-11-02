#!/usr/bin/env python3
"""
Shaadi Suite Centralized Dynamic Backend Server
- Serves the centralized Shaadi Suite Portal on port 8085
- Multi-threaded via ThreadingHTTPServer for instant response times
- Direct route mapping: / -> Shaadi_Suite_Portal.html
- Fallback route: any legacy .html request seamlessly serves Shaadi_Suite_Portal.html
- Provides REST API for instant exclusion, restoration, and autonomous dispatch
- Real-time disk persistence across all workspace directories
"""

import os
import sys
import json
import subprocess
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

PORT = 8085
DASHBOARD_DIR = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard'
PORTAL_FILE = os.path.join(DASHBOARD_DIR, 'Shaadi_Suite_Portal.html')

DATA_PATHS = [
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/goud_excluded_pids.json',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/goud_excluded_pids.json',
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/goud_excluded_pids.json'
]

MASTER_PATHS = [
    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/goud_matrimony_master.json',
    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/goud_matrimony_master.json',
    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/goud_matrimony_master.json'
]

DISPATCH_SCRIPT = '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/scripts/dispatch_goud_remaining.py'
LOG_PATH = '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/logs/dispatch_goud_remaining.log'

def get_excluded_set():
    s = set()
    for p in DATA_PATHS:
        if os.path.exists(p):
            try:
                with open(p) as f:
                    for it in json.load(f):
                        if isinstance(it, str):
                            s.add(it)
            except Exception:
                pass
    return s

def save_excluded_set(s):
    lst = sorted(list(s))
    for p in DATA_PATHS:
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w') as f:
                json.dump(lst, f, indent=2)
        except Exception:
            pass

class ShaadiPortalHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DASHBOARD_DIR, **kwargs)

    def do_GET(self):
        clean_path = self.path.split('?')[0].split('#')[0]

        # Directly serve Shaadi_Suite_Portal.html for root and all legacy paths
        if clean_path in ['/', '', '/index.html', '/dashboard.html', '/goud_matrimony_portal.html',
                          '/Shaadi_Live_Dashboard.html', '/before_batch.html', '/beacon.html',
                          '/Shaadi_Before_Batch_Dashboard.html', '/Shaadi_Visitor_Beacon_Tracker.html',
                          '/Shaadi_Visual_Curation_Deck.html', '/Shaadi_Next_200_Queue.html']:
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            try:
                with open(PORTAL_FILE, 'rb') as f:
                    content = f.read()
                self.send_header('Content-Length', str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return
            except Exception as e:
                pass

        if clean_path in ['/favicon.ico', '/favicon.png']:
            fav_path = os.path.join(DASHBOARD_DIR, 'favicon.png')
            if not os.path.exists(fav_path):
                fav_path = os.path.join(DASHBOARD_DIR, 'shaadi_app_icon_192.png')
            if os.path.exists(fav_path):
                self.send_response(200)
                self.send_header('Content-Type', 'image/png')
                with open(fav_path, 'rb') as f:
                    content = f.read()
                self.send_header('Content-Length', str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return

        if clean_path == '/api/exclusions':
            ex = get_excluded_set()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'excluded_pids': list(ex)}).encode('utf-8'))
            return
        elif clean_path == '/api/dispatch-status':
            status = 'idle'
            last_lines = []
            if os.path.exists(LOG_PATH):
                try:
                    with open(LOG_PATH) as f:
                        last_lines = [l.strip() for l in f.readlines()[-15:]]
                except Exception:
                    pass
            try:
                ps = subprocess.check_output(['pgrep', '-f', 'dispatch_goud_remaining.py']).decode().strip()
                if ps:
                    status = 'running'
            except Exception:
                status = 'idle'
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'status': status, 'logs': last_lines}).encode('utf-8'))
            return

        return super().do_GET()

    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length).decode('utf-8') if length > 0 else '{}'
        try:
            data = json.loads(body)
        except Exception:
            data = {}

        if self.path == '/api/exclude':
            pid = data.get('pid')
            if pid:
                ex = get_excluded_set()
                ex.add(pid)
                save_excluded_set(ex)
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({'success': True, 'pid': pid, 'total_excluded': len(ex)}).encode('utf-8'))
                return
        elif self.path == '/api/restore':
            pid = data.get('pid')
            if pid:
                ex = get_excluded_set()
                if pid in ex:
                    ex.remove(pid)
                    save_excluded_set(ex)
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({'success': True, 'pid': pid, 'total_excluded': len(ex)}).encode('utf-8'))
                return
        elif self.path == '/api/dispatch-remaining':
            browser_ex = data.get('excluded_pids', [])
            if browser_ex:
                ex = get_excluded_set()
                for b in browser_ex:
                    ex.add(b)
                save_excluded_set(ex)

            try:
                ps = subprocess.check_output(['pgrep', '-f', 'dispatch_goud_remaining.py']).decode().strip()
                already_running = bool(ps)
            except Exception:
                already_running = False

            if not already_running:
                subprocess.Popen(['python3', DISPATCH_SCRIPT], cwd='/home/upc/pradeep-workspace/.claude/worktrees/shaadi-engine')

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({
                'success': True,
                'status': 'launched',
                'message': 'Autonomous dispatch launched for remaining non-excluded candidates!'
            }).encode('utf-8'))
            return

        self.send_response(404)
        self.end_headers()

if __name__ == '__main__':
    server = ThreadingHTTPServer(('0.0.0.0', PORT), ShaadiPortalHandler)
    print(f'Shaadi Suite Dynamic Server running on http://0.0.0.0:{PORT}')
    server.serve_forever()
