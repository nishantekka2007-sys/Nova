import json
import os
import urllib.error
import urllib.request

GROQ_BASE = "https://api.groq.com/openai/v1"

class APIError(Exception):
    def __init__(self, message, status=502):
        self.message = message
        self.status = status
        super().__init__(message)

def json_response(handler, status, payload):
    body = json.dumps(payload).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Cache-Control", "no-store")
    handler.send_header("X-Content-Type-Options", "nosniff")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)

def api_request(path, payload=None, timeout=25):
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        raise APIError("Groq is not configured on the server. Add GROQ_API_KEY in Vercel.", 503)
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(GROQ_BASE + path, data=data, headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"}, method="POST" if payload is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            detail = json.loads(exc.read().decode("utf-8")).get("error", {}).get("message", "Groq request failed.")
        except Exception:
            detail = "Groq request failed."
        status = exc.code if exc.code in (400,401,403,404,413,429) else 502
        if exc.code == 401:
            detail = "Groq rejected the server API key. Rotate it and update Vercel GROQ_API_KEY."
        raise APIError(str(detail)[:500], status) from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise APIError("Could not reach Groq. Please try again.", 502) from exc
    except (ValueError, UnicodeDecodeError) as exc:
        raise APIError("Groq returned an invalid response.", 502) from exc

def available_chat_models():
    result = api_request("/models")
    models = []
    for item in result.get("data", []):
        model_id = item.get("id")
        if not model_id or item.get("active") is False:
            continue
        lowered = model_id.lower()
        if any(term in lowered for term in ("whisper","guard","embedding","safeguard")):
            continue
        models.append({"name":model_id,"id":model_id,"owned_by":item.get("owned_by","")})
    return models
