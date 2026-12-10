#!/usr/bin/env bash
set -euo pipefail
python -m pip install --upgrade uv
uv sync --locked --python 3.14
echo
echo "Arow Codespaces environment prepared."
echo "Try: uv run arow --help"
echo "Configure your model provider through: uv run arow setup"
