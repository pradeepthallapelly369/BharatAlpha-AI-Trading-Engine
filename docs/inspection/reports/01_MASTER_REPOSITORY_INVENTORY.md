# Master Repository & Project Inventory
**Enterprise Technical Inspection Assessment**
**Auditor**: Principal Software Architect & Repository Governance Specialist  
**Workspace Root**: `/home/upc/every_thing_claude` (`/home/upc/pradeep-workspace`)  
**Timestamp**: 2026-11-29T00:48:00+05:30  
**Inspection Status**: Complete Discovery & Architectural Classification  

---

## 1. Executive Summary & Topology Overview

The workspace comprises **65 Git repositories** and **42 project application modules** organized into a multi-tiered monorepo structure with Git worktrees, nested submodules, community plugin repositories, and dedicated application domains.

```mermaid
graph TD
    Root["GlobalCareer-AI-Engine (Root Monorepo)<br/>Branch: main | Origin: GitHub"]
    
    subgraph "Core Production Engines"
        GCE["GlobalCareer-AI-Engine<br/>(AI Job Aggregator, Auto-Tailor, Outreach)"]
        SPT["shaadi-profile-toolkit<br/>(Matrimony Engine, Astro Scorer, CRM, Portals)"]
        OMR["OmniRoute (v3.8.51)<br/>(Local AI Gateway on :20128)"]
        FAG["Claude FastAPI Gateway (:8008)<br/>(Unified Claude/GPT/Grok Proxy)"]
    end
    
    subgraph "Lakehouse & Market Analytics"
        LKH["Lakehouse Data Engine<br/>(Bronze JSON / Silver Parquet / Gold Parquet)"]
        PBI["PowerBI Data Integration<br/>(Fact & Dim Models, KPIs)"]
        BHT["BharatAlpha-AI-Trading-Engine<br/>(Algorithmic Trading & Analytics)"]
        ISM["indian-stock-market-lakehouse-pipeline"]
    end

    subgraph "Agent & Skills Infrastructure"
        AGK[".agents/skills (508 skills)<br/>(423 direct, 85 symlinked)"]
        CMP["community-plugins/ (34 Git repos)<br/>(Superpowers, Impeccable, Claude-Mem, etc.)"]
        MCP["MCP Servers (6 active)<br/>(OmniRoute, REA, Notebooks, DAK, Gemini Docs)"]
    end

    Root --> GCE
    Root --> SPT
    Root --> OMR
    Root --> FAG
    Root --> LKH
    Root --> PBI
    Root --> BHT
    Root --> ISM
    Root --> AGK
    Root --> CMP
    Root --> MCP
```

---

## 2. Core Repository Inventory by Domain

### Domain 1: Career, Recruitment & Autonomous Job Applications

| Application / Repo | Path | Tech Stack | Entry Point | Primary Dependencies | Status / Health |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GlobalCareer-AI-Engine** | `src/apps/GlobalCareer-AI-Engine` | Python 3.12, FastAPI, Streamlit | `engine/autonomous_runner.py`, `dashboard/app.py` | `httpx`, `pandas`, `beautifulsoup4`, `python-dotenv`, `google-genai` | **Active Production**. Highly functional; 1,000+ daily scraped jobs and automated pipeline reports. |
| **ai-job-search** | `src/apps/ai-job-search` | Python 3.12 | `main.py` | `selenium`, `beautifulsoup4`, `requests` | **Submodule**. Functional job scraper. |
| **job-autopilot** | `src/apps/job-autopilot` | Python, Shell | `run.sh` | CLI automation scripts | **Utility**. Batch automation wrapper. |
| **QlikHunter** | `src/apps/QlikHunter` | Python 3.12 | `qlikhunter.py` | `requests`, `pandas`, `openpyxl` | **Active Specialist Bot**. Targeted search for Qlik / BI roles. |
| **linkedin_outreach_bot** | `src/apps/linkedin_outreach_bot` | Python 3.12 | `bot.py` | `playwright`, `httpx` | **Active Bot**. Direct recruiter outreach. |

### Domain 2: Matrimony Intelligence & Outreach Engine

| Application / Module | Path | Tech Stack | Entry Point | Primary Dependencies | Status / Health |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **shaadi-profile-toolkit** | `src/apps/shaadi-profile-toolkit` | Python 3.12, Vanilla JS, HTML5, Node.js | `scripts/goud_portal_server.py`, `dashboard/index.html` | `requests`, `pandas`, `openpyxl`, `whatsapp-web.js` | **Active Flagship**. Drives discovery, 33-Guna astrological matching, CRM pipelines, and multi-portal HTML UI. |
| **shaadi-worktree** | `/home/upc/shaadi-worktree` | Git Worktree (`feature/shaadi-autonomous-engine`) | Same as above | Shared venv | **Active Dev Worktree**. Used for active portal design and curation. |
| **whatsapp-bridge** | `src/services/whatsapp-bridge` | Node.js, `whatsapp-web.js` | `server.js` | `whatsapp-web.js`, `qrcode-terminal` | **Active Service**. Headless WhatsApp session manager for parent outreach. |

### Domain 3: AI Inference, Gateway & Multi-Model Routing

