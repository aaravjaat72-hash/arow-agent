#!/usr/bin/env bash
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
echo "[Arow] Syncing pinned worker sources..."
git submodule sync --recursive
git submodule update --init --recursive --depth 1
echo
echo "[Arow] Worker source checkout complete."
echo "[Arow] Run: uv run python -m arow_master list"
