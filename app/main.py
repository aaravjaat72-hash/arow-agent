from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.browser import inspect_page
from app.nim import chat_completion
from app.security import require_api_key, queue_approval, decide_approval

app = FastAPI(title="Nova Agent", version="0.1.0")

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=12000)

class BrowserRequest(BaseModel):
    url: str

class ApprovalDecision(BaseModel):
    approved: bool

@app.get("/health")
async def health():
    return {"status": "ok", "service": "nova-agent"}

@app.post("/v1/chat", dependencies=[Depends(require_api_key)])
async def chat(body: ChatRequest):
    reply = await chat_completion([
        {"role": "system", "content": "You are Nova, a helpful task assistant. Do not claim to have performed actions unless a connected tool confirms completion. Ask for approval before consequential external side effects."},
        {"role": "user", "content": body.message},
    ])
    return {"reply": reply}

@app.post("/v1/browser/open", dependencies=[Depends(require_api_key)])
async def browser_open(body: BrowserRequest):
    return await inspect_page(body.url)

@app.post("/v1/approvals", dependencies=[Depends(require_api_key)])
async def create_approval(payload: dict):
    action = str(payload.get("action", "")).strip()
    if not action:
        raise HTTPException(status_code=400, detail="action is required")
    return queue_approval(action, payload.get("details", {}))

@app.post("/v1/approvals/{approval_id}/decision", dependencies=[Depends(require_api_key)])
async def approval_decision(approval_id: str, body: ApprovalDecision):
    return decide_approval(approval_id, body.approved)
