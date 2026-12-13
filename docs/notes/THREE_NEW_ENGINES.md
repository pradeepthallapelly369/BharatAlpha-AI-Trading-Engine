# Three New Engines & Integrations

Documentation for the 3 Instagram Reel tools and workflows integrated into the workspace:

---

## 1. Paperclip AI (`community-plugins/paperclip-ai`)
- **Source Reel**: [https://www.instagram.com/reels/DfJW6URh_rv/](https://www.instagram.com/reels/DfJW6URh_rv/) (rahuliyer.ai)
- **Repository**: [https://github.com/paperclipai/paperclip.git](https://github.com/paperclipai/paperclip.git)
- **Local Path**: [community-plugins/paperclip-ai](file:///home/upc/every_thing_claude/community-plugins/paperclip-ai)
- **Concept**: Open-source multi-agent company orchestration control plane.
  - Allows you to act as the Board of Directors, hire an AI CEO, CTO, software developers, and growth marketers.
  - Decomposes high-level strategic company objectives into atomic sub-tasks with strict approval checkpoints.
  - Features per-agent spending budgets, token governance, and persistent Markdown state logs (`AGENTS.md`, `SOUL.md`, `HEARTBEAT.md`, `TOOLS.md`).
- **Installed Skills (Symlinked into `.agents/skills/`)**:
  - `paperclip`: Main multi-agent company orchestrator
  - `paperclip-board`: Direct Board of Directors communication interface
  - `paperclip-create-agent`: Autonomous agent creation and hiring pipeline
  - `paperclip-converting-plans-to-tasks`: Plan decomposition into actionable tasks
  - `para-memory-files`: PARA system & persistent markdown state management
  - `agentmail`, `complain`, `slack`, `suggestion-box`: Team communications suite

---

## 2. J.A.R.V.I.S. Desktop Voice Assistant (`community-plugins/jarvis-assistant`)
- **Source Reel**: [https://www.instagram.com/reels/DdMCUhWAwjg/](https://www.instagram.com/reels/DdMCUhWAwjg/) (nicholas.puru)
- **Repository**: [https://github.com/adewaskar/jarvis.git](https://github.com/adewaskar/jarvis.git)
- **Local Path**: [community-plugins/jarvis-assistant](file:///home/upc/every_thing_claude/community-plugins/jarvis-assistant)
- **Concept**: Local Iron Man holographic voice assistant powered by Claude Code headless brain + ElevenLabs voice bridge.
  - **Interface**: React + Vite + Three.js + Custom GLSL shaders for a glowing Arc Reactor particle HUD.
  - **Voice Integration**: ElevenLabs voice synthesis (British "George" voice or browser Web Speech fallback) + wake-word detection ("Hey Jarvis").
  - **Capabilities**: Daily calendar morning briefing, revenue tracking, email triage, and Chrome automation.
- **Verification Status**:
  - `npm install` completed cleanly (0 errors).
  - `npm run build` compiled successfully to production bundle in `dist/`.

---

## 3. OrderBlock Screener & Market Breadth Strategy (`BharatAlpha-AI-Trading-Engine`)
- **Source Reel**: [https://www.instagram.com/reels/De1RTmoAhjU/](https://www.instagram.com/reels/De1RTmoAhjU/) (shubhamtradingcoach)
- **Engine Path**: [orderblock_screener.py](file:///home/upc/every_thing_claude/src/apps/BharatAlpha-AI-Trading-Engine/bharat_alpha_trade/backend/engine/orderblock_screener.py)
- **Concept**: Institutional Order Block & Market Breadth Stock Selection Engine for 213 NSE F&O stocks.
  - **Market Breadth Scanner**: Real-time ratio of Bullish vs Bearish stocks across all 213 F&O symbols (e.g. 7 Bullish vs 206 Bearish indicates heavy short day).
  - **Derivatives Buildup Classification**: Identifies `LONG BUILD-UP`, `SHORT BUILD-UP`, `LONG UNWINDING`, and `SHORT COVERING` based on Open Interest and Price delta.
  - **Order Block Zones**: Calculates high-probability Supply and Demand zones, intraday VWAP, Support levels (S1, S2), and Resistance levels (R1–R4).
  - **Strict Top 3 Filter**: Ranks stocks by conviction score and enforces trading ONLY the Top 3 candidates aligned with dominant breadth (e.g. HAVELLS #1 Bear -5.64%, SAGILITY #2 Bear -4.08%, GAIL #3 Bear -3.88%; excludes NHPC #4 Bear).
  - **Automated Trade Plan**: Generates exact entry zones, stop loss, targets (R:R >= 1:2.5), lot sizing, and ATM Options contracts (e.g. HAVELLS 1010 PE).

---

## 4. J.A.R.V.I.S. Desktop App & Workspace Sync
- **Desktop Launcher**: [JARVIS.desktop](file:///home/upc/Desktop/JARVIS.desktop)
- **App Icon**: [jarvis.png](file:///home/upc/.local/share/icons/jarvis.png)
- **Unified Launcher**: [launch_desktop.sh](file:///home/upc/every_thing_claude/community-plugins/jarvis-assistant/launch_desktop.sh)
- **Synchronized Capabilities**:
  - Bound to `/home/upc/every_thing_claude` with file read/write permissions.
  - Linked to all active MCP servers (`rea`, `omniroute-models`, `notebooks`, `data-agent-kit`).
  - Integrated with [Antigravity Voice Agent](file:///home/upc/every_thing_claude/src/apps/antigravity-voice-agent).
  - Port isolated on `5180` to prevent collisions with `ceo_monitor`.
