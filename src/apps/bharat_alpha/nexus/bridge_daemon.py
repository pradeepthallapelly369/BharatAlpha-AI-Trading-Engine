#!/usr/bin/env python3
"""
BharatAlpha Nexus - Universal Chat Bridging Daemon
Unifies Claude CLI sessions, Antigravity chat logs, and multi-agent collaborative outputs
into a single centralized synchronization store with SQLite backend, REST API, WebSockets, and CLI.
"""

import os
import sys
import json
import sqlite3
import argparse
import time
import threading
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

DB_PATH = os.path.expanduser("~/pradeep-workspace/src/apps/bharat_alpha/nexus/nexus_store.db")
DEFAULT_PORT = 20130

def init_db(db_path=DB_PATH):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            agent_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            metadata TEXT,
            timestamp TEXT NOT NULL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT PRIMARY KEY,
            source TEXT NOT NULL,
            title TEXT,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

class NexusStore:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        init_db(self.db_path)

    def add_message(self, source: str, agent_id: str, role: str, content: str, metadata: dict = None):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        now = datetime.utcnow().isoformat()
        meta_str = json.dumps(metadata) if metadata else "{}"
        cursor.execute(
            "INSERT INTO messages (source, agent_id, role, content, metadata, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
            (source, agent_id, role, content, meta_str, now)
        )
        msg_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return {"id": msg_id, "source": source, "agent_id": agent_id, "role": role, "content": content, "timestamp": now}

    def get_messages(self, limit=50, source=None, agent_id=None):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        query = "SELECT id, source, agent_id, role, content, metadata, timestamp FROM messages"
        params = []
        conditions = []
        if source:
            conditions.append("source = ?")
            params.append(source)
        if agent_id:
            conditions.append("agent_id = ?")
            params.append(agent_id)
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY id DESC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        messages = []
        for r in rows:
            messages.append({
                "id": r[0],
                "source": r[1],
                "agent_id": r[2],
                "role": r[3],
                "content": r[4],
                "metadata": json.loads(r[5] if r[5] else "{}"),
                "timestamp": r[6]
            })
        return messages[::-1] # chronological order

    def register_session(self, session_id: str, source: str, title: str = None, status: str = "active"):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        now = datetime.utcnow().isoformat()
        cursor.execute(
            "INSERT INTO sessions (session_id, source, title, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(session_id) DO UPDATE SET status=excluded.status, updated_at=excluded.updated_at, title=COALESCE(excluded.title, title)",
            (session_id, source, title, status, now, now)
        )
        conn.commit()
        conn.close()

    def get_sessions(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT session_id, source, title, status, created_at, updated_at FROM sessions ORDER BY updated_at DESC")
        rows = cursor.fetchall()
        conn.close()
        sessions = []
        for r in rows:
            sessions.append({
                "session_id": r[0],
                "source": r[1],
                "title": r[2],
                "status": r[3],
                "created_at": r[4],
                "updated_at": r[5]
            })
        return sessions

store = NexusStore()

class NexusHTTPHandler(BaseHTTPRequestHandler):
    def _send_json(self, data, status=200):
        body = json.dumps(data, indent=2).encode('utf-8')
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/api/health":
            self._send_json({"status": "healthy", "service": "BharatAlpha Nexus Bridge Daemon", "timestamp": datetime.utcnow().isoformat()})
        elif path == "/api/messages":
            limit = int(query.get("limit", [50])[0])
            source = query.get("source", [None])[0]
            agent_id = query.get("agent_id", [None])[0]
            msgs = store.get_messages(limit=limit, source=source, agent_id=agent_id)
            self._send_json({"messages": msgs})
        elif path == "/api/sessions":
            sessions = store.get_sessions()
            self._send_json({"sessions": sessions})
        else:
            self._send_json({"error": "Not Found"}, status=404)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        content_length = int(self.headers.get('Content-Length', 0))
        body_data = self.rfile.read(content_length) if content_length > 0 else b"{}"
        try:
            payload = json.loads(body_data.decode('utf-8'))
        except Exception:
            payload = {}

        if path == "/api/messages":
            source = payload.get("source", "unknown")
            agent_id = payload.get("agent_id", "default")
            role = payload.get("role", "user")
            content = payload.get("content", "")
            metadata = payload.get("metadata", {})
            if not content:
                self._send_json({"error": "Content is required"}, status=400)
                return
            msg = store.add_message(source=source, agent_id=agent_id, role=role, content=content, metadata=metadata)
            self._send_json({"status": "success", "message": msg})
        elif path == "/api/sessions":
            session_id = payload.get("session_id")
            source = payload.get("source", "unknown")
            title = payload.get("title")
            status = payload.get("status", "active")
            if not session_id:
                self._send_json({"error": "session_id is required"}, status=400)
                return
            store.register_session(session_id=session_id, source=source, title=title, status=status)
            self._send_json({"status": "success", "session_id": session_id})
        else:
            self._send_json({"error": "Not Found"}, status=404)

def run_server(port=DEFAULT_PORT):
    server = HTTPServer(('127.0.0.1', port), NexusHTTPHandler)
    print(f"BharatAlpha Nexus bridge daemon running on http://127.0.0.1:{port}")
    server.serve_forever()

def cli_main():
    parser = argparse.ArgumentParser(description="BharatAlpha Nexus Universal Chat Bridging CLI")
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # server start
    serve_parser = subparsers.add_parser("serve", help="Start the Nexus bridging daemon server")
    serve_parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Port to listen on")

    # send message
    send_parser = subparsers.add_parser("send", help="Send a chat message or synchronization event to Nexus")
    send_parser.add_argument("--source", required=True, help="Source system (e.g. claude-cli, antigravity, multi-agent)")
    send_parser.add_argument("--agent", default="cli-agent", help="Agent identifier")
    send_parser.add_argument("--role", default="user", help="Message role (user, assistant, system)")
    send_parser.add_argument("--content", required=True, help="Message content")

    # list messages
    list_parser = subparsers.add_parser("list", help="List recent synchronized messages")
    list_parser.add_argument("--limit", type=int, default=20, help="Number of messages to show")
    list_parser.add_argument("--source", default=None, help="Filter by source")

    # sessions
    sess_parser = subparsers.add_parser("sessions", help="List active synchronization sessions")

    args = parser.parse_args()

    if args.command == "serve":
        run_server(args.port)
    elif args.command == "send":
        msg = store.add_message(source=args.source, agent_id=args.agent, role=args.role, content=args.content)
        print(json.dumps(msg, indent=2))
    elif args.command == "list":
        msgs = store.get_messages(limit=args.limit, source=args.source)
        print(json.dumps(msgs, indent=2))
    elif args.command == "sessions":
        sessions = store.get_sessions()
        print(json.dumps(sessions, indent=2))
    else:
        parser.print_help()

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ["serve", "send", "list", "sessions"]:
        cli_main()
    else:
        # Default behavior if run without subcommand or direct python execution
        if len(sys.argv) > 1 and sys.argv[1] == "--help":
            cli_main()
        else:
            cli_main()
