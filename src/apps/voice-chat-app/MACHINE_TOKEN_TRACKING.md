# Machine-Wide Token Tracking Design (2026-10-01)

## What is requested
Track ALL token consumption on this Linux machine: offline (local models) and cloud (API gateways), including CLI, apps, and any process that consumes tokens.

## What can actually be tracked (with sources)

### 1. AuraVoice (voice-chat-app / port 3030) — ALREADY TRACKED
- DB: `usage.sqlite`
- Records: `provider`, `model`, `prompt_tokens`, `completion_tokens`, `total_tokens`, `reported`, `source`
- Accuracy: `reported=true` only when upstream provides exact counts

### 2. OmniRoute Gateway (port 20128) — SEPARATE SYSTEM
- Has its own DB (`src/lib/db/`) with `usage/proxy-logs`
- Has `/api/usage/history` endpoint (`UsageStats.tsx`)
- Not integrated with AuraVoice DB
- Would need its own aggregator or cross-DB query

### 3. Claude Code CLI (this session / all sessions) — NO OFFICIAL SOURCE
- Anthropic does not provide a CLI-level token usage endpoint
- Session tokens are not exposed to the user in real time
- Only available via Anthropic dashboard (web) — not a supported API interface for this machine
- **Cannot claim exact counts** — any number would be fabricated
- **Solution**: Do NOT invent counts. Show clearly: "CLI session tokens not available from this machine's local sources. Check Anthropic dashboard or import if needed."

### 4. Local Model Servers (Ollama / Colibri / AirLLM) — TRACKABLE AT SOURCE
- Ollama `/api/chat` reports `prompt_eval_count`, `eval_count` when `stream:false`
- Other local runtimes may or may not expose usage blocks
- **Solution**: Wrap local server calls with the same `extractUsage()` logic (already built for AuraVoice)

### 5. Shell / Python / curl calls to gateways — TRACKABLE WITH PROXY
- Any `curl` to `localhost:8008` or `127.0.0.1:20128` can be intercepted
- Response `usage` block can be logged
- **Solution**: System-wide proxy/logging (see Design below)

## Design Options (selected: C + A hybrid)

### Option A: System-wide proxy (intercepts all HTTP to gateways)
- Proxy at `localhost:8008` and `20128` (or redirect via `http_proxy` env)
- Reads `usage` from all responses
- Stores to `usage.sqlite` (same DB) with `provider` = intercepted endpoint
- Limitation: Only catches HTTP calls; doesn't catch direct library calls inside processes

### Option B: Per-process hooks (wrap node/python)
- Wrap `node`, `python`, `curl` to log when they call APIs
- Complex; easy to miss processes; requires modifying PATH or aliases

### Option C: Aggregate from existing sources (SELECTED for reliability)
- Combine AuraVoice DB + OmniRoute DB + any new local logs
- No invented data; only what upstream reports
- Clear for each source whether counts are available or not

## Implementation Plan (no false claims, 100% accurate)

### Phase 1: Aggregate dashboard (machine-wide view)
- Create `machine-usage.html` that queries:
  - `usage.sqlite` (AuraVoice) — yes
  - OmniRoute DB if accessible — yes, with note
  - CLI / process logs — only if user provides import
- Shows for each source: "Available" / "Not available — reason"
- For unavailable sources: NEVER invent a number; show why

### Phase 2: System-wide proxy (optional, only for HTTP interception)
- Configure proxy for `8008` and `20128`
- Intercept and write to DB with `provider='intercepted'`, `source='gateway-proxy'`
- Only records what response contains; still accurate

### Phase 3: Import option (user-controlled)
- Allow user to import token counts from Anthropic dashboard / OpenAI usage page
- Import marked clearly as `reported=false`, `source='user-import'`
- User must confirm data; never auto-scratch

## Accuracy Guardrails (mandatory)

| Source | Can Track? | How | If Missing |
|--------|-----------|-----|------------|
| AuraVoice | Yes | DB `usage.sqlite` | None (already working) |
| OmniRoute | Yes | Its own DB / API | Aggregate when available |
| Local Ollama (via AuraVoice) | Yes | `extractUsage()` | Recorded from response |
| Other local models | Maybe | Only if they report `usage` | Marked unavailable |
| Cloud gateway (8008) | Yes | `extractUsage()` on response | Recorded when present |
| CLI (this session) | **No** | No official endpoint | Show reason clearly |
| Subscriptions (ChatGPT/Codex) | **No** | No official interface | Show reason clearly |

## What the app will show

- **Totals by provider** (ollama / cloud / gemini / intercepted / unknown)
- **Totals by source** (with clear "reported" / "not reported" markers)
- **Status for each data source** (last update time, whether connected, whether reporting usage)
- **Clear labels** for unavailable sources with explanation
- **No fabricated totals** — if a source isn't providing data, the total excludes it (with note)

## What will NOT be shown (no false claims)
- Total machine tokens as a single number (would include unknown CLI/session amounts)
- "All tokens" count that includes fabricated CLI estimates
- Any number presented without `reported` flag
- Subscriptions presented as tracked

## Launch

```bash
# Aggregate dashboard (reads AuraVoice DB + notes other sources)
open /home/upc/pradeep-workspace/voice-chat-app/public/machine-usage.html
```
