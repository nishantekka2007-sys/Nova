# NOVA

A local-first AI companion demo for macOS, powered by Ollama. This repository is the clean, runnable demo foundation; it does not contain the earlier Antigravity workspace or claim the previous five milestones have been imported.

## What works in this demo

- Chat UI with conversation history stored in the browser's local storage.
- FastAPI backend that talks to a local Ollama server.
- Model discovery from Ollama; the UI lets you select an installed model.
- Health status for the backend and Ollama.
- Local-only request path: the backend sends prompts only to the configured Ollama URL. There is no cloud-provider fallback.
- Clear errors when Ollama is offline or no model is installed.

## Requirements

- macOS, Windows, or Linux
- Python 3.10+
- Ollama installed and running
- At least one model pulled, e.g. `ollama pull llama3.2`

## Run locally

Terminal 1 — start Ollama if it is not already running:

```bash
ollama serve
```

If Ollama is already running as a background service, leave it running.

Terminal 2 — start the API:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Terminal 3 — serve the UI:

```bash
cd frontend
python3 -m http.server 3000 --bind 127.0.0.1
```

Open **http://127.0.0.1:3000**.

## Configuration

The backend reads:
- `OLLAMA_BASE_URL` (default `http://127.0.0.1:11434`)
- `NOVA_ALLOWED_ORIGINS` (default `http://127.0.0.1:3000,http://localhost:3000`)

Copy `.env.example` to `backend/.env` only if you want to change defaults. Do not put API keys in the frontend.

## API

- `GET /api/health`
- `GET /api/models`
- `POST /api/chat` with `{ "model": "llama3.2:latest", "messages": [{ "role": "user", "content": "Hello" }] }`

OpenAPI docs: http://127.0.0.1:8000/docs

## Scope and safety

This is the first working local demo, not the complete long-term NOVA vision. It does not yet implement accounts, cloud inference, voice, screen/camera access, computer control, or persistent server-side memory. Browser chat history is local to that browser profile. No destructive computer actions are implemented.

The GitHub connector can create and inspect source files, but cannot run this application on your Mac. Run the commands above locally to verify it on your machine.
