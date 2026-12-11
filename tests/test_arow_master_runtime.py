from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

from arow_master.adapters import (
    AdapterError,
    ApprovalRequired,
    RuntimeDisabled,
    SandboxRequired,
    run_worker,
)


def worker(tmp_path: Path) -> dict:
    source = tmp_path / "worker"
    source.mkdir()
    return {"id": "reasoning", "display_name": "Reasoning Worker", "path": "worker"}


def enable_runtime(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AROW_ENABLE_WORKER_EXECUTION", "1")
    monkeypatch.setenv("AROW_WORKER_SANDBOXED", "1")
    monkeypatch.setenv("AROW_WORKER_REASONING_COMMAND", json.dumps([
        sys.executable, "-c",
        "import json,sys; x=json.load(sys.stdin); print(json.dumps({'ok': True, 'task': x['task']}))",
    ]))


def test_requires_per_task_approval(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    enable_runtime(monkeypatch)
    with pytest.raises(ApprovalRequired):
        run_worker(worker(tmp_path), "inspect repo", approved=False, repo_root=tmp_path)


def test_dispatch_disabled_by_default(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("AROW_ENABLE_WORKER_EXECUTION", raising=False)
    monkeypatch.setenv("AROW_WORKER_SANDBOXED", "1")
    with pytest.raises(RuntimeDisabled):
        run_worker(worker(tmp_path), "inspect repo", approved=True, repo_root=tmp_path)


def test_requires_sandbox_attestation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AROW_ENABLE_WORKER_EXECUTION", "1")
    monkeypatch.delenv("AROW_WORKER_SANDBOXED", raising=False)
    with pytest.raises(SandboxRequired):
        run_worker(worker(tmp_path), "inspect repo", approved=True, repo_root=tmp_path)


def test_json_stdio_round_trip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    enable_runtime(monkeypatch)
    result = run_worker(worker(tmp_path), "check the project", approved=True, repo_root=tmp_path)
    assert result.worker_id == "reasoning"
    assert result.output == {"ok": True, "task": "check the project"}


def test_rejects_shell_string_command(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AROW_ENABLE_WORKER_EXECUTION", "1")
    monkeypatch.setenv("AROW_WORKER_SANDBOXED", "1")
    monkeypatch.setenv("AROW_WORKER_REASONING_COMMAND", "python -c 'print(1)'")
    with pytest.raises(AdapterError):
        run_worker(worker(tmp_path), "task", approved=True, repo_root=tmp_path)


def test_rejects_worker_path_escape(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    enable_runtime(monkeypatch)
    escaped = {"id": "reasoning", "display_name": "Reasoning", "path": "../"}
    with pytest.raises(AdapterError):
        run_worker(escaped, "task", approved=True, repo_root=tmp_path)


def test_all_worker_bridges_are_valid_python() -> None:
    import ast
    bridge_root = Path(__file__).resolve().parents[1] / "worker_bridges"
    expected = {
        "agent_zero.py", "openhands.py", "open_interpreter.py", "crewai.py",
        "langgraph.py", "browser_use.py", "mini_swe_agent.py",
        "microsoft_agent_framework.py",
    }
    found = {path.name for path in bridge_root.glob("*.py")} - {"common.py"}
    assert found == expected
    for name in sorted(expected | {"common.py"}):
        ast.parse((bridge_root / name).read_text(encoding="utf-8"), filename=name)


def test_registry_marks_all_eight_bridges_available() -> None:
    from arow_master.catalog import load_registry
    registry = load_registry()
    assert len(registry["workers"]) == 8
    assert all(worker["adapter"] == "bridge" for worker in registry["workers"])
