import json
import os
import urllib.request
from http.server import BaseHTTPRequestHandler

def respond(h,status,data):
    body=json.dumps(data).encode()
    h.send_response(status);h.send_header("Content-Type","application/json");h.send_header("Cache-Control","no-store");h.send_header("Content-Length",str(len(body)));h.end_headers();h.wfile.write(body)

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        key=os.environ.get("GROQ_API_KEY")
        if not key:
            respond(self,503,{"connected":False,"provider":"Groq","error":"GROQ_API_KEY is missing."});return
        req=urllib.request.Request("https://api.groq.com/openai/v1/models",headers={"Authorization":"Bearer "+key})
        try:
            with urllib.request.urlopen(req,timeout=15) as res: data=json.loads(res.read().decode())
            models=[x for x in data.get("data",[]) if x.get("active") is not False and not any(t in x.get("id","").lower() for t in ("whisper","guard","embedding","safeguard"))]
            respond(self,200,{"status":"ok","connected":True,"provider":"Groq","model_count":len(models),"mode":"cloud"})
        except Exception as e:
            respond(self,502,{"connected":False,"provider":"Groq","error":"Groq connection failed: "+type(e).__name__})
    def log_message(self,*args): pass
