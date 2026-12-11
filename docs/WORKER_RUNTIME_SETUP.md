# Arow worker runtime setup

Arow currently vendors eight upstream projects as pinned Git submodules. Their
source trees are not interchangeable applications: they have different
entry points, dependency sets, APIs, and runtime assumptions. The master layer
therefore uses a small, explicit **JSON-stdio v1 bridge contract** instead of
pretending that every upstream project has the same CLI.

## What is implemented

- A single adapter interface for all eight registered workers.
- Per-worker command configuration using JSON argument arrays (never shell strings).
- A bounded timeout and a strict one-JSON-value stdout contract.
- No inherited environment by default; secrets are passed only through an
  explicit per-worker environment allowlist.
- Per-task approval, a global dispatch switch, and a sandbox-attestation gate.
- Status inspection without starting any worker.

## What is not automatic yet

The bridge is the integration boundary, not a claim that upstream CLIs have
already been wrapped. Each engine still needs a small, reviewed bridge program
that imports/starts that engine using its documented API and implements the
contract below. Engine dependencies must be installed in isolated environments;
do not combine all eight dependency trees into Arow Core's environment.

## Bridge contract

A configured process receives one JSON object on stdin:

```json
{"protocol":"json-stdio-v1","worker_id":"reasoning","task":"Summarize this repository"}
```

It must print exactly one JSON value to stdout. Diagnostic logs belong on
stderr. A suitable success response is:

```json
{"status":"completed","summary":"...","artifacts":[]}
```

The bridge should reject unsupported requests and must not perform external
side effects without a separate approval step. Do not expose host credentials,
browser profiles, SSH keys, cloud metadata, or unrestricted host filesystem
access to a worker.

## Configure a worker

Set its command variable to a JSON array. Example for a local bridge:

```bash
export AROW_WORKER_REASONING_COMMAND='["python","bridge.py"]'
```

Worker IDs and command variables:

| Worker ID | Environment variable |
|---|---|
| reasoning | `AROW_WORKER_REASONING_COMMAND` |
| coding | `AROW_WORKER_CODING_COMMAND` |
| desktop | `AROW_WORKER_DESKTOP_COMMAND` |
| team | `AROW_WORKER_TEAM_COMMAND` |
| workflows | `AROW_WORKER_WORKFLOWS_COMMAND` |
| browser | `AROW_WORKER_BROWSER_COMMAND` |
| repair | `AROW_WORKER_REPAIR_COMMAND` |
| multi-runtime | `AROW_WORKER_MULTI_RUNTIME_COMMAND` |

To pass a secret to one bridge, list only its environment variable names in
`AROW_WORKER_<ID>_ENV_ALLOWLIST` (comma-separated). Never put secret values in
the command, registry, source files, or logs.

## Inspect and dispatch

```bash
uv run python -m arow_master list
uv run python -m arow_master doctor
uv run pytest tests/test_arow_master_runtime.py -q
```

Dispatch is intentionally blocked unless all three conditions are met:
1. The operator sets `AROW_ENABLE_WORKER_EXECUTION=1`.
2. The operator runs the worker inside a real isolated container/restricted
   workspace and sets `AROW_WORKER_SANDBOXED=1` there.
3. The individual task is reviewed and explicitly approved by passing
   `--approve` to the dispatch command.

The sandbox flag is an operator attestation, not a sandbox implementation.
Do not set it on an ordinary host session. GitHub Codespaces and GitHub Actions
are development/test environments, not persistent production hosts.
