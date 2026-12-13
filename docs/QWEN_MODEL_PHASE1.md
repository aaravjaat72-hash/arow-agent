# Arow Qwen2.5-3B: Phase 1

This is an additive model subsystem. It does not replace Arow Core, Arow Master, existing providers, Telegram, NVIDIA NIM, worker engines, or the existing test suite.

## Components

- Base model for training: `Qwen/Qwen2.5-3B-Instruct`.
- Training: `training/qlora/train.py` using 4-bit NF4 + PEFT LoRA.
- CPU inference: `deploy/qwen-cpu/` builds llama.cpp server and downloads a Q4_K_M GGUF at startup.
- API: llama.cpp exposes an OpenAI-compatible `/v1/chat/completions` endpoint.
- Security: deployment must set `AROW_API_KEY` as a private environment secret. Never put it in a commit or public workflow log.

## Free-tier reality

The model's Q4_K_M GGUF file is approximately 1.93 GB. A 2-vCPU / 16-GB RAM machine can attempt CPU inference, but latency will be noticeable and concurrent requests should be limited. The model volume should be persistent to avoid re-downloading the weights after each restart.

Important: current Hugging Face documentation says personal Gradio/Docker Spaces require PRO; free personal accounts can use up to two ZeroGPU Spaces, which are not an always-on CPU service. Therefore this repository does **not** claim that a free Hugging Face Docker Space is available without payment. GitHub Actions and free notebook sessions are not 24/7 servers either.

This phase provides a portable Docker service that can run on an already available no-cost Linux CPU server (for example, an existing student/community server account if its terms permit model hosting). If no such server is available, use a GPU notebook for temporary tests; do not enter payment details or enable paid hardware.

## Run on a Linux CPU host

1. Ensure Docker is available and persistent storage is mounted at `/data`.
2. Build from the repository root:

   ```bash
   docker build -t arow-qwen-cpu deploy/qwen-cpu
   ```

3. Run with a strong private API key:

   ```bash
   docker run -d --name arow-qwen --restart unless-stopped \
     -p 7860:7860 -v arow-models:/data \
     -e AROW_API_KEY='set-a-long-random-secret' \
     arow-qwen-cpu
   ```

4. Call `POST /v1/chat/completions` with `Authorization: Bearer <AROW_API_KEY>`. Keep this endpoint behind HTTPS and do not expose it publicly without access controls.

## Phase 1 verification

- `GET /health` should report the llama.cpp server health after the model loads.
- A chat-completions request should return a response from the Qwen model.
- Restart the container and confirm the model is reused from the persistent volume.
- The QLoRA script should fail clearly when CUDA is unavailable, rather than pretending CPU training is supported.

## Next phases

Phase 2: validate Kaggle GPU compatibility and produce an adapter from a reviewed dataset. Phase 3: evaluate the adapter against a held-out set, then merge/convert only if the result is better. Phase 4: connect the endpoint to Arow's existing provider/router without changing Telegram or NVIDIA NIM defaults.
