import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

from fiverr_mcp import AuthRequired, FiverrMCP, decode_messages, extract_text, parse_sse  # noqa: E402
from mcp_stub import mcp_stub  # noqa: E402


class ParseTests(unittest.TestCase):
    def test_parse_sse_multi_event(self):
        body = 'event: message\ndata: {"jsonrpc":"2.0","id":1}\n\nevent: message\ndata: {"jsonrpc":"2.0","id":2}\n\n'
        messages = parse_sse(body)
        self.assertEqual([m["id"] for m in messages], [1, 2])

    def test_parse_sse_line_split_json(self):
        body = 'data: {"jsonrpc":"2.0",\ndata: "id":7}\n\n'
        self.assertEqual(parse_sse(body), [{"jsonrpc": "2.0", "id": 7}])

    def test_decode_json_and_text(self):
        self.assertEqual(decode_messages("application/json", '{"id":1}'), [{"id": 1}])
        self.assertEqual(decode_messages("text/event-stream", 'data: {"id":2}\n\n'), [{"id": 2}])
        self.assertEqual(decode_messages("application/json", ""), [])

    def test_extract_text(self):
        result = {"content": [{"type": "text", "text": "halo"}, {"type": "image", "data": "x"}, {"type": "text", "text": "dunia"}]}
        self.assertEqual(extract_text(result), "halo\ndunia")
        self.assertEqual(extract_text({}), "")


class ClientTests(unittest.TestCase):
    def test_initialize_and_list_tools(self):
        with mcp_stub() as (url, state):
            client = FiverrMCP(url=url, timeout=10)
            client.initialize()
            tools = [tool["name"] for tool in client.list_tools()]
            self.assertEqual(tools, ["find_freelancers", "list_conversations"])
            self.assertEqual(client.session_id, "sess-1")
            self.assertEqual(state.session_seen, {"sess-1"})

    def test_signed_in_tool_requires_auth(self):
        with mcp_stub(signed_in=False) as (url, _):
            client = FiverrMCP(url=url, timeout=10)
            client.initialize()
            with self.assertRaises(AuthRequired):
                client.call_tool("list_conversations", {})

    def test_signed_in_tool_returns_payload_via_sse(self):
        with mcp_stub(signed_in=True, sse=True) as (url, state):
            client = FiverrMCP(url=url, timeout=10)
            client.initialize()
            result = client.call_tool_text("list_conversations", {})
            self.assertFalse(result["is_error"])
            self.assertEqual(json.loads(result["text"]), {"conversations": [{"id": "c1"}]})
            self.assertEqual(state.calls, [("list_conversations", {})])

    def test_connection_error_wrapped(self):
        client = FiverrMCP(url="http://127.0.0.1:9/mcp", timeout=2)
        with self.assertRaises(Exception):
            client.initialize()


if __name__ == "__main__":
    unittest.main()
