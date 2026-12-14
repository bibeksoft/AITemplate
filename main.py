"""Development HTTP server for the React chat application."""

import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from apiclient import get_ai_response

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "frontend" / "dist"
MAX_BODY_BYTES = 64 * 1024
MAX_MESSAGES = 40


class ChatHandler(BaseHTTPRequestHandler):
    def _json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "http://localhost:5173")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "http://localhost:5173")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.end_headers()

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/chat":
            self._json(404, {"error": "Not found"})
            return

        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size < 1 or size > MAX_BODY_BYTES:
                self._json(413 if size > MAX_BODY_BYTES else 400, {"error": "Request size is invalid."})
                return
            payload = json.loads(self.rfile.read(size))
            messages = payload.get("messages") if isinstance(payload, dict) else None
            if not isinstance(messages, list) or not messages or len(messages) > MAX_MESSAGES:
                self._json(400, {"error": "Send between 1 and 40 chat messages."})
                return

            cleaned = []
            for item in messages:
                if not isinstance(item, dict) or item.get("role") not in ("user", "assistant"):
                    self._json(400, {"error": "Each message must have a user or assistant role."})
                    return
                content = item.get("content")
                if not isinstance(content, str) or not content.strip() or len(content) > 12000:
                    self._json(400, {"error": "Messages must contain 1 to 12,000 characters."})
                    return
                cleaned.append({"role": item["role"], "content": content.strip()})
            if cleaned[-1]["role"] != "user":
                self._json(400, {"error": "The latest message must be from the user."})
                return

            answer = get_ai_response(cleaned)
            self._json(200, {"reply": answer})
        except json.JSONDecodeError:
            self._json(400, {"error": "Request body must be valid JSON."})
        except Exception as exc:
            # Keep credentials and provider internals out of the browser response.
            print(f"Chat request failed: {exc}")
            self._json(502, {"error": "The AI service could not respond. Check the server configuration and try again."})

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        target = (DIST / ("index.html" if path == "/" else path.lstrip("/"))).resolve()
        if not target.is_relative_to(DIST.resolve()):
            self.send_error(404)
            return
        if target.is_dir():
            target = target / "index.html"
        if not target.is_file():
            self.send_error(404, "Frontend not built. Run npm run build in frontend.")
            return
        body = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(target.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    print(f"Chat server listening at http://{host}:{port}")
    ThreadingHTTPServer((host, port), ChatHandler).serve_forever()
