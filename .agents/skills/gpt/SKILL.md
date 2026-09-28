---
name: gpt
description: Directly consults OpenAI GPT-4o via OmniRoute. Trigger with /gpt or when the user asks for OpenAI GPT assistance.
---

# OpenAI GPT (GPT-4o)

Invoke OpenAI's GPT-4o directly inside Antigravity without needing external CLIs.

## Execution
Run the local CLI helper or invoke the MCP tool:
```bash
python3 /home/upc/every_thing_claude/ask_model.py "<USER_PROMPT>" --model gpt --max-tokens 1024
```
Or use the MCP tool `ask_openai_gpt`.

## Guidelines
1. Pass the user's inquiry directly to GPT-4o.
2. Present GPT-4o's output directly in the Antigravity chat.
