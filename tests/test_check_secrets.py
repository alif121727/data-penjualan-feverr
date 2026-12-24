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
            (root / "settings.py").write_text('API_KEY = "' + ("abcdef" + "1234567890abcdef") + '"\n', encoding="utf-8")
            hits = check_secrets.scan(root)
        self.assertEqual(len(hits), 1)

    def test_detects_aws_key_synthesised_at_runtime(self):
        fake = "AKIA" + "Q" * 16
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "aws.env").write_text(f"AWS_ACCESS_KEY_ID={fake}\n", encoding="utf-8")
            hits = check_secrets.scan(root)
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = check_secrets.main(["--root", tmp])
        self.assertEqual(code, 1)
        self.assertEqual(hits, [("aws.env", 1)])
        self.assertNotIn(fake, buffer.getvalue())

    def test_detects_slack_token_synthesised_at_runtime(self):
        fake = "xoxb-" + "123456789012" + "-" + "abcdefghijklmnop"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "slack.txt").write_text(f"SLACK_TOKEN={fake}\n", encoding="utf-8")
            hits = check_secrets.scan(root)
        self.assertEqual([rel for rel, _ in hits], ["slack.txt"])

    def test_detects_jwt_synthesised_at_runtime(self):
        header = "eyJ" + "hbGciOiJIUzI1NiJ9"
        payload = "eyJ" + "zdWIiOiIxMjM0NTY3ODkwIn0"
        signature = "dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U"
        fake = f"{header}.{payload}.{signature}"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "session.json").write_text('{"jwt": "%s"}\n' % fake, encoding="utf-8")
            hits = check_secrets.scan(root)
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                check_secrets.main(["--root", tmp])
        self.assertEqual([rel for rel, _ in hits], ["session.json"])
        self.assertNotIn(fake, buffer.getvalue())

    def test_plain_words_are_not_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "notes.md").write_text(
                "AKIA bukan kunci. xoxb- juga bukan. Token disimpan di secret lingkungan.\n",
                encoding="utf-8",
            )
            hits = check_secrets.scan(root)
        self.assertEqual(hits, [])

    def test_skip_list_protects_scanner_itself(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "scripts" / "check_secrets.py"
            target.parent.mkdir(parents=True)
            target.write_text('API_KEY = "' + ("abcdef" + "1234567890abcdef") + '"\n', encoding="utf-8")
            hits = check_secrets.scan(root)
        self.assertEqual(hits, [])


    def test_scans_test_files_for_synthesised_secret(self):
        fake = "AKIA" + "R" * 16
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            test_dir = root / "tests"
            test_dir.mkdir()
            fixture = test_dir / "test_fixture.py"
            fixture.write_text(f"AWS_KEY={fake}\n", encoding="utf-8")
            hits = check_secrets.scan(root)
        self.assertEqual(hits, [("tests/test_fixture.py", 1)])


if __name__ == "__main__":
    unittest.main()
