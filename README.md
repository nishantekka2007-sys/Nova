# NOVA — Personal Intelligence

NOVA is a local-first personal AI workspace. The Vercel deployment hosts the browser application and server-side Groq API routes. The browser never receives the Groq API key.

## What is implemented in the current web app

- Chat interface with separate conversations and browser-local session history.
- Groq model discovery and backend connection health checks.
- Configurable backend URL, so the browser is not hard-wired to one address.
- Memory vault with add/delete controls. Memories are stored in this browser profile and can optionally be injected into chat context.
- Personality presets and a custom system instruction.
- Browser speech recognition for voice input where supported by the browser.
- Browser speech synthesis with voice and speed selection.
- Camera preview and screen-sharing preview after explicit browser permission.
- Export of local NOVA data and download of the current conversation.
- Responsive layout for desktop and mobile.
- Groq chat requests are proxied through Vercel serverless routes; the API key is stored only as a server-side environment variable. A local Ollama bridge can still be configured manually.

## What is not implemented yet

NOVA is not yet the full autonomous companion roadmap. In particular, the current release does **not** provide account login or cross-device sync, AI image/video understanding, realtime duplex voice, autonomous computer control, external app integrations, multi-user tenancy, or collective model training. Camera and screen features are permission-gated previews only; they do not upload or interpret the media. The memory vault is browser-local, not encrypted server-side or synced between devices.

These capabilities require additional services, permissions, threat modelling, and in some cases explicit provider credentials and cost/privacy decisions. They are not represented as active features in this release.

## Run NOVA locally on macOS

Requirements: Python 3.10+, Ollama installed, and at least one model.

1. Start Ollama. If it is not running as a background service, run `ollama serve`.
2. Download a model if needed, for example `ollama pull llama3.2`.
3. In a terminal, open the repository's `backend` folder and run:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

4. Open the deployed NOVA app at https://nova-nishantekka2007-6282.vercel.app.
5. Open **Settings → AI connection** and enter `http://127.0.0.1:8000` and select Save & connect. Save & connect.

You do not need to run Git commands. The frontend is deployed automatically from the GitHub `main` branch.

## Local development

Serve `frontend` using any static web server, then run the backend as above. The browser app defaults to the hosted Groq API. To use Ollama, configure your local bridge URL in Settings. For another origin, set `NOVA_ALLOWED_ORIGINS` in `backend/.env` to a comma-separated allowlist. Do not use wildcard CORS for a private assistant.

## Backend API

- `GET /api/health`
- `GET /api/models`
- `POST /api/chat`

Example chat request:

```json
{
  "model": "llama3.2:latest",
  "messages": [
    {"role": "user", "content": "Hello, NOVA"}
  ]
}
```

OpenAPI docs are available at `http://127.0.0.1:8000/docs` while the local backend is running.

## Privacy and security

- Chat history and memory vault entries are stored in browser local storage on the device.
- When a chat is sent, the selected conversation and (if enabled) saved memory context are sent to the backend URL configured in Settings.
- In the default hosted setup, chat messages and enabled memory context are sent through NOVA's server-side Groq proxy to Groq. If you configure a local bridge, prompts are sent to that backend instead.
- Never configure a backend URL you do not trust. Do not expose the local FastAPI bridge to the public internet without authentication, TLS, rate limiting, and an explicit security review.
- Browser camera and screen permissions are requested only after the user presses the corresponding button. Stop sharing when finished.
- No API keys are stored in the frontend.
