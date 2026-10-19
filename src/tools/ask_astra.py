#!/usr/bin/env python3
"""
CLI helper to query ChatGPT Astra (OpenAI GPT-6 Astra) via local OmniRoute gateway.
Usage:
  python3 ask_astra.py "Your prompt here"
  python3 ask_astra.py --system "Custom system prompt" "Your prompt"
"""
import sys
import json
import argparse
import urllib.request
import urllib.error

OMNIROUTE_URL = "http://127.0.0.1:20128/api/v1/chat/completions"
OMNIROUTE_API_KEY = "sk-ant-api03-dummy-key-for-local-routing-to-work-properly-with-omniroute-AAAAAAAAAAAAAAAAAAAAAAA"
DEFAULT_MODEL = "openrouter/openai/gpt-6-astra"

def query_astra(prompt: str, system_prompt: str = None, max_tokens: int = 1024, stream: bool = True, show_reasoning: bool = False):
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": DEFAULT_MODEL,
        "messages": messages,
        "max_tokens": max_tokens,
        "stream": stream
    }

    req = urllib.request.Request(
        OMNIROUTE_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {OMNIROUTE_API_KEY}",
            "Content-Type": "application/json"
        }
    )

    try:
        with urllib.request.urlopen(req) as resp:
            if stream:
                has_content = False
                reasoning_chunks = []
                for line in resp:
                    line = line.decode("utf-8").strip()
                    if line.startswith("data: "):
                        data_str = line[6:]
                        if data_str == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data_str)
                            choices = chunk.get("choices", [])
                            if choices:
                                delta = choices[0].get("delta", {})
                                content = delta.get("content", "")
                                reasoning = delta.get("reasoning", "")
                                
                                if content:
                                    has_content = True
                                    sys.stdout.write(content)
                                    sys.stdout.flush()
                                elif reasoning:
                                    reasoning_chunks.append(reasoning)
                                    if show_reasoning:
                                        sys.stdout.write(f"\033[90m{reasoning}\033[0m")
                                        sys.stdout.flush()
                        except Exception:
                            pass
                if not has_content and reasoning_chunks and not show_reasoning:
                    # If all tokens were spent on reasoning traces, print the reasoning
                    sys.stdout.write("".join(reasoning_chunks))
                print()
            else:
                data = json.loads(resp.read().decode("utf-8"))
                choice = data["choices"][0]["message"]
                content = choice.get("content") or choice.get("reasoning") or ""
                print(content)
    except urllib.error.HTTPError as e:
        err_msg = e.read().decode("utf-8")
        if e.code == 402:
            import re
            m = re.search(r"only afford (\d+)", err_msg)
            if m:
                affordable = int(m.group(1))
                if affordable > 5 and affordable < max_tokens:
                    sys.stderr.write(f"[Info] Auto-adjusting to affordable token limit: {affordable} tokens...\n")
                    return query_astra(prompt, system_prompt=system_prompt, max_tokens=affordable, stream=stream, show_reasoning=show_reasoning)
        print(f"Error (HTTP {e.code}): {err_msg}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Query ChatGPT Astra (GPT-6 Astra, 1.05M Context)")
    parser.add_argument("prompt", nargs="+", help="The user prompt to send to Astra")
    parser.add_argument("--system", "-s", help="Optional system instruction for Astra")
    parser.add_argument("--max-tokens", "-t", type=int, default=1024, help="Max tokens (default: 1024)")
    parser.add_argument("--no-stream", action="store_true", help="Disable streaming output")
    parser.add_argument("--reasoning", "-r", action="store_true", help="Display internal reasoning traces")
    args = parser.parse_args()

    full_prompt = " ".join(args.prompt)
    query_astra(
        full_prompt, 
        system_prompt=args.system, 
        max_tokens=args.max_tokens, 
        stream=not args.no_stream,
        show_reasoning=args.reasoning
    )

if __name__ == "__main__":
    main()
