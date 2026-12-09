# Nova / Arotron

A self-hostable personal AI assistant with a multi-provider brain, persistent conversation memory, a guarded Playwright browser, and an authenticated HTTP API.

## Phase 1: Core Brain
- Provider priority: NVIDIA NIM, Groq, OpenRouter, then Gemini.
- Roman Hinglish-first assistant instructions with honest tool-use and approval rules.
- SQLite conversation history, scoped by conversation ID.
- FastAPI endpoints for chat, health, browser inspection, and approval records.
- GitHub Actions compiles the app and runs tests. Actions is CI/on-demand compute, not a permanent server.

## Safety defaults
- Browser navigation is restricted to `BROWSER_ALLOWED_HOSTS` and HTTPS.
- Browser inspection is read-only.
- External side effects (submitting forms, account changes, purchases, sending messages, publishing, deploying, or deleting) require explicit owner approval before implementation.
- Never commit API keys. Configure them as environment variables on the host.
- Keep the service private or behind HTTPS. Protect API routes with `X-Nova-API-Key`.

## Run locally
1. Copy `.env.example` to `.env` and add at least one provider key plus a long random `NOVA_API_KEY`.
2. Install: `pip install -r requirements.txt`
3. Install browser runtime: `playwright install chromium`
4. Start: `uvicorn app.main:app --host 0.0.0.0 --port 8000`

## API
- `GET /health` — service and configured-provider status (does not expose keys).
- `POST /v1/chat` — JSON: `{"message":"Hi Nova","conversation_id":"optional-id"}`; returns reply, provider, and conversation ID.
- `DELETE /v1/conversations/{conversation_id}` — erase one conversation's stored messages.
- `POST /v1/browser/open` — inspect an allowlisted HTTPS page (read-only).
- `POST /v1/approvals` — queue a proposed sensitive action.
- `POST /v1/approvals/{approval_id}/decision` — record approve/reject decision.

Protected endpoints require `X-Nova-API-Key`.

## Hosting
The included Dockerfile runs the API on port 8000. For an always-on deployment use a persistent host (such as your Altare server) and mount persistent storage for `NOVA_DB_PATH`. GitHub Actions is used for CI and later on-demand workers; it is not a 24/7 web server.

## Next phases
Phase 2 adds Telegram control and a web dashboard. Browser task execution, developer tools, and media workers are separate later phases.
