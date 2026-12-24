import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import sync_fiverr  # noqa: E402
from mcp_stub import mcp_stub  # noqa: E402
from validate_gigs import load_config  # noqa: E402


def make_root(tmp: str, url: str) -> Path:
    root = Path(tmp)
    (root / "config").mkdir(parents=True)
    config = load_config()
    config["mcp"]["url"] = url
    (root / "config" / "fiverr.json").write_text(json.dumps(config), encoding="utf-8")
    return root


class SyncTests(unittest.TestCase):
    def test_offline_report_without_products(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp, "http://127.0.0.1:9/mcp")
            code = sync_fiverr.main(["--root", str(root), "--offline"])
            summary = (root / "reports" / "summary.md").read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertIn("Belum ada produk", summary)

    def test_sync_without_login_reports_auth_needed(self):
        with mcp_stub(signed_in=False) as (url, _):
            with tempfile.TemporaryDirectory() as tmp:
                root = make_root(tmp, url)
                code = sync_fiverr.main(["--root", str(root), "--timeout", "10"])
                status = json.loads((root / "data" / "sync-status.json").read_text(encoding="utf-8"))
                summary = (root / "reports" / "summary.md").read_text(encoding="utf-8")
                inbox_exists = (root / "data" / "inbox.json").exists()
        self.assertEqual(code, 0)
        self.assertTrue(status["connected"])
        self.assertFalse(status["authenticated"])
        self.assertIn("butuh login", " ".join(status["notes"]))
        self.assertIn("Login aktif: belum", summary)
        self.assertFalse(inbox_exists)

    def test_sync_with_login_writes_inbox(self):
        with mcp_stub(signed_in=True) as (url, _):
            with tempfile.TemporaryDirectory() as tmp:
                root = make_root(tmp, url)
                code = sync_fiverr.main(["--root", str(root), "--timeout", "10"])
                status = json.loads((root / "data" / "sync-status.json").read_text(encoding="utf-8"))
                inbox = json.loads((root / "data" / "inbox.json").read_text(encoding="utf-8"))
                summary = (root / "reports" / "summary.md").read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertTrue(status["authenticated"])
        self.assertEqual(inbox, {"conversations": [{"id": "c1"}]})
        self.assertIn("Login aktif: ya", summary)
        self.assertIn("Percakapan inbox: 1", summary)

    def test_connection_failure_returns_error_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_root(tmp, "http://127.0.0.1:9/mcp")
            code = sync_fiverr.main(["--root", str(root), "--timeout", "3"])
            status = json.loads((root / "data" / "sync-status.json").read_text(encoding="utf-8"))
        self.assertEqual(code, 1)
        self.assertFalse(status["connected"])
        self.assertTrue(status["notes"])

    def test_parse_payload_variants(self):
        self.assertEqual(sync_fiverr.parse_payload('{"orders": []}'), {"orders": []})
        self.assertEqual(sync_fiverr.parse_payload("[1,2]"), {"items": [1, 2]})
        self.assertEqual(sync_fiverr.parse_payload("bukan json"), {"raw": "bukan json"})
        self.assertEqual(sync_fiverr.count_items({"conversations": [1, 2, 3]}), 3)
        self.assertIsNone(sync_fiverr.count_items({"lain": 1}))
        self.assertIsNone(sync_fiverr.count_items(None))


if __name__ == "__main__":
    unittest.main()
