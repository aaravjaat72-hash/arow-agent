"""Download the selected public GGUF file once into the persistent model volume."""
import os
from pathlib import Path
from huggingface_hub import hf_hub_download

repo_id = os.environ.get("MODEL_REPO_ID", "bartowski/Qwen2.5-3B-Instruct-GGUF")
filename = os.environ.get("MODEL_FILE", "Qwen2.5-3B-Instruct-Q4_K_M.gguf")
model_path = Path(os.environ.get("MODEL_PATH", "/data/model.gguf"))
model_path.parent.mkdir(parents=True, exist_ok=True)

if not model_path.exists() or model_path.stat().st_size == 0:
    downloaded = hf_hub_download(repo_id=repo_id, filename=filename)
    Path(downloaded).replace(model_path)

print(f"Model ready: {model_path} ({model_path.stat().st_size} bytes)")
