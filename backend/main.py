import os
from pathlib import Path
from typing import Literal

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Load optional backend/.env without ever exposing it to the frontend.
load_dotenv(Path(__file__).with_name(".env"))
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "NOVA_ALLOWED_ORIGINS",
        "http://127.0.0.1:3000,http://localhost:3000,https://nova-nishantekka2007-6282.vercel.app,https://nova-git-main-nishantekka2007-6282.vercel.app",
    ).split(",")
    if origin.strip()
]

app = FastAPI(title="NOVA Local API", version="0.1.1")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=20000)


class ChatRequest(BaseModel):
    model: str = Field(min_length=1, max_length=120)
    messages: list[Message] = Field(min_length=1, max_length=80)


async def ollama_get(path: str):
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}{path}")
            response.raise_for_status()
            return response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise HTTPException(
            status_code=503,
            detail="Ollama is unavailable. Start Ollama and try again.",
        ) from exc


@app.get("/api/health")
async def health():
    try:
        data = await ollama_get("/api/tags")
        models = data.get("models", [])
        return {
            "status": "ok",
            "ollama": "connected",
            "model_count": len(models),
            "mode": "local-only",
        }
    except HTTPException:
        return {
            "status": "degraded",
            "ollama": "offline",
            "model_count": 0,
            "mode": "local-only",
        }


@app.get("/api/models")
async def models():
    data = await ollama_get("/api/tags")
    return {
        "models": [
            {"name": item.get("name"), "size": item.get("size")}
            for item in data.get("models", [])
            if item.get("name")
        ]
    }


@app.post("/api/chat")
async def chat(request: ChatRequest):
    # Only allow a model that Ollama reports as installed. No cloud fallback exists.
    data = await ollama_get("/api/tags")
    installed = {item.get("name") for item in data.get("models", [])}
    if request.model not in installed:
        raise HTTPException(
            status_code=400,
            detail="That model is not installed in Ollama. Refresh the model list.",
        )

    messages = [
        {"role": message.role, "content": message.content}
        for message in request.messages
    ]
    system_prompt = (
        "You are NOVA, a helpful, thoughtful personal AI companion. "
        "Be clear, warm, honest about uncertainty, and practical. "
        "You are running locally through Ollama. Do not claim to control "
        "the user's computer or access files unless a real, authorized tool exists."
    )
    if not messages or messages[0]["role"] != "system":
        messages.insert(0, {"role": "system", "content": system_prompt})

    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(180.0)) as client:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/chat",
                json={"model": request.model, "messages": messages, "stream": False},
            )
            response.raise_for_status()
            result = response.json()
    except httpx.TimeoutException as exc:
        raise HTTPException(status_code=504, detail="The local model took too long to respond.") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail="Ollama could not complete the request.") from exc

    content = result.get("message", {}).get("content", "")
    if not content:
        raise HTTPException(status_code=502, detail="Ollama returned an empty response.")
    return {
        "message": {"role": "assistant", "content": content},
        "model": result.get("model", request.model),
        "done": result.get("done", True),
        "mode": "local-only",
    }


@app.get("/")
async def root():
    return {"name": "NOVA Local API", "docs": "/docs", "health": "/api/health"}
