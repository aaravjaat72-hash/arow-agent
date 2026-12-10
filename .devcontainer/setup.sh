#!/usr/bin/env bash
set -euo pipefail
python -m pip install --upgrade uv
uv sync --locked --python 3.14
bash scripts/bootstrap_agent_engines.sh
echo
echo "Arow Codespaces environment prepared."
echo "Try: uv run arow --help"
echo "List the integrated workers: uv run python -m arow_master list"
echo "Configure your model provider through: uv run arow setup"
