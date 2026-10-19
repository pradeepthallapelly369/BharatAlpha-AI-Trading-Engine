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
- **Career Automation:** `GlobalCareer-AI-Engine`, `job-autopilot`, `linkedin_outreach_bot`, `unified-career-engine`
- **Trading / Market:** `bharat_alpha`, `algo_trading_bot`, `BharatAlpha-AI-Trading-Engine`, `investment_engine`
- **Submodules:** All upstream repos preserved via `.gitmodules` (AirLLM, MiroFish, NemoClaw, TradingAgents, openclaw, etc.)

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