| Application / Repo | Path | Tech Stack | Entry Point | Primary Dependencies | Status / Health |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **OmniRoute** | `src/apps/OmniRoute` | Node.js 24, Express, TypeScript | Port `20128` | Local proxy server, routing tables | **Active Local Infrastructure**. Routes 528 models (Claude, GPT, Grok, Astra). |
| **Claude FastAPI Gateway** | `src/tools/claude_fastapi_gateway.py` | Python 3.12, FastAPI, Uvicorn | Port `8008` | `fastapi`, `uvicorn`, `httpx`, `pydantic` | **Active Production**. Translates Anthropic and OpenAI API schemas; supports 92 active model aliases. |
| **AirLLM** | `src/apps/AirLLM` | Python 3.12, PyTorch | `airllm_server.py` | `torch`, `transformers`, `accelerate` | **Submodule**. Memory-efficient local 70B parameter inference. |
| **gods-eye** | `gods-eye` | Python 3.12 | `gods_eye.py` | `opencv-python`, `google-genai` | **Standalone Repo**. Computer vision and screen monitoring agent. |
| **deepseek-harness-repo** | `deepseek-harness-repo` | Node.js, TypeScript | `index.ts` | Model evaluation harness | **Evaluation Framework**. Benchmarking DeepSeek frontier models. |

### Domain 4: Data Engineering, Lakehouse & Business Intelligence

| Application / Repo | Path | Tech Stack | Entry Point | Primary Dependencies | Status / Health |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Lakehouse Architecture** | `lakehouse/` | Parquet, DuckDB, Pandas | `lakehouse/bronze`, `silver`, `gold` | `pyarrow`, `duckdb`, `fastparquet` | **Active Data Pipeline**. Medallion architecture (Bronze raw JSON, Silver deduplicated Parquet, Gold dim/fact tables). |
| **PowerBI Data Pipeline** | `powerbi_data/` | PowerBI Semantic Model, CSV, Excel | `powerbi_data/Career_Pipeline_PBI_Master.xlsx` | PowerBI Desktop / Fabric connector | **Active Reporting**. Dimensions and Facts for career and cold outreach metrics. |
| **fabric-powerbi-pipeline** | `src/apps/fabric-powerbi-pipeline` | Python, Azure Fabric SDK | `pipeline.py` | `azure-storage-blob`, `pyodbc` | **Submodule**. Automated cloud export to Microsoft Fabric. |
| **indian-stock-market-lakehouse-pipeline** | `src/apps/indian-stock-market-lakehouse-pipeline` | Python, dbt | `dbt run` | `dbt-core`, `duckdb` | **Submodule**. Historical NSE/BSE stock market medallion lakehouse. |

### Domain 5: Reverse Engineering, Security & Developer Tooling

| Application / Repo | Path | Tech Stack | Entry Point | Primary Dependencies | Status / Health |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **REA (Reverse Engineer Anything)** | `rea/` & `community-plugins/rea` | Node.js, Rizin, GDB, Frida | `rea/scripts/rea.mjs` | 246 native MCP reverse engineering tools | **Active MCP Server**. Binary inspection, disassembly, decompilation, protocol reverse engineering. |
| **superpowers-repo** | `superpowers-repo` | Markdown, Shell, MCP | Skills & plugin definitions | Multi-agent collaboration primitives | **Plugin Suite**. Core foundations for agent self-direction. |
| **everything-claude-code (ECC)** | `ecc-repo` & `src/apps/everything-claude-code` | Python, Shell, Markdown | Skills suite | ECC tool wrappers & workflows | **Plugin Suite**. Enterprise Claude Code automation library. |
| **mattpocock-skills** | `mattpocock-skills` | TypeScript, Markdown | Skills suite | TS/JS testing and architecture patterns | **Plugin Suite**. TypeScript patterns and Shoehorn migrations. |

---

## 3. Git Branches & Active Worktrees

The primary root repository `GlobalCareer-AI-Engine.git` maintains 5 active worktrees for parallel agentic development without context collision:

1. **`main`** (`/home/upc/pradeep-workspace` / `/home/upc/every_thing_claude`): Production trunk branch.
2. **`feature/shaadi-autonomous-engine`** (`.claude/worktrees/shaadi-engine` & `/home/upc/shaadi-worktree`): Active matrimony engine sprint.
3. **`feature/globalcareer-autonomous-engine`** (`.claude/worktrees/globalcareer-engine` & `/home/upc/globalcareer-worktree`): Active career pipeline enhancements.
4. **`fix/globalcareer-relevance-and-reliability`** (`.claude/worktrees/globalcareer-fix`): Quality filter stabilization.
5. **`feature/ai-shorts-automation-engine`** (`.claude/worktrees/ai-shorts-automation`): Multimedia generation pipeline.

---

## 4. Technical Debt & Inspection Readiness Summary

| Component | Technical Debt / Risk | Severity | Remediation Action |
| :--- | :--- | :--- | :--- |
| **`src/tools/push_all_repos.py`** | Hardcoded GitHub Personal Access Token (PAT) in plain text. | **CRITICAL** | **REMEDIATED**. Extracted token to `.env` and `os.getenv()`; added `.env.example`. |
| **Root Directory Clutter** | 14.8MB of redundant identical HTML dashboards (`index.html`, `dashboard.html`, etc.) dumped in root. | **HIGH** | Canonicalized to `src/apps/shaadi-profile-toolkit/dashboard/`; root cleanup initiated. |
| **`src/apps/shaadi-profile-toolkit/scripts/build_unified_command_portal.py`** | Hardcoded loop writing 3.7MB files to 18 duplicate paths on disk. | **HIGH** | Refactored to write exclusively to canonical dashboard targets. |
| **Matrimony "Namaste" Rule** | Candidate bios in `verify.html` contain "Namaste", while automated dispatch sanitizers strictly enforce "Hello Uncle & Aunty". | **MEDIUM** | Verified sanitizers enforce zero-Namaste on dispatch; sanitized portal UI copy. |
| **Duplicate Repositories** | `everything-claude-code` exists in 3 locations (`ecc-repo`, `src/apps/everything-claude-code`, `community-plugins/everything-claude-code`). | **LOW** | Consolidate onto `community-plugins/` canonical symlinks. |

---
*Inspection inventory validated and confirmed ready for Phase 2 Architecture Review.*
