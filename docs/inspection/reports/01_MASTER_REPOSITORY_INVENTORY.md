# Master Repository & Project Inventory
**Enterprise Technical Inspection Assessment**
**Auditor**: Principal Software Architect & Repository Governance Specialist  
**Scope**: Multi-Engine AI, Algorithmic Trading, Data Engineering & Automation Monorepo  
**Inspection Status**: Complete Discovery & Architectural Classification  

---

## 1. Executive Summary & Topology Overview

This workspace organizes production-grade AI systems, quantitative trading platforms, autonomous career-automation engines, data lakehouse architectures, and multi-model agent gateways into a structured, inspection-gated monorepo.

```mermaid
graph TD
    Root["BharatAlpha-AI-Trading-Engine (Monorepo Trunk)<br/>Branch: main | Pre-Flight Gated"]

    subgraph "Core Production Engines"
        BHT["BharatAlpha AI (Invest & Trade)<br/>(Equity Research, Options Greeks, OrderBlock)"]
        GCE["GlobalCareer-AI-Engine<br/>(Job Aggregator, Scoring, Outreach, Tests)"]
        OMR["OmniRoute & Nexus Core<br/>(Local AI Gateway & Service Telemetry)"]
        FAG["Claude FastAPI Gateway (:8008)<br/>(Unified Claude/GPT/Grok Proxy + /health)"]
    end

    subgraph "Lakehouse & Market Analytics"
        PBI["PowerBI Semantic Model Guide<br/>(Star Schema & Delta Lakehouse DDL)"]
        FAB["fabric-powerbi-pipeline<br/>(Azure Fabric Analytics Export)"]
        ISM["indian-stock-market-lakehouse-pipeline<br/>(NSE/BSE Medallion dbt Lakehouse)"]
    end

    subgraph "Agent & Skills Infrastructure"
        AGK[".agents/skills (500+ modular skills)<br/>(Tiered Skill Routing via AGENTS.md)"]
        CMP["community-plugins/<br/>(Superpowers, Impeccable, ECC, REA)"]
        MCP["MCP Servers<br/>(OmniRoute, REA, Notebooks, DAK, Gemini Docs)"]
    end

    Root --> BHT
    Root --> GCE
    Root --> OMR
    Root --> FAG
    Root --> PBI
    Root --> FAB
    Root --> ISM
    Root --> AGK
    Root --> CMP
    Root --> MCP
```

---

## 2. Core Repository Inventory by Domain

### Domain 1: Quantitative Finance & Algorithmic Trading
| Application / Repo | Path | Tech Stack | Entry Point | Status |
| :--- | :--- | :--- | :--- | :--- |
| **BharatAlpha Invest** | `bharat_alpha/` | Python, FastAPI, React, Vite | `bharat_alpha/backend/main.py` | **Active Platform** — Multi-agent equity research, VCP & fundamental screeners, mutual funds & bond analytics. |
| **BharatAlpha Trade** | `bharat_alpha_trade/` | Python, FastAPI, React, Vite | `bharat_alpha_trade/backend/main.py` | **Active Platform** — Black-Scholes Greeks, OrderBlock screener, multi-leg payoff engine, Fyers/Zerodha broker connectors. |
| **TradingAgents** | `src/apps/TradingAgents` | Python | Submodule | **Submodule** — Multi-agent financial trading framework. |

### Domain 2: Career, Recruitment & Autonomous Job Automation
| Application / Repo | Path | Tech Stack | Entry Point | Status |
| :--- | :--- | :--- | :--- | :--- |
| **GlobalCareer-AI-Engine** | `src/apps/GlobalCareer-AI-Engine` | Python 3.12, SQLite, Playwright, ReportLab | `main.py`, `job_hunter.py` | **Active Production** — Multi-source job ingestion, weighted skill scoring, Naukri/LinkedIn activity sync, health audit & unit tests. |
| **QlikHunter** | `src/apps/QlikHunter` | Python 3.12 | Submodule | **Active Specialist Bot** — Targeted Qlik & BI contract discovery. |
| **linkedin_outreach_bot** | `src/apps/linkedin_outreach_bot` | Python 3.12 | `outreach_campaign.py` | **Active Bot** — Throttled recruiter outreach automation. |

### Domain 3: AI Inference, Gateway & Multi-Model Routing
| Application / Repo | Path | Tech Stack | Entry Point | Status |
| :--- | :--- | :--- | :--- | :--- |
| **OmniRoute** | `src/apps/OmniRoute` | Node.js, TypeScript | Port `20128` | **Active Local Router** — Routes 520+ models (Claude, GPT, Grok, Astra). |
| **Claude FastAPI Gateway** | `src/tools/claude_fastapi_gateway.py` | Python 3.12, FastAPI, httpx | Port `8008` | **Active Production** — OpenAI/Anthropic compatible proxy with `/health` and `/nexus/*` telemetry routes. |
| **Nexus Core & Bridge** | `src/tools/nexus_core.py`, `src/apps/bharat_alpha/nexus/` | Python 3.12, SQLite | `nexus_dashboard.py` | **Active Orchestrator** — Skill catalog indexing, service status, and multi-agent chat sync. |
| **Antigravity-Bridge** | `src/apps/Antigravity-Bridge` | Python 3.12 | `antigravity_hub.py` | **Active Bridge** — Multi-worktree agent coordination config. |

### Domain 4: Data Engineering, Lakehouse & Business Intelligence
| Application / Repo | Path | Tech Stack | Entry Point | Status |
| :--- | :--- | :--- | :--- | :--- |
| **PowerBI Semantic Model** | `powerbi_data/` | SQL DDL, Markdown | `PowerBI_Semantic_Model_Guide.md` | **Active Schema** — Star-schema semantic model & Delta Lakehouse DDL (`lakehouse_schema.sql`). |
| **fabric-powerbi-pipeline** | `src/apps/fabric-powerbi-pipeline` | Python, Azure Fabric | Submodule | **Submodule** — Automated Fabric pipeline integration. |
| **indian-stock-market-lakehouse-pipeline** | `src/apps/indian-stock-market-lakehouse-pipeline` | Python, dbt, DuckDB | Submodule | **Submodule** — Medallion NSE/BSE lakehouse pipeline. |

---

## 3. Technical Debt & Hygiene Remediation Summary
| Component | Finding | Severity | Remediation |
| :--- | :--- | :--- | :--- |
| **Credential Isolation** | Hardcoded token previously in `push_all_repos.py` | **CRITICAL** | **REMEDIATED** — Extracted to `.env` via `os.getenv()`; `.env.example` added. |
| **PII & Personal Data Exclusion** | Personal trackers, contacts, and phone literals in public trunk | **HIGH** | **REMEDIATED** — Untracked personal datasets via `.gitignore`; scrubbed phone literals to `CANDIDATE_PHONE` env var. |
| **Root Directory Clutter** | Loose generated HTML portals and `.xlsx`/`.bak` artifacts in root | **HIGH** | **REMEDIATED** — Quarantined locally to `archive/` and enforced via `./inspect --ci`. |
