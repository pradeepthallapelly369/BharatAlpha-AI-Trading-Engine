#!/usr/bin/env python3
"""
Microsoft Graph API Client for Outlook.com
Author: Pradeep Thallapelly Career Engine
Capabilities:
- 100% Headless REST API (No DOM, No Browser automation)
- Device Code OAuth2 Flow (Easy, one-time authentication)
- Auto-refreshing tokens stored securely in .ms_graph_tokens.json
- Read/Search Inbox (Find interview requests, recruiter replies)
- Auto-draft & Send emails via Microsoft Graph
"""

import os
import sys
import json
import time
import requests
from typing import List, Dict, Any, Optional

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
TOKEN_FILE = os.path.join(PROJECT_ROOT, "config", ".ms_graph_tokens.json")
CONFIG_FILE = os.path.join(PROJECT_ROOT, "config", "graph_config.json")

GRAPH_BASE_URL = "https://graph.microsoft.com/v1.0"
OAUTH_DEVICE_CODE_URL = "https://login.microsoftonline.com/consumers/oauth2/v2.0/devicecode"
OAUTH_TOKEN_URL = "https://login.microsoftonline.com/consumers/oauth2/v2.0/token"

SCOPES = [
    "offline_access",
    "https://graph.microsoft.com/Mail.ReadWrite",
    "https://graph.microsoft.com/Mail.Send",
    "https://graph.microsoft.com/User.Read"
]

