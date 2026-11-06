# Workspace Guidelines for Claude Code, Antigravity & OmniRoute Cowork

## Gateway & Model Routing
- Local AI Gateway: **OmniRoute** running at `http://127.0.0.1:20128`
- Fast API Gateway: [claude_fastapi_gateway.py](file:///home/upc/every_thing_claude/claude_fastapi_gateway.py) (default port `8008` / configurable via `PORT`)
- Model Catalog Reference: [models.json](file:///home/upc/every_thing_claude/models.json) (520+ models indexed across Claude, GPT, and Grok)

## Available Models & Aliases

### 1. Claude Family (Anthropic)
- **Frontier / v5**: `claude-opus-5.5`, `claude-opus-5` (alias `opus`), `claude-fable-5.1`, `claude-fable-5` (alias `fable`), `claude-sonnet-5`, `claude-opus-latest`, `claude-sonnet-latest`, `claude-fable-latest`
- **v4 / High Performance**: `claude-sonnet-4.6` (alias `sonnet`, `claude`), `claude-haiku-4.5` (alias `haiku`), `claude-opus-4.8`, `claude-opus-4.7`, `claude-opus-4.6`, `claude-opus-4.5`, `claude-sonnet-4.5`, `claude-opus-4.1`, `claude-sonnet-4`
- **Legacy Aliases**: `claude-3-5-sonnet`, `claude-3-5-sonnet-20241022` (auto-routes to `claude-sonnet-4.6`), `claude-3-5-haiku`, `claude-3-haiku` (auto-routes to `claude-haiku-4.5`)

### 2. GPT Family (OpenAI)
- **Frontier & Multimodal**: `gpt-4o` (alias `gpt`, `gpt4`, `4o`), `gpt-4o-mini` (alias `gpt4omini`, `4o-mini`), `chatgpt-4o-latest`, `gpt-4-turbo`, `gpt-4`, `gpt-3.5-turbo`
- **Reasoning o-series**: `o1`, `o1-pro`, `o1-mini`, `o3`, `o3-mini`, `o3-pro`, `o4-mini`, `o4-mini-high`
- **Next-Gen & Preview**: `gpt-4.1`, `gpt-4.1-mini`, `gpt-5`, `gpt-5-mini`, `gpt-5-pro`, `gpt-5.1`, `gpt-5.2`, `gpt-5.3-codex`, `gpt-5.4`, `gpt-5.5`, `gpt-5.6-sol`, `gpt-5.6-luna`, `gpt-5.6-terra`, `gpt-6-sol`

### 3. Grok Family (xAI)
- **Frontier**: `grok-4.7`, `grok-4.6` (alias `grok`, `grok4`), `grok-4.5`, `grok-latest`, `grok-4.3`
- **Specialized & Legacy**: `grok-4.20`, `grok-4.20-multi-agent`, `grok-build-0.1`, `grok-2`, `grok-2-1212`, `grok-beta`

## Example Usage

### Via OmniRoute Directly (Port 20128)
```bash
# Chat Completions (OpenAI Compatible)
curl -X POST http://127.0.0.1:20128/v1/chat/completions \
  -H "Authorization: Bearer sk-ant-api03-dummy-key-for-local-routing-to-work-properly-with-omniroute-AAAAAAAAAAAAAAAAAAAAAAA" \
  -H "Content-Type: application/json" \
  -d '{"model": "grok-4.6", "messages": [{"role": "user", "content": "Hello!"}]}'

# Native Anthropic Messages API
curl -X POST http://127.0.0.1:20128/v1/messages \
  -H "x-api-key: sk-ant-api03-dummy-key-for-local-routing-to-work-properly-with-omniroute-AAAAAAAAAAAAAAAAAAAAAAA" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{"model": "claude-haiku-4.5", "max_tokens": 1024, "messages": [{"role": "user", "content": "Hello!"}]}'
```

### Via Claude FastAPI Gateway (Port 8008 / 8000)
```bash
# List all models
curl http://localhost:8008/v1/models

# Chat with Grok, GPT, or Claude using short aliases
curl -X POST http://localhost:8008/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "grok", "messages": [{"role": "user", "content": "Hi!"}]}'
```

## Agent Cowork Protocol
When working alongside Google Antigravity:
1. Preserve Git state and existing branches.
2. Changes made by Claude CLI are immediately tracked by Antigravity's filesystem watcher.
3. Test commands before modifying existing services.

## Claude Code & Antigravity Pair-Programming Directives
- **Operational Protocol**:
  1. Inspect active code, imports, and types before proposing changes.
  2. Implement surgical diffs rather than full-file replacements; preserve existing comments.
  3. Validate all changes using the terminal (build, linter, tests) before declaring completion.
  4. Output concise clickable file paths (file:///path/to/file#Lline).
- **Safety Boundaries**:
  - Never modify configuration (.env, package.json, settings) without explicit approval.
  - Never run destructive git commands (git reset --hard, force pushes, branch deletions).
  - Stop and ask if an error persists across two consecutive attempts or scope extends outside target modules.
- **Prompt Master Engine**:
  - Prompt Master is installed in .agents/skills/prompt-master and ~/.claude/skills/prompt-master.
  - When asked to write, improve, or adapt a prompt, invoke the Prompt Master skill to generate a structured, production-ready prompt block.
