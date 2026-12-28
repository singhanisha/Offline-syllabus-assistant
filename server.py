import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from rag import answer

DIST = Path(__file__).parent / "web" / "dist"

class Handler(SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/api/ask":
            return self.send_error(404)
        try:
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            text, found, seconds, memory = answer(body["question"], body.get("mode", "bm25"))
            status, data = 200, {"answer": text, "passages": found, "seconds": seconds, "memory": memory}
        except Exception as e:
            status, data = 500, {"error": str(e)}
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

print("Open http://127.0.0.1:5000")
ThreadingHTTPServer(("127.0.0.1", 5000), partial(Handler, directory=str(DIST))).serve_forever()
