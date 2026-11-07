#!/usr/bin/env python3
import http.server
import socketserver
import json
import os

PORT = 8090
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DASHBOARD_DIR = os.path.join(REPO_ROOT, 'src', 'apps', 'shaadi-profile-toolkit', 'dashboard')

class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DASHBOARD_DIR, **kwargs)

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        if self.path == '/api/save-approved':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            try:
                data = json.loads(post_data.decode('utf-8'))
                approved_pids = data.get('pids', [])
                
                # Save to data directory in worktree
                out_path = os.path.join(REPO_ROOT, 'src', 'apps', 'shaadi-profile-toolkit', 'data', 'user_approved_pids.json')
                os.makedirs(os.path.dirname(out_path), exist_ok=True)
                with open(out_path, 'w', encoding='utf-8') as f:
                    json.dump(approved_pids, f, indent=2)
                
                # Also save to main workspace if distinct
                ws_path = '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/user_approved_pids.json'
                if os.path.abspath(out_path) != os.path.abspath(ws_path):
                    os.makedirs(os.path.dirname(ws_path), exist_ok=True)
                    with open(ws_path, 'w', encoding='utf-8') as f:
                        json.dump(approved_pids, f, indent=2)

                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'success', 'saved_count': len(approved_pids)}).encode('utf-8'))
                print(f'[API] Successfully saved {len(approved_pids)} user-approved PIDs to {out_path}')
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'error', 'message': str(e)}).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

if __name__ == '__main__':
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(('', PORT), DashboardHandler) as httpd:
        print(f'Serving Dashboard from {DASHBOARD_DIR} on port {PORT} with CORS & POST API support...')
        httpd.serve_forever()
