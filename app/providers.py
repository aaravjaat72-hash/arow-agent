"""OpenAI-compatible AI provider router with safe sequential fallback."""
from __future__ import annotations

import httpx
from fastapi import HTTPException
from app.config import settings

PROVIDERS = [
    ("nvidia", settings.nvidia_nim_api_key, settings.nvidia_nim_base_url, settings.nvidia_nim_model),
    ("groq", settings.groq_api_key, settings.groq_base_url, settings.groq_model),
    ("openrouter", settings.openrouter_api_key, settings.openrouter_base_url, settings.openrouter_model),
]

async def _request(provider: str, key: str, base_url: str, model: str, messages: list[dict]) -> str:
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    if provider == "openrouter":
        headers["HTTP-Referer"] = settings.openrouter_app_url
        headers["X-Title"] = "Nova Arotron"
    if provider == "gemini":
        headers = {"x-goog-api-key": key, "Content-Type": "application/json"}
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {"model": model, "messages": messages, "temperature": 0.4, "max_tokens": settings.ai_max_tokens}
    async with httpx.AsyncClient(timeout=httpx.Timeout(60.0, connect=10.0)) as client:
        response = await client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
    content = data.get("choices", [{}])[0].get("message", {}).get("content")
    if isinstance(content, list):
        content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
    if not isinstance(content, str) or not content.strip():
        raise ValueError(f"{provider} returned an empty response")
    return content.strip()

async def chat_completion(messages: list[dict]) -> tuple[str, str]:
    """Try configured providers in priority order; never expose API keys."""
    configured = [(name, key, base, model) for name, key, base, model in PROVIDERS if key]
    if settings.gemini_api_key:
        configured.append(("gemini", settings.gemini_api_key, settings.gemini_base_url, settings.gemini_model))
    if not configured:
        raise HTTPException(status_code=503, detail="No AI provider is configured. Add NVIDIA_NIM_API_KEY or a fallback provider key.")
    failures: list[str] = []
    for name, key, base, model in configured:
        try:
            return await _request(name, key, base, model, messages), name
        except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError) as exc:
            failures.append(f"{name}: {type(exc).__name__}")
    raise HTTPException(status_code=502, detail="All configured AI providers failed: " + "; ".join(failures))
