"""
FastAPI AI Gateway for Claude, GPT, and Grok Models via OmniRoute.
Provides unified OpenAI-compatible (/v1/chat/completions, /v1/models) and
Anthropic-compatible (/v1/messages) access with model aliasing and streaming.

Run with:
  uvicorn claude_fastapi_gateway:app --host 0.0.0.0 --port 8000 --reload
"""
import os
import json
import time
from typing import List, Optional, Dict, Any
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import httpx

# ==========================================
# NEXUS CENTRAL ECOSYSTEM INTEGRATION
# ==========================================
import sys
sys.path.insert(0, '/home/upc/every_thing_claude')
from src.tools.nexus_core import (
    get_ecosystem_status,
    search_skills,
    load_skills_catalog,
    control_service,
    sync_all_community_plugins
)


app = FastAPI(
    title="OmniRoute AI Gateway (Claude, GPT, Grok)",
    description="Unified API Gateway connecting Claude, OpenAI GPT, and xAI Grok frontier models.",
    version="2.0.0"
)

# Enable CORS for external web dashboards or local tooling
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

OMNIROUTE_BASE_URL = os.getenv("OMNIROUTE_BASE_URL", "http://127.0.0.1:20128")
OMNIROUTE_API_KEY = os.getenv(
    "OMNIROUTE_API_KEY", 
    "sk-ant-api03-dummy-key-for-local-routing-to-work-properly-with-omniroute-AAAAAAAAAAAAAAAAAAAAAAA"
)

# ==========================================
# MODEL DEFINITIONS & ALIAS MAP
# ==========================================

# 1. Claude Family (Anthropic)
CLAUDE_MODELS = {
    # Frontier / v5 series
    "claude-opus-5.5": "openrouter/anthropic/claude-opus-5.5",
    "claude-opus-5": "openrouter/anthropic/claude-opus-5",
    "claude-fable-5.1": "openrouter/anthropic/claude-fable-5.1",
    "claude-fable-5": "openrouter/anthropic/claude-fable-5",
    "claude-sonnet-5": "openrouter/anthropic/claude-sonnet-5",
    "claude-fable-latest": "openrouter/~anthropic/claude-fable-latest",
    "claude-opus-latest": "openrouter/~anthropic/claude-opus-latest",
    "claude-sonnet-latest": "openrouter/~anthropic/claude-sonnet-latest",
    "claude-haiku-latest": "openrouter/~anthropic/claude-haiku-latest",
    # v4 series
    "claude-opus-4.8": "openrouter/anthropic/claude-opus-4.8",
    "claude-opus-4.7": "openrouter/anthropic/claude-opus-4.7",
    "claude-sonnet-4.6": "openrouter/anthropic/claude-sonnet-4.6",
    "claude-opus-4.6": "openrouter/anthropic/claude-opus-4.6",
    "claude-opus-4.5": "openrouter/anthropic/claude-opus-4.5",
    "claude-haiku-4.5": "openrouter/anthropic/claude-haiku-4.5",
    "claude-sonnet-4.5": "openrouter/anthropic/claude-sonnet-4.5",
    "claude-opus-4.1": "openrouter/anthropic/claude-opus-4.1",
    "claude-sonnet-4": "openrouter/anthropic/claude-sonnet-4",
    # Legacy aliases mapped to recommended active targets
    "claude-3-5-sonnet": "openrouter/anthropic/claude-sonnet-4.6",
    "claude-3-5-sonnet-20241022": "openrouter/anthropic/claude-sonnet-4.6",
    "claude-3-5-sonnet-latest": "openrouter/anthropic/claude-sonnet-4.6",
    "claude-3-5-haiku": "openrouter/anthropic/claude-haiku-4.5",
    "claude-3-5-haiku-latest": "openrouter/anthropic/claude-haiku-4.5",
    "claude-3-haiku": "openrouter/anthropic/claude-haiku-4.5",
    "claude-3-opus": "openrouter/anthropic/claude-opus-5",
    # Shorthand aliases
    "claude": "openrouter/anthropic/claude-sonnet-4.6",
    "sonnet": "openrouter/anthropic/claude-sonnet-4.6",
    "haiku": "openrouter/anthropic/claude-haiku-4.5",
    "opus": "openrouter/anthropic/claude-opus-5",
    "fable": "openrouter/anthropic/claude-fable-5",
    "claude-sonnet": "openrouter/anthropic/claude-sonnet-4.6",
    "claude-opus": "openrouter/anthropic/claude-opus-5",
    "claude-haiku": "openrouter/anthropic/claude-haiku-4.5",
    "claude-fable": "openrouter/anthropic/claude-fable-5",
}

