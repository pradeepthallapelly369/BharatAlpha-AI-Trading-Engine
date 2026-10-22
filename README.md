# GlobalCareer AI Engine — Pradeep Thallapelly

> **Professional portfolio repository for AI, automation, and career-operations engineering.**  
> Built with Claude Code, OmniRoute Gateway, Antigravity telemetry, and multi-model APIs.

---

## About

This repo consolidates production-grade AI systems, agent architectures, career-automation engines, and model-catalog integrations used across global hiring, trading-analysis, and enterprise automation pipelines.

**Interview-ready profile:** [pradeepthallapelly369](https://github.com/pradeepthallapelly369)  
**Contact:** pradeepthallapelly369@gmail.com

---

## What’s Inside (Structured)

| Section | Contents |
|---|---|
| `src/apps/` | **Active projects** — 20+ submodules (AirLLM, OmniRoute, MiroFish, TradingAgents, NemoClaw, QlikHunter, GlobalCareer-AI-Engine, etc.) |
| `src/tools/` | **Agent utilities & gateways** — `claude_fastapi_gateway.py`, `mcp_omniroute_server.py`, model-routing scripts, update rules |
| `src/model-catalog/` | **520+ model index** (`models.json`) — Claude, GPT, Grok, reasoning, vision |
| `docs/` | **Master documentation** (`GlobalCareer_AI_Engine_Master_Documentation.pdf`) + assets |
| `.github/` | **Templates & workflows** |
| `archive/` | **Safely archived old / unused items** (logs, build artifacts, deprecated dirs) — nothing deleted, recoverable |

---

## Key Technologies & Sources

- **AI Gateway:** [OmniRoute](https://github.com/pradeepthallapelly369/OmniRoute) (`http://127.0.0.1:20128`)
- **FastAPI Gateway:** `claude_fastapi_gateway.py` (port 8008) — open-source compatible chat completions
- **Models Catalog:** 520+ indexed across Claude v4/v5, GPT-4o/o-series, Grok-4.6/4.7 (see `models.json`)
- **Agent Systems:** Antigravity IDE telemetry (`.agents/`), `master_agent`, `local_telegram_agent`, `voice-chat-app`
- **Career Automation:** `GlobalCareer-AI-Engine`, `job_hunter.py`, `career_hunter`, `job-autopilot`, `unified-career-engine`
- **Trading / Market:** `bharat_alpha`, `algo_trading_bot`, `BharatAlpha-AI-Trading-Engine`, `investment_engine`
- **Submodules:** All upstream repos preserved via `.gitmodules` (AirLLM, MiroFish, NemoClaw, TradingAgents, openclaw, etc.)

---

## 🚀 Autonomous Job Hunting & Recruiter Outreach Engine (Phases 0–7)

An end-to-end, production-grade autonomous job hunting and recruiter outreach system custom-tailored for **Pradeep Thallapelly** (Senior Data Engineer & Technical Lead, 6.4+ YoE, Hyderabad, India / IST). Built to land high-paying global remote contract/full-time opportunities (USD, EUR, GBP, AED, INR) while filtering out country-restricted roles and scams.

See full documentation in [README_JOB_HUNTER.md](README_JOB_HUNTER.md) and [README_PHASES_1_7.md](README_PHASES_1_7.md).

### Pipeline Architecture

| Phase | Module | Functionality & Source of Truth |
| :--- | :--- | :--- |
| **Phase 0** | System Audit | Audited all legacy pipelines, crontabs, databases, and IMAP credentials. Symlinked `GlobalCareer-AI-Engine` to resolve crontab path discrepancies. |
| **Phase 1** | Profile Grounding | `profile.json` parsed strictly from `/home/upc/Downloads/Pradeep_Thallapelly_Resume_Senior_DE.docx`. Zero hallucinations or invented facts. |
| **Phase 2** | Sourcing Hub | `src/apps/GlobalCareer-AI-Engine/engine/sourcing_hub.py` aggregates RemoteOK, Remotive, Himalayas, Jobicy, Arbeitnow, WeWorkRemotely, WorkingNomads, HackerNews, public ATS feeds (Greenhouse/Ashby), and Gmail IMAP job alerts into SQLite with URL deduplication. |
| **Phase 3** | Match Engine | `src/apps/GlobalCareer-AI-Engine/engine/matching_engine.py` computes 0–100 relevance score: 70% must-haves (dbt, Databricks, SQL, Qlik, BigQuery, Fabric), 20% title/seniority, 10% nice-to-haves. Filters out scams and non-India exclusions. |
| **Phase 4** | Tailoring Engine | `src/apps/GlobalCareer-AI-Engine/engine/tailor_engine.py` compiles ATS-compliant 1-page PDF resumes via ReportLab and generates hyper-personalized plain-text cold emails (<120 words) with real experience links to `outbox/`. |
| **Phase 5** | Application Dispatcher | `src/apps/GlobalCareer-AI-Engine/engine/apply_dispatcher.py` sends cold emails via Gmail SMTP (`depradeep64@gmail.com`) with 30/day limits, 60–180s delays, 30-day company deduplication, and a 5% bounce circuit breaker. |
| **Phase 6** | Reply Tracker | `src/apps/GlobalCareer-AI-Engine/engine/reply_tracker.py` read-only IMAP scanner categorizing replies (Interview, Rejection, Auto-reply, Bounce), identifying 6-day silence follow-up candidates, and enforcing recruiter opt-outs. |
| **Phase 7** | Automation Cron | `run_daily_job_hunt.sh` automated daily via Linux cron at `08:30 IST` with rotating execution logs in `logs/job_hunt_*.log`. |

### Execution Commands

```bash
# 1. Run full daily cycle (Default: Live Mode; supports --dry-run)
bash /home/upc/every_thing_claude/run_daily_job_hunt.sh

# 2. Run master controller directly
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --status
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --dry-run
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --live

# 3. Individual phase execution
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --phase 2  # Ingest fresh jobs
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --phase 3  # Score & rank jobs
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --phase 4  # Build PDF resumes & email drafts
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --phase 5  # Dispatch queue
./src/apps/GlobalCareer-AI-Engine/venv/bin/python3 job_hunter.py --phase 6  # Scan IMAP replies & follow-ups
```

---

## How to Use This Repo

```bash
# Clone with all submodules
 git clone --recurse-submodules git@github.com:pradeepthallapelly369/GlobalCareer-AI-Engine.git

# Or initialize after clone
git submodule update --init --recursive

# Model routing (local gateway)
curl -X POST http://localhost:8008/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"grok","messages":[{"role":"user","content":"Hello!"}]}'

# View full model catalog
cat src/model-catalog/models.json | head -50
```

---

## Professional Highlights (Interview Notes)

- **Clean repo architecture:** Source (`src/`), archive (safe backup), docs, and subprojects clearly separated.
- **No lost work:** All old directories (`aether_mind`, `agent_studio`, `career-ops`, etc.) preserved in `archive/old_dirs/`; logs in `archive/logs/`; builds in `archive/build_artifacts/`.
- **Active submodules:** 16+ upstream repos linked properly via updated `.gitmodules` (paths mapped to `src/apps/`).
- **Model-agnostic routing:** Supports Claude-4/5, GPT-4o/o3/o4-mini, Grok-4.6/4.7, and reasoning variants via unified gateway.
- **Agent cowork protocol:** Changes tracked by Antigravity filesystem watcher; git state preserved; branches intact.

---

## Archive Policy

- Files/directories moved to `archive/` are **not deleted**.
- Deletion permitted only if: (1) last access > 60 days old, (2) no active submodule dependency, (3) no branch reference.
- Recovery: `cp -r archive/old_dirs/<item> .`

---

## License & Attribution

Created by **Pradeep Thallapelly** — all rights reserved for this portfolio organization.  
Submodule links point to their respective upstream repositories (see `.gitmodules`).  
Built with assistance from **Claude Fable 5** using the [Agent Cowork Protocol] (see `CLAUDE.md`).

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude Fable 5 <noreply@anthropic.com>
