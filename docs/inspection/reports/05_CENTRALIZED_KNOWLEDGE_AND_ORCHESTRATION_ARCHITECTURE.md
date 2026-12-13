# Centralized Knowledge & Multi-Agent Orchestration Architecture
**Enterprise Technical Inspection Assessment**
**Scope**: Antigravity IDE, Claude Code CLI, OmniRoute Frontier Router, Nexus Telemetry, Context Budget Optimization  
**Inspection Status**: Finalized Enterprise Architecture  

---

## 1. Architectural Vision & Core Principles

This workspace implements a **Centralized Knowledge & Instruction Architecture (CKIA)** to keep multiple AI agents, gateways, and automated pipelines aligned without instruction drift or context bloat:

1. **Single Source of Truth (SSOT)**: Master directives reside in root `AGENTS.md` and `CLAUDE.md`.
2. **Tiered On-Demand Skill Routing**: Agents preload only 5 core invariant skills on initialization, loading domain skills on demand.
3. **Git Worktree Isolation**: Parallel agent feature sprints execute in `.claude/worktrees/*` to prevent working-tree collisions on `main`.

---

## 2. Centralized Knowledge Architecture (CKIA) Hierarchy

```mermaid
graph TD
    User["Developer / Operator"] --> Router["Prompt Master Engine (.agents/skills/prompt-master)"]

    subgraph "Level 0: Master Governance (Invariants)"
        AGMD["AGENTS.md (Root Directives)<br/>- OmniRoute & FastAPI Endpoints<br/>- Safety & Autonomy Gates<br/>- Root Hygiene & Credential Isolation"]
        CLMD["CLAUDE.md (Paired CLI Protocol)<br/>- Worktree Isolation<br/>- Model Aliases & API Mapping"]
    end

    subgraph "Level 1: Core Agentic Skills (Always In Context)"
        SK_SS["using-superpowers"]
        SK_SD["systematic-debugging"]
        SK_PM["prompt-master"]
        SK_KG["karpathy-guidelines"]
        SK_DL["accidental-data-loss-prevention"]
    end

    subgraph "Level 2: Domain Specialist Clusters (On-Demand)"
        D_TRD["Quant & Trading Cluster<br/>- BharatAlpha Invest & Trade<br/>- Options Greeks & OrderBlock"]
        D_CAR["Career Automation Cluster<br/>- GlobalCareer-AI-Engine<br/>- Relevance Scoring & Unit Tests"]
        D_FNT["Frontend & UI Cluster<br/>- impeccable / ui-ux-pro-max"]
        D_DAT["Data & Lakehouse Cluster<br/>- dbt / BigQuery / Fabric / PowerBI"]
        D_SEC["Reverse Eng & Quality Cluster<br/>- rea MCP / codehealth-mcp / security-review"]
    end

    subgraph "Level 3: Multi-Model Inference & Nexus Telemetry"
        OMR["OmniRoute (:20128)<br/>(520+ Models: Claude, GPT, Grok)"]
        FAG["Claude FastAPI Gateway (:8008)<br/>(/v1/* + /health + /nexus/*)"]
        NEX["Nexus Core & Bridge<br/>(Skill Catalog & Agent Sync)"]
    end

    Router --> AGMD
    AGMD --> SK_SS
    SK_SS --> D_TRD
    D_TRD --> OMR
    FAG --> OMR
    FAG --> NEX
```

---

## 3. Summary of Governance Directives
1. **Strict Root Hygiene**: No loose `.html`, `.xlsx`, `.csv`, `.parquet`, `.bak`, or `.db` files in the repository root.
2. **Credential & PII Isolation**: All API keys, SMTP passwords, and personal contact values live strictly in `.env` (git-ignored), with `.env.example` as the public contract.
3. **Pre-Flight Verification**: `./inspect --ci` and `unittest` checks verify hygiene, secret isolation, syntax compilation, and documentation integrity before pushing to `main`.
