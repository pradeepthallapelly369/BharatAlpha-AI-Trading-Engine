import json
import requests
import ollama
from typing import List, Dict, Any, Tuple

try:
    from .config import (
        OMNIROUTE_URL, OMNIROUTE_API_KEY, PRIMARY_CLOUD_MODEL,
        DEFAULT_LOCAL_MODEL, FALLBACK_LOCAL_MODEL
    )
    from .tools import (
        TOOLS_SCHEMA, TOOLS_MAPPING, execute_terminal, send_email,
        get_system_health, run_job_hunt, remember, recall, list_running_services
    )
except ImportError:
    from config import (
        OMNIROUTE_URL, OMNIROUTE_API_KEY, PRIMARY_CLOUD_MODEL,
        DEFAULT_LOCAL_MODEL, FALLBACK_LOCAL_MODEL
    )
    from tools import (
        TOOLS_SCHEMA, TOOLS_MAPPING, execute_terminal, send_email,
        get_system_health, run_job_hunt, remember, recall, list_running_services
    )

TOOL_FUNCTIONS = [
    execute_terminal,
    send_email,
    get_system_health,
    run_job_hunt,
    remember,
    recall,
    list_running_services
]

SYSTEM_PROMPT = """You are Pradeep's Master Personal AI Agent.
You assist Pradeep with daily tasks, developer workflows, system monitoring, emails, and job automation.
You have real tools to execute commands, send emails, trigger job hunting routines, remember preferences, and monitor this machine.
Be concise, proactive, accurate, and professional.
When a user asks to perform an action (e.g. check system, run command, send email, remember something), use the appropriate tool.
"""

def call_omniroute(messages: List[Dict[str, Any]], model: str = PRIMARY_CLOUD_MODEL) -> Dict[str, Any]:
    url = f"{OMNIROUTE_URL}/chat/completions"
    headers = {
        "Authorization": f"Bearer {OMNIROUTE_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "messages": messages,
        "tools": TOOLS_SCHEMA,
        "max_tokens": 1024
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()

def call_ollama(messages: List[Dict[str, Any]], model: str = DEFAULT_LOCAL_MODEL) -> Dict[str, Any]:
    try:
        response = ollama.chat(
            model=model,
            messages=messages,
            tools=TOOL_FUNCTIONS
        )
        return {"source": "ollama", "response": response}
    except Exception as e:
        if model != FALLBACK_LOCAL_MODEL:
            response = ollama.chat(
                model=FALLBACK_LOCAL_MODEL,
                messages=messages,
                tools=TOOL_FUNCTIONS
            )
            return {"source": "ollama", "response": response}
        raise e

def process_agent_turn(conversation_history: List[Dict[str, Any]]) -> Tuple[str, str]:
    """
    Executes an agent turn with tool execution.
    Returns: (final_reply_text, engine_used)
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + conversation_history
    engine_used = "Astra / Cloud"
    
    # 1. Try Cloud (OmniRoute / Astra)
    try:
        cloud_resp = call_omniroute(messages)
        choice = cloud_resp["choices"][0]["message"]
        
        tool_calls = choice.get("tool_calls")
        if tool_calls:
            messages.append(choice)
            for tc in tool_calls:
                fn_name = tc["function"]["name"]
                args = json.loads(tc["function"].get("arguments", "{}"))
                if fn_name in TOOLS_MAPPING:
                    tool_res = TOOLS_MAPPING[fn_name](**args)
                else:
                    tool_res = f"Error: unknown tool '{fn_name}'"
                
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "name": fn_name,
                    "content": str(tool_res)
                })
            final_resp = call_omniroute(messages)
            return final_resp["choices"][0]["message"].get("content", ""), "Astra (Cloud)"
        
        content = choice.get("content", "")
        if content:
            return content, "Astra (Cloud)"
            
    except Exception:
        # Seamlessly fall back to local model if cloud encounters 429, timeout, or error
        pass

    # 2. Local Fallback (Ollama: Gemma4 or Llama3.1)
    engine_used = f"Local ({DEFAULT_LOCAL_MODEL})"
    try:
        ollama_res = call_ollama(messages, model=DEFAULT_LOCAL_MODEL)
        msg = ollama_res["response"]["message"]
        tool_calls = msg.get("tool_calls")
        
        if tool_calls:
            tool_outputs = []
            for tc in tool_calls:
                fn_name = tc.function.name
                args = tc.function.arguments or {}
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except Exception:
                        args = {}
                if fn_name in TOOLS_MAPPING:
                    tool_res = TOOLS_MAPPING[fn_name](**args)
                else:
                    tool_res = f"Error: unknown tool '{fn_name}'"
                tool_outputs.append(f"[{fn_name}]:\n{tool_res}")
            
            # Send tool outputs back to LLM to formulate final reply
            messages.append({
                "role": "assistant",
                "content": f"Calling tools: {[tc.function.name for tc in tool_calls]}"
            })
            messages.append({
                "role": "user",
                "content": f"Tool execution output:\n" + "\n\n".join(tool_outputs) + "\n\nPlease summarize the result clearly and directly for Pradeep."
            })
            summary_res = call_ollama(messages, model=DEFAULT_LOCAL_MODEL)
            return summary_res["response"]["message"].get("content", ""), engine_used
            
        return msg.get("content", ""), engine_used
        
    except Exception as local_err:
        return f"Agent Error: {local_err}", "Offline Error"
