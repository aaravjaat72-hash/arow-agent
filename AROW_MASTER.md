# Arow Master

Arow Master is the unified control layer for Arow Core plus eight isolated worker
engines. It uses neutral Arow worker labels in the product layer while
preserving each source project's required license and attribution.

## Included workers

| Arow label | Role | Pinned source |
|---|---|---|
| Reasoning Worker | Planning, decomposition, research | Agent Zero |
| Engineering Worker | Software development and repository work | OpenHands |
| Computer Worker | Local computing and desktop workflows | Open Interpreter |
| Team Worker | Multi-agent delegation and structured crews | CrewAI |
| Workflow Worker | Stateful, checkpointed workflows | LangGraph |
| Web Worker | Browser navigation and form workflows | Browser Use |
| Code Repair Worker | Issue-to-fix and test-driven repair | mini-SWE-agent |
| Multi-runtime Worker | Python/.NET multi-agent workflows | Microsoft Agent Framework |

Arow Core is the existing Hermes-derived agent runtime. See
THIRD_PARTY_NOTICES.md for pinned commits and licenses.

## Source checkout

The eight engines are pinned Git submodules. This keeps their dependency trees
separate and avoids copying incompatible dependencies into Arow Core.

After pulling the integration commit, run this once in an existing Codespace:

    bash scripts/bootstrap_agent_engines.sh

New Codespaces also run this during setup.

## Inspect the registry

    uv run python -m arow_master list
    uv run python -m arow_master doctor
    uv run python -m arow_master plan "Review this Python project and fix its failing tests"

The plan command is planner-only. It does not execute a worker.

## Master architecture and current boundary

- Arow Core: existing Hermes-derived runtime, shared provider setup and built-in tools.
- Worker source layer: eight pinned, independent source trees under engines/.
- Master registry: arow_master/registry.json records neutral IDs, labels, capabilities, source pins and execution policy.
- Task planner: selects a worker by capability or explicit worker ID.
- Approval boundary: any execution or external side effect must require explicit user approval.
- Runtime bridge: a guarded JSON-stdio v1 adapter, dispatch CLI, per-worker command configuration, timeout handling, and environment allowlisting are implemented in `arow_master/`. Each upstream engine still needs its own reviewed bridge program; those eight engine-specific bridges are not yet supplied or enabled. The projects do not expose one common native runtime protocol.

## Runtime commands\n\n    uv run python -m arow_master list\n    uv run python -m arow_master doctor\n    uv run python -m arow_master dispatch "Review this project" --worker coding --approve\n\nDispatch is blocked by default. It additionally requires `AROW_ENABLE_WORKER_EXECUTION=1`, `AROW_WORKER_SANDBOXED=1` inside a real isolated environment, and an explicit `--approve` for each task. See `docs/WORKER_RUNTIME_SETUP.md` for the bridge protocol and per-worker command variables.\n\n## Safety defaults

Arow must not perform account logins, send messages, publish content, delete data,
change settings, deploy services, or run untrusted code without user approval.
Run code-capable workers in isolated containers with no host credential mounts
by default. Use separate, least-privilege credentials for each worker. Browser
automation must use normal access paths and must not bypass site restrictions,
CAPTCHAs, or bot protections.

## Important

This is source consolidation plus the first master registry/planner layer, not
a claim that the eight upstream apps have been fully adapted into one executable
process. The later integration phase must add and test the eight individual
runtime adapters before enabling dispatch.