# 2. GPT Family (OpenAI)
GPT_MODELS = {
    # Frontier GPT-4o & Reasoning series
    "gpt-4o": "openrouter/openai/gpt-4o",
    "gpt-4o-mini": "openrouter/openai/gpt-4o-mini",
    "gpt-4-turbo": "openrouter/openai/gpt-4-turbo",
    "gpt-4": "openrouter/openai/gpt-4",
    "gpt-3.5-turbo": "openrouter/openai/gpt-3.5-turbo",
    "chatgpt-4o-latest": "openrouter/openai/chatgpt-4o-latest",
    # Reasoning o-series
    "o1": "openrouter/openai/o1",
    "o1-pro": "openrouter/openai/o1-pro",
    "o1-mini": "openrouter/openai/o1-mini",
    "o3": "openrouter/openai/o3",
    "o3-mini": "openrouter/openai/o3-mini",
    "o3-mini-high": "openrouter/openai/o3-mini-high",
    "o3-pro": "openrouter/openai/o3-pro",
    "o4-mini": "openrouter/openai/o4-mini",
    "o4-mini-high": "openrouter/openai/o4-mini-high",
    # v4.1 & Next-gen preview series
    "gpt-4.1": "openrouter/openai/gpt-4.1",
    "gpt-4.1-mini": "openrouter/openai/gpt-4.1-mini",
    "gpt-4.1-nano": "openrouter/openai/gpt-4.1-nano",
    "gpt-5": "openrouter/openai/gpt-5",
    "gpt-5-mini": "openrouter/openai/gpt-5-mini",
    "gpt-5-pro": "openrouter/openai/gpt-5-pro",
    "gpt-5.1": "openrouter/openai/gpt-5.1",
    "gpt-5.2": "openrouter/openai/gpt-5.2",
    "gpt-5.3-codex": "openrouter/openai/gpt-5.3-codex",
    "gpt-5.4": "openrouter/openai/gpt-5.4",
    "gpt-5.5": "openrouter/openai/gpt-5.5",
    "gpt-5.6-sol": "openrouter/openai/gpt-5.6-sol",
    "gpt-5.6-luna": "openrouter/openai/gpt-5.6-luna",
    "gpt-5.6-terra": "openrouter/openai/gpt-5.6-terra",
    "gpt-6-sol": "openrouter/openai/gpt-6-sol",
    "gpt-6-luna": "openrouter/openai/gpt-6-luna",
    "gpt-6-astra": "openrouter/openai/gpt-6-astra",
    "gpt-6-astra-pro": "openrouter/openai/gpt-6-astra-pro",
    "gpt-astra": "openrouter/openai/gpt-6-astra",
    "gpt-astra-latest": "openrouter/~openai/gpt-astra-latest",
    "chatgpt-astra": "openrouter/openai/gpt-6-astra",
    "astra": "openrouter/openai/gpt-6-astra",
    # Shorthand aliases
    "gpt": "openrouter/openai/gpt-4o",
    "gpt4": "openrouter/openai/gpt-4o",
    "gpt4o": "openrouter/openai/gpt-4o",
    "gpt4omini": "openrouter/openai/gpt-4o-mini",
    "4o": "openrouter/openai/gpt-4o",
    "4o-mini": "openrouter/openai/gpt-4o-mini",
}

# 3. Grok Family (xAI)
GROK_MODELS = {
    # Grok frontier & recent series
    "grok-4.7": "openrouter/x-ai/grok-4.7",
    "grok-4.6": "openrouter/x-ai/grok-4.6",
    "grok-4.5": "openrouter/x-ai/grok-4.5",
    "grok-latest": "openrouter/~x-ai/grok-latest",
    "grok-4.3": "openrouter/x-ai/grok-4.3",
    "grok-4.20": "openrouter/x-ai/grok-4.20",
    "grok-4.20-multi-agent": "openrouter/x-ai/grok-4.20-multi-agent",
    "grok-build-0.1": "openrouter/x-ai/grok-build-0.1",
    "grok-2": "openrouter/x-ai/grok-2",
    "grok-2-1212": "openrouter/x-ai/grok-2-1212",
    "grok-beta": "openrouter/x-ai/grok-4.6",
    "grok-vision-beta": "openrouter/x-ai/grok-4.6",
    # Shorthand aliases
    "grok": "openrouter/x-ai/grok-4.6",
    "grok4": "openrouter/x-ai/grok-4.6",
    "grok2": "openrouter/x-ai/grok-2",
}

