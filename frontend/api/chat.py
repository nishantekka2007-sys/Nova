import json
import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler

BASE="https://api.groq.com/openai/v1"
def respond(h,status,data):
    body=json.dumps(data).encode()
    h.send_response(status);h.send_header("Content-Type","application/json");h.send_header("Cache-Control","no-store");h.send_header("Content-Length",str(len(body)));h.end_headers();h.wfile.write(body)
def groq(path,payload,timeout=90):
    key=os.environ.get("GROQ_API_KEY")
    if not key: raise RuntimeError("GROQ_API_KEY is missing.")
    req=urllib.request.Request(BASE+path,data=json.dumps(payload).encode(),headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=timeout) as res: return json.loads(res.read().decode())
    except urllib.error.HTTPError as e:
        try: msg=json.loads(e.read().decode()).get("error",{}).get("message","Groq request failed.")
        except Exception: msg="Groq request failed."
        raise RuntimeError("PROVIDER_"+str(e.code)+": "+str(msg)[:400])
class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            n=int(self.headers.get("Content-Length","0"))
            if n<2 or n>120000: respond(self,413,{"detail":"Request body is empty or too large."});return
            try: body=json.loads(self.rfile.read(n).decode())
            except Exception: respond(self,400,{"detail":"Invalid JSON request."});return
            model=body.get("model");messages=body.get("messages")
            if not isinstance(model,str) or not isinstance(messages,list) or not messages or len(messages)>50:
                respond(self,400,{"detail":"Provide a model and between 1 and 50 messages."});return
            clean=[]
            for m in messages:
                if not isinstance(m,dict) or m.get("role") not in ("system","user","assistant") or not isinstance(m.get("content"),str):
                    respond(self,400,{"detail":"Invalid message format."});return
                if len(m["content"])>30000: respond(self,413,{"detail":"A message is too long."});return
                clean.append({"role":m["role"],"content":m["content"]})
            key=os.environ.get("GROQ_API_KEY")
            if not key: respond(self,503,{"detail":"GROQ_API_KEY is missing from Vercel."});return
            model_req=urllib.request.Request(BASE+"/models",headers={"Authorization":"Bearer "+key})
            with urllib.request.urlopen(model_req,timeout=20) as res: model_data=json.loads(res.read().decode())
            valid={x.get("id") for x in model_data.get("data",[]) if x.get("active") is not False}
            if model not in valid: respond(self,400,{"detail":"Model unavailable. Refresh the model list."});return
            result=groq("/chat/completions",{"model":model,"messages":clean,"temperature":0.7,"max_completion_tokens":2048})
            answer=result.get("choices",[{}])[0].get("message",{}).get("content","")
            if not isinstance(answer,str) or not answer.strip(): respond(self,502,{"detail":"Groq returned an empty response."});return
            respond(self,200,{"message":{"role":"assistant","content":answer},"model":result.get("model",model),"done":True,"provider":"Groq","usage":result.get("usage",{})})
        except urllib.error.HTTPError as e:
            status=e.code if e.code in (401,403,429) else 502
            respond(self,status,{"detail":"Groq rejected the credential or request (HTTP "+str(e.code)+"). Check API access and model availability."})
        except Exception as e:
            msg=str(e)
            status=401 if msg.startswith("PROVIDER_401:") else 403 if msg.startswith("PROVIDER_403:") else 429 if msg.startswith("PROVIDER_429:") else 502
            safe=msg.split(": ",1)[1] if msg.startswith("PROVIDER_") else "NOVA could not complete the request. "+type(e).__name__
            respond(self,status,{"detail":safe})
    def do_GET(self): respond(self,405,{"detail":"Method not allowed."})
    def log_message(self,*args): pass
