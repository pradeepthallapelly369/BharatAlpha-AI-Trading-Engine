---
name: chatgpt-astra
description: |
  Invokes ChatGPT Astra (OpenAI GPT-6 Astra, 1.05M Context reasoning model) via the local OmniRoute gateway.
  Use when the user asks to consult Astra, run deep reasoning with ChatGPT Astra, get a second opinion from Astra,
  or analyze complex tasks with OpenAI's 1.05M-context flagship model.
license: Apache-2.0
metadata:
  version: v1
  author: custom
---

# ChatGPT Astra Skill

This skill enables Antigravity to consult **ChatGPT Astra** (OpenAI `gpt-6-astra`, 1.05M context window) using the local OmniRoute gateway (`http://127.0.0.1:20128`).

## When to Use
- When the user asks to "consult Astra", "ask Astra", or "use ChatGPT Astra".
- For deep mathematical, algorithmic, or multi-step logic problem solving requiring long reasoning traces.
- For second opinions on code architecture or complex refactoring across huge codebases (1M context).

## How to Execute
Run the local CLI tool:
```bash
python3 /home/upc/every_thing_claude/ask_astra.py "Your prompt or question"
```

With custom max tokens (default is 1024):
```bash
python3 /home/upc/every_thing_claude/ask_astra.py -m 1024 "Your prompt here"
```

Or query the local OmniRoute gateway directly:
```bash
curl -N -X POST http://127.0.0.1:20128/v1/chat/completions \
  -H "Authorization: Bearer sk-ant-api03-dummy-key-for-local-routing-to-work-properly-with-omniroute-AAAAAAAAAAAAAAAAAAAAAAA" \
  -H "Content-Type: application/json" \
  -d '{"model": "chatgpt-astra", "messages": [{"role": "user", "content": "Analyze..."}], "stream": true, "max_tokens": 1024}'
```
