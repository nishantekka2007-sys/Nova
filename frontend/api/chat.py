import json
from http.server import BaseHTTPRequestHandler
from _groq import APIError, api_request, available_chat_models, json_response

MAX_BODY = 120_000
ALLOWED_ROLES = {"system","user","assistant"}

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length","0"))
            if length < 2 or length > MAX_BODY:
                json_response(self,413,{"detail":"Request body is empty or too large."})
                return
            try:
                body = json.loads(self.rfile.read(length).decode("utf-8"))
            except (ValueError,UnicodeDecodeError):
                json_response(self,400,{"detail":"Invalid JSON request."})
                return
            model = body.get("model")
            messages = body.get("messages")
            if not isinstance(model,str) or not isinstance(messages,list) or not messages or len(messages)>50:
                json_response(self,400,{"detail":"Provide a model and between 1 and 50 messages."})
                return
            clean=[]
            for message in messages:
                if not isinstance(message,dict) or message.get("role") not in ALLOWED_ROLES or not isinstance(message.get("content"),str):
                    json_response(self,400,{"detail":"Each message must have a valid role and text content."})
                    return
                if len(message["content"])>30000:
                    json_response(self,413,{"detail":"A message is too long."})
                    return
                clean.append({"role":message["role"],"content":message["content"]})
            allowed={item["name"] for item in available_chat_models()}
            if model not in allowed:
                json_response(self,400,{"detail":"That model is not currently available from Groq. Refresh the model list."})
                return
            result=api_request("/chat/completions",{"model":model,"messages":clean,"temperature":0.7,"max_completion_tokens":2048},timeout=90)
            answer=result.get("choices",[{}])[0].get("message",{}).get("content","")
            if not isinstance(answer,str) or not answer.strip():
                json_response(self,502,{"detail":"Groq returned an empty response."})
                return
            json_response(self,200,{"message":{"role":"assistant","content":answer},"model":result.get("model",model),"done":True,"provider":"Groq","usage":result.get("usage",{})})
        except APIError as exc:
            json_response(self,exc.status,{"detail":exc.message})
        except Exception:
            json_response(self,500,{"detail":"NOVA could not complete the request. Please try again."})
    def do_GET(self):
        json_response(self,405,{"detail":"Method not allowed."})
    def log_message(self, format, *args):
        return