class OutlookGraphClient:
    def __init__(self, client_id: Optional[str] = None):
        self.client_id = client_id or self._load_client_id()
        self.token_data = self._load_tokens()

    def _load_client_id(self) -> str:
        # Check env or config
        cid = os.environ.get("MS_GRAPH_CLIENT_ID")
        if not cid and os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    data = json.load(f)
                    cid = data.get("client_id")
            except Exception: pass
        return cid or ""

    def _load_tokens(self) -> Dict[str, Any]:
        if os.path.exists(TOKEN_FILE):
            try:
                with open(TOKEN_FILE, "r") as f:
                    return json.load(f)
            except Exception: pass
        return {}

    def _save_tokens(self, token_data: Dict[str, Any]):
        os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
        self.token_data = token_data
        with open(TOKEN_FILE, "w") as f:
            json.dump(token_data, f, indent=2)

    def is_authenticated(self) -> bool:
        return bool(self.token_data.get("refresh_token") or self.token_data.get("access_token"))

    def start_device_code_login(self) -> Dict[str, Any]:
        """Initiates Microsoft Device Code Flow."""
        if not self.client_id:
            raise ValueError("Client ID is missing. Please set MS_GRAPH_CLIENT_ID or save in config/graph_config.json")

        payload = {
            "client_id": self.client_id,
            "scope": " ".join(SCOPES)
        }
        resp = requests.post(OAUTH_DEVICE_CODE_URL, data=payload, timeout=15)
        if resp.status_code != 200:
            raise RuntimeError(f"Device code initiation failed: {resp.status_code} - {resp.text}")
        return resp.json()

    def poll_for_token(self, device_code_data: Dict[str, Any], timeout_sec: int = 300) -> bool:
        """Polls token endpoint until user approves or timeout."""
        device_code = device_code_data["device_code"]
        interval = device_code_data.get("interval", 5)
        expires_in = device_code_data.get("expires_in", timeout_sec)
        start_time = time.time()

        payload = {
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
            "client_id": self.client_id,
            "device_code": device_code
        }

        print("\n" + "="*70)
        print("🔐 MICROSOFT GRAPH ONE-TIME DEVICE LOGIN")
        print("="*70)
        print(f"👉 1. Open URL:  {device_code_data['verification_uri']}")
        print(f"🔑 2. Enter Code: {device_code_data['user_code']}")
        print(f"📧 3. Log in with: pradeep.thallapelly369@outlook.com & Click 'Accept'")
        print("="*70)
        print("⏳ Waiting for approval...\n")

        while time.time() - start_time < expires_in:
            time.sleep(interval)
            resp = requests.post(OAUTH_TOKEN_URL, data=payload, timeout=15)
            data = resp.json()

            if resp.status_code == 200:
                self._save_tokens(data)
                print("🎉 Authentication Successful! Tokens saved to .ms_graph_tokens.json")
                return True

            err = data.get("error")
            if err == "authorization_pending":
                continue
            elif err == "slow_down":
                interval += 5
            elif err in ["expired_token", "access_denied"]:
                print(f"❌ Authorization stopped: {err}")
                return False
            else:
                print(f"⚠️ Unexpected polling error: {data}")
                return False

        print("❌ Login timed out.")
        return False

    def get_valid_access_token(self) -> str:
        """Returns active token, refreshing if necessary."""
        if not self.is_authenticated():
            raise RuntimeError("Not authenticated with Microsoft Graph. Run device login first.")

        # Check if current access_token exists
        token = self.token_data.get("access_token")
        refresh_token = self.token_data.get("refresh_token")

        # Test token with a simple request
        test_resp = requests.get(
            f"{GRAPH_BASE_URL}/me",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if test_resp.status_code == 200:
            return token

        # If expired, refresh using refresh_token
        if refresh_token:
            payload = {
                "client_id": self.client_id,
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
                "scope": " ".join(SCOPES)
            }
            resp = requests.post(OAUTH_TOKEN_URL, data=payload, timeout=15)
            if resp.status_code == 200:
                new_tokens = resp.json()
                self._save_tokens(new_tokens)
                return new_tokens["access_token"]
            else:
                raise RuntimeError(f"Token refresh failed: {resp.text}")

        return token

    def get_messages(self, limit: int = 10, unread_only: bool = False, query: str = "") -> List[Dict[str, Any]]:
        """Fetches inbox messages via Microsoft Graph REST API."""
        token = self.get_valid_access_token()
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        
        params = {
            "$top": limit,
            "$select": "id,subject,from,receivedDateTime,bodyPreview,isRead,webLink",
            "$orderby": "receivedDateTime desc"
        }
        if unread_only:
            params["$filter"] = "isRead eq false"
        if query:
            params["$search"] = f'"{query}"'

        resp = requests.get(f"{GRAPH_BASE_URL}/me/messages", headers=headers, params=params, timeout=15)
        if resp.status_code != 200:
            raise RuntimeError(f"Failed to fetch messages: {resp.status_code} - {resp.text}")
        return resp.json().get("value", [])

    def send_email(self, to_email: str, subject: str, body_html: str) -> bool:
        """Sends an email via Microsoft Graph API."""
        token = self.get_valid_access_token()
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

        message = {
            "message": {
                "subject": subject,
                "body": {
                    "contentType": "HTML",
                    "content": body_html
                },
                "toRecipients": [
                    {"emailAddress": {"address": to_email}}
                ]
            },
            "saveToSentItems": "true"
        }

        resp = requests.post(f"{GRAPH_BASE_URL}/me/sendMail", headers=headers, json=message, timeout=15)
        return resp.status_code in [200, 202]

if __name__ == "__main__":
    client = OutlookGraphClient()
    print("OutlookGraphClient ready.")
    print("Authenticated:", client.is_authenticated())

def run_triage():
    client = OutlookGraphClient()
    if not client.is_authenticated():
        print("❌ Not authenticated. Run with --login first.")
        return

    print("📬 Fetching recent inbox messages via Microsoft Graph API...")
    try:
        messages = client.get_messages(limit=15)
        print(f"✅ Found {len(messages)} recent messages.")
        
        keywords = ["interview", "call", "schedule", "position", "recruiter", "application", "contract", "databricks", "qlik"]
        flagged = []
        
        for msg in messages:
            subj = msg.get("subject", "")
            sender = msg.get("from", {}).get("emailAddress", {}).get("address", "")
            preview = msg.get("bodyPreview", "")
            received = msg.get("receivedDateTime", "")
            
            combined = f"{subj} {preview}".lower()
            if any(k in combined for k in keywords):
                flagged.append({
                    "subject": subj,
                    "sender": sender,
                    "received": received,
                    "preview": preview[:120] + "..."
                })

        print("\n" + "="*70)
        print(f"🎯 RECRUITER & CAREER TRIAGE ({len(flagged)} Flagged Messages)")
        print("="*70)
        for idx, item in enumerate(flagged, 1):
            print(f"{idx}. [{item['sender']}] {item['subject']}")
            print(f"   Date: {item['received']}")
            print(f"   Preview: {item['preview']}\n")

    except Exception as e:
        print(f"⚠️ Triage error: {e}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Microsoft Graph Outlook Email Engine")
    parser.add_argument("--login", action="store_true", help="Start Device Code OAuth login")
    parser.add_argument("--client-id", type=str, help="Save Azure App Client ID")
    parser.add_argument("--inbox", action="store_true", help="Fetch recent inbox messages")
    parser.add_argument("--triage", action="store_true", help="Run recruiter email triage")
    args = parser.parse_args()

    if args.client_id:
        os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
        with open(CONFIG_FILE, "w") as f:
            json.dump({"client_id": args.client_id}, f, indent=2)
        print(f"✅ Saved Client ID: {args.client_id}")

    client = OutlookGraphClient()
    if args.login:
        flow = client.start_device_code_login()
        client.poll_for_token(flow)
    elif args.inbox:
        msgs = client.get_messages(limit=10)
        for m in msgs:
            sender = m.get("from", {}).get("emailAddress", {}).get("address", "unknown")
            print(f"- [{m.get('receivedDateTime', '')[:10]}] {sender}: {m.get('subject', '')}")
    elif args.triage:
        run_triage()
