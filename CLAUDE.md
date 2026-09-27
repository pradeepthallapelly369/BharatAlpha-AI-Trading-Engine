# Workspace Guidelines for Claude Code & Antigravity Cowork

## Gateway & Model Routing
- Local AI Gateway: **OmniRoute** running at `http://127.0.0.1:20128`
- Fast API Gateway: [claude_fastapi_gateway.py](file:///home/upc/every_thing_claude/claude_fastapi_gateway.py) running on port `8000`
- Available Anthropic Models routed via OmniRoute:
  - `claude-fable-5` (Fast, high-efficiency context model)
  - `claude-opus-5` (Deep reasoning & thinking model)

## Agent Cowork Protocol
When working alongside Google Antigravity:
1. Preserve Git state and existing branches.
2. Changes made by Claude CLI are immediately tracked by Antigravity's filesystem watcher.
3. Test commands before modifying existing services.
