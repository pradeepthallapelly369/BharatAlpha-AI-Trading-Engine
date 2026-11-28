# Centralized Knowledge & Multi-Agent Orchestration Architecture
**Enterprise Technical Inspection Assessment**
**Auditor**: Principal AI Agent Architect & Systems Engineering Specialist  
**Scope**: Antigravity IDE, Claude Code CLI, Gemini 3.8 Flash/Pro, OmniRoute Frontier Router, Context Budget Optimization  
**Timestamp**: 2026-11-29T00:56:00+05:30  
**Inspection Status**: Finalized Enterprise Architecture  

---

## 1. Architectural Vision & Core Principles

To prepare the workspace for enterprise inspection and continuous autonomous operations, we establish a **Centralized Knowledge & Instruction Architecture (CKIA)**.

Previously, individual AI tools (Claude Code CLI, Antigravity IDE, OpenAI/Grok via OmniRoute, and bash automation scripts) operated with fragmented context, risking:
1. **Instruction Drift**: Different agents interpreting safety or matrimony rules differently.
2. **Context Window Exhaustion**: Blindly loading 508 skills into an agent's system prompt (60,000+ tokens wasted).
3. **Redundant Execution**: Parallel agents editing the same files without worktree isolation.

### The Three CKIA Invariants:
1. **Single Source of Truth (SSOT)**: Master directives reside in root `AGENTS.md` and `CLAUDE.md`. All local tools inherit from these root definitions.
2. **Tiered On-Demand Skill Routing**: Agents load only invariant core safety skills on initialization, dynamically retrieving domain skills only when invoked.
3. **Zero-Token Waste Prompt Master Engine**: All multi-step user tasks are pre-compiled into dense, structured, constraint-gated directives before execution.

---

## 2. Centralized Knowledge Architecture (CKIA) Hierarchy

```mermaid
graph TD
    User["Developer / Operator"] --> Router["Prompt Master Engine (.agents/skills/prompt-master)"]
    
    subgraph "Level 0: Master Governance (Invariants)"
        AGMD["AGENTS.md (Root Directives)<br/>- OmniRoute / Gateway Endpoints<br/>- Strict Anti-Namaste Rule<br/>- Strict SC/ST Exclusion Gate<br/>- Safety & Autonomy Gates"]
        CLMD["CLAUDE.md (Paired CLI Protocol)<br/>- Worktree Isolation<br/>- Model Aliases & Fast API Mapping"]
    end

    subgraph "Level 1: Core Agentic Skills (Always In Context)"
        SK_SS["using-superpowers<br/>(Skill Discovery Protocol)"]
        SK_SD["systematic-debugging<br/>(Root-Cause Isolation)"]
        SK_PM["prompt-master<br/>(Zero-Waste Prompting)"]
        SK_KG["karpathy-guidelines<br/>(Surgical Edits & Anti-Complexity)"]
        SK_DL["accidental-data-loss-prevention<br/>(Irreversible Command Gates)"]
    end

    subgraph "Level 2: Domain Specialist Clusters (On-Demand Activation)"
        D_MAT["Matrimony & Outreach Cluster<br/>- shaadi-profile-toolkit<br/>- whatsapp-bridge<br/>- high-eq-personalization"]
        D_CAR["Career & Job Search Cluster<br/>- GlobalCareer-AI-Engine<br/>- resume-tailor<br/>- cold-email"]
        D_FNT["Frontend & Aesthetic Cluster<br/>- impeccable<br/>- ui-ux-pro-max<br/>- modern-web-guidance"]
        D_DAT["Lakehouse & Data Cluster<br/>- duckdb / dbt<br/>- lakehouse parquet<br/>- powerbi-pipeline"]
        D_SEC["Reverse Eng & Security Cluster<br/>- rea (246 tools)<br/>- codehealth-mcp<br/>- security-review"]
    end

    subgraph "Level 3: Multi-Model Inference & Gateway Infrastructure"
        OMR["OmniRoute (:20128)<br/>(528 Models: Claude, GPT, Grok)"]
        FAG["Claude FastAPI Gateway (:8008)<br/>(OpenAI & Anthropic Compatible)"]
        AST["ChatGPT Astra (GPT-6 Astra 1.05M)<br/>(Deep Second-Opinion Reasoning)"]
    end

    Router --> AGMD
    AGMD --> Level 1
    Level 1 --> Level 2
    Level 2 --> Level 3
```

