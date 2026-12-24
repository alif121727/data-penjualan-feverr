"""Uji `scripts/check_secrets.py`: temuan dilaporkan tanpa membocorkan nilainya."""

from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import check_secrets  # noqa: E402

FAKE_GITHUB = "ghp_" + "A1b2C3d4E5f6G7h8I9j0" + "K1l2M3n4O5p6"


class CheckSecretsTests(unittest.TestCase):
    def test_detects_github_token_without_printing_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config.json").write_text('{"token": "%s"}' % FAKE_GITHUB, encoding="utf-8")
            hits = check_secrets.scan(root)
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = check_secrets.main(["--root", tmp])
            output = buffer.getvalue()
        self.assertEqual(code, 1)
        self.assertEqual(hits, [("config.json", 1)])
        self.assertIn("config.json:1", output)
        self.assertNotIn(FAKE_GITHUB, output)

    def test_clean_repository_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("Tidak ada kredensial di sini.\n", encoding="utf-8")
            (root / "run.sh").write_text("export TOKEN=\"$MY_SECRET_ENV\"\n", encoding="utf-8")
            code, hits = check_secrets.main(["--root", tmp]), check_secrets.scan(root)
        self.assertEqual(code, 0)
        self.assertEqual(hits, [])

    def test_assignment_with_long_value_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "settings.py").write_text('API_KEY = "abcdef1234567890abcdef"\n', encoding="utf-8")
            hits = check_secrets.scan(root)
        self.assertEqual(len(hits), 1)

    def test_skip_list_protects_scanner_itself(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "scripts" / "check_secrets.py"
            target.parent.mkdir(parents=True)
            target.write_text('API_KEY = "abcdef1234567890abcdef"\n', encoding="utf-8")
            hits = check_secrets.scan(root)
        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
