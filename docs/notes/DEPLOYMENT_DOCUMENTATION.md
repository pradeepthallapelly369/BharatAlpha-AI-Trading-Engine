# Deployment & Architecture Notes — Nexus, OmniRoute & GlobalCareer AI Engine

**Author:** Pradeep Thallapelly  
**Target Branch:** `main`  
**Status:** Production-Synced & Pre-Flight Verified  

---

## 1. Unified AI Gateway & Nexus Ecosystem (`src/tools/`)
- **Claude FastAPI Gateway (`src/tools/claude_fastapi_gateway.py`)**:
  - Added `/health` self-diagnosis endpoint checking OmniRoute (`127.0.0.1:20128`) connectivity, active service health, indexed skills count, and git worktree telemetry.
  - Added `/nexus/status`, `/nexus/skills`, `/nexus/skills/{skill_name}`, `/nexus/service/{action}/{service_id}`, and `/nexus/sync` endpoints.
- **Nexus Core & Dashboard (`src/tools/nexus_core.py`, `nexus_dashboard.py`, `nexus_chat_bridge.py`)**:
  - Centralizes skill indexing (`config/central_skills_catalog.json`), multi-agent bridge daemons (`src/apps/bharat_alpha/nexus/bridge_daemon.py`), and service telemetry.
- **Antigravity Central Bridge (`src/apps/Antigravity-Bridge/`)**:
  - Coordinates multi-agent workspaces and worktree status via `antigravity_hub.py` and `bridge_config.json`.

---

## 2. GlobalCareer AI Engine Upgrades (`src/apps/GlobalCareer-AI-Engine/`)
- **Naukri Daily Activity & Scoring (`engine/naukri_daily_activity.py`, `connect_naukri.py`)**:
  - Automated profile refresh, experience-range parser, and role-relevance scorer with regression unit tests (`tests/test_naukri_and_linkedin_daily.py`).
- **LinkedIn Profile & Contract Hunter (`engine/linkedin_profile_updater.py`, `engine/linkedin_contract_hunter.py`)**:
  - A/B headline & about section sync, automated networking, and deduplicated Qlik/Data Engineering outreach (`dispatch_fresh_qlik.py`).
- **Cold Email Reliability (`engine/cold_emailer.py`, `apply_now.py`)**:
  - Mandatory PDF resume attachment guard (fails loudly if missing), sanitized markdown-to-HTML rendering, and single-sign-off body formatting.
- **Daily Self-Healing Audit (`engine/daily_health_audit.py`, `run_daily_health_audit.sh`)**:
  - Automated log verification and health reporting across scheduled runs.

---

## 3. Standard Operating Commands
```bash
# Run workspace inspection & governance gate
./inspect
make test-ci

# Run GlobalCareer unit tests
./src/apps/GlobalCareer-AI-Engine/venv/bin/python -m unittest discover -s src/apps/GlobalCareer-AI-Engine/tests -p "test_*.py" -v

# Check Antigravity Central Hub
python3 src/apps/Antigravity-Bridge/antigravity_hub.py
```
