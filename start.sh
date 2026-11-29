#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"
VENV="$BACKEND/.venv"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 is required. Install Python 3.10 or newer."
  exit 1
fi
if ! command -v ollama >/dev/null 2>&1; then
  echo "Ollama CLI was not found. Install Ollama first: https://ollama.com/download"
  exit 1
fi
if ! curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
  echo "Ollama is installed but its server is not responding."
  echo "Start it in another Terminal with: ollama serve"
  exit 1
fi

if [ ! -d "$VENV" ]; then
  python3 -m venv "$VENV"
fi
# shellcheck disable=SC1091
source "$VENV/bin/activate"
python -m pip install --upgrade pip
pip install -r "$BACKEND/requirements.txt"

if [ ! -f "$BACKEND/.env" ]; then
  cp "$ROOT/.env.example" "$BACKEND/.env"
fi

cleanup() {
  echo "Stopping NOVA services…"
  [ -n "${API_PID:-}" ] && kill "$API_PID" 2>/dev/null || true
  [ -n "${WEB_PID:-}" ] && kill "$WEB_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

(
  cd "$BACKEND"
  "$VENV/bin/uvicorn" main:app --host 127.0.0.1 --port 8000
) &
API_PID=$!

for attempt in $(seq 1 30); do
  if curl -fsS http://127.0.0.1:8000/api/health >/dev/null 2>&1; then
    break
  fi
  sleep 1
done
if ! curl -fsS http://127.0.0.1:8000/api/health >/dev/null 2>&1; then
  echo "NOVA API did not become ready. Check the backend logs above."
  exit 1
fi

(
  cd "$FRONTEND"
  python3 -m http.server 3000 --bind 127.0.0.1
) &
WEB_PID=$!

sleep 1
echo ""
echo "NOVA is starting."
echo "App:    http://127.0.0.1:3000"
echo "API:    http://127.0.0.1:8000"
echo "Docs:   http://127.0.0.1:8000/docs"
echo "Press Ctrl+C to stop both services."
open http://127.0.0.1:3000 2>/dev/null || true
wait
