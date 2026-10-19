"""
Investment Engine — 30-Year Expert Multibagger Screener
Market: NSE (India) via Fyers (Primary) + yfinance fallback
Budget: 50,000 INR risk budget
Strategy: High-quality growth + technical confirmation for multi-bagger returns
Uses: Claude Fable 5 (claude-fable-5) / Opus 5 (claude-opus-5) via OmniRoute
"""
from __future__ import annotations
import sys, os, json, math
from datetime import datetime
from pathlib import Path

sys.path.insert(0, "/home/upc/pradeep-workspace/bharat_alpha/src")
sys.path.insert(0, "/home/upc/pradeep-workspace/bharat_alpha")
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from src import universe, data_sources, short_term
from src.config import Config
try:
    from investment_engine.fyers_source import FyersSource
except ImportError:
    from fyers_source import FyersSource

# Investment profile
INVESTMENT_PROFILE = {
    "budget_inr": 50000,
    "max_positions": 5,
    "max_per_position_inr": 15000,
    "min_market_cap_inr": 500_000_000,
    "target_horizon_years": 3,
    "min_revenue_growth_pct": 15,
    "min_roe_pct": 15,
    "max_pe": 35,
    "strategy_label": "30yr_Expert_Multibagger",
}

MID_SMALL_CAP_NSE = [
    "RELIANCE.NS", "INFY.NS", "TCS.NS", "HDFCBANK.NS", "ITC.NS",
    "BAJAJ-AUTO.NS", "BOSCHLTD.NS", "HAVELLS.NS", "TATAMOTORS.NS",
    "SBIN.NS", "KOTAKBANK.NS", "INDUSINDBK.NS", "BAJAJFINSV.NS",
    "MGL.NS", "AUROPHARMA.NS", "BIOCON.NS", "TRENT.NS"
]

def build_universe():
    base = universe.get_default_universe()
    combined = list(dict.fromkeys(base + MID_SMALL_CAP_NSE))
    return [s for s in combined if s.endswith(".NS")]

class InvestmentEngine:
    def __init__(self):
        self.cfg = Config()
        self.profile = INVESTMENT_PROFILE
        self.engine = "claude-fable-5 (fast) / claude-opus-5 (deep reasoning) via OmniRoute @ 20128"
        self.fyers = FyersSource()
        self.fyers_connected = self.fyers.connect_status().get("connected", False)

    def get_prices(self, symbol: str, period_days: int = 730) -> tuple[pd.DataFrame, str]:
        """Fetch price history using Fyers as primary, yfinance as fallback."""
        if self.fyers_connected:
            try:
                hist = self.fyers.get_historical(symbol, days=period_days, resolution="D")
                candles = hist.get("candles", [])
                if candles and len(candles) > 10:
                    df = pd.DataFrame(candles, columns=["Date", "Open", "High", "Low", "Close", "Volume"])
                    df["Date"] = pd.to_datetime(df["Date"], unit="s")
                    return df, "fyers"
            except Exception:
                pass
        
        # Fallback to yfinance
        df = data_sources.get_prices(symbol, self.cfg, data_sources.FetchStats(), period="2y")
        return df, "yfinance"

    def screen(self):
        stocks = build_universe()
        cfg = self.cfg
        results = {}

        # Fetch live quotes in batch via Fyers if connected
        live_quotes = {}
        if self.fyers_connected:
            q_res = self.fyers.get_quotes(stocks)
            if q_res.get("status") == "success":
                live_quotes = q_res.get("quotes", {})

        for sym in stocks:
            try:
                fund = data_sources.get_fundamentals(sym, cfg, data_sources.FetchStats())
                df, source = self.get_prices(sym, period_days=730)
                tech = short_term.score_technicals(
                    df,
                    {"rsi": 0.15, "macd": 0.2, "ema_stack": 0.2, "bollinger": 0.15, "volume": 0.15, "crossover": 0.15}
                ) if not df.empty else {"score": 0}
                
                score = fund.get("buffett_score", 0)
                growth = fund.get("growth_score", 0)
                roe = fund.get("roe", 0) or 0
                rev_growth = fund.get("revenueGrowth", 0) or 0
                market_cap = fund.get("marketCap", float('inf'))

                # Multibagger expert filters
                passes_fundamental = (
                    score >= 55 and
                    growth >= 50 and
                    roe >= 12 and
                    rev_growth >= 10 and
                    market_cap >= self.profile["min_market_cap_inr"]
                )
                tech_ok = tech.get("score", 0) >= 40
                combined = round(score * 0.45 + growth * 0.30 + tech.get("score", 0) * 0.25, 1)

                quote_info = live_quotes.get(sym, {})
                ltp = quote_info.get("ltp") or (df["Close"].iloc[-1] if not df.empty else None)
                chg_pct = quote_info.get("chg_percent")

                results[sym] = {
                    "fund": fund,
                    "tech_score": tech.get("score", 0),
                    "combined": combined,
                    "price_source": source,
                    "ltp": ltp,
                    "chg_percent": chg_pct,
                    "passes_expert_filter": passes_fundamental and tech_ok,
                    "rationale": f"Buffett={score}, Growth={growth}, Tech={tech.get('score',0)}, ROE={roe:.1f}%, RevGrowth={rev_growth:.1f}%",
                    "budget_allocation_inr": min(self.profile["max_per_position_inr"], int(self.profile["budget_inr"] / self.profile["max_positions"])),
                }
            except Exception as e:
                results[sym] = {"error": str(e), "combined": 0}

        # Filter and rank
        ranked = sorted(
            [(s, v) for s, v in results.items() if v.get("passes_expert_filter")],
            key=lambda x: x[1]["combined"], reverse=True
        )
        top_picks = ranked[:self.profile["max_positions"]]
        return {
            "engine": self.engine,
            "fyers_status": "Connected (Primary)" if self.fyers_connected else "Fallback (yfinance)",
            "profile": self.profile,
            "top_picks": [{"symbol": s, **v} for s, v in top_picks],
            "all_candidates": ranked,
        }

    def portfolio_optimization(self, picks):
        total = self.profile["budget_inr"]
        allocations = {}
        for item in picks:
            sym = item["symbol"]
            alloc = item.get("budget_allocation_inr", int(total / len(picks)))
            allocations[sym] = alloc
        # Ensure sum doesn't exceed budget
        current_sum = sum(allocations.values())
        if current_sum > total:
            factor = total / current_sum
            allocations = {k: int(v * factor) for k, v in allocations.items()}
        return allocations

if __name__ == "__main__":
    engine = InvestmentEngine()
    print("Fyers Connection:", engine.fyers_connected)
    print("Running sample screen on 3 stocks...")
    df, src = engine.get_prices("RELIANCE.NS")
    print(f"RELIANCE price data source: {src}, rows: {len(df)}")
