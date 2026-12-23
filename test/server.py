"""A stand-in for hook2push in CI. Answers like the real endpoint and writes each request to last-request.json.

/h/ok answers 200 accepted; /h/missing answers 404 not_found.
Usage: python3 test/server.py <port> <output dir>
"""

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

PORT, OUT = int(sys.argv[1]), Path(sys.argv[2])


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()
        request = {
            "method": self.command,
            "path": self.path,
            "content_type": self.headers.get("Content-Type"),
            "authorization": self.headers.get("Authorization"),
            "fields": {k: v[0] for k, v in parse_qs(raw).items()},
        }
        (OUT / "last-request.json").write_text(json.dumps(request, indent=2))
        if self.path == "/h/ok":
            self.reply(200, {"id": "0b6f6f0e-test", "status": "accepted"})
        else:
            self.reply(404, {"error": "not_found", "message": "No endpoint has this URL."})

    def reply(self, status, body):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())


HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
