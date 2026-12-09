import secrets
import uuid
from fastapi import Header, HTTPException
from app.config import settings

_pending: dict[str, dict] = {}

def require_api_key(x_nova_api_key: str = Header(default="")) -> None:
    if not settings.nova_api_key or not secrets.compare_digest(x_nova_api_key, settings.nova_api_key):
        raise HTTPException(status_code=401, detail="Invalid or missing Nova API key")

def queue_approval(action: str, details: dict) -> dict:
    approval_id = str(uuid.uuid4())
    item = {"id": approval_id, "action": action, "details": details, "status": "pending"}
    _pending[approval_id] = item
    return item

def decide_approval(approval_id: str, approved: bool) -> dict:
    item = _pending.get(approval_id)
    if not item:
        raise HTTPException(status_code=404, detail="Approval request not found")
    item["status"] = "approved" if approved else "rejected"
    return item
