# Workspace Cleanup & Reorganization Blueprint
**Enterprise Technical Inspection Assessment**
**Scope**: Workspace Root Directory, Canonical Directory Standards, Archival Protocol, Public Portfolio Hygiene  
**Inspection Status**: Executed & Verified  

---

## 1. Executive Summary

To keep the repository clean, navigable, and interview-ready, all loose generated HTML artifacts, Excel trackers, backup `.bak` files, runtime SQLite databases, and personal datasets are excluded from the repository root and public Git tracking.

```text
CLEAN ENTERPRISE REPOSITORY ROOT
├── README.md                 (Unified Portfolio & Architecture Guide)
├── AGENTS.md                 (Agent Governance & Tiered Skill Routing)
├── CLAUDE.md                 (Claude Code & Gateway Reference)
├── Makefile                  (Standardized Inspect, Test & Cache Targets)
├── inspect                   (Pre-Flight Multi-Gate CLI Runner)
├── .env.example              (Sanitized Environment Contract)
├── .gitignore                (Hardened Root & Runtime Exclusion Rules)
├── .gitmodules               (Verified Upstream Submodules)
├── bharat_alpha/             (BharatAlpha Invest Platform)
├── bharat_alpha_trade/       (BharatAlpha Options & Futures Terminal)
├── src/                      (Canonical Source: apps/, tools/, model-catalog/)
├── docs/                     (Architecture Guides, Notes & Inspection Portal)
├── powerbi_data/             (Semantic Model Guide & Star-Schema DDL)
└── scripts/                  (Portal & Analytics Tooling)
```

---

## 2. Non-Destructive Archival & Exclusion Protocol
- **Local Runtime Preservation**: Loose root HTML portals, `.bak` backups, and personal trackers were relocated safely into git-ignored `archive/` subdirectories rather than deleted.
- **Public Repo Hygiene**: Runtime databases (`*.db`), browser profile directories, generated application outputs, and contact registries are git-ignored so local automation continues running without polluting version control.
- **Root Notes Consolidation**: Loose root markdown notes (`THREE_NEW_ENGINES.md`, `TOP_30_CLAUDE_PLUGINS.md`, deployment & operational notes) are organized cleanly under `docs/notes/`.

---

## 3. Root Symlink Compatibility
Local backward-compatible symlinks (`GlobalCareer-AI-Engine`, `claude_fastapi_gateway.py`, `ask_astra.py`, `ask_model.py`, `models.json`) remain git-ignored while canonical implementations live under `src/apps/`, `src/tools/`, and `src/model-catalog/`.
