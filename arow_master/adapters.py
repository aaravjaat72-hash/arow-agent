"""Opt-in JSON-stdio adapter shared by Arow's isolated worker engines.

Each worker is launched through an explicitly configured command. No shell is
used, credentials are not inherited by default, and execution is disabled
unless the operator enables the sandbox and approves the individual task.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class AdapterError(RuntimeError):
    """Base class for safe worker-dispatch failures."""


class ApprovalRequired(AdapterError):
    pass


class RuntimeDisabled(AdapterError):
    pass


class SandboxRequired(AdapterError):
    pass


class AdapterNotConfigured(AdapterError):
    pass


@dataclass(frozen=True)
class AdapterResult:
    worker_id: str
    exit_code: int
    output: Any
    stderr: str


def _env_key(worker_id: str, suffix: str) -> str:
    safe_id = "".join(ch if ch.isalnum() else "_" for ch in worker_id.upper())
    return f"AROW_WORKER_{safe_id}_{suffix}"


def _command_for(worker_id: str) -> list[str]:
    raw = os.environ.get(_env_key(worker_id, "COMMAND"), "").strip()
    if not raw:
        raise AdapterNotConfigured(
            f"No command configured. Set {_env_key(worker_id, 'COMMAND')} "
            "to a JSON array such as [\"python\", \"worker_bridge.py\"]."
        )
    try:
        command = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise AdapterError(f"{_env_key(worker_id, 'COMMAND')} must be valid JSON.") from exc
    if (
        not isinstance(command, list)
        or not command
        or any(not isinstance(part, str) or not part for part in command)
    ):
        raise AdapterError("Worker command must be a non-empty JSON array of strings.")
    executable = command[0]
    if not (Path(executable).is_absolute() and Path(executable).is_file()) and not shutil.which(executable):
        raise AdapterError(f"Worker executable not found: {executable}")
    return command


def _worker_directory(worker: dict[str, Any], repo_root: Path) -> Path:
    root = repo_root.resolve()
    candidate = (root / str(worker.get("path", ""))).resolve()
    if candidate != root and root not in candidate.parents:
        raise AdapterError("Worker path escapes the Arow repository.")
    if not candidate.is_dir():
        raise AdapterNotConfigured(
            f"Worker source is missing at {candidate}. Run the submodule bootstrap script."
        )
    return candidate


def _worker_environment(worker_id: str, home: str) -> dict[str, str]:
    # Deliberately do not inherit the caller's environment wholesale.
    env = {
        "PATH": os.environ.get("PATH", ""),
        "HOME": home,
        "LANG": os.environ.get("LANG", "C.UTF-8"),
        "AROW_WORKER_ID": worker_id,
        "AROW_PROTOCOL": "json-stdio-v1",
    }
    allowed = os.environ.get(_env_key(worker_id, "ENV_ALLOWLIST"), "")
    for name in (item.strip() for item in allowed.split(",")):
        if name and name in os.environ:
            env[name] = os.environ[name]
    return env


def run_worker(
    worker: dict[str, Any],
    task: str,
    *,
    approved: bool,
    repo_root: Path,
    timeout: int = 300,
) -> AdapterResult:
    """Run one configured worker using the Arow JSON-stdio contract.

    The caller must obtain task-specific approval. The operator must also
    explicitly enable dispatch and attest that the worker is sandboxed.
    """
    if not approved:
        raise ApprovalRequired("This task requires explicit approval; pass --approve after review.")
    if os.environ.get("AROW_ENABLE_WORKER_EXECUTION") != "1":
        raise RuntimeDisabled("Worker execution is disabled. Set AROW_ENABLE_WORKER_EXECUTION=1.")
    if os.environ.get("AROW_WORKER_SANDBOXED") != "1":
        raise SandboxRequired(
            "Worker execution is blocked until AROW_WORKER_SANDBOXED=1 is set "
            "inside an isolated container or restricted workspace."
        )
    if not isinstance(task, str) or not task.strip():
        raise AdapterError("Task cannot be empty.")
    if not 1 <= timeout <= 3600:
        raise AdapterError("Timeout must be between 1 and 3600 seconds.")

    worker_id = str(worker["id"])
    command = _command_for(worker_id)
    cwd = _worker_directory(worker, repo_root)

    with tempfile.TemporaryDirectory(prefix="arow-worker-") as home:
        try:
            completed = subprocess.run(
                command,
                input=json.dumps({"protocol": "json-stdio-v1", "worker_id": worker_id, "task": task.strip()}),
                text=True,
                capture_output=True,
                cwd=cwd,
                env=_worker_environment(worker_id, home),
                timeout=timeout,
                check=False,
                shell=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise AdapterError(f"Worker timed out after {timeout} seconds.") from exc
        except OSError as exc:
            raise AdapterError(f"Could not start worker: {exc}") from exc

    if completed.returncode != 0:
        raise AdapterError(
            f"Worker exited with code {completed.returncode}. "
            f"stderr: {completed.stderr[-4000:]}"
        )
    try:
        output = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        raise AdapterError(
            "Worker violated json-stdio-v1: stdout must contain one JSON value. "
            f"stderr: {completed.stderr[-2000:]}"
        ) from exc
    return AdapterResult(worker_id, completed.returncode, output, completed.stderr[-4000:])
