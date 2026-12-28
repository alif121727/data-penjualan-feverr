"""Tes Pembersih Data CSV. Jalankan: python3 -m unittest discover -s products/pembersih-csv/tests"""

from __future__ import annotations

import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRODUCT = HERE.parent
sys.path.insert(0, str(PRODUCT))

import pembersih_csv as tool  # noqa: E402

MESSY = (
    "  Nama Produk , Harga Jual ,,,KOSONG\n"
    "Kopi Arabika, 45000 ,,, \n"
    "Teh Hijau , 30000 ,,, \n"
    ",,,\n"
    "  ,  ,,,  \n"
)


def run_cli(*args: str) -> tuple[int, str]:
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = tool.main(list(args))
    return code, buffer.getvalue()


class ReadAndCleanTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.dir / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_drops_empty_rows_and_columns(self):
        rows, _ = tool.read_rows(self.write("a.csv", MESSY))
        cleaned, summary = tool.clean(rows)
        self.assertEqual(summary["baris_masuk"], 4)
        self.assertEqual(summary["baris_keluar"], 2)
        self.assertEqual(summary["baris_kosong_dibuang"], 2)
        self.assertEqual(summary["kolom_masuk"], 5)
        self.assertEqual(summary["kolom_keluar"], 2)
        self.assertEqual(cleaned[1], ["Kopi Arabika", "45000"])
        self.assertEqual(cleaned[2], ["Teh Hijau", "30000"])

    def test_headers_become_snake_case_and_unique(self):
        rows, _ = tool.read_rows(self.write("b.csv", "Nama Produk,Harga Jual,Nama Produk\nA,1,B\n"))
        cleaned, summary = tool.clean(rows)
        self.assertEqual(cleaned[0], ["nama_produk", "harga_jual", "nama_produk_2"])
        self.assertEqual(
            summary["header_diubah"],
            [
                {"dari": "Nama Produk", "menjadi": "nama_produk"},
                {"dari": "Harga Jual", "menjadi": "harga_jual"},
                {"dari": "Nama Produk", "menjadi": "nama_produk_2"},
            ],
        )
        self.assertNotIn("Nama Produk", cleaned[0])

    def test_duplicate_does_not_collide_with_existing_suffix(self):
        headers = tool.snake_case(["Harga", "Harga", "Harga 2", "Harga"])
        self.assertEqual(headers, ["harga", "harga_2", "harga_2_2", "harga_3"])

    def test_unnamed_column_gets_generated_header(self):
        rows, _ = tool.read_rows(self.write("c.csv", "a,,c\n1,2,3\n"))
        cleaned, _ = tool.clean(rows)
        self.assertEqual(cleaned[0], ["a", "kolom_2", "c"])

    def test_keep_headers_leaves_names_alone(self):
        rows, _ = tool.read_rows(self.write("d.csv", "Nama Produk, Harga\nA,1\n"))
        cleaned, summary = tool.clean(rows, keep_headers=True)
        self.assertEqual(cleaned[0], ["Nama Produk", "Harga"])
        self.assertEqual(summary["header_diubah"], [])

    def test_cells_are_stripped(self):
        rows, _ = tool.read_rows(self.write("e.csv", "a,b\n  teks  ,  7 \n"))
        cleaned, _ = tool.clean(rows)
        self.assertEqual(cleaned[1], ["teks", "7"])

    def test_semicolon_delimiter_detected(self):
        rows, delimiter = tool.read_rows(self.write("f.csv", "nama;harga\nKopi;45000\nTeh;30000\nA;B\n"))
        self.assertEqual(delimiter, ";")
        cleaned, _ = tool.clean(rows)
        self.assertEqual(cleaned[1], ["Kopi", "45000"])

    def test_bom_header_is_removed(self):
        path = self.write("g.csv", "\ufeffnama,nilai\nA,1\n")
        rows, _ = tool.read_rows(path)
        self.assertEqual(rows[0][0], "nama")
        cleaned, _ = tool.clean(rows)
        self.assertEqual(cleaned[0][0], "nama")

    def test_empty_file_returns_empty_result(self):
        rows, _ = tool.read_rows(self.write("h.csv", "\n\n"))
        cleaned, summary = tool.clean(rows)
        self.assertEqual(cleaned, [])
        self.assertEqual(summary["baris_keluar"], 0)


class CommandLineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.input = self.dir / "data.csv"
        self.input.write_text(MESSY, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_preview_writes_nothing(self):
        before = self.input.read_bytes()
        code, out = run_cli(str(self.input))
        self.assertEqual(code, 0)
        self.assertIn("pratinjau saja", out)
        self.assertEqual(self.input.read_bytes(), before)
        self.assertEqual([p.name for p in self.dir.iterdir()], ["data.csv"])

    def test_out_writes_new_file_and_keeps_input(self):
        before = self.input.read_bytes()
        target = self.dir / "bersih.csv"
        code, out = run_cli(str(self.input), "--out", str(target))
        self.assertEqual(code, 0)
        self.assertTrue(target.exists())
        self.assertEqual(self.input.read_bytes(), before)
        with target.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.reader(handle))
        self.assertEqual(rows[0], ["nama_produk", "harga_jual"])
        self.assertEqual(len(rows), 3)

    def test_in_place_makes_backup(self):
        original = self.input.read_bytes()
        code, _ = run_cli(str(self.input), "--in-place")
        self.assertEqual(code, 0)
        backup = self.dir / "data.csv.bak"
        self.assertTrue(backup.exists())
        self.assertEqual(backup.read_bytes(), original)
        self.assertNotIn("Nama Produk", self.input.read_text(encoding="utf-8"))

    def test_report_json_matches_summary(self):
        report = self.dir / "ringkasan.json"
        code, _ = run_cli(str(self.input), "--out", str(self.dir / "o.csv"), "--report", str(report))
        self.assertEqual(code, 0)
        data = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(data["baris_masuk"], 4)
        self.assertEqual(data["baris_keluar"], 2)
        self.assertEqual(
            data["header_diubah"],
            [
                {"dari": "Nama Produk", "menjadi": "nama_produk"},
                {"dari": "Harga Jual", "menjadi": "harga_jual"},
            ],
        )

    def test_out_and_in_place_together_rejected(self):
        code, _ = run_cli(str(self.input), "--out", str(self.dir / "o.csv"), "--in-place")
        self.assertEqual(code, 2)
        self.assertFalse((self.dir / "o.csv").exists())

    def test_missing_input_is_friendly_error(self):
        code, _ = run_cli(str(self.dir / "tidak-ada.csv"))
        self.assertEqual(code, 2)

    def test_runs_as_standalone_script(self):
        result = subprocess.run(
            [sys.executable, str(PRODUCT / "pembersih_csv.py"), str(self.input), "--limit", "1"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("pemisah terdeteksi", result.stdout)
        self.assertIn("baris lagi", result.stdout)


if __name__ == "__main__":
    unittest.main()
