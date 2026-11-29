import json
import os
import urllib.error
import urllib.request

BASE = "https://api.groq.com/openai/v1"

def respond(h, status, data):
    body=json.dumps(data).encode()
    h.send_response(status)
    h.send_header("Content-Type","application/json; charset=utf-8")
    h.send_header("Cache-Control","no-store")
    h.send_header("X-Content-Type-Options","nosniff")
    h.send_header("Content-Length",str(len(body)))
    h.end_headers()
    h.wfile.write(body)

def groq(path, payload=None, timeout=25):
    key=os.environ.get("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is missing from Vercel.")
    data=json.dumps(payload).encode() if payload is not None else None
    req=urllib.request.Request(BASE+path,data=data,headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"},method="POST" if payload is not None else "GET")
    try:
        with urllib.request.urlopen(req,timeout=timeout) as res:
            return json.loads(res.read().decode())
    except urllib.error.HTTPError as e:
        try: msg=json.loads(e.read().decode()).get("error",{}).get("message","Groq request failed.")
        except Exception: msg="Groq request failed."
        raise RuntimeError(("AUTH: " if e.code==401 else "")+str(msg)[:400]) from e
    except Exception as e:
        raise RuntimeError("Could not reach Groq: "+type(e).__name__) from e

def chat_models():
    data=groq("/models")
    out=[]
    for item in data.get("data",[]):
        mid=item.get("id","")
        low=mid.lower()
        if mid and item.get("active") is not False and not any(x in low for x in ("whisper","guard","embedding","safeguard")):
            out.append({"name":mid,"id":mid,"owned_by":item.get("owned_by","")})
    return out
