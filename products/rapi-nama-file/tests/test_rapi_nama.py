"""Tes Perapi Nama File Massal. Jalankan: python3 -m unittest discover -s tests"""

from __future__ import annotations

import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRODUCT = HERE.parent
sys.path.insert(0, str(PRODUCT))

import rapi_nama as tool  # noqa: E402


def run_cli(*args: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = tool.main(list(args))
    return code, out.getvalue(), err.getvalue()


class RenameTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)
        for name in ("IMG-0001.jpg", "IMG-0002.jpg", "IMG-0003.jpg", "catatan.txt"):
            (self.folder / name).write_text(name, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def names(self) -> list[str]:
        return sorted(path.name for path in self.folder.iterdir() if path.is_file())

    def test_preview_changes_nothing(self):
        before = self.names()
        code, out, _ = run_cli(str(self.folder), "--prefix", "nota", "--number")
        self.assertEqual(code, 0)
        self.assertIn("pratinjau 4 berkas", out)
        self.assertEqual(self.names(), before)

    def test_apply_with_prefix_and_numbering(self):
        code, _, _ = run_cli(str(self.folder), "--prefix", "nota", "--number", "--start", "7", "--digits", "3", "--apply")
        self.assertEqual(code, 0)
        self.assertIn("nota-catatan-007.txt", self.names())
        self.assertIn("nota-IMG-0001-008.jpg", self.names())
        self.assertEqual(len([n for n in self.names() if n.startswith("nota-")]), 4)

    def test_find_and_replace(self):
        code, _, _ = run_cli(str(self.folder), "--find", "IMG-", "--replace", "foto-", "--apply")
        self.assertEqual(code, 0)
        self.assertIn("foto-0001.jpg", self.names())
        self.assertNotIn("IMG-0001.jpg", self.names())

    def test_pattern_limits_scope(self):
        code, _, _ = run_cli(str(self.folder), "--pattern", "*.jpg", "--prefix", "p", "--apply")
        self.assertEqual(code, 0)
        self.assertIn("catatan.txt", self.names())

    def test_collision_aborts_everything(self):
        (self.folder / "nota-catatan.txt").write_text("sudah ada", encoding="utf-8")
        before = self.names()
        code, _, err = run_cli(str(self.folder), "--prefix", "nota", "--apply")
        self.assertEqual(code, 1)
        self.assertIn("BATAL", err)
        self.assertEqual(self.names(), before)

    def test_manifest_can_undo(self):
        code, _, _ = run_cli(str(self.folder), "--find", "IMG-", "--replace", "foto-", "--apply")
        self.assertEqual(code, 0)
        manifest = next(self.folder.glob("rapi-nama-*.json"))
        data = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(len(data["berkas"]), 3)
        code, out, _ = run_cli(str(self.folder), "--undo", str(manifest))
        self.assertEqual(code, 0)
        self.assertIn("di kembalikan: 3 berkas", out)
        self.assertIn("IMG-0001.jpg", self.names())

    def test_manifest_records_pairs(self):
        manifest_path = self.folder / "manifest.json"
        run_cli(str(self.folder), "--prefix", "arsip", "--apply", "--manifest", str(manifest_path))
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        pairs = {(item["dari"], item["menjadi"]) for item in data["berkas"]}
        self.assertIn(("catatan.txt", "arsip-catatan.txt"), pairs)

    def test_recursive_renames_in_subfolders(self):
        sub = self.folder / "2026"
        sub.mkdir()
        (sub / "IMG-9999.jpg").write_text("x", encoding="utf-8")
        code, _, _ = run_cli(str(self.folder), "--pattern", "*.jpg", "--recursive", "--find", "IMG-", "--replace", "foto-", "--apply")
        self.assertEqual(code, 0)
        self.assertTrue((sub / "foto-9999.jpg").exists())

    def test_no_rule_is_rejected(self):
        code, _, err = run_cli(str(self.folder))
        self.assertEqual(code, 2)
        self.assertIn("tidak ada aturan", err)

    def test_missing_folder_is_friendly_error(self):
        code, _, err = run_cli(str(self.folder / "tidak-ada"), "--prefix", "x")
        self.assertEqual(code, 2)
        self.assertIn("folder tidak ditemukan", err)

    def test_empty_folder_reports_clearly(self):
        empty = self.folder / "kosong"
        empty.mkdir()
        code, _, err = run_cli(str(empty), "--prefix", "x")
        self.assertEqual(code, 1)
        self.assertIn("tidak ada berkas", err)

    def test_runs_as_standalone_script(self):
        result = subprocess.run(
            [sys.executable, str(PRODUCT / "rapi_nama.py"), str(self.folder), "--prefix", "uji"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("uji-IMG-0001.jpg", result.stdout)


if __name__ == "__main__":
    unittest.main()
