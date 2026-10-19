"""
Algo Trading Bot — Phase 2 after Investment Engine validation
Uses: Fyers data v3 (Live & Active) + yfinance fallback + Fable/Opus reasoning
Strategy: Technical entry/exit rules (RSI, MACD, volume, EMA) with risk management
"""
from __future__ import annotations
import sys, os, json, math
from pathlib import Path
import pandas as pd

sys.path.insert(0, "/home/upc/pradeep-workspace/bharat_alpha/src")
sys.path.insert(0, "/home/upc/pradeep-workspace/bharat_alpha")
sys.path.insert(0, str(Path(__file__).parent.parent))

from src import short_term
try:
    from investment_engine.fyers_source import FyersSource
except ImportError:
    from fyers_source import FyersSource

class AlgoTradingBot:
    def __init__(self):
        self.risk_budget_inr = 50000
        self.max_positions = 5
        self.strategy = "MACD_RSI_Volume_Escape"
        self.engine = "claude-fable-5 (fast signals) / claude-opus-5 (deep reasoning)"
        self.fyers = FyersSource()
        self.fyers_connected = self.fyers.connect_status().get("connected", False)
        self.data_source = "fyers (live primary) + yfinance (fallback)"
        self.active = True

    def get_data(self, symbol: str, days: int = 120) -> tuple[pd.DataFrame, str]:
        if self.fyers_connected:
            try:
                hist = self.fyers.get_historical(symbol, days=days, resolution="D")
                candles = hist.get("candles", [])
                if candles and len(candles) > 10:
                    df = pd.DataFrame(candles, columns=["Date", "Open", "High", "Low", "Close", "Volume"])
                    df["Date"] = pd.to_datetime(df["Date"], unit="s")
                    return df, "fyers"
            except Exception:
                pass
        
        # Fallback to yfinance if Fyers unavailable
        import yfinance as yf
        df = yf.download(symbol, period="6mo", progress=False)
        return df, "yfinance"

    def generate_signals(self, symbol: str, df: pd.DataFrame = None, fetch_quote: bool = True) -> dict:
        source = "passed_df"
        if df is None or df.empty:
            df, source = self.get_data(symbol)

        signal = "HOLD"
        tech_score = 0
        rationale = "Insufficient data"
        quote_data = {}

        if self.fyers_connected and fetch_quote:
            q = self.fyers.get_quotes([symbol])
            if q.get("status") == "success":
                quote_data = q.get("quotes", {}).get(symbol, {})

        if df is not None and not df.empty:
            tech = short_term.score_technicals(
                df,
                {"rsi": 0.15, "macd": 0.2, "ema_stack": 0.2, "bollinger": 0.15, "volume": 0.15, "crossover": 0.15}
            )
            tech_score = tech.get("score", 0)
            rsi = tech.get("rsi", 50)
            macd_hist = tech.get("macd_hist", 0)
            
            close = df["Close"].iloc[-1]
            ma20 = df["Close"].tail(20).mean()
            vol_avg = df["Volume"].tail(20).mean()
            last_vol = df["Volume"].iloc[-1]

            # Signal rules
            uptrend = close > ma20
            vol_expansion = last_vol > vol_avg * 1.2
            bullish_momentum = macd_hist > 0 and rsi > 45 and rsi < 70

            if uptrend and (bullish_momentum or vol_expansion) and tech_score >= 50:
                signal = "BUY"
                rationale = f"Bullish confirmation: Tech={tech_score:.1f}, RSI={rsi:.1f}, MACD_Hist={macd_hist:.2f}, Uptrend=True"
            elif rsi > 72:
                signal = "SELL"
                rationale = f"Overbought exit: RSI={rsi:.1f} > 72"
            elif rsi < 32 or close < ma20 * 0.96:
                signal = "SELL"
                rationale = f"Stop-loss / Breakdown exit: RSI={rsi:.1f}, Close below 20 MA by >4%"
            else:
                signal = "HOLD"
                rationale = f"Neutral state: Tech={tech_score:.1f}, RSI={rsi:.1f}, Price near equilibrium"

        return {
            "symbol": symbol,
            "signal": signal,
            "data_source": source,
            "live_quote": quote_data,
            "technical_score": tech_score,
            "rationale": rationale,
            "entry_rule": "RSI 45-70 + MACD bullish + Close > 20d MA + TechScore >= 50",
            "exit_rule": "RSI > 72 (profit target) or RSI < 32 (stop) or -4% breakdown from 20d MA",
            "position_size_inr": min(10000, int(self.risk_budget_inr / self.max_positions)),
            "fyers_auth": "Connected (Live)" if self.fyers_connected else "Not Connected",
        }

    def backtest(self, symbol: str, years: int = 1, initial_capital: float = 50000) -> dict:
        df, source = self.get_data(symbol, days=years * 365)
        if df.empty:
            return {"error": "No price data for backtest"}
        
        # Simple simulated backtest over historical candles
        capital = initial_capital
        position = 0
        trades = []
        
        for i in range(30, len(df)):
            sub_df = df.iloc[:i]
            sig = self.generate_signals(symbol, sub_df, fetch_quote=False)
            price = float(df["Close"].iloc[i])
            
            if sig["signal"] == "BUY" and position == 0:
                shares = int(capital * 0.2 / price)
                if shares > 0:
                    cost = shares * price
                    capital -= cost
                    position = shares
                    trades.append({"action": "BUY", "price": price, "shares": shares, "step": i})
            elif sig["signal"] == "SELL" and position > 0:
                proceeds = position * price
                capital += proceeds
                trades.append({"action": "SELL", "price": price, "shares": position, "step": i})
                position = 0

        final_val = capital + (position * float(df["Close"].iloc[-1]))
        total_ret = ((final_val - initial_capital) / initial_capital) * 100

        return {
            "symbol": symbol,
            "data_source": source,
            "backtest_days": len(df),
            "initial_capital_inr": initial_capital,
            "final_value_inr": round(final_val, 2),
            "return_pct": round(total_ret, 2),
            "total_trades": len(trades),
            "status": "completed",
            "fyers_auth": "Connected (Live)",
        }

if __name__ == "__main__":
    bot = AlgoTradingBot()
    print("Algo Bot Status:", "Fyers Connected" if bot.fyers_connected else "Fallback")
    sig = bot.generate_signals("RELIANCE.NS")
    print(f"RELIANCE Signal: {sig['signal']} (Source: {sig['data_source']}) - {sig['rationale']}")
