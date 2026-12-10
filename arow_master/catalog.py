"""Read the pinned Arow worker registry without importing worker dependencies."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = Path(__file__).with_name("registry.json")

def load_registry() -> dict[str, Any]:
    try:
        data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"Missing worker registry: {REGISTRY_PATH}") from exc
    if data.get("schema_version") != 1 or not isinstance(data.get("workers"), list):
        raise RuntimeError("Unsupported or malformed Arow worker registry")
    return data

def source_present(worker: dict[str, Any]) -> bool:
    path = ROOT / str(worker["path"])
    return path.is_dir() and (path / ".git").exists()