# Combined Model Map
MODEL_MAP: Dict[str, str] = {
    **CLAUDE_MODELS,
    **GPT_MODELS,
    **GROK_MODELS,
}

def resolve_model(model_name: str) -> str:
    """Resolve an incoming model string or alias to its canonical routing target."""
    if not model_name:
        return "openrouter/anthropic/claude-sonnet-4.6"
    norm = model_name.strip().lower()
    # Direct dictionary match
    if norm in MODEL_MAP:
        return MODEL_MAP[norm]
    # Handle version tag suffix e.g. claude-fable-5[1m]
    if "[" in norm and "]" in norm:
        base = norm.split("[")[0].strip()
        if base in MODEL_MAP:
            return MODEL_MAP[base]
    # Check if already prefixed
    if norm.startswith("openrouter/") or norm.startswith("anthropic/") or norm.startswith("openai/") or norm.startswith("x-ai/"):
        return model_name
    # Pass through verbatim to let OmniRoute resolve
    return model_name


class ChatMessage(BaseModel):
    role: str
    content: Any

class ChatRequest(BaseModel):
    model: str = Field(..., description="Model alias (e.g. claude-sonnet-4.6, gpt-4o, grok-4.6)")
    messages: List[ChatMessage]
    max_tokens: Optional[int] = 1024
    temperature: Optional[float] = 0.7
    stream: Optional[bool] = False
    extra_body: Optional[Dict[str, Any]] = None

    class Config:
        extra = "allow"


@app.get("/")
def root():
    return {
        "status": "online",
        "gateway": OMNIROUTE_BASE_URL,
        "summary": {
            "claude_models": len(CLAUDE_MODELS),
            "gpt_models": len(GPT_MODELS),
            "grok_models": len(GROK_MODELS),
            "total_configured_aliases": len(MODEL_MAP)
        },
        "featured_models": {
            "claude": [
                "claude-opus-5.5", "claude-opus-5", "claude-fable-5.1",
                "claude-sonnet-5", "claude-sonnet-4.6", "claude-haiku-4.5"
            ],
            "gpt": [
                "gpt-4o", "gpt-4o-mini", "o1", "o3-mini", "o4-mini", "gpt-5.6-sol"
            ],
            "grok": [
                "grok-4.7", "grok-4.6", "grok-4.5", "grok-latest"
            ]
        },
        "endpoints": [
            "/v1/models (GET)",
            "/v1/chat/completions (POST)",
            "/v1/messages (POST)"
        ]
    }




@app.get('/health')
async def health_check():
    '''Enhanced self-diagnosis endpoint for Claude Fable & Antigravity.'''
    import socket
    omniroute_ok = False
    try:
        with socket.create_connection(('127.0.0.1', 20128), timeout=0.5):
            omniroute_ok = True
    except Exception:
        omniroute_ok = False

    eco = get_ecosystem_status()
    active_svcs = [s['name'] for s in eco['services'] if s['healthy']]

    return {
        'status': 'healthy' if omniroute_ok else 'degraded',
        'gateway': 'online',
        'omniroute_connected': omniroute_ok,
        'omniroute_url': OMNIROUTE_BASE_URL,
        'active_services_count': len(active_svcs),
        'active_services': active_svcs,
        'skills_indexed': eco['skills_count'],
        'worktrees': [
            {'name': w['name'], 'branch': w.get('branch'), 'dirty': w.get('dirty_count', 0)}
            for w in eco['worktrees']
        ],
        'timestamp': eco['timestamp']
    }


@app.get('/nexus/status')
def nexus_status():
    '''Returns the full real-time Nexus ecosystem telemetry payload.'''
    return get_ecosystem_status()


@app.get('/nexus/skills')
def nexus_skills(q: Optional[str] = None, category: Optional[str] = None):
    '''Search across all 508 indexed agent skills.'''
    return search_skills(query=q, category=category)


@app.get('/nexus/skills/{skill_name}')
def nexus_skill_detail(skill_name: str):
    '''Dynamic Skill Retriever: Returns full SKILL.md content for on-demand injection.'''
    catalog = load_skills_catalog()
    target_skill = next((s for s in catalog if s['name'].lower() == skill_name.lower()), None)
    if not target_skill:
        raise HTTPException(status_code=404, detail=f'Skill {skill_name} not found in Nexus catalog.')
    file_path = target_skill['path']
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f'Skill file {file_path} does not exist on disk.')
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    return {
        'name': target_skill['name'],
        'category': target_skill['category'],
        'description': target_skill['description'],
        'path': file_path,
        'content': content
    }


