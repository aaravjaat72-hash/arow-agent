# Arow worker runtime setup

Arow includes Hermes as its core and eight separately pinned upstream worker projects. Each worker now has a native bridge entrypoint in `worker_bridges/`. Dependencies are installed in separate virtual environments; they are not mixed into the Hermes core environment.

## Install all worker runtimes

From the repository root in a Linux Codespace or Linux host:

```bash
bash scripts/setup_worker_bridges.sh
source .arow-workers.env
uv run python -m arow_master list
uv run python -m arow_master doctor
```

The setup script initializes the pinned submodules, creates one Python 3.12 virtual environment per worker, installs that worker's dependency set, and writes local bridge command configuration to `.arow-workers.env`. That generated file is ignored by Git. The setup does not enable task execution.

## Eight worker bridges

| Worker | Upstream engine | Bridge | Configuration |
|---|---|---|---|
| reasoning | Agent Zero | `worker_bridges/agent_zero.py` | Running Agent Zero URL + external API key |
| coding | OpenHands | `worker_bridges/openhands.py` | NVIDIA/OpenAI-compatible model key and endpoint |
| desktop | Open Interpreter | `worker_bridges/open_interpreter.py` | NVIDIA/OpenAI-compatible model key and endpoint |
| team | CrewAI | `worker_bridges/crewai.py` | NVIDIA/OpenAI-compatible model key and endpoint |
| workflows | LangGraph | `worker_bridges/langgraph.py` | NVIDIA/OpenAI-compatible model key and endpoint |
| browser | Browser Use | `worker_bridges/browser_use.py` | NVIDIA/OpenAI-compatible model key and endpoint; Playwright Chromium |
| repair | mini-SWE-agent | `worker_bridges/mini_swe_agent.py` | NVIDIA/OpenAI-compatible model key and endpoint |
| multi-runtime | Microsoft Agent Framework | `worker_bridges/microsoft_agent_framework.py` | NVIDIA/OpenAI-compatible model key and endpoint |

The bridges use the official Python APIs or documented external API surfaces of their upstream projects. Keep each worker's environment isolated because dependency versions and runtime requirements differ.

## Credentials

Set credentials in the current shell or a secure runtime secret store. Do not commit keys and do not paste them into source files.

For NVIDIA NIM-backed workers:

```bash
export NVIDIA_API_KEY="your-key"
export NVIDIA_BASE_URL="https://integrate.api.nvidia.com/v1"
export NVIDIA_MODEL="meta/llama-3.3-70b-instruct"
```

The setup-generated environment allowlists pass only the named model variables to the relevant worker process.

Agent Zero is a separately running service. Configure its external API URL and token:

```bash
export AROW_AGENT_ZERO_URL="http://127.0.0.1:5080"
export AROW_AGENT_ZERO_API_KEY="your-agent-zero-external-api-token"
```

Agent Zero's external API uses `POST /api_message` and the `X-API-KEY` header. Configure and test the Agent Zero instance separately before dispatching to it.

## Planning and dispatch

```bash
uv run python -m arow_master list
uv run python -m arow_master doctor
uv run python -m arow_master plan "Review this repository for bugs" --worker repair
uv run --with pytest pytest tests/test_arow_master_runtime.py -q
```

A task dispatch requires all of these independent gates:

1. The operator explicitly enables dispatch with `AROW_ENABLE_WORKER_EXECUTION=1`.
2. The worker process runs inside a real isolated container or restricted workspace. Only then may the operator set `AROW_WORKER_SANDBOXED=1`.
3. The operator reviews and approves the specific task with `--approve`.

Example command shape (do not run on an ordinary host session):

```bash
AROW_ENABLE_WORKER_EXECUTION=1 AROW_WORKER_SANDBOXED=1 \
  uv run python -m arow_master dispatch "Summarize the isolated workspace" --worker workflows --approve
```

The sandbox flag is an operator attestation, not a sandbox implementation. Never set it merely to bypass the safety gate. Use a disposable workspace with narrowly scoped files, network access, and secrets. Browser Use must respect website access rules and must not attempt to bypass bot protections, CAPTCHAs, logins, or other access controls. Account changes, messages, deployments, publishing, payments, and other consequential actions require separate confirmation.

## Limitations and readiness

The eight bridges and their dependency manifests are committed, and CI checks their Python syntax plus the guarded runtime contract. A passing CI run does not prove that external services, provider credentials, model compatibility, browser drivers, or each upstream runtime are operational on your machine. Run the setup and per-engine smoke checks in your Codespace or isolated server, then fix any provider-specific errors before production use.

GitHub Actions and Codespaces are development environments, not persistent production hosts.
