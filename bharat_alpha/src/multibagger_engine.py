"""
Multibagger Stock Screener — combines:
  1) Fundamental Buffett Score (from backend.engine.fundamentals)
  2) Technical score (from src.short_term.score_technicals)
  3) Growth / momentum filters for multi-bagger potential

Returns ranked lists:
  - long_term_multibaggers (high fundamental + growth)
  - quick_gains (high technical + volume + recent breakouts)

Data sources: yfinance (primary), Alpha Vantage (enrichment when key available)
No broker account actions — pure analysis / recommendation.
"""
from __future__ import annotations
import sys, os, math, json
sys.path.insert(0, "/home/upc/pradeep-workspace/bharat_alpha")
sys.path.insert(0, "/home/upc/pradeep-workspace/bharat_alpha/backend")

import pandas as pd
import yfinance as yf
from src import universe, data_sources, short_term
from src.config import Config
from backend.engine.fundamentals import analyze_stock_fundamentals

# Expanded universe with mid/small-cap NSE sectors (manual curated high-quality list)
MID_SMALL_CAPS = [
    "TATAELXSI.NS", "PAGEIND.NS", "BAJAJ-AUTO.NS", "BOSCHLTD.NS", "Astral.NS",
    "Polycab.NS", "Dixon.NS", "AartiIndustries.NS", "LaurelRl.NS", "NavinFluor.NS",
    "KRBL.NS", "AavasFin.NS", "CanfinHomes.NS", "PNB.NS", "UCOBank.NS",
    "IDFCFirstB.NS", "FederalBNK.NS", "AUROPHARMA.NS", "Biocon.NS", "MGL.NS",
    "Trent.NS", "Zomato.NS", "Nykaa.NS", "PolicyBazaar.NS", "Paytm.NS",
    "DELHIVRY.NS", "TataElxsi.NS", "MindaCorp.NS", "Gmm.NS", "Havells.NS"
]

def pick_multibaggers():
    # Use expanded universe = Nifty 50 + curated mid/small
    base = universe.get_default_universe()
    universe_all = list(dict.fromkeys(base + MID_SMALL_CAPS))  # dedup
    cfg = Config()
    stocks = {}
    for sym in universe_all:
        try:
            fund = analyze_stock_fundamentals(sym)
            score = fund.get("buffett_score", 0)
            growth = fund.get("growth_score", 0)
            # Quick technical score
            df = data_sources.get_prices(sym, cfg, data_sources.FetchStats(), period="1y")
            tech = short_term.score_technicals(df, {"rsi":0.15,"macd":0.2,"ema_stack":0.2,"bollinger":0.15,"volume":0.15,"crossover":0.15}) if not df.empty else {"score":0}
            combined = round(score*0.4 + growth*0.3 + tech.get("score",0)*0.3, 1)
            stocks[sym] = {"fund": fund, "tech_score": tech.get("score",0), "combined": combined, "rationale": f"Buffett={score}, Growth={growth}, Tech={tech.get('score',0)}"}
        except Exception as e:
            pass
    # Sort by combined score descending
    ranked = sorted(stocks.items(), key=lambda x: x[1]["combined"], reverse=True)
    long_term = [s for s,v in ranked if v["fund"].get("revenueGrowth",0) > 10 and v["fund"].get("buffett_score",0) > 60][:10]
    quick = [s for s,v in ranked if v["tech_score"] > 70 and v["fund"].get("marketCap",1e9) < 5e10][:10]
    return {"long_term": long_term, "quick": quick, "all_ranked": ranked[:20]}

if __name__ == "__main__":
    result = pick_multibaggers()
    print(json.dumps({
        "long_term_multibaggers": result["long_term"],
        "quick_gains": result["quick"],
        "top_20": [(s, round(v["combined"],1)) for s,v in result["all_ranked"]]
    }, indent=2))
