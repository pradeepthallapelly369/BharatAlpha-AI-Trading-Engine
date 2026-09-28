---
name: astra
description: Directly consults ChatGPT Astra (OpenAI GPT-6 Astra, 1.05M Context reasoning model) via OmniRoute. Trigger with /astra or when the user asks for ChatGPT Astra reasoning.
---

# ChatGPT Astra (GPT-6 Astra)

Invoke OpenAI's flagship 1.05M context reasoning model directly inside Antigravity without needing external CLIs.

## Execution
Run the local CLI helper or invoke the MCP tool:
```bash
python3 /home/upc/every_thing_claude/ask_model.py "<USER_PROMPT>" --model astra --max-tokens 1024
```
Or use the MCP tool `ask_chatgpt_astra`.

## Guidelines
1. Pass the user's inquiry or code context directly to Astra.
2. Present Astra's reasoning and final solution directly in the Antigravity chat.
