"""Klien MCP (Model Context Protocol) stdlib-only untuk server Fiverr MCP.

Dipakai oleh skrip lain dan bisa dipakai langsung:

    python3 scripts/fiverr_mcp.py doctor
    python3 scripts/fiverr_mcp.py tools
    python3 scripts/fiverr_mcp.py call list_conversations '{}'

Token OAuth opsional diambil dari argumen --token atau env FIVERR_ACCESS_TOKEN.
Tanpa token, tool publik tetap jalan; tool yang butuh login memunculkan AuthRequired.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_URL = "https://mcp.fiverr.com/mcp"
PROTOCOL_VERSION = "2025-06-18"
CLIENT_INFO = {"name": "data-penjualan-feverr", "version": "1.0.0"}


class MCPError(RuntimeError):
    """Kesalahan umum saat bicara dengan server MCP."""


class AuthRequired(MCPError):
    """Server menolak permintaan karena butuh login Fiverr."""


def parse_sse(body: str) -> list[dict]:
    """Ambil semua objek JSON dari body Server-Sent Events."""
    messages: list[dict] = []
    data_lines: list[str] = []
    for raw_line in body.splitlines():
        line = raw_line.rstrip("\r")
        if not line:
            if data_lines:
                chunk = "\n".join(data_lines)
                data_lines = []
                try:
                    messages.append(json.loads(chunk))
                except json.JSONDecodeError:
                    continue
            continue
        if line.startswith("data:"):
            data_lines.append(line[5:].lstrip())
    if data_lines:
        try:
            messages.append(json.loads("\n".join(data_lines)))
        except json.JSONDecodeError:
            pass
    return messages


def decode_messages(content_type: str, body: str) -> list[dict]:
    """Ubah body HTTP (JSON atau SSE) menjadi daftar pesan JSON-RPC."""
    if not body.strip():
        return []
    if "text/event-stream" in (content_type or ""):
        return parse_sse(body)
    try:
        return [json.loads(body)]
    except json.JSONDecodeError:
        return parse_sse(body)


def extract_text(result: dict) -> str:
    """Gabungkan blok teks dari hasil tools/call."""
    parts = []
    for item in result.get("content") or []:
        if isinstance(item, dict) and item.get("type") == "text":
            parts.append(item.get("text") or "")
    return "\n".join(p for p in parts if p).strip()


class FiverrMCP:
    def __init__(self, url: str = DEFAULT_URL, token: str | None = None, timeout: float = 60.0):
        self.url = url
        self.token = token or os.environ.get("FIVERR_ACCESS_TOKEN") or ""
        self.timeout = timeout
        self.session_id: str | None = None
        self._next_id = 0
        self.server_info: dict = {}

    def _headers(self) -> dict:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        if self.session_id:
            headers["mcp-session-id"] = self.session_id
        return headers

    def _post(self, payload: dict, expect_response: bool = True) -> dict | None:
        data = json.dumps(payload).encode()
        request = urllib.request.Request(self.url, data=data, headers=self._headers(), method="POST")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                session = response.headers.get("mcp-session-id")
                if session:
                    self.session_id = session
                content_type = response.headers.get("Content-Type", "")
                body = response.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:
            if exc.code == 401:
                raise AuthRequired("Authentication required") from exc
            detail = exc.read().decode("utf-8", "replace")[:300]
            raise MCPError(f"HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise MCPError(f"tidak bisa menghubungi {self.url}: {exc.reason}") from exc

        if not expect_response:
            return None

        messages = decode_messages(content_type, body)
        for message in messages:
            if message.get("id") == payload.get("id"):
                if "error" in message:
                    code = (message["error"] or {}).get("code")
                    text = (message["error"] or {}).get("message", "")
                    if code == -32001 or "authentication" in text.lower():
                        raise AuthRequired(text or "Authentication required")
                    raise MCPError(f"{text} (code {code})")
                return message.get("result")
        raise MCPError("server tidak mengirim balasan untuk permintaan ini")

    def _request(self, method: str, params: dict | None = None) -> dict:
        self._next_id += 1
        payload = {"jsonrpc": "2.0", "id": self._next_id, "method": method}
        if params is not None:
            payload["params"] = params
        result = self._post(payload)
        return result or {}

    def initialize(self) -> dict:
        result = self._request(
            "initialize",
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": CLIENT_INFO,
            },
        )
        self.server_info = result.get("serverInfo", {})
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"}, expect_response=False)
        return result

    def list_tools(self) -> list[dict]:
        return self._request("tools/list", {}).get("tools", [])

    def call_tool(self, name: str, arguments: dict | None = None) -> dict:
        return self._request("tools/call", {"name": name, "arguments": arguments or {}})

    def call_tool_text(self, name: str, arguments: dict | None = None) -> dict:
        result = self.call_tool(name, arguments)
        return {
            "is_error": bool(result.get("isError")),
            "text": extract_text(result),
            "structured": result.get("structuredContent"),
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Klien MCP Fiverr")
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument("--token", default=None, help="Token OAuth; default dari FIVERR_ACCESS_TOKEN")
    parser.add_argument("--timeout", type=float, default=60.0)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("doctor", help="Cek koneksi, daftar tool, dan status login")
    sub.add_parser("tools", help="Daftar nama tool")
    call = sub.add_parser("call", help="Panggil satu tool")
    call.add_argument("name")
    call.add_argument("arguments", nargs="?", default="{}")

    args = parser.parse_args(argv)
    client = FiverrMCP(url=args.url, token=args.token, timeout=args.timeout)

    try:
        client.initialize()
        if args.command == "doctor":
            tools = client.list_tools()
            print(f"server      : {client.server_info.get('name')} {client.server_info.get('version')}")
            print(f"protokol    : {PROTOCOL_VERSION}")
            print(f"tool tersedia: {len(tools)}")
            print(f"token       : {'ada' if client.token else 'tidak ada (tool login akan menolak)'}")
            return 0
        if args.command == "tools":
            for tool in client.list_tools():
                print(tool.get("name"))
            return 0
        result = client.call_tool_text(args.name, json.loads(args.arguments))
        if result["text"]:
            print(result["text"])
        elif result["structured"] is not None:
            print(json.dumps(result["structured"], ensure_ascii=False, indent=2))
        return 1 if result["is_error"] else 0
    except AuthRequired:
        print("AuthRequired: login Fiverr dibutuhkan untuk tool ini", file=sys.stderr)
        return 2
    except MCPError as exc:
        print(f"MCPError: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
