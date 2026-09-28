---
name: grok
description: Directly consults xAI Grok (Grok 4.6) via OmniRoute. Trigger with /grok or when the user asks for Grok assistance.
---

# xAI Grok (Grok 4.6)

Invoke xAI's Grok 4.6 directly inside Antigravity without needing external CLIs.

## Execution
Run the local CLI helper or invoke the MCP tool:
```bash
python3 /home/upc/every_thing_claude/ask_model.py "<USER_PROMPT>" --model grok --max-tokens 1024
```
Or use the MCP tool `ask_xai_grok`.

## Guidelines
1. Pass the user's prompt or code context directly to Grok.
2. Present Grok's output directly in the Antigravity chat.
