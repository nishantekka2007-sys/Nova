import json, os, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler
def respond(h,s,d):
 b=json.dumps(d).encode();h.send_response(s);h.send_header("Content-Type","application/json");h.send_header("Cache-Control","no-store");h.send_header("Content-Length",str(len(b)));h.end_headers();h.wfile.write(b)
class handler(BaseHTTPRequestHandler):
 def do_GET(self):
  key=os.environ.get("GROQ_API_KEY")
  if not key: respond(self,503,{"error":"GROQ_API_KEY is missing."});return
  req=urllib.request.Request("https://api.groq.com/openai/v1/models",headers={"Authorization":"Bearer "+key})
  try:
   with urllib.request.urlopen(req,timeout=20) as r: data=json.loads(r.read().decode())
   items=[]
   for x in data.get("data",[]):
    mid=x.get("id","");low=mid.lower()
    if mid and x.get("active") is not False and not any(t in low for t in ("whisper","guard","embedding","safeguard")): items.append({"name":mid,"id":mid,"owned_by":x.get("owned_by","")})
   respond(self,200,{"models":items,"provider":"Groq"})
  except urllib.error.HTTPError as e: respond(self,e.code if e.code in (401,403,429) else 502,{"error":"Groq rejected the credential or request (HTTP "+str(e.code)+"). Check the Vercel key."})
  except Exception as e: respond(self,502,{"error":"Groq model list failed: "+type(e).__name__})
 def log_message(self,*args): pass
