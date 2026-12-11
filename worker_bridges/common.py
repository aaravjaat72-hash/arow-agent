"""Shared JSON-stdio helpers for isolated Arow engine bridges."""
from __future__ import annotations
import json, os, sys
from typing import Any

def read_request() -> dict[str, Any]:
    value=json.load(sys.stdin)
    if not isinstance(value,dict) or value.get("protocol")!="json-stdio-v1":
        raise ValueError("Expected one json-stdio-v1 request object")
    task=value.get("task")
    if not isinstance(task,str) or not task.strip():
        raise ValueError("task must be a non-empty string")
    return value

def model_config() -> tuple[str,str,str]:
    key=os.getenv("NVIDIA_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("Set NVIDIA_API_KEY (or OPENAI_API_KEY) in the worker's explicit environment allowlist")
    base=os.getenv("NVIDIA_BASE_URL","https://integrate.api.nvidia.com/v1")
    model=os.getenv("NVIDIA_MODEL","meta/llama-3.3-70b-instruct")
    return key,base,model

def emit(output: Any) -> None:
    print(json.dumps({"status":"completed","worker_id":os.getenv("AROW_WORKER_ID"),"output":output},ensure_ascii=False,default=str),flush=True)

def fail(message: str) -> None:
    print(message,file=sys.stderr,flush=True)

if __name__ == "__main__":
    raise SystemExit(0)
