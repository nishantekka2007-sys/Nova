from http.server import BaseHTTPRequestHandler
from _groq import APIError, available_chat_models, json_response

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            models = available_chat_models()
            json_response(self, 200, {"status":"ok","connected":True,"provider":"Groq","model_count":len(models),"mode":"cloud"})
        except APIError as exc:
            json_response(self, exc.status, {"status":"degraded","connected":False,"provider":"Groq","error":exc.message,"model_count":0})
    def log_message(self, format, *args):
        return
