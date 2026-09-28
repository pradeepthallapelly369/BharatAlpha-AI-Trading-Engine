#!/usr/bin/env python3
"""
MCP Server for OmniRoute Frontier Models
Exposes ChatGPT Astra, xAI Grok, OpenAI GPT, and Anthropic Claude
directly to Antigravity as native tools via Standard Input/Output.
"""
import sys
import json
import requests

OMNIRUTE_URL = "http://127.0.0.1:20128/api/v1/chat/completions"
OMNIRUTE_API_KEY = "sk-ant-api03-dummy-key-for-local-routing-to-work-properly-with-omniroute-AAAAAAAAAAAAAAAAAAAAAAA"

TOOLS = [
    {
        "name": "ask_chatgpt_astra",
        "description": "Invoke ChatGPT Astra (OpenAI GPT-6 Astra, 1.05M Context reasoning model) via OmniRoute to perform deep reasoning, complex code analysis, or get high-level second opinions.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "The prompt or task for ChatGPT Astra"},
                "max_tokens": {"type": "integer", "description": "Maximum tokens to generate (default: 1024)", "default": 1024}
            },
            "required": ["prompt"]
        }
    },
    {
        "name": "ask_xai_grok",
        "description": "Invoke xAI Grok (Grok 4.6) via OmniRoute for witty, direct, frontier reasoning and coding assistance.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "The prompt or task for Grok"},
                "max_tokens": {"type": "integer", "description": "Maximum tokens to generate (default: 1024)", "default": 1024}
            },
            "required": ["prompt"]
        }
    },
    {
        "name": "ask_openai_gpt",
        "description": "Invoke OpenAI GPT (GPT-4o or GPT-4o-mini) via OmniRoute for general knowledge, coding, and fast analysis.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "The prompt or task for GPT"},
                "model": {"type": "string", "description": "Model ID (e.g. openrouter/openai/gpt-4o, openrouter/openai/gpt-4o-mini)", "default": "openrouter/openai/gpt-4o"},
                "max_tokens": {"type": "integer", "description": "Maximum tokens to generate (default: 1024)", "default": 1024}
            },
            "required": ["prompt"]
        }
    },
    {
        "name": "ask_custom_model",
        "description": "Invoke any of the 528 frontier models (Claude, GPT, Grok, Astra) indexed in models.json via OmniRoute.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "The prompt to send to the model"},
                "model": {"type": "string", "description": "The model identifier or alias"},
                "max_tokens": {"type": "integer", "description": "Maximum tokens to generate (default: 1024)", "default": 1024}
            },
            "required": ["prompt", "model"]
        }
    }
]

def query_omniroute(prompt: str, model: str, max_tokens: int = 1024) -> str:
    # Resolve aliases
    model_aliases = {
        "astra": "openrouter/openai/gpt-6-astra",
        "chatgpt-astra": "openrouter/openai/gpt-6-astra",
        "grok": "openrouter/x-ai/grok-4.6",
        "gpt": "openrouter/openai/gpt-4o",
        "gpt-4o": "openrouter/openai/gpt-4o",
        "sonnet": "openrouter/anthropic/claude-sonnet-4.6",
        "opus": "openrouter/anthropic/claude-opus-4.6",
    }
    resolved_model = model_aliases.get(model.lower(), model)
    if not (resolved_model.startswith("openrouter/") or resolved_model.startswith("openai/") or resolved_model.startswith("anthropic/")):
        resolved_model = f"openrouter/{resolved_model}"
        
    payload = {
        "model": resolved_model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "stream": False
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {OMNIRUTE_API_KEY}"
    }
    
    try:
        resp = requests.post(OMNIRUTE_URL, headers=headers, json=payload, timeout=90)
        if resp.status_code == 402:
            import re
            m = re.search(r"only afford (\d+)", resp.text)
            if m:
                affordable = int(m.group(1))
                if affordable > 5 and affordable < max_tokens:
                    payload["max_tokens"] = affordable
                    resp = requests.post(OMNIRUTE_URL, headers=headers, json=payload, timeout=90)
        resp.raise_for_status()
        data = resp.json()
        return data.get("choices", [{}])[0].get("message", {}).get("content", "")
    except Exception as e:
        return f"Error executing query on {resolved_model}: {str(e)}"

def handle_message(msg: dict):
    msg_id = msg.get("id")
    method = msg.get("method")
    params = msg.get("params", {})
    
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {}
                },
                "serverInfo": {
                    "name": "omniroute-model-hub",
                    "version": "1.0.0"
                }
            }
        }
    elif method == "notifications/initialized":
        return None
    elif method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    elif method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "tools": TOOLS
            }
        }
    elif method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        prompt = arguments.get("prompt", "")
        max_tokens = arguments.get("max_tokens", 1024)
        
        if tool_name == "ask_chatgpt_astra":
            output = query_omniroute(prompt, "openrouter/openai/gpt-6-astra", max_tokens)
        elif tool_name == "ask_xai_grok":
            output = query_omniroute(prompt, "openrouter/x-ai/grok-4.6", max_tokens)
        elif tool_name == "ask_openai_gpt":
            model = arguments.get("model", "openrouter/openai/gpt-4o")
            output = query_omniroute(prompt, model, max_tokens)
        elif tool_name == "ask_custom_model":
            model = arguments.get("model", "openrouter/openai/gpt-6-astra")
            output = query_omniroute(prompt, model, max_tokens)
        else:
            output = f"Unknown tool: {tool_name}"
            
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": output
                    }
                ]
            }
        }
    else:
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "error": {
                "code": -32601,
                "message": f"Method not found: {method}"
            }
        }

def main():
    while True:
        line = sys.stdin.readline()
        if not line:
            break
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
            resp = handle_message(msg)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
        except Exception as e:
            sys.stderr.write(f"MCP error: {e}\n")
            sys.stderr.flush()

if __name__ == "__main__":
    main()