@app.post('/nexus/service/{action}/{service_id}')
def nexus_service_control(action: str, service_id: str):
    '''Direct service control for Claude Fable (start, stop, restart, status).'''
    if action not in ['start', 'stop', 'restart', 'status']:
        raise HTTPException(status_code=400, detail='Invalid action.')
    success, msg = control_service(service_id, action)
    return {'success': success, 'service': service_id, 'action': action, 'message': msg}


@app.post('/nexus/sync')
def nexus_sync_plugins():
    '''Trigger parallel pull & sync across all 33 community plugins.'''
    results = sync_all_community_plugins()
    return {'status': 'success', 'synced_count': len(results), 'results': results}


@app.get("/v1/models")
async def list_models():
    """Standard OpenAI-compatible list models endpoint."""
    created_time = int(time.time())
    model_entries = []

    # Claude models
    for alias, target in CLAUDE_MODELS.items():
        model_entries.append({
            "id": alias,
            "object": "model",
            "created": created_time,
            "owned_by": "anthropic",
            "root": target,
            "permission": []
        })

    # GPT models
    for alias, target in GPT_MODELS.items():
        model_entries.append({
            "id": alias,
            "object": "model",
            "created": created_time,
            "owned_by": "openai",
            "root": target,
            "permission": []
        })

    # Grok models
    for alias, target in GROK_MODELS.items():
        model_entries.append({
            "id": alias,
            "object": "model",
            "created": created_time,
            "owned_by": "x-ai",
            "root": target,
            "permission": []
        })

    return {"object": "list", "data": model_entries}


@app.post("/v1/chat/completions")
async def chat_completion(request: Request):
    """OpenAI-compatible Chat Completions endpoint with streaming support."""
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    raw_model = body.get("model", "claude-sonnet-4.6")
    resolved_model = resolve_model(raw_model)
    body["model"] = resolved_model
    if "max_tokens" not in body or body.get("max_tokens") is None:
        body["max_tokens"] = 1024
    is_stream = body.get("stream", False)

    headers = {
        "Authorization": f"Bearer {OMNIROUTE_API_KEY}",
        "Content-Type": "application/json"
    }

    if is_stream:
        async def stream_generator():
            async with httpx.AsyncClient(timeout=120.0) as client:
                async with client.stream(
                    "POST",
                    f"{OMNIROUTE_BASE_URL}/v1/chat/completions",
                    json=body,
                    headers=headers
                ) as resp:
                    if resp.status_code != 200:
                        err_content = await resp.aread()
                        yield f"data: {json.dumps({'error': err_content.decode()})}\n\n"
                        return
                    async for chunk in resp.aiter_raw():
                        yield chunk

        return StreamingResponse(stream_generator(), media_type="text/event-stream")

    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            resp = await client.post(
                f"{OMNIROUTE_BASE_URL}/v1/chat/completions",
                json=body,
                headers=headers
            )
            return JSONResponse(status_code=resp.status_code, content=resp.json())
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


@app.post("/v1/messages")
async def anthropic_messages(request: Request):
    """Native Anthropic Messages API passthrough with model resolution."""
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    raw_model = body.get("model", "claude-sonnet-4.6")
    body["model"] = resolve_model(raw_model)
    if "max_tokens" not in body or body.get("max_tokens") is None:
        body["max_tokens"] = 1024
    is_stream = body.get("stream", False)

    headers = {
        "x-api-key": OMNIROUTE_API_KEY,
        "anthropic-version": "2023-06-01",
        "Content-Type": "application/json"
    }

    if is_stream:
        async def stream_generator():
            async with httpx.AsyncClient(timeout=120.0) as client:
                async with client.stream(
                    "POST",
                    f"{OMNIROUTE_BASE_URL}/v1/messages",
                    json=body,
                    headers=headers
                ) as resp:
                    if resp.status_code != 200:
                        err_content = await resp.aread()
                        yield f"event: error\ndata: {err_content.decode()}\n\n"
                        return
                    async for chunk in resp.aiter_raw():
                        yield chunk

        return StreamingResponse(stream_generator(), media_type="text/event-stream")

    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            resp = await client.post(
                f"{OMNIROUTE_BASE_URL}/v1/messages",
                json=body,
                headers=headers
            )
            return JSONResponse(status_code=resp.status_code, content=resp.json())
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("GATEWAY_PORT", os.getenv("PORT", "8008")))
    print(f"Starting Claude, GPT, Grok FastAPI Gateway on http://0.0.0.0:{port}")
    uvicorn.run("claude_fastapi_gateway:app", host="0.0.0.0", port=port, reload=True)
