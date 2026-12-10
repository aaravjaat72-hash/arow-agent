"""Safe task-to-worker planning for Arow Master.

This module plans work but does not execute worker code. Each external engine is
pinned as an isolated submodule. Runtime adapters must enforce registry policy.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any
from .catalog import load_registry, source_present

@dataclass(frozen=True)
class TaskPlan:
    task: str
    worker_id: str
    worker_label: str
    capabilities: tuple[str, ...]
    source_ready: bool
    execution_adapter_ready: bool
    approval_required: bool = True

RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("browser", ("browser", "website", "web page", "navigate", "form", "online")),
    ("repair", ("bug", "fix", "failing test", "github issue", "patch", "regression")),
    ("coding", ("code", "program", "repository", "refactor", "debug", "software")),
    ("desktop", ("desktop", "computer", "local file", "spreadsheet", "terminal")),
    ("team", ("delegate", "parallel agents", "team of agents", "split into agents")),
    ("workflows", ("workflow", "state machine", "checkpoint", "long running")),
    ("reasoning", ("plan", "research", "analyze", "compare", "strategy", "break down")),
    ("multi-runtime", ("multi-agent", "a2a", ".net", "dotnet", "python and dotnet")),
)

def choose_worker(task: str, requested_worker: str | None = None) -> dict[str, Any]:
    registry = load_registry()
    workers = {w["id"]: w for w in registry["workers"]}
    if requested_worker:
        if requested_worker not in workers:
            raise KeyError(f"Unknown worker id: {requested_worker}")
        return workers[requested_worker]
    text = task.casefold()
    for worker_id, terms in RULES:
        if any(term in text for term in terms):
            return workers[worker_id]
    return {
        "id": "core",
        "display_name": registry["core_engine"]["display_name"],
        "capabilities": ["general_assistance", "tool_routing"],
        "path": ".",
        "adapter": "built-in"
    }

def plan_task(task: str, requested_worker: str | None = None) -> TaskPlan:
    if not isinstance(task, str) or not task.strip():
        raise ValueError("Task cannot be empty")
    worker = choose_worker(task, requested_worker)
    present = True if worker["id"] == "core" else source_present(worker)
    return TaskPlan(
        task=task.strip(),
        worker_id=worker["id"],
        worker_label=worker["display_name"],
        capabilities=tuple(worker.get("capabilities", [])),
        source_ready=present,
        execution_adapter_ready=(worker.get("adapter") == "built-in"),
        approval_required=True,
    )

def describe_plan(plan: TaskPlan) -> str:
    source = "checked out" if plan.source_ready else "not checked out yet"
    adapter = "available" if plan.execution_adapter_ready else "pending"
    return (
        f"Worker: {plan.worker_label} ({plan.worker_id})\n"
        f"Source: {source}\n"
        f"Runtime adapter: {adapter}\n"
        f"Approval: required before any execution or external side effect\n"
        f"Capabilities: {', '.join(plan.capabilities)}"
    )
