#!/usr/bin/env bash
set -euo pipefail
python -m pip install --upgrade uv
uv sync --locked --python 3.14
echo
echo "Nova Codespaces environment prepared."
echo "Try: uv run nova --help"
echo "Configure your model provider through: uv run nova setup"
