from __future__ import annotations

import json
import os
import posixpath
import socketserver
from http import HTTPStatus
from http.client import HTTPSConnection
from http.server import SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse


BASE_DIR = Path(__file__).resolve().parent
INDEX_FILE = BASE_DIR / "python-teaching-ai-chat.html"
DEFAULT_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com")
OPENAI_API_MODE = os.environ.get("OPENAI_API_MODE", "responses").strip().lower()


def json_bytes(payload: dict) -> bytes:
    return json.dumps(payload, ensure_ascii=False).encode("utf-8")


class ThreadingHTTPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


class AppHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def log_message(self, fmt: str, *args) -> None:
        super().log_message(fmt, *args)

    def end_json(self, status: int, payload: dict) -> None:
        body = json_bytes(payload)
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def translate_path(self, path: str) -> str:
        path = path.split("?", 1)[0].split("#", 1)[0]
        path = posixpath.normpath(path)
        relative = path.lstrip("/")
        if not relative:
            return str(INDEX_FILE)
        return str(BASE_DIR / relative)

    def do_GET(self) -> None:
        if self.path == "/healthz":
            return self.end_json(HTTPStatus.OK, {"ok": True})
        if self.path in ("/", "/index.html"):
            self.path = "/python-teaching-ai-chat.html"
        return super().do_GET()

    def do_POST(self) -> None:
        if self.path == "/api/chat":
            return self.handle_chat(stream=False)
        if self.path == "/api/stream":
            return self.handle_chat(stream=True)
        self.end_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def read_payload(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            raise ValueError("请求体不是合法 JSON")
        if not isinstance(payload, dict):
            raise ValueError("请求体必须是 JSON 对象")
        return payload

    def build_upstream_request(self, client_payload: dict, stream: bool) -> tuple[str, dict]:
        api_mode = (client_payload.get("apiMode") or OPENAI_API_MODE or "responses").strip().lower()
        model = (client_payload.get("model") or DEFAULT_MODEL).strip() or DEFAULT_MODEL
        messages = client_payload.get("messages") or []
        system_prompt = client_payload.get("systemPrompt", "")
        if not isinstance(messages, list):
            raise ValueError("messages 必须是数组")
        if api_mode not in {"responses", "chat"}:
            api_mode = "responses"

        if api_mode == "responses":
            upstream_path = "/v1/responses"
            body = {
                "model": model,
                "input": [{"role": "system", "content": system_prompt}] + messages,
                "stream": stream
            }
        else:
            upstream_path = "/v1/chat/completions"
            body = {
                "model": model,
                "messages": [{"role": "system", "content": system_prompt}] + messages,
                "temperature": 0.7,
                "stream": stream
            }
        return upstream_path, body

    def openai_request(self, path: str, payload: dict):
        if not OPENAI_API_KEY:
            raise RuntimeError("服务器未设置 OPENAI_API_KEY")

        base = urlparse(OPENAI_BASE_URL)
        connection = HTTPSConnection(base.netloc, timeout=120)
        connection.request(
            "POST",
            path,
            body=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {OPENAI_API_KEY}"
            }
        )
        return connection, connection.getresponse()

    def handle_chat(self, stream: bool) -> None:
        try:
            client_payload = self.read_payload()
            upstream_path, upstream_body = self.build_upstream_request(client_payload, stream=stream)
            connection, response = self.openai_request(upstream_path, upstream_body)
        except ValueError as error:
            return self.end_json(HTTPStatus.BAD_REQUEST, {"error": str(error)})
        except Exception as error:
            return self.end_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(error)})

        if stream:
            try:
                self.send_response(response.status)
                self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Connection", "keep-alive")
                self.end_headers()
                while True:
                    chunk = response.read(1024)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    self.wfile.flush()
            finally:
                connection.close()
            return

        try:
            raw = response.read()
            self.send_response(response.status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        finally:
            connection.close()


def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    with ThreadingHTTPServer(("0.0.0.0", port), AppHandler) as server:
        print(f"PyPath AI server running at http://127.0.0.1:{port}")
        server.serve_forever()


if __name__ == "__main__":
    main()