---

## 3. Tiered Skill Routing & Context Budget Optimization

### 3.1 The Context Exhaustion Problem
- Total skills available: **508 skills**.
- Each skill's `SKILL.md` average size: ~120 lines (~600 tokens).
- Preloading all skills into the initial system prompt consumed **~60,000 to 75,000 tokens** before any user interaction began, severely limiting the agent's available context for reading large codebases or logs.

### 3.2 The Tiered Routing Solution
Agents MUST follow the 3-tier routing strategy:

1. **Tier 1 (Invariants - 5 Skills Preloaded, ~2,500 tokens)**:
   - `using-superpowers`: Foundation for dynamically discovering other skills.
   - `prompt-master`: Compressing instructions into zero-waste prompt tokens.
   - `systematic-debugging`: Ensuring scientific root-cause isolation.
   - `karpathy-guidelines`: Enforcing minimal surgical edits.
   - `accidental-data-loss-prevention`: Mandating confirmation before destructive actions.

2. **Tier 2 (Domain Clusters - Loaded via Trigger Keywords)**:
   - **Shaadi / Matrimony Tasks**: Triggers `shaadi-profile-toolkit` directives, astrologic scoring, and WhatsApp sanitizers.
   - **Career / Job Search Tasks**: Triggers `GlobalCareer-AI-Engine` scrapers, resume tailor, and cold emailers.
   - **Frontend / Portal UI Tasks**: Triggers `impeccable`, `ui-ux-pro-max`, and `modern-web-guidance`.
   - **Data Engineering Tasks**: Triggers `dbt-patterns`, `pyspark-data-engineering`, and `lakehouse` models.
   - **Reverse Engineering Tasks**: Triggers `rea` MCP tools and `rea-tool-design`.

3. **Tier 3 (External Frontier Second Opinions)**:
   - Complex architectural tradeoffs or ambiguous debugging challenges invoke `ask_chatgpt_astra` or `ask_xai_grok` via OmniRoute, receiving targeted answers without loading massive secondary agent contexts.

---

## 4. Multi-Agent Worktree Isolation Protocol

To guarantee that multiple parallel agents (Antigravity IDE, Claude CLI, Background Daemons) never overwrite working trees or cause merge conflicts, all agentic feature development adheres to the **Git Worktree Isolation Protocol**:

| Agent / Workflow | Dedicated Worktree Path | Target Branch | Purpose |
| :--- | :--- | :--- | :--- |
| **Antigravity Primary** | `/home/upc/every_thing_claude` | `main` | Production orchestration, architectural audits, master review |
| **Shaadi Engine Agent** | `/home/upc/shaadi-worktree` | `feature/shaadi-autonomous-engine` | Matrimony portals, candidate curation, dispatch runs |
| **GlobalCareer Agent** | `/home/upc/globalcareer-worktree` | `feature/globalcareer-autonomous-engine` | Job scrapers, resume tailor models, outreach batches |
| **Quality Fix Agent** | `.claude/worktrees/globalcareer-fix` | `fix/globalcareer-relevance-and-reliability` | Bugfixes and test suite improvements |
| **Shorts Automation** | `.claude/worktrees/ai-shorts-automation` | `feature/ai-shorts-automation-engine` | Multimedia generation, video rendering |

Each worktree maintains its own `.git` reference and independent checkout, ensuring zero interference between active agents.

---

## 5. Summary of Governance Directives

1. **Strict Zero-Namaste Enforcement**: Automatically enforced by regex sanitizers and fatal assertions in all dispatch modules; outreach messages strictly address parents as `"Hello Uncle & Aunty,"` and candidates as `"Hi [First_Name],"`.
2. **Strict SC/ST Exclusion Gate**: Actively enforced across all 49 data harvesting scripts; candidate `DSHr9888940` (Akshara Sarapu) is the sole whitelisted exception.
3. **Non-Destructive Cleanup**: All cleanup actions quarantine deprecated files to `archive/` rather than executing irreversible deletes.
4. **Credential Isolation**: All tokens reside in `.env` (gitignored); `.env.example` serves as the sanitized public contract.

---
*Centralized Knowledge and Multi-Agent Orchestration Architecture finalized and inspection-ready.*
