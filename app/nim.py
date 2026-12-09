import httpx
from fastapi import HTTPException
from app.config import settings

async def chat_completion(messages: list[dict]) -> str:
    if not settings.nvidia_nim_api_key:
        raise HTTPException(status_code=503, detail="NVIDIA_NIM_API_KEY is not configured")
    url = settings.nvidia_nim_base_url.rstrip("/") + "/chat/completions"
    payload = {"model": settings.nvidia_nim_model, "messages": messages, "temperature": 0.3, "max_tokens": 1200}
    headers = {"Authorization": f"Bearer {settings.nvidia_nim_api_key}", "Content-Type": "application/json"}
    async with httpx.AsyncClient(timeout=90) as client:
        response = await client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise HTTPException(status_code=502, detail="Unexpected response from NVIDIA NIM")
