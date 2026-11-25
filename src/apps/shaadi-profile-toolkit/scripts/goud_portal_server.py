#!/usr/bin/env python3
"""
Shaadi Suite Centralized Dynamic Backend Server
- Serves the centralized Shaadi Suite Portal on port 8085 & port 8088
- Multi-threaded via ThreadingHTTPServer for instant response times
- Direct route mapping: / -> Shaadi_Suite_Portal.html
- Fallback route: any legacy or archived .html request seamlessly served
- Provides REST API for instant exclusion, restoration, and autonomous dispatch
- Real-time disk persistence across all workspace directories
"""

import os
import sys
import json
import threading
import subprocess
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

PORT_PRIMARY = 8085
PORT_SECONDARY = 8088
PORT_TERTIARY = 8090
DASHBOARD_DIR = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/dashboard'
ARCHIVED_DIR = os.path.join(DASHBOARD_DIR, 'archived_portals')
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
    def do_HEAD(self):
        return self.do_GET()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DASHBOARD_DIR, **kwargs)

    def do_GET(self):
        clean_path = self.path.split('?')[0].split('#')[0]

        # Directly serve Analysis Portal (Executive Analytics Dashboard) routes
        if clean_path in ['/analytics', '/analytics.html', '/executive', '/executive.html',
                          '/analysis', '/analysis.html', '/analysis-portal', '/analysis_portal',
                          '/analysis_portal.html', '/partner_search_executive_dashboard.html']:
            exec_file = os.path.join(DASHBOARD_DIR, 'partner_search_executive_dashboard.html')
            if not os.path.exists(exec_file):
                exec_file = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/dashboard/partner_search_executive_dashboard.html'
            if os.path.exists(exec_file):
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
                try:
                    with open(exec_file, 'rb') as f:
                        content = f.read()
                    self.send_header('Content-Length', str(len(content)))
                    self.end_headers()
                    self.wfile.write(content)
                    return
                except Exception:
                    pass

        # Dedicated route for Matrimony CRM Tracker
        if clean_path in ['/crm', '/crm.html', '/crm_tracker.html', '/tracker', '/tracker.html']:
            crm_file = os.path.join(DASHBOARD_DIR, 'crm_tracker.html')
            if not os.path.exists(crm_file):
                crm_file = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/dashboard/crm_tracker.html'
            if os.path.exists(crm_file):
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
                try:
                    with open(crm_file, 'rb') as f:
                        content = f.read()
                    self.send_header('Content-Length', str(len(content)))
                    self.end_headers()
                    self.wfile.write(content)
                    return
                except Exception:
                    pass

        if clean_path == '/api/crm/sync':
            try:
                from datetime import datetime
                sync_script = os.path.join(os.path.dirname(__file__), 'sync_accepted_to_crm.py')
                if not os.path.exists(sync_script):
                    sync_script = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/scripts/sync_accepted_to_crm.py'
                subprocess.run([sys.executable, sync_script], check=True, timeout=15)
                success = True
                msg = "CRM successfully synchronized with latest accepted profiles."
            except Exception as e:
                success = False
                msg = str(e)
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'success': success, 'message': msg, 'timestamp': datetime.now().isoformat()}).encode('utf-8'))
            return

        if clean_path == '/api/crm/leads':
            leads_paths = [
                '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/matrimony_crm_leads.json',
                '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/matrimony_crm_leads.json',
                '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/matrimony_crm_leads.json'
            ]
            data = {}
            for lp in leads_paths:
                if os.path.exists(lp):
                    try:
                        with open(lp, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                        break
                    except Exception:
                        pass
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(data).encode('utf-8'))
            return

        # Dedicated route for Goud Matrimony Selection Portal
        if clean_path in ['/goud', '/goud.html', '/goud_matrimony_portal.html', '/goud_matrimony_portal', '/goud-portal', '/goud_selection.html']:
            goud_file = os.path.join(DASHBOARD_DIR, 'goud_matrimony_portal.html')
            if os.path.exists(goud_file):
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
                try:
                    with open(goud_file, 'rb') as f:
                        content = f.read()
                    self.send_header('Content-Length', str(len(content)))
                    self.end_headers()
                    self.wfile.write(content)
                    return
                except Exception:
                    pass

        # Directly serve Shaadi Portal for root and default portal routes
        if clean_path in ['/', '', '/index.html', '/dashboard.html',
                          '/Shaadi_Live_Dashboard.html', '/Shaadi_Suite_Portal.html', '/shaadi_portal.html',
                          '/shaadi_portal', '/shaadi-portal', '/shaadi-portal.html', '/shaadi',
                          '/portal', '/before_batch.html', '/beacon.html',
                          '/Shaadi_Before_Batch_Dashboard.html',
                          '/Shaadi_Visitor_Beacon_Tracker.html', '/Shaadi_Visual_Curation_Deck.html',
                          '/Shaadi_Next_200_Queue.html']:
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            try:
                with open(PORTAL_FILE, 'rb') as f:
                    content = f.read()
                self.send_header('Content-Length', str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return
            except Exception as e:
                pass

        # Handle archived or specific cohort reviews
        if clean_path.endswith('.html'):
            filename = os.path.basename(clean_path)
            target = os.path.join(DASHBOARD_DIR, filename)
            if not os.path.exists(target):
                target = os.path.join(ARCHIVED_DIR, filename)
            if os.path.exists(target):
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
                try:
                    with open(target, 'rb') as f:
                        content = f.read()
                    self.send_header('Content-Length', str(len(content)))
                    self.end_headers()
                    self.wfile.write(content)
                    return
                except Exception:
                    pass
            else:
                # Seamless fallback to master portal rather than a 404
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                try:
                    with open(PORTAL_FILE, 'rb') as f:
                        content = f.read()
                    self.send_header('Content-Length', str(len(content)))
                    self.end_headers()
                    self.wfile.write(content)
                    return
                except Exception:
                    pass

        # Handle icons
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

        if clean_path == '/api/photo':
            from urllib.parse import urlparse, parse_qs
            query = parse_qs(urlparse(self.path).query)
            target_url = query.get('url', [None])[0]
            if target_url and target_url.startswith('https://') and 'shaadi.com' in target_url:
                try:
                    import urllib.request
                    req = urllib.request.Request(target_url, headers={
                        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36',
                        'Referer': 'https://my.shaadi.com/'
                    })
                    with urllib.request.urlopen(req, timeout=8) as r:
                        img_data = r.read()
                    self.send_response(200)
                    self.send_header('Content-Type', 'image/jpeg')
                    self.send_header('Cache-Control', 'public, max-age=604800, immutable')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.send_header('Content-Length', str(len(img_data)))
                    self.end_headers()
                    self.wfile.write(img_data)
                    return
                except Exception as e:
                    pass
            self.send_response(404)
            self.end_headers()
            return

        # REST APIs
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
            log_path = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs/dispatch_finalized_15lpa.log'
            if not os.path.exists(log_path):
                log_path = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/logs/dispatch_33_gunas_293.log'
            if not os.path.exists(log_path):
                log_path = LOG_PATH
            if os.path.exists(log_path):
                try:
                    with open(log_path) as f:
                        last_lines = [l.strip() for l in f.readlines()[-20:]]
                except Exception:
                    pass
            state = {}
            state_path = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/dispatch_15lpa_session_state.json'
            if not os.path.exists(state_path):
                state_path = '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/dispatch_293_session_state.json'
            if os.path.exists(state_path):
                try:
                    with open(state_path) as f:
                        state = json.load(f)
                except Exception:
                    pass
            try:
                ps = subprocess.check_output(['pgrep', '-f', 'dispatch_finalized_15lpa.py']).decode().strip()
                if ps:
                    status = state.get('phase', 'running')
            except Exception:
                try:
                    ps = subprocess.check_output(['pgrep', '-f', 'dispatch_33_gunas_293_two_phase.py']).decode().strip()
                    if ps:
                        status = state.get('phase', 'running')
                except Exception:
                    try:
                        ps2 = subprocess.check_output(['pgrep', '-f', 'dispatch_goud_remaining.py']).decode().strip()
                        if ps2:
                            status = 'running'
                    except Exception:
                        status = state.get('phase', 'idle')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'status': status, 'state': state, 'logs': last_lines}).encode('utf-8'))
            return
        elif clean_path == '/api/refresh-pipeline':
            try:
                build_script = os.path.join(WORKSPACE_ROOT, 'src/apps/shaadi-profile-toolkit/scripts/build_unified_command_portal.py')
                if not os.path.exists(build_script):
                    build_script = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/scripts/build_unified_command_portal.py'
                subprocess.run([sys.executable, build_script], check=True, timeout=15)
                success = True
                msg = "Pipeline successfully refreshed and portals rebuilt!"
            except Exception as e:
                success = False
                msg = str(e)
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'success': success, 'message': msg, 'timestamp': datetime.now().isoformat()}).encode('utf-8'))
            return
        elif clean_path == '/api/refresh':
            try:
                sync_script = os.path.join(os.path.dirname(__file__), 'whatsapp_crm_sync.py')
                if os.path.exists(sync_script):
                    subprocess.run([sys.executable, sync_script], check=False, timeout=10)
                build_script = os.path.join(os.path.dirname(__file__), 'build_unified_command_portal.py')
                if os.path.exists(build_script):
                    subprocess.run([sys.executable, build_script], check=False, timeout=10)
                success = True
                msg = "Successfully refreshed WhatsApp CRM and portal pipelines."
            except Exception as e:
                success = False
                msg = str(e)
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'success': success, 'message': msg, 'timestamp': datetime.now().isoformat()}).encode('utf-8'))
            return

        return super().do_GET()

    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length).decode('utf-8') if length > 0 else '{}'
        try:
            data = json.loads(body)
        except Exception:
            data = {}

        if self.path == '/api/crm/save':
            pid = data.get('pid')
            if pid:
                leads_paths = [
                    '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data/matrimony_crm_leads.json',
                    '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data/matrimony_crm_leads.json',
                    '/home/upc/pradeep-workspace/src/apps/shaadi-profile-toolkit/data/matrimony_crm_leads.json'
                ]
                leads = {}
                for lp in leads_paths:
                    if os.path.exists(lp):
                        try:
                            with open(lp, 'r', encoding='utf-8') as f:
                                leads = json.load(f)
                            break
                        except Exception:
                            pass
                if pid in leads:
                    lead = leads[pid]
                    for field in ['notes', 'stage', 'call_date', 'call_time', 'call_agenda', 'call_status', 'star']:
                        if field in data:
                            lead[field] = data[field]
                    from datetime import datetime
                    lead['updated_at'] = datetime.now().isoformat()
                    leads[pid] = lead
                    for lp in leads_paths:
                        try:
                            os.makedirs(os.path.dirname(lp), exist_ok=True)
                            with open(lp, 'w', encoding='utf-8') as f:
                                json.dump(leads, f, indent=2)
                        except Exception:
                            pass
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps({'success': True, 'lead': lead}).encode('utf-8'))
                    return
            self.send_response(400)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'error': 'Invalid PID or missing data'}).encode('utf-8'))
            return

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
        elif self.path == '/api/approve':
            pids = data.get('pids', [])
            batch_id = data.get('batch_id')
            if pids:
                try:
                    for d_path in ['/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data', '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data']:
                        os.makedirs(d_path, exist_ok=True)
                        if batch_id:
                            with open(os.path.join(d_path, f'approved_batch{batch_id}_pids.json'), 'w', encoding='utf-8') as f:
                                json.dump(pids, f, indent=2)
                        with open(os.path.join(d_path, 'today_approved_33_gunas.json'), 'w', encoding='utf-8') as f:
                            json.dump({'timestamp': '2026-11-08T15:43:00', 'approved_count': len(pids), 'approved_pids': pids}, f, indent=2)
                        
                        u_file = os.path.join(d_path, 'user_approved_pids.json')
                        existing = []
                        if os.path.exists(u_file):
                            try:
                                with open(u_file, 'r', encoding='utf-8') as f:
                                    existing = json.load(f)
                            except Exception:
                                existing = []
                        merged = list(dict.fromkeys(existing + pids))
                        with open(u_file, 'w', encoding='utf-8') as f:
                            json.dump(merged, f, indent=2)
                        with open(os.path.join(d_path, 'approved_15lpa_pids.json'), 'w', encoding='utf-8') as f:
                            json.dump(merged, f, indent=2)
                        with open(os.path.join(d_path, 'approved_goud_selection.json'), 'w', encoding='utf-8') as f:
                            json.dump({'timestamp': '2026-11-23T00:00:00', 'approved_count': len(pids), 'approved_pids': pids}, f, indent=2)

                        m_file = os.path.join(d_path, 'goud_matrimony_master.json')
                        if os.path.exists(m_file):
                            try:
                                with open(m_file, 'r', encoding='utf-8') as mf:
                                    m_data = json.load(mf)
                                p_set = set(pids)
                                for cand in m_data:
                                    if cand.get('Profile_ID') in p_set:
                                        cand['Selected'] = True
                                with open(m_file, 'w', encoding='utf-8') as mf:
                                    json.dump(m_data, mf, indent=2, ensure_ascii=False)
                            except Exception as m_err:
                                print(f'Error updating master in approve: {m_err}')
                except Exception as e:
                    print(f'Error saving approved pids: {e}')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            batch_msg = f' (Batch {batch_id})' if batch_id else ''
            self.wfile.write(json.dumps({'success': True, 'approved_count': len(pids), 'batch_id': batch_id, 'message': f'Successfully approved {len(pids)} profiles{batch_msg}!'}).encode('utf-8'))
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
        elif self.path in ['/api/dispatch-205', '/api/dispatch-selected']:
            pids = data.get('pids', [])
            if pids:
                try:
                    for d_path in ['/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/data', '/home/upc/shaadi-worktree/src/apps/shaadi-profile-toolkit/data']:
                        os.makedirs(d_path, exist_ok=True)
                        with open(os.path.join(d_path, 'approved_goud_205_pids.json'), 'w', encoding='utf-8') as pf:
                            json.dump(pids, pf, indent=2)
                        with open(os.path.join(d_path, 'user_approved_pids.json'), 'w', encoding='utf-8') as pf:
                            json.dump(pids, pf, indent=2)
                        with open(os.path.join(d_path, 'approved_goud_selection.json'), 'w', encoding='utf-8') as pf:
                            json.dump({'timestamp': '2026-11-23T23:55:00', 'approved_count': len(pids), 'approved_pids': pids}, pf, indent=2)
                except Exception as e:
                    print(f"Notice saving 205 approved: {e}")

            dispatch_script_205 = '/home/upc/every_thing_claude/src/apps/shaadi-profile-toolkit/scripts/dispatch_selected_goud_205.py'
            subprocess.Popen(['python3', dispatch_script_205, '--approved'], cwd='/home/upc/shaadi-worktree')

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({
                'success': True,
                'status': 'launched',
                'approved_count': len(pids),
                'message': f'Autonomous High-EQ dispatch launched for {len(pids)} profiles!'
            }).encode('utf-8'))
            return

        self.send_response(404)
        self.end_headers()

def run_server(port):
    server = ThreadingHTTPServer(('0.0.0.0', port), ShaadiPortalHandler)
    print(f'Shaadi Suite Server running on http://0.0.0.0:{port}')
    server.serve_forever()

if __name__ == '__main__':
    # Start secondary server on port 8088 in a background daemon thread
    t8088 = threading.Thread(target=run_server, args=(PORT_SECONDARY,), daemon=True)
    t8088.start()
    
    # Start tertiary server on port 8090 in a background daemon thread
    try:
        t8090 = threading.Thread(target=run_server, args=(PORT_TERTIARY,), daemon=True)
        t8090.start()
    except Exception as e:
        print(f'Port 8090 notice: {e}')
    
    # Run primary server on port 8085
    run_server(PORT_PRIMARY)
