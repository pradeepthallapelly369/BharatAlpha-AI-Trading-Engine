# BharatAlpha AI & Autonomous Engineering Platform — Pradeep Thallapelly

[![Technical Inspection](https://img.shields.io/badge/Technical%20Inspection-6%2F6%20Gates%20Passed-10b981?style=for-the-badge)](docs/inspection/index.html)
[![Python 3.12](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://reactjs.org/)
[![Security](https://img.shields.io/badge/Security-Isolated%20.env%20%280%20Leaks%29-38bdf8?style=for-the-badge)](docs/inspection/reports/03_CODE_QUALITY_AND_SECURITY_AUDIT.md)

> **Unified portfolio repository showcasing institutional quantitative trading systems, multi-model AI gateway orchestration, data lakehouse modeling, and automated CI governance.**

**Author:** Pradeep Thallapelly — Senior Data Engineer & AI Systems Architect  
**GitHub:** [pradeepthallapelly369](https://github.com/pradeepthallapelly369) · **LinkedIn:** [pradeep-thallapelly](https://linkedin.com/in/pradeep-thallapelly-890b17312) · **Email:** pradeep.thallapelly369@outlook.com

---

## Core Systems & Architecture

```
┌──────────────────────────────────────────────────────────────────────────────────────┐
│                   UNIFIED AI, QUANT & DATA ENGINEERING PLATFORM                      │
│                                                                                      │
│  ┌────────────────────────────────────┐   ┌───────────────────────────────────────┐  │
│  │  📈 BHARAT ALPHA INVEST (:8000)    │   │  ⚡ BHARAT ALPHA TRADE (:8001)         │  │
│  │  • Multi-Agent Equity Research     │   │  • Black-Scholes Greeks & IV Engine   │  │
│  │  • VCP & Fundamental Screeners     │   │  • OrderBlock & Breadth Screener      │  │
│  │  • Mutual Funds, SGB & Bond Matrix │   │  • Multi-Leg Strategy Payoff Builder  │  │
│  │  • Portfolio & SIP Step-Up Models  │   │  • Fyers & Zerodha Broker Connectors  │  │
│  └────────────────────────────────────┘   └───────────────────────────────────────┘  │
│                                                                                      │
│  ┌────────────────────────────────────┐   ┌───────────────────────────────────────┐  │
│  │  🌐 NEXUS & OMNIROUTE GATEWAY      │   │  📊 DATA & CAREER AUTOMATION          │  │
│  │  • FastAPI Proxy (:8008)           │   │  • GlobalCareer-AI-Engine (Sourcing,  │  │
│  │  • OmniRoute Router (:20128)       │   │    Weighted Scoring, Naukri/LI Sync)  │  │
│  │  • /health & /nexus/* Telemetry    │   │  • Star-Schema & Delta Lakehouse DDL  │  │
│  │  • 520+ Model Catalog & MCP Server │   │  • Unit Tests + CI Governance Gates   │  │
│  └────────────────────────────────────┘   └───────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 1. BharatAlpha AI (`bharat_alpha/` & `bharat_alpha_trade/`)

Dual-application quantitative equity research and algorithmic options trading platform built for Indian capital markets (NSE/BSE).

- **BharatAlpha Invest** (`bharat_alpha/backend/main.py`, React UI on `:5175`, API on `:8000`):
  - **Multi-Agent Research Hub** (`agent_hub.py`, `tauric_research.py`): Synthesizes fundamental metrics (ROE, ROCE, P/E, PEG, Debt/Equity) with quantitative screening.
  - **Technical & VCP Screener** (`screener.py`, `technicals.py`): Screens NSE universes using Mark Minervini Volatility Contraction Pattern (VCP), 20/50/200 EMA trends, and momentum filters.
  - **Asset & Fixed-Income Suite** (`mutual_funds.py`, `commodities_bonds.py`, `portfolio_advisor.py`, `backtester.py`): Mutual fund CAGR/AUM screening, Sovereign Gold Bonds, G-Sec yields, and backtesting.
- **BharatAlpha Trade** (`bharat_alpha_trade/backend/main.py`, React UI on `:5174`, API on `:8001`):
  - **Black-Scholes Greeks Engine** (`options_greeks.py`): Real-time Delta, Gamma, Theta, Vega, Rho, and Newton-Raphson Implied Volatility (IV) across NIFTY and BANKNIFTY chains.
  - **OrderBlock & Market Breadth Screener** (`orderblock_screener.py`): Supply/demand order blocks, OI buildup classification (`LONG BUILD-UP`, `SHORT BUILD-UP`, `LONG UNWINDING`, `SHORT COVERING`), and automated risk/reward trade plans.
  - **Multi-Leg Strategy & Execution** (`options_strategies.py`, `swarm_simulator.py`, `broker/fyers_connector.py`, `broker/zerodha_connector.py`): Preset multi-leg payoff builders with paper and live broker execution connectors.

---

## 2. Nexus & OmniRoute Multi-Model AI Gateway (`src/tools/`)

Unified local AI routing, skill indexing, and multi-agent telemetry layer:

- **Claude FastAPI Gateway** (`src/tools/claude_fastapi_gateway.py`, port `8008`): OpenAI- and Anthropic-compatible completions proxy with `/health` diagnostics and `/nexus/*` endpoints (`/nexus/status`, `/nexus/skills`, `/nexus/service/{action}/{service_id}`, `/nexus/sync`).
- **Nexus Core & Chat Bridge** (`src/tools/nexus_core.py`, `nexus_dashboard.py`, `nexus_chat_bridge.py`, `src/apps/bharat_alpha/nexus/bridge_daemon.py`): Indexes modular skills (`config/central_skills_catalog.json`), tracks worktree/service health, and bridges multi-agent sessions.
- **Model Catalog & MCP Integration** (`src/model-catalog/models.json`, `mcp_omniroute_server.py`, `src/tools/ask_astra.py`, `ask_model.py`): Standardizes routing across 520+ indexed models via OmniRoute (`127.0.0.1:20128`).

---

## 3. GlobalCareer AI Engine & Lakehouse Modeling (`src/apps/GlobalCareer-AI-Engine/`, `powerbi_data/`)

Production automation pipeline and dimensional analytics architecture:

- **Autonomous Sourcing & Matching** (`engine/sourcing_hub.py`, `engine/matching_engine.py`, `engine/naukri_daily_activity.py`): Aggregates roles, parses experience bands, and scores skill fit deterministically.
- **Outreach, Profile Sync & Health Audits** (`engine/cold_emailer.py`, `engine/linkedin_profile_updater.py`, `engine/daily_health_audit.py`): Enforces mandatory PDF resume attachments, structured logging, and automated health checks.
- **Star-Schema Semantic Model** (`powerbi_data/PowerBI_Semantic_Model_Guide.md`, `powerbi_data/delta_lakehouse/lakehouse_schema.sql`): Dimensional SQL DDL (`Dim_Date`, `Dim_Jobs`, `Dim_Contacts`, `Fact_Applications`, `Fact_ColdEmails`) designed for Delta Lakehouse and Power BI reporting.

---

## 4. Enterprise Pre-Flight Governance & Inspection Gates

Every commit and pull request is validated by a 6-gate automated inspection runner (`./inspect`, `Makefile`, `.githooks/pre-commit`, and `.github/workflows/workspace_inspection_gate.yml`):

| Gate | Scope | Verification |
| :--- | :--- | :--- |
| **1. Root Hygiene** | Repository root cleanliness | Zero loose `.html`, `.xlsx`, `.csv`, `.parquet`, `.bak`, or `.db` clutter |
| **2. Secret Isolation** | Credential leak prevention | Regex token scan across tracked files + `.env` gitignore + `.env.example` |
| **3. AI Gateways** | Local inference health | FastAPI (`:8008`) & OmniRoute (`:20128`) checks (CI-aware) |
| **4. Code Quality & PII** | Syntax & privacy guard | `py_compile` on core tooling + zero personal phone PII in tracked files |
| **5. Skills & CKIA** | Agent architecture | Tiered skill routing in `AGENTS.md` and `.agents/skills` index |
| **6. Documentation Hub** | Audit & portal integrity | 5 architecture/security reports + interactive `docs/inspection/index.html` |

---

## Repository Structure

```text
.
├── bharat_alpha/                  # BharatAlpha Invest (FastAPI backend + React/Vite UI)
├── bharat_alpha_trade/            # BharatAlpha Trade (Options Greeks, OrderBlock, Brokers)
├── src/
│   ├── apps/
│   │   ├── GlobalCareer-AI-Engine/ # Job sourcing, scoring, outreach & unittest suite
│   │   ├── Antigravity-Bridge/    # Multi-worktree orchestration hub
│   │   ├── QlikHunter/            # Targeted BI/Qlik contract discovery submodule
│   │   └── ...                    # Additional modular submodules (.gitmodules)
│   ├── tools/                     # FastAPI gateway, Nexus core/dashboard, workspace inspector
│   └── model-catalog/             # 520+ indexed LLM catalog (models.json)
├── powerbi_data/                  # Power BI semantic model guide & Delta Lakehouse SQL DDL
├── docs/
│   ├── inspection/                # Executive inspection portal & 5 technical audit reports
│   └── notes/                     # Deployment, operational, and engineering notes
├── scripts/                       # Inspection portal generator & analytics utilities
├── .github/workflows/             # CI pre-flight inspection gate
├── AGENTS.md / CLAUDE.md          # Multi-agent orchestration & CLI cowork protocols
├── Makefile / inspect             # Pre-flight verification & cache management
└── launch_all.sh                  # One-command BharatAlpha Invest & Trade launcher
```

---

## Quick Start & Verification

```bash
# 1. Configure local environment
cp .env.example .env

# 2. Run pre-flight governance & hygiene inspection
./inspect --ci
make test-ci

# 3. Run GlobalCareer unit tests
./src/apps/GlobalCareer-AI-Engine/venv/bin/python -m unittest discover -s src/apps/GlobalCareer-AI-Engine/tests -p "test_*.py" -v

# 4. Launch BharatAlpha Invest (:5175 / :8000) & BharatAlpha Trade (:5174 / :8001)
chmod +x launch_all.sh
./launch_all.sh
```
