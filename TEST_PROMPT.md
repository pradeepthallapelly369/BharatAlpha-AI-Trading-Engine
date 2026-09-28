=== TEST PROMPT FOR SCREEN-ACCESS AGENT ===
Agent with screen/browser access: test full Bharat Alpha workflow end-to-end.

WORKSPACE: /home/upc/pradeep-workspace (main branch, commits ready)

1. OPEN SCREEN TESTS (test BOTH apps — you have screen access):
   a. Bharat Alpha Vite frontend: http://localhost:5173/
   b. Our live dashboard: file:///home/upc/pradeep-workspace/web_dashboard/index.html (or serve via python3 -m http.server)
   c. Verify both show consistent data (Fyers live quotes, algo signals)
   b. Verify live Fyers data shown (RELIANCE 1226 +0.56%, TCS 2082 -0.24%)
   c. Verify LIVE badge active (green pulse)
   d. Verify algo signal: RELIANCE SELL / TCS HOLD
   e. Verify portfolio table (₹50K budget, 5 positions)

2. FUNCTIONAL TESTS (run commands):
   a. Fyers connection: python3 -c "from investment_engine.fyers_source import FyersSource; print(FyersSource().connect_status())"
      Expected: {'status':'Connected','connected':True}
   b. Investment screen: python3 -c "from investment_engine.investment_engine import InvestmentEngine; e=InvestmentEngine(); r=e.screen(); print('Top picks:', len(r['top_picks'])); print('Engine:', r['engine'])"
   c. Algo bot: python3 algo_trading_bot/algo_bot.py
      Expected: "Algo Bot Status: Fyers Connected" + signal output
   d. Live quote: python3 -c "from investment_engine.fyers_source import FyersSource; f=FyersSource(); q=f.get_quotes(['RELIANCE.NS','TCS.NS']); print('Quotes fetched:', q.get('status'))"

3. BUG/PERFORMANCE CHECKS:
   a. Does Fyers auth expire (token has exp 1790555400)? Check if still connected.
   b. Check if .env token is present and not placeholder (<complete_oauth_first>).
   c. Verify yfinance fallback works when Fyers unavailable (simulate by renaming .env temporarily — restore after).
   d. Check if algo bot backtest runs without crash (backtest("RELIANCE.NS", years=1)).
   e. Check web server (fyers_auth_callback.py) still running on port 8001.
   f. Check if investment_engine.py uses correct NSE symbols (not delisted ones).

4. REPORT FORMAT (give me back in 10 lines or less):
   - Status: [PASS / FAIL / PARTIAL]
   - Screen: [PASS / FAIL] — describe what you saw
   - API: [PASS / FAIL] — connection + quotes
   - Engine: [PASS / FAIL] — screen results
   - Bot: [PASS / FAIL] — signal + backtest
   - Bugs found: list any errors/messages
   - Recommendation: [Continue / Fix / Skip]

SAFEGUARDS (DO NOT BREAK):
- Do NOT delete .env (contains secret token)
- Do NOT commit .env to git
- Do NOT modify fyers_auth_callback.py unless broken
- If anything fails, stop and report — don't fix silently

QUESTIONS FOR YOU (agent with screen):
- Is dashboard clearly showing live data?
- Is Fyers connection verified?
- Any errors in browser console (F12)?
- Is algo bot generating signals correctly?
