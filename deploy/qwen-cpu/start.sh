#!/usr/bin/env bash
set -euo pipefail

python3 -m pip install --no-cache-dir --break-system-packages "huggingface_hub>=0.27,<2"
python3 /app/download_model.py

if [[ -z "${AROW_API_KEY:-}" ]]; then
  echo "AROW_API_KEY must be configured as a private environment secret; refusing to expose an unauthenticated model API." >&2
  exit 1
fi

exec /usr/local/bin/llama-server \
  --model "${MODEL_PATH:-/data/model.gguf}" \
  --host 0.0.0.0 \
  --port "${PORT:-7860}" \
  --ctx-size "${CTX_SIZE:-2048}" \
  --threads "${CPU_THREADS:-2}" \
  --batch-size 128 \
  --api-key "${AROW_API_KEY}"
