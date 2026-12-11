#!/usr/bin/env bash
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"
command -v uv >/dev/null || { echo "Install uv first: https://docs.astral.sh/uv/" >&2; exit 1; }
bash scripts/bootstrap_agent_engines.sh
ENV_FILE="$ROOT/.arow-workers.env"
: > "$ENV_FILE"
chmod 600 "$ENV_FILE"
setup_worker() {
  local id="$1" req="$2" bridge="$3" source="$4"
  local venv="$ROOT/.arow-venvs/$id"
  mkdir -p "$ROOT/.arow-venvs"
  echo "[Arow] Preparing isolated environment: $id"
  uv venv --python 3.12 "$venv"
  if [[ -s "$ROOT/$req" ]]; then
    uv pip install --python "$venv/bin/python" -r "$ROOT/$req"
  fi
  if [[ "$id" == "browser" ]]; then
    "$venv/bin/python" -m playwright install chromium
  fi
  printf "export AROW_WORKER_%s_COMMAND='[\"%s\",\"../../worker_bridges/%s\"]'\n" "$source" "$venv/bin/python" "$bridge" >> "$ENV_FILE"
}
setup_worker reasoning worker_bridges/requirements/agent-zero.txt agent_zero.py REASONING
setup_worker coding worker_bridges/requirements/openhands.txt openhands.py CODING
setup_worker desktop worker_bridges/requirements/open-interpreter.txt open_interpreter.py DESKTOP
setup_worker team worker_bridges/requirements/crewai.txt crewai.py TEAM
setup_worker workflows worker_bridges/requirements/langgraph.txt langgraph.py WORKFLOWS
setup_worker browser worker_bridges/requirements/browser-use.txt browser_use.py BROWSER
setup_worker repair worker_bridges/requirements/mini-swe-agent.txt mini_swe_agent.py REPAIR
setup_worker multi-runtime worker_bridges/requirements/microsoft-agent-framework.txt microsoft_agent_framework.py MULTI_RUNTIME
cat >> "$ENV_FILE" <<'EOF'
export AROW_WORKER_REASONING_ENV_ALLOWLIST="AROW_AGENT_ZERO_URL,AROW_AGENT_ZERO_API_KEY,AROW_AGENT_ZERO_CHAT_ID,AROW_AGENT_ZERO_TIMEOUT"
export AROW_WORKER_CODING_ENV_ALLOWLIST="NVIDIA_API_KEY,OPENAI_API_KEY,NVIDIA_BASE_URL,NVIDIA_MODEL,OPENHANDS_MODEL"
export AROW_WORKER_DESKTOP_ENV_ALLOWLIST="NVIDIA_API_KEY,OPENAI_API_KEY,NVIDIA_BASE_URL,NVIDIA_MODEL"
export AROW_WORKER_TEAM_ENV_ALLOWLIST="NVIDIA_API_KEY,OPENAI_API_KEY,NVIDIA_BASE_URL,NVIDIA_MODEL"
export AROW_WORKER_WORKFLOWS_ENV_ALLOWLIST="NVIDIA_API_KEY,OPENAI_API_KEY,NVIDIA_BASE_URL,NVIDIA_MODEL"
export AROW_WORKER_BROWSER_ENV_ALLOWLIST="NVIDIA_API_KEY,OPENAI_API_KEY,NVIDIA_BASE_URL,NVIDIA_MODEL"
export AROW_WORKER_REPAIR_ENV_ALLOWLIST="NVIDIA_API_KEY,OPENAI_API_KEY,NVIDIA_BASE_URL,NVIDIA_MODEL,MINISWE_MODEL,MINISWE_MODEL_NAME"
export AROW_WORKER_MULTI_RUNTIME_ENV_ALLOWLIST="NVIDIA_API_KEY,OPENAI_API_KEY,NVIDIA_BASE_URL,NVIDIA_MODEL"
EOF
echo
echo "[Arow] Worker environments prepared."
echo "Set your NVIDIA_API_KEY in the current shell (do not put it in the repo)."
echo "For Agent Zero, also set AROW_AGENT_ZERO_URL and AROW_AGENT_ZERO_API_KEY."
echo "Load bridge commands with: source .arow-workers.env"
echo "Execution remains OFF until you deliberately enable it inside a real sandbox."
