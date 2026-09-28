#!/usr/bin/env python3
"""
Universal Model Invoker via OmniRoute Gateway (http://127.0.0.1:20128)
Supports all 528 models: Claude, GPT, Grok, and Astra.
Default max_tokens: 1024 (auto-capped if provider balance constraint detected)
"""
import sys
import argparse
import requests
import json

OMNIRUTE_URL = "http://127.0.0.1:20128/api/v1/chat/completions"
OMNIRUTE_API_KEY = "sk-ant-api03-dummy-key-for-local-routing-to-work-properly-with-omniroute-AAAAAAAAAAAAAAAAAAAAAAA"

MODEL_ALIASES = {
    "astra": "openrouter/openai/gpt-6-astra",
    "gpt-6-astra": "openrouter/openai/gpt-6-astra",
    "chatgpt-astra": "openrouter/openai/gpt-6-astra",
    "grok": "openrouter/x-ai/grok-4.6",
    "grok-4.6": "openrouter/x-ai/grok-4.6",
    "grok-latest": "openrouter/~x-ai/grok-latest",
    "gpt": "openrouter/openai/gpt-4o",
    "gpt4o": "openrouter/openai/gpt-4o",
    "gpt-4o": "openrouter/openai/gpt-4o",
    "gpt-4o-mini": "openrouter/openai/gpt-4o-mini",
    "sonnet": "openrouter/anthropic/claude-sonnet-4.6",
    "claude-sonnet": "openrouter/anthropic/claude-sonnet-4.6",
    "opus": "openrouter/anthropic/claude-opus-4.6",
    "claude-opus": "openrouter/anthropic/claude-opus-4.6",
}

def resolve_model(model_name: str) -> str:
    cleaned = model_name.strip()
    if cleaned.lower() in MODEL_ALIASES:
        return MODEL_ALIASES[cleaned.lower()]
    if not (cleaned.startswith("openrouter/") or cleaned.startswith("openai/") or cleaned.startswith("anthropic/")):
        return f"openrouter/{cleaned}"
    return cleaned

def query_model(prompt: str, model: str = "openrouter/openai/gpt-6-astra", max_tokens: int = 1024, stream: bool = True):
    resolved_model = resolve_model(model)
    payload = {
        "model": resolved_model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": max_tokens,
        "stream": stream
    }
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {OMNIRUTE_API_KEY}"
    }
    
    try:
        response = requests.post(OMNIRUTE_URL, headers=headers, json=payload, stream=stream, timeout=120)
        
        # If openrouter credit constraint on max_tokens is hit, extract affordable limit and retry
        if response.status_code == 402:
            err_text = response.text
            import re
            m = re.search(r"only afford (\d+)", err_text)
            if m:
                affordable = int(m.group(1))
                if affordable > 5 and affordable < max_tokens:
                    sys.stderr.write(f"[Info] Auto-adjusting max_tokens to {affordable} based on current balance...\n")
                    payload["max_tokens"] = affordable
                    response = requests.post(OMNIRUTE_URL, headers=headers, json=payload, stream=stream, timeout=120)

        response.raise_for_status()
        
        if stream:
            full_content = []
            for line in response.iter_lines():
                if not line:
                    continue
                decoded = line.decode('utf-8')
                if decoded.startswith("data: "):
                    data_str = decoded[6:].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data_str)
                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                        content = delta.get("content", "")
                        if content:
                            sys.stdout.write(content)
                            sys.stdout.flush()
                            full_content.append(content)
                    except Exception:
                        continue
            print()
            return "".join(full_content)
        else:
            res_json = response.json()
            content = res_json.get("choices", [{}])[0].get("message", {}).get("content", "")
            print(content)
            return content
    except Exception as e:
        sys.stderr.write(f"Error querying {resolved_model}: {e}\n")
        if hasattr(e, 'response') and e.response is not None:
            sys.stderr.write(f"Details: {e.response.text}\n")
        return None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Query any AI model via OmniRoute")
    parser.add_argument("prompt", type=str, help="Prompt to send to the model")
    parser.add_argument("--model", "-m", type=str, default="openrouter/openai/gpt-6-astra", help="Model name or alias (astra, grok, gpt, sonnet, etc.)")
    parser.add_argument("--max-tokens", "-t", type=int, default=1024, help="Maximum tokens (default: 1024)")
    parser.add_argument("--no-stream", action="store_true", help="Disable streaming output")
    args = parser.parse_args()
    
    query_model(args.prompt, model=args.model, max_tokens=args.max_tokens, stream=not args.no_stream)
