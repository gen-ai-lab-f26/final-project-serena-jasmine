"""A FAKE OpenRouter server for testing OpenCall's AI step without real AI calls.

It runs on this computer only, never contacts a real AI service and costs
nothing. Every answer it gives is SIMULATED. It accepts requests from web
pages (CORS), so the website can be tested against it too.

Use from tests:  server, url = start()   then point the app or website at url.
Run it by hand:  python3 tests/fake_openrouter.py 8766
"""

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SIMULATED_REPLY = {
    "media": ["painting", "mixed_media", "poetry"],  # "poetry" isn't tracked: must be dropped
    "themes": ["city at night", "memory", "family kitchens"],
    "style": "loose brushwork with saturated blues and oranges",
    "summary": "SIMULATED: Small paintings of interiors and streets at night. "
               "The pieces share a warm, nostalgic palette.",
}


class State:
    reply_text = json.dumps(SIMULATED_REPLY)
    status = 200
    requests = []


class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type, X-Title")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")

    def do_OPTIONS(self):  # noqa: N802 - browser "preflight" check before the real request
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_POST(self):  # noqa: N802 - name required by http.server
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        State.requests.append({"path": self.path, "body": body,
                               "has_auth": self.headers.get("Authorization", "").startswith("Bearer ")})
        if State.status != 200:
            self._send(State.status, {"error": {"message": "simulated error"}})
            return
        images = [c for c in body["messages"][0]["content"] if c.get("type") == "image_url"]
        self._send(200, {
            "model": body.get("model"),
            "choices": [{"message": {"role": "assistant", "content": State.reply_text}}],
            "usage": {"prompt_tokens": 900 * len(images) + 400, "completion_tokens": 120},
        })

    def _send(self, status, payload):
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self._cors()
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):  # keep test output quiet
        pass


def start(port=0):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}/api/v1"


if __name__ == "__main__":
    server, url = start(int(sys.argv[1]) if len(sys.argv) > 1 else 8766)
    print(f"Fake OpenRouter (SIMULATED answers) running at {url}")
    threading.Event().wait()
