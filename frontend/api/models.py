from http.server import BaseHTTPRequestHandler
from _groq import APIError, available_chat_models, json_response

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            json_response(self, 200, {"models":available_chat_models(),"provider":"Groq"})
        except APIError as exc:
            json_response(self, exc.status, {"error":exc.message})
    def log_message(self, format, *args):
        return
