#!/usr/bin/env python3
"""
BharatAlpha Nexus Universal Chat & Multi-Agent Bridge (Standard Library HTTP Server)
Synchronizes Antigravity chats, Claude CLI sessions, and OmniRoute multi-agent collaboration.
"""
import os
import json
import sqlite3
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

DB_PATH = Path('/home/upc/every_thing_claude/data/nexus_chats.db')

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS universal_chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT,
            session_id TEXT,
            sender TEXT,
            content TEXT,
            model TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

class NexusChatHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "active", "service": "nexus-chat-bridge"}).encode())
        elif parsed.path == '/api/chats':
            init_db()
            conn = sqlite3.connect(DB_PATH)
            rows = conn.execute(
                'SELECT id, source, session_id, sender, content, model, timestamp FROM universal_chats ORDER BY id DESC LIMIT 50'
            ).fetchall()
            conn.close()
            data = [
                {
                    "id": r[0], "source": r[1], "session_id": r[2],
                    "sender": r[3], "content": r[4], "model": r[5], "timestamp": r[6]
                } for r in rows
            ]
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(data).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == '/api/chats':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body.decode())
                init_db()
                conn = sqlite3.connect(DB_PATH)
                conn.execute(
                    'INSERT INTO universal_chats (source, session_id, sender, content, model) VALUES (?, ?, ?, ?, ?)',
                    (
                        data.get('source', 'unknown'),
                        data.get('session_id', 'default'),
                        data.get('sender', 'user'),
                        data.get('content', ''),
                        data.get('model', 'claude-fable-5')
                    )
                )
                conn.commit()
                conn.close()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "logged", "source": data.get('source')}).encode())
            except Exception as e:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode())
        else:
            self.send_response(404)
            self.end_headers()

def run(server_class=HTTPServer, handler_class=NexusChatHandler, port=9095):
    init_db()
    server_address = ('127.0.0.1', port)
    httpd = server_class(server_address, handler_class)
    print(f"Nexus Chat Bridge running on http://127.0.0.1:{port}")
    httpd.serve_forever()

if __name__ == '__main__':
    run()
