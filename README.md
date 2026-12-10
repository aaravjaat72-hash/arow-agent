# NOVA — Unified Autonomous Agent

Nova is a self-hostable agent platform being developed as one product with one identity, a unified runtime, shared memory, tools, and an extensible worker system.

## Current testing foundation

This first runtime imports the stable **NousResearch/hermes-agent v1.0.0** source snapshot and adapts it for Nova. The upstream MIT license, copyright notice, and applicable third-party notices are retained. See [NOVA_ORIGIN.md](NOVA_ORIGIN.md) for the exact source tag, commit, and modifications.

This is a source-derived project, not a claim that Nous Research created or endorses Nova. Nova uses its own API keys, OAuth applications, and service credentials. Do not reuse upstream registered OAuth client IDs.

## Start in GitHub Codespaces

1. Open the [`github-first-test` branch](https://github.com/scolerbitesorg-lgtm/Nova-agent/tree/github-first-test).
2. Select **Code → Codespaces → Create codespace on github-first-test**.
3. Wait for the devcontainer to finish its first setup.
4. In the terminal, run:

```bash
uv run nova --help
uv run nova setup
```

The devcontainer uses Python 3.14 and prepares the locked environment with `uv sync --locked`.

## Configure NVIDIA NIM

Add your key as a **Codespaces secret** named `NVIDIA_API_KEY` in the repository's Codespaces secrets settings. Do not paste API keys into source files, commits, issues, or chat messages.

The upstream-compatible provider setup can also be completed through Nova's setup/model commands. A valid provider key and model access are required for live model responses.

## Local development

```bash
python -m pip install --upgrade uv
uv sync --locked --python 3.14
uv run nova --help
```

## GitHub testing

GitHub Actions runs bounded checks for the locked runtime, Nova CLI entrypoint, and core imports. Actions is for build/test work, not a permanent 24/7 server.

## Roadmap

- Complete the Nova-specific identity and configuration layer.
- Integrate browser, computer-use, coding, and automation capabilities into the same Nova runtime.
- Add authenticated remote worker registration and subagent scheduling.
- Add isolation, resource limits, logging, approval gates, and worker health checks.
- Deploy the same tested codebase to Altare after the GitHub test phase.

## Source and license

The imported base source is licensed under MIT. Keep the upstream [LICENSE](LICENSE), source attribution, and third-party notices with redistributed copies. Nova-specific changes and additional integrations must respect each dependency's own license.
