"""
FastAPI Gateway to access Claude Fable and Claude Opus via OmniRoute or OpenRouter.
Run with: uvicorn claude_fastapi_gateway:app --host 0.0.0.0 --port 8000 --reload
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import httpx
import os

app = FastAPI(title="Claude Fable & Opus FastAPI Gateway", version="1.0.0")

OMNIROUTE_BASE_URL = os.getenv("OMNIROUTE_BASE_URL", "http://127.0.0.1:20128")
OMNIROUTE_API_KEY = os.getenv(
    "OMNIROUTE_API_KEY", 
    "sk-ant-api03-dummy-key-for-local-routing-to-work-properly-with-omniroute-AAAAAAAAAAAAAAAAAAAAAAA"
)

# Supported model map
MODEL_MAP = {
    "fable": "claude-fable-5",
    "claude-fable": "claude-fable-5",
    "claude-fable-5": "claude-fable-5",
    "opus": "claude-opus-5",
    "claude-opus": "claude-opus-5",
    "claude-opus-5": "claude-opus-5",
}

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    model: str = Field(..., description="fable or opus (e.g. claude-fable-5, claude-opus-5)")
    messages: List[ChatMessage]
    max_tokens: Optional[int] = 1024
    temperature: Optional[float] = 0.7

@app.get("/")
def root():
    return {
        "status": "online",
        "supported_models": ["fable (claude-fable-5)", "opus (claude-opus-5)"],
        "gateway": OMNIROUTE_BASE_URL
    }

@app.post("/v1/chat/completions")
async def chat_completion(request: ChatRequest):
    resolved_model = MODEL_MAP.get(request.model.lower(), request.model)
    payload = {
        "model": resolved_model,
        "messages": [m.model_dump() for m in request.messages],
        "max_tokens": request.max_tokens,
        "temperature": request.temperature,
    }
    
    headers = {
        "Authorization": f"Bearer {OMNIROUTE_API_KEY}",
        "Content-Type": "application/json"
    }
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            resp = await client.post(
                f"{OMNIROUTE_BASE_URL}/v1/chat/completions",
                json=payload,
                headers=headers
            )
            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

@app.post("/v1/messages")
async def anthropic_messages(request: Dict[str, Any]):
    """Native Anthropic Messages API passthrough"""
    headers = {
        "x-api-key": OMNIROUTE_API_KEY,
        "anthropic-version": "2023-06-01",
        "Content-Type": "application/json"
    }
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            resp = await client.post(
                f"{OMNIROUTE_BASE_URL}/v1/messages",
                json=request,
                headers=headers
            )
            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("claude_fastapi_gateway:app", host="0.0.0.0", port=8000, reload=True)
