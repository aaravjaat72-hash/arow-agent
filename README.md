# AROW — Unified Autonomous Agent

Arow is a self-hostable agent platform being developed as one product with one identity, a unified runtime, shared memory, tools, and an extensible worker system.

## Current testing foundation

This first runtime imports the stable **NousResearch/hermes-agent v1.0.0** source snapshot and adapts it for Arow. The upstream MIT license, copyright notice, and applicable third-party notices are retained. See [NOVA_ORIGIN.md](NOVA_ORIGIN.md) for the exact source tag, commit, and modifications.

This is a source-derived project, not a claim that Nous Research created or endorses Arow. Arow uses its own API keys, OAuth applications, and service credentials. Do not reuse upstream registered OAuth client IDs.

## Start in GitHub Codespaces

1. Open the [Arow repository](https://github.com/aaravjaat72-hash/arow-agent).
2. Select **Code → Codespaces → Create codespace on main**.
3. Wait for the devcontainer to finish its first setup.
4. In the terminal, run:

```bash
uv run arow --help
uv run arow setup
```

The devcontainer uses Python 3.14 and prepares the locked environment with `uv sync --locked`.

## Arow Master and worker engines

The repository now pins eight additional worker codebases alongside Arow Core:
Reasoning, Engineering, Computer, Team, Workflow, Web, Code Repair, and
Multi-runtime. Their full source trees are separate Git submodules under
engines/, with upstream licenses and notices preserved.

For an existing Codespace, pull the latest main branch and run:

    bash scripts/bootstrap_agent_engines.sh

New Codespaces initialize these source trees during devcontainer setup.

Inspect the integrated workers and the current planner:

    uv run python -m arow_master list
    uv run python -m arow_master doctor
    uv run python -m arow_master plan "Fix the failing tests in this repository"

Important: this stage adds pinned source trees, a common registry, and a safe
task planner. The eight external runtime adapters are not wired or tested yet;
the planner does not execute workers. They must be integrated and verified
individually before task dispatch is enabled. See AROW_MASTER.md and
THIRD_PARTY_NOTICES.md for details.

## Configure NVIDIA NIM

Add these as **Codespaces secrets** in your GitHub account's Codespaces settings, and grant access to this repository:
- `NVIDIA_API_KEY` — your NVIDIA NIM API key.
- `TELEGRAM_BOT_TOKEN` — only if you want to connect your Telegram bot.

For Telegram, also configure `TELEGRAM_ALLOWED_USERS` with your own numeric Telegram user ID so only your account can control Arow. Keep all tokens out of source files, commits, issues, and chat messages. If a Codespace was already created before adding a secret, restart or rebuild it so the environment receives the secret.

Codespaces secrets are for interactive Codespaces. GitHub Actions secrets are separate and are only needed by workflows. When deploying Arow to Altare, add the same variables to the server's private environment instead.

The upstream-compatible provider setup can also be completed through Arow's setup/model commands. A valid provider key and model access are required for live model responses.

## Local development

```bash
python -m pip install --upgrade uv
uv sync --locked --python 3.14
uv run arow --help
```

## GitHub testing

GitHub Actions runs bounded checks for the locked runtime, Arow CLI entrypoint, and core imports. Actions is for build/test work, not a permanent 24/7 server.

## Roadmap

- Complete the Arow-specific identity and configuration layer.
- Complete isolated runtime adapters for the eight pinned worker engines.
- Add authenticated remote worker registration and subagent scheduling.
- Add container isolation, resource limits, logging, approval gates, and worker health checks.
- Deploy the same tested codebase to Altare after the GitHub test phase.

## Source and license

The imported base source is licensed under MIT. Keep the upstream [LICENSE](LICENSE), source attribution, and third-party notices with redistributed copies. Arow-specific changes and additional integrations must respect each dependency's own license.
