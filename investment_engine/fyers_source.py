"""
Fyers Data Source — connects to Fyers Trading API v3
Provides live quotes, historical OHLCV data, profile & funds.
Seamlessly converts NSE symbols (e.g. RELIANCE.NS -> NSE:RELIANCE-EQ).
Supports multi-chunk stitching for multi-year historical queries.
"""
from __future__ import annotations
import os
import sys
import json
import requests
from pathlib import Path
from datetime import datetime, timedelta

# Auto-load from .env
ENV_PATH = Path(__file__).parent / ".env"
if ENV_PATH.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(ENV_PATH, override=True)
    except ImportError:
        # Fallback manual parser if dotenv not present
        with open(ENV_PATH, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip())

class FyersSource:
    def __init__(self):
        self.app_id = os.getenv("FYERS_APP_ID", "HE1TWRFP4Y-200")
        self.secret_id = os.getenv("FYERS_SECRET_ID", "r1ocfg67e91g6mt6")
        self.primary_ip = os.getenv("FYERS_PRIMARY_IP", "103.57.133.235")
        self.redirect_uri = os.getenv("FYERS_REDIRECT_URI", "http://localhost:8001/api/broker/callback")
        self.auth_token = os.getenv("FYERS_AUTH_TOKEN", "")
        self.base_url = "https://api-t1.fyers.in/api/v3"
        self.data_url = "https://api-t1.fyers.in/data"

    def _headers(self) -> dict:
        return {"Authorization": f"{self.app_id}:{self.auth_token}"}

    def _to_fyers_symbol(self, sym: str) -> str:
        """Convert Yahoo-style or generic symbol to Fyers symbol."""
        sym_clean = sym.strip().upper()
        if sym_clean.startswith("NSE:") or sym_clean.startswith("BSE:"):
            return sym_clean
        if sym_clean in ["^NSEI", "NIFTY", "NIFTY50"]:
            return "NSE:NIFTY50-INDEX"
        if sym_clean in ["^NSEBANK", "BANKNIFTY"]:
            return "NSE:NIFTYBANK-INDEX"
        if sym_clean.endswith(".NS"):
            base = sym_clean[:-3]
            return f"NSE:{base}-EQ"
        return f"NSE:{sym_clean}-EQ"

    def connect_status(self) -> dict:
        has_token = bool(self.auth_token and not self.auth_token.startswith("<"))
        return {
            "app_id": self.app_id,
            "primary_ip": self.primary_ip,
            "redirect_uri": self.redirect_uri,
            "connected": has_token,
            "status": "Connected" if has_token else "Not Connected — complete OAuth via docs",
            "note": "Permissions granted: Order placements, Profile details, Transaction info, Historical data, Quotes, Market data",
        }

    def get_profile(self) -> dict:
        if not self.auth_token:
            return {"status": "error", "message": "Not connected — auth token missing"}
        try:
            resp = requests.get(f"{self.base_url}/profile", headers=self._headers(), timeout=10)
            return resp.json()
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def get_funds(self) -> dict:
        if not self.auth_token:
            return {"status": "error", "message": "Not connected — auth token missing"}
        try:
            resp = requests.get(f"{self.base_url}/funds", headers=self._headers(), timeout=10)
            return resp.json()
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def get_quotes(self, symbols: list[str]) -> dict:
        """Fetch live quotes for symbols via Fyers API v3."""
        if not self.auth_token:
            return {"status": "not_connected", "message": "Complete Fyers OAuth first"}
        
        fyers_sym_map = {self._to_fyers_symbol(s): s for s in symbols}
        symbols_param = ",".join(fyers_sym_map.keys())

        try:
            resp = requests.get(
                f"{self.data_url}/quotes",
                headers=self._headers(),
                params={"symbols": symbols_param},
                timeout=10
            )
            if resp.status_code == 200:
                data = resp.json()
                results = {}
                for item in data.get("d", []):
                    f_name = item.get("n", "")
                    orig_sym = fyers_sym_map.get(f_name, f_name)
                    v = item.get("v", {})
                    results[orig_sym] = {
                        "source": "fyers",
                        "status": "fetched",
                        "ltp": v.get("lp"),
                        "open": v.get("open_price"),
                        "high": v.get("high_price"),
                        "low": v.get("low_price"),
                        "close": v.get("prev_close_price"),
                        "volume": v.get("volume"),
                        "chg_percent": v.get("chp"),
                        "fyers_symbol": f_name
                    }
                return {"status": "success", "quotes": results}
            return {"status": "error", "code": resp.status_code, "message": resp.text}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def get_historical(self, symbol: str, days: int = 365, resolution: str = "D") -> dict:
        """Fetch historical candle data via Fyers API v3, auto-chunking if days > 360."""
        if not self.auth_token:
            return {"status": "not_connected", "message": "Complete Fyers OAuth first"}

        fyers_sym = self._to_fyers_symbol(symbol)
        
        try:
            all_candles = []
            chunk_size = 360
            end_date = datetime.now()
            remaining = days

            while remaining > 0:
                c_days = min(remaining, chunk_size)
                start_date = end_date - timedelta(days=c_days)
                params = {
                    "symbol": fyers_sym,
                    "resolution": resolution,
                    "date_format": "1",
                    "range_from": start_date.strftime("%Y-%m-%d"),
                    "range_to": end_date.strftime("%Y-%m-%d"),
                    "cont_flag": "1"
                }

                resp = requests.get(
                    f"{self.data_url}/history",
                    headers=self._headers(),
                    params=params,
                    timeout=12
                )
                if resp.status_code == 200:
                    c = resp.json().get("candles", [])
                    if c:
                        all_candles = c + all_candles
                else:
                    break

                end_date = start_date - timedelta(days=1)
                remaining -= c_days

            if not all_candles:
                return {"status": "error", "message": "No candle data returned"}

            # Deduplicate by timestamp
            seen = set()
            deduped = []
            for candle in all_candles:
                if candle[0] not in seen:
                    seen.add(candle[0])
                    deduped.append(candle)
            deduped.sort(key=lambda x: x[0])

            return {
                "symbol": symbol,
                "fyers_symbol": fyers_sym,
                "status": "success",
                "source": "fyers",
                "candles": deduped
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    fs = FyersSource()
    print(json.dumps(fs.connect_status(), indent=2))
