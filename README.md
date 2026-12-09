# Nova Agent

A self-hostable AI assistant powered by NVIDIA NIM, with a guarded Playwright browser and an HTTP API.

## Architecture
- **FastAPI** service runs on your Altare server (recommended for always-on use).
- **NVIDIA NIM** provides the chat model through its OpenAI-compatible API.
- **Playwright** provides a controlled Chromium browser.
- **GitHub Actions** runs lint and test checks; Actions is CI, not a permanent browser server.

## Safety defaults
- Browser navigation is restricted to `BROWSER_ALLOWED_HOSTS`.
- Browser actions are read-only by default.
- Form submission, account changes, purchases, messages, file uploads/deletions, and other external side effects must go through an explicit approval gate.
- Never put API keys in source code. Configure secrets on Altare; use GitHub Actions secrets only for CI jobs that need them.

## Run locally
1. Copy `.env.example` to `.env` and fill in the values.
2. Install dependencies: `pip install -r requirements.txt`
3. Install Chromium: `playwright install chromium`
4. Start: `uvicorn app.main:app --host 0.0.0.0 --port 8000`

## API
- `GET /health` — health check
- `POST /v1/chat` — send a message to NVIDIA NIM
- `POST /v1/browser/open` — open an allowlisted URL and return page title/text
- `POST /v1/approvals/{approval_id}/decision` — approve or reject a queued sensitive action

Set an `X-Nova-API-Key` header on protected endpoints.

## Deploy on Altare
Deploy this repository as a Docker service using the included `Dockerfile`. Add environment variables from `.env.example` in the server dashboard. Keep the service private or behind HTTPS and authentication.

## GitHub Actions
The workflow in `.github/workflows/ci.yml` performs syntax checks and tests. It does not host a persistent service or run a 24/7 browser.
