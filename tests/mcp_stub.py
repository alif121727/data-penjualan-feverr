"""Stub server MCP (streamable HTTP) untuk tes lokal, tanpa jaringan keluar."""

from __future__ import annotations

import json
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class StubState:
    def __init__(self, signed_in: bool = False, sse: bool = False):
        self.signed_in = signed_in
        self.sse = sse
        self.calls: list[tuple[str, dict]] = []
        self.session_seen: set[str] = set()


@contextmanager
def mcp_stub(signed_in: bool = False, sse: bool = False):
    state = StubState(signed_in=signed_in, sse=sse)

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):  # noqa: D401 - senyap saat tes
            return

        def _send(self, status: int, body: bytes, content_type: str, extra_headers: dict | None = None):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            for key, value in (extra_headers or {}).items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):  # noqa: N802 - nama wajib dari BaseHTTPRequestHandler
            length = int(self.headers.get("Content-Length") or 0)
            payload = json.loads(self.rfile.read(length) or b"{}")
            session = self.headers.get("mcp-session-id")
            if session:
                state.session_seen.add(session)
            method = payload.get("method")
            request_id = payload.get("id")

            if method == "initialize":
                body = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "protocolVersion": "2025-06-18",
                        "capabilities": {"tools": {"listChanged": False}},
                        "serverInfo": {"name": "stub-fiverr", "version": "0.0.1"},
                    },
                }
                self._send(200, json.dumps(body).encode(), "application/json", {"mcp-session-id": "sess-1"})
                return

            if method == "notifications/initialized":
                self._send(202, b"", "application/json")
                return

            if method == "tools/list":
                body = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "tools": [
                            {"name": "find_freelancers", "description": "cari freelancer"},
                            {"name": "list_conversations", "description": "inbox"},
                        ]
                    },
                }
                self._send(200, json.dumps(body).encode(), "application/json")
                return

            if method == "tools/call":
                params = payload.get("params") or {}
                name = params.get("name", "")
                state.calls.append((name, params.get("arguments") or {}))
                if name in {"list_conversations", "list_orders"} and not state.signed_in:
                    body = {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32001, "message": "Authentication required"}}
                    self._send(
                        401,
                        json.dumps(body).encode(),
                        "application/json",
                        {"WWW-Authenticate": 'Bearer resource_metadata="https://mcp.fiverr.com/.well-known/oauth-protected-resource"'},
                    )
                    return
                result = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {"content": [{"type": "text", "text": json.dumps({"conversations": [{"id": "c1"}]})}]},
                }
                if state.sse:
                    body = f"event: message\ndata: {json.dumps(result)}\n\n".encode()
                    self._send(200, body, "text/event-stream")
                else:
                    self._send(200, json.dumps(result).encode(), "application/json")
                return

            body = {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32601, "message": "method not found"}}
            self._send(404, json.dumps(body).encode(), "application/json")

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/mcp", state
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
