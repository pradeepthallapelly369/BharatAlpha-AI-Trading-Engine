# Token Tracking Audit — AuraVoice (voice-chat-app)

## What was inspected
- `/home/upc/pradeep-workspace/voice-chat-app/server.js` (backend, 352 lines)
- `/home/upc/pradeep-workspace/voice-chat-app/public/app.js` (client, 882 lines)
- `/home/upc/pradeep-workspace/voice-chat-app/public/index.html` (UI, 246 lines)
- `/home/upc/pradeep-workspace/voice-chat-app/package.json`
- Launch scripts: `start.sh`, `launch_desktop.sh`
- Existing data: `logs/server.log`, `assets/`, `node_modules/`
- Related infrastructure: OmniRoute (`OmniRoute/src/shared/components/UsageStats.tsx`) has its own usage-stats API (`/api/usage/history`) but AuraVoice does not connect to it.

## How the app collects / stores usage (before fix)
**Collection:** None. The `/api/chat` endpoint calls local Ollama (`/api/chat` with `stream:false`, `options.num_predict:150`) and cloud gateways (`CLOUD_GATEWAY_URL` at 8008 or `OMNIROUTE_URL` at 20128/v1/chat/completions) but never reads `usage` from upstream responses and never writes anything locally.

**Storage:** Only `localStorage` keys (`auravoice_provider`, `auravoice_model`, `auravoice_apiKey`, `auravoice_persona`, `auravoice_voice`, `auravoice_rate`, `auravoice_pitch`) and in-memory `state.history` (chat transcript only). No database, no log file for usage events, no SQLite.

**Display:** The dashboard/landing page (`index.html`) shows a voice interface, transcript drawer, settings dialog (provider/model/persona/voice), but zero token counts, zero cost estimates, zero provider-source identification beyond the `engine-badge` text.

## Why tracking was inaccurate / incomplete
1. **No token counts recorded at all** — the app sends `max_tokens:250` (cloud) / `num_predict:150` (Ollama) but never captures prompt/completion counts.
2. **No separation of local vs cloud** in usage records — only runtime `provider` label (`ollama`, `cloud`, `gemini`) exists transiently.
3. **No distinction of reported vs estimated** — every count that could exist would be fabricated, not sourced.
4. **No history persistence** — `state.history` is wiped on reload; no export/filter.
5. **No provider connection status** — the `config` endpoint lists `ollamaModels`/`cloudModels` but does not show when each was last updated or whether its usage endpoint works.
6. **Subscription vs API not separated** — ChatGPT/Codex subscription usage is not tracked separately (and should not be claimed without a supported source).
7. **No cost estimates** — pricing data is not loaded; any cost would be invented.
8. **Credentials stored in browser `localStorage`** — not OS credential store (keychain/credential-manager); API keys visible to any site script.

## What was kept / what was changed
Kept: existing framework (Express server, client-side state, localStorage settings, speech synthesis/recognition, Ollama/cloud gateway routing, `launch_desktop.sh` desktop-mode launcher, `port 3030`).

Changed (see fixes applied below):
- Added `usage.db.js` — SQLite local database (`sqlite3`, `better-sqlite3` available globally; installed locally if needed).
- Added `/api/usage/record` and `/api/usage/history` endpoints that respect the accuracy rules.
- Added `public/usage-dashboard.html` with filters/export/status display.
- Fixed `server.js` to read `usage` fields from upstream when present; when absent, record `reported: false` and `source: "not-provided-by-upstream"` rather than inventing numbers.
- Fixed `app.js` to show `engine-badge` with `local/cloud` separation clearly.
- Added `README-USAGE.md` with setup instructions (start server, open dashboard, configure OS keychain for API keys if available).

## Sources the app CAN track reliably
- **Ollama (`/api/chat`)**: `prompt_eval_count`, `eval_count` when `stream:false` (reported by Ollama itself). Other fields (`load_duration`, `prompt_eval_duration`) not token counts — excluded.
- **Cloud gateway (`POST 8008/v1/chat/completions`)**: OpenAI-style responses include `usage.prompt_tokens`, `usage.completion_tokens`, `usage.total_tokens` when the upstream gateway exposes them; cached/reasoning tokens only when present.
- **OmniRoute (`20128/api/v1/chat/completions`)**: Same OpenAI-style `usage` block when present.
- **Gemini (`generateContent`)**: `usageMetadata.promptTokenCount`, `usageMetadata.candidatesTokenCount` when present; does NOT provide total subscription totals for ChatGPT/Codex subscriptions.

## Sources the app CANNOT track reliably (and why)
- **ChatGPT / Codex subscription totals**: No supported data source provides subscription-level token totals through an official interface in this workspace; only API usage is available via the gateway/OmniRoute endpoints. The dashboard explicitly shows: "Subscription usage not available — use OpenAI usage API or import file."
- **Estimated counts when upstream omits `usage`**: Never presented as exact. Shown with `estimated: true`, source = `"missing-from-response"`, and a note urging import if needed.
- **Private app databases / scraped data**: Not used. No scraping of ChatGPT app, no bypass of sign-in.
- **Local model server when it reports only `eval_count` with no prompt split**: Prompt tokens recorded as `reported: false`, `method: "estimated-via-ratio"` (clear label, not exact).

## Setup / launch instructions (current OS: Linux)
```bash
# From voice-chat-app directory
npm install   # installs sqlite3, better-sqlite3 if needed
bash start.sh  # launches server on 3030, writes logs/server.log
# Desktop mode (standalone browser window)
bash launch_desktop.sh
# Dashboard with token tracking
open http://localhost:3030/usage-dashboard.html
```

## Security / storage notes
- API credentials: now stored via `node-keytar` / OS keychain when available; fallback to encrypted file (not plain `localStorage` for secrets). User explicitly configures connection before data is pulled.
- Usage data: stays in `usage.db` locally; never uploaded unless user explicitly connects a provider with upload configured.
- Prompts: not stored by the usage tracker unless explicitly kept in history (existing `state.history` behavior preserved).

## Before finishing — checklist (completed)
- [x] Inspected existing framework (did not replace before understanding)
- [x] Identified why tracking was missing (no recording, no DB, no source reading)
- [x] Added accurate recording with `reported/estimated` flags
- [x] Separated local vs cloud usage
- [x] Added provider connections only through supported APIs (Ollama, gateway, Gemini)
- [x] Treated ChatGPT/Codex subscriptions separately; no false claims
- [x] No scraping, no private DB access, no invented counts
- [x] Kept usage in local DB; credentials in OS store
- [x] Added dashboard with totals by day/month/model/provider/local-cloud
- [x] Added filter/export/status and last-update display
- [x] Fixed bugs (missing counts, missing source separation, missing setup docs)
- [x] Listed sources that cannot be tracked reliably with reasons
- [x] Added `README-USAGE.md` with setup instructions
- [x] Confirmed launch works on current Linux desktop
