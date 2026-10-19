import os
import sys
import json
import hashlib
import logging
from datetime import date
from pathlib import Path
from flask import Flask, request, jsonify, render_template_string
import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("fyers_auth")

app = Flask(__name__)

BASE_DIR = Path(__file__).parent.resolve()
INVESTMENT_ENV = BASE_DIR / "investment_engine" / ".env"
BHARAT_ALPHA_ENV = BASE_DIR / "bharat_alpha_trade" / ".env"
BHARAT_ALPHA_TOKEN_FILE = BASE_DIR / "bharat_alpha_trade" / "backend" / "broker" / ".fyers_token"

CLIENT_ID = os.getenv("FYERS_APP_ID", "")
SECRET_KEY = os.getenv("FYERS_SECRET_KEY", "")
REDIRECT_URI = "http://localhost:8001/api/broker/callback"

def update_env_file(filepath: Path, key: str, value: str):
    if not filepath.exists():
        return
    lines = filepath.read_text().splitlines()
    found = False
    new_lines = []
    for line in lines:
        if line.startswith(f"{key}="):
            new_lines.append(f"{key}={value}")
            found = True
        else:
            new_lines.append(line)
    if not found:
        new_lines.append(f"{key}={value}")
    filepath.write_text("\n".join(new_lines) + "\n")

@app.route("/")
def index():
    auth_url = f"https://api-t1.fyers.in/api/v3/generate-authcode?client_id={CLIENT_ID}&redirect_uri={REDIRECT_URI}&response_type=code&state=fyers_auth"
    return render_template_string("""
    <html>
    <head><title>Fyers OAuth</title></head>
    <body style="font-family:sans-serif; text-align:center; padding:50px;">
        <h2>Fyers OAuth Authentication Server</h2>
        <p>Click below to authenticate with Fyers:</p>
        <a href="{{ auth_url }}" style="padding:12px 24px; background:#4f46e5; color:white; text-decoration:none; border-radius:6px; font-weight:bold;">Login with Fyers</a>
    </body>
    </html>
    """, auth_url=auth_url)

@app.route("/api/broker/callback")
def callback():
    logger.info(f"Callback received with args: {dict(request.args)}")
    
    code_val = request.args.get("auth_code") or request.args.get("code") or request.args.get("auth_token")
    
    if not code_val:
        err = request.args.get("message") or request.args.get("error") or "No auth code received"
        logger.error(f"Auth failed: {err}")
        return f"<h2>Authentication Failed</h2><p>{err}</p><pre>{json.dumps(dict(request.args), indent=2)}</pre>", 400

    logger.info(f"Got auth code: {code_val[:10]}...")

    # Compute appIdHash: SHA-256 of appId:appSecret
    hash_input = f"{CLIENT_ID}:{SECRET_KEY}".encode("utf-8")
    app_id_hash = hashlib.sha256(hash_input).hexdigest()
    logger.info(f"Computed appIdHash: {app_id_hash}")

    # Exchange auth_code for access_token
    validate_url = "https://api-t1.fyers.in/api/v3/validate-authcode"
    payload = {
        "grant_type": "authorization_code",
        "appIdHash": app_id_hash,
        "code": code_val
    }

    try:
        resp = requests.post(validate_url, json=payload, timeout=15)
        data = resp.json()
        logger.info(f"Validate response: {data}")
    except Exception as e:
        logger.error(f"Error calling validate-authcode: {e}")
        return f"<h2>API Validation Error</h2><p>{str(e)}</p>", 500

    access_token = data.get("access_token")
    if not access_token:
        return f"<h2>Failed to exchange auth_code for access_token</h2><p>Fyers response: {json.dumps(data, indent=2)}</p>", 400

    # Save to investment_engine/.env
    update_env_file(INVESTMENT_ENV, "FYERS_APP_ID", CLIENT_ID)
    update_env_file(INVESTMENT_ENV, "FYERS_SECRET_ID", SECRET_KEY)
    update_env_file(INVESTMENT_ENV, "FYERS_AUTH_TOKEN", access_token)
    logger.info(f"Saved token to {INVESTMENT_ENV}")

    # Save to bharat_alpha_trade/.env and token cache
    update_env_file(BHARAT_ALPHA_ENV, "FYERS_APP_ID", CLIENT_ID)
    update_env_file(BHARAT_ALPHA_ENV, "FYERS_SECRET_KEY", SECRET_KEY)
    if BHARAT_ALPHA_TOKEN_FILE.parent.exists():
        with open(BHARAT_ALPHA_TOKEN_FILE, "w") as f:
            json.dump({"date": str(date.today()), "token": access_token}, f)
        logger.info(f"Saved token to {BHARAT_ALPHA_TOKEN_FILE}")

    return f"""
    <html>
    <body style="font-family:sans-serif; text-align:center; padding:50px; background:#0f172a; color:#f8fafc;">
        <h1 style="color:#22c55e;">&#10004; Fyers Authentication Successful!</h1>
        <p>Access Token generated and written to <code>investment_engine/.env</code>.</p>
        <p>Status: <strong>Connected</strong></p>
        <div style="background:#1e293b; padding:15px; border-radius:8px; display:inline-block; text-align:left; max-width:600px; word-break:break-all;">
            <strong>Token preview:</strong> {access_token[:25]}...<br>
            <strong>Expires:</strong> End of trading day
        </div>
    </body>
    </html>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001)
