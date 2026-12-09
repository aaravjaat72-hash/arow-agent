from uuid import uuid4
from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

from app.agent import run_agent
from app.browser import inspect_page
from app.config import settings
from app.memory import clear_conversation
from app.security import require_api_key, queue_approval, decide_approval

app = FastAPI(title="Nova / Arotron", version="0.2.0")

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    conversation_id: str | None = Field(default=None, max_length=100)

class BrowserRequest(BaseModel):
    url: str

class ApprovalRequest(BaseModel):
    action: str = Field(min_length=1, max_length=200)
    details: dict = Field(default_factory=dict)

class ApprovalDecision(BaseModel):
    approved: bool

@app.get("/health")
async def health():
    configured = [
        name for name, value in [
            ("nvidia", settings.nvidia_nim_api_key),
            ("groq", settings.groq_api_key),
            ("openrouter", settings.openrouter_api_key),
            ("gemini", settings.gemini_api_key),
        ] if value
    ]
    return {"status": "ok", "service": "nova-arotron", "version": app.version,
            "configured_ai_providers": configured}

@app.post("/v1/chat", dependencies=[Depends(require_api_key)])
async def chat(body: ChatRequest):
    conversation_id = body.conversation_id or str(uuid4())
    reply, provider = await run_agent(body.message, conversation_id)
    return {"reply": reply, "provider": provider, "conversation_id": conversation_id}

@app.delete("/v1/conversations/{conversation_id}", dependencies=[Depends(require_api_key)])
async def delete_conversation(conversation_id: str):
    return {"deleted_messages": clear_conversation(conversation_id), "conversation_id": conversation_id}

@app.post("/v1/browser/open", dependencies=[Depends(require_api_key)])
async def browser_open(body: BrowserRequest):
    return await inspect_page(body.url)

@app.post("/v1/approvals", dependencies=[Depends(require_api_key)])
async def create_approval(body: ApprovalRequest):
    return queue_approval(body.action, body.details)

@app.post("/v1/approvals/{approval_id}/decision", dependencies=[Depends(require_api_key)])
async def approval_decision(approval_id: str, body: ApprovalDecision):
    return decide_approval(approval_id, body.approved)
