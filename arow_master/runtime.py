"""Arow Master runtime dispatch entry points."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .adapters import AdapterResult, run_worker
from .catalog import load_registry
from .orchestrator import choose_worker


def dispatch_task(
    task: str,
    *,
    approved: bool,
    requested_worker: str | None = None,
    repo_root: Path | None = None,
    timeout: int = 300,
) -> AdapterResult:
    """Select and run a worker through the guarded JSON-stdio adapter."""
    if not isinstance(task, str) or not task.strip():
        raise ValueError("Task cannot be empty.")
    worker = choose_worker(task, requested_worker)
    if worker["id"] == "core":
        raise ValueError(
            "Core is the conversational runtime, not an external JSON-stdio worker. "
            "Use the normal Arow/Hermes CLI for core conversations."
        )
    root = (repo_root or Path(__file__).resolve().parents[1]).resolve()
    return run_worker(
        worker,
        task,
        approved=approved,
        repo_root=root,
        timeout=timeout,
    )


def worker_status() -> list[dict[str, Any]]:
    """Return registry and local configuration status without launching workers."""
    import os
    from .adapters import _env_key
    from .catalog import source_present

    registry = load_registry()
    statuses = []
    for worker in registry["workers"]:
        configured = bool(os.environ.get(_env_key(worker["id"], "COMMAND"), "").strip())
        statuses.append({
            "id": worker["id"],
            "name": worker["display_name"],
            "source_present": source_present(worker),
            "adapter_configured": configured,
            "dispatch_enabled": os.environ.get("AROW_ENABLE_WORKER_EXECUTION") == "1",
            "sandbox_attested": os.environ.get("AROW_WORKER_SANDBOXED") == "1",
        })
    return statuses
