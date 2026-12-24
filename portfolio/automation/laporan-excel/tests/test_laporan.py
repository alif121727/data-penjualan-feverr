import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import laporan  # noqa: E402

SAMPLE = """tanggal,produk,jumlah,harga
2026-01-05,Kopi Arabika,12,85000
2026-02-11,Kopi Arabika,8,85000
2026-02-20,Teh Melati,20,32000
"""


class ParsingTests(unittest.TestCase):
    def test_parse_date_formats(self):
        self.assertEqual(laporan.parse_date("2026-03-01").isoformat(), "2026-03-01")
        self.assertEqual(laporan.parse_date("01/03/2026").isoformat(), "2026-03-01")
        self.assertEqual(laporan.parse_date("01-03-2026").isoformat(), "2026-03-01")
        with self.assertRaises(ValueError):
            laporan.parse_date("kemarin")

    def test_parse_amount_variants(self):
        self.assertEqual(laporan.parse_amount("85000"), 85000)
        self.assertEqual(laporan.parse_amount("Rp 85.000"), 85000)
        self.assertEqual(laporan.parse_amount("85.000,50"), 85000.5)
        with self.assertRaises(ValueError):
            laporan.parse_amount("")
        with self.assertRaises(ValueError):
            laporan.parse_amount("-5")

    def test_read_sales_ok(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.csv"
            path.write_text(SAMPLE, encoding="utf-8")
            result = laporan.read_sales(path)
        self.assertTrue(result.ok)
        self.assertEqual(len(result.rows), 3)
        self.assertEqual(result.rows[0].omzet, 12 * 85000)

    def test_read_sales_semicolon_and_bom(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.csv"
            path.write_bytes(b"\xef\xbb\xbftanggal;produk;jumlah;harga\n2026-01-05;Kopi;2;10000\n")
            result = laporan.read_sales(path)
        self.assertTrue(result.ok)
        self.assertEqual(result.rows[0].jumlah, 2)

    def test_read_sales_missing_column(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.csv"
            path.write_text("tanggal,produk,jumlah\n2026-01-05,Kopi,2\n", encoding="utf-8")
            result = laporan.read_sales(path)
        self.assertFalse(result.ok)
        self.assertIn("harga", result.errors[0])

    def test_read_sales_bad_rows_collected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.csv"
            path.write_text(
                "tanggal,produk,jumlah,harga\n"
                "2026-01-05,Kopi,2,10000\n"
                "bukan-tanggal,Kopi,2,10000\n"
                "2026-01-07,Teh,0,10000\n",
                encoding="utf-8",
            )
            result = laporan.read_sales(path)
        self.assertEqual(len(result.rows), 1)
        self.assertEqual(len(result.errors), 2)
        self.assertIn("baris 3", result.errors[0])

    def test_empty_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.csv"
            path.write_text("   ", encoding="utf-8")
            result = laporan.read_sales(path)
        self.assertEqual(result.errors, ["file kosong"])


class AggregationTests(unittest.TestCase):
    def rows(self):
        return [
            laporan.Row(laporan.parse_date("2026-01-05"), "Kopi", 10, 5000),
            laporan.Row(laporan.parse_date("2026-01-20"), "Teh", 5, 4000),
            laporan.Row(laporan.parse_date("2026-02-02"), "Kopi", 4, 5000),
        ]

    def test_monthly_summary(self):
        summary = laporan.monthly_summary(self.rows())
        self.assertEqual([item["bulan"] for item in summary], ["2026-01", "2026-02"])
        self.assertEqual(summary[0]["transaksi"], 2)
        self.assertEqual(summary[0]["unit"], 15)
        self.assertEqual(summary[0]["omzet"], 10 * 5000 + 5 * 4000)

    def test_top_products_sorted_by_omzet(self):
        products = laporan.top_products(self.rows(), limit=1)
        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]["produk"], "Kopi")
        self.assertEqual(products[0]["unit"], 14)

    def test_top_products_limit_larger_than_data(self):
        self.assertEqual(len(laporan.top_products(self.rows(), limit=99)), 2)


class OutputTests(unittest.TestCase):
    def test_write_xlsx_structure(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = laporan.write_xlsx(
                Path(tmp) / "rekap.xlsx",
                [("Data", ["Tanggal", "Omzet"], [["2026-01-05", 85000]])],
            )
            with zipfile.ZipFile(path) as archive:
                names = archive.namelist()
                for name in names:
                    ET.fromstring(archive.read(name))
                sheet = archive.read("xl/worksheets/sheet1.xml").decode()
                workbook = archive.read("xl/workbook.xml").decode()
        self.assertIn("xl/workbook.xml", names)
        self.assertIn("<v>85000</v>", sheet)
        self.assertIn('name="Data"', workbook)

    def test_write_html_escapes_and_totals(self):
        rows = [laporan.Row(laporan.parse_date("2026-01-05"), "Kopi <A>", 2, 10000)]
        with tempfile.TemporaryDirectory() as tmp:
            path = laporan.write_html(
                Path(tmp) / "laporan.html", rows, laporan.monthly_summary(rows), laporan.top_products(rows)
            )
            document = path.read_text(encoding="utf-8")
        self.assertIn("Rp20.000", document)
        self.assertIn("Kopi &lt;A&gt;", document)
        self.assertIn("<svg", document)

    def test_main_success_and_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "good.csv"
            good.write_text(SAMPLE, encoding="utf-8")
            code = laporan.main(
                ["--input", str(good), "--xlsx", str(Path(tmp) / "a.xlsx"), "--html", str(Path(tmp) / "a.html")]
            )
            self.assertEqual(code, 0)
            self.assertTrue((Path(tmp) / "a.xlsx").exists())
            self.assertTrue((Path(tmp) / "a.html").exists())

            bad = Path(tmp) / "bad.csv"
            bad.write_text("tanggal,produk,jumlah,harga\nx,y,1,1\n", encoding="utf-8")
            self.assertEqual(
                laporan.main(["--input", str(bad), "--xlsx", str(Path(tmp) / "b.xlsx"), "--html", str(Path(tmp) / "b.html")]),
                1,
            )
            self.assertFalse((Path(tmp) / "b.xlsx").exists())


if __name__ == "__main__":
    unittest.main()
