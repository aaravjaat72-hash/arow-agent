#!/usr/bin/env bash
set -euo pipefail

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install --with-deps chromium

echo
echo "Nova development environment is ready."
echo "Start the API with:"
echo "  uvicorn app.main:app --host 0.0.0.0 --port 8000"
