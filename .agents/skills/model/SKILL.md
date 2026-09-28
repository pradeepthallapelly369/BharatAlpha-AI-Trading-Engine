---
name: model
description: Queries any model from the 528 model catalog (Claude, GPT, Grok, Astra) via OmniRoute. Trigger with /model or when the user asks to consult a specific model.
---

# Universal Model Gateway

Invoke any model from the 528 models indexed in `models.json` directly inside Antigravity.

## Execution
Run the universal invoker:
```bash
python3 /home/upc/every_thing_claude/ask_model.py "<USER_PROMPT>" --model "<MODEL_NAME>" --max-tokens 1024
```
Or use the MCP tool `ask_custom_model`.

## Guidelines
1. Accepts model aliases (e.g. `astra`, `grok`, `gpt`, `sonnet`, `opus`, or full IDs from `models.json`).
2. Returns the external model's answer directly in the Antigravity chat.
