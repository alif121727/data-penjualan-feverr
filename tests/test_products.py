"""Uji gate produk (`check_products.py`) dan pembungkus ZIP (`build_product_package.py`)."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_product_package  # noqa: E402
import check_products  # noqa: E402

README = "# Alat Uji\n\n```bash\npython3 alat.py data.csv\n```\n\n## Batas\n\nHanya untuk uji.\n"
TOOL = '''#!/usr/bin/env python3
VERSION = "2.1.0"


def ganda(value: int) -> int:
    return value * 2
'''
TESTS = """
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import alat  # noqa: E402
import unittest


class AlatTests(unittest.TestCase):
{body}

if __name__ == "__main__":
    unittest.main()
"""


def make_product(root: Path, slug: str = "alat-uji", tests: int = 9, readme: str = README,
                 tool: str = TOOL, samples: bool = True, failing: bool = False) -> Path:
    directory = root / "products" / slug
    (directory / "tests").mkdir(parents=True)
    (directory / "README.md").write_text(readme, encoding="utf-8")
    (directory / "alat.py").write_text(tool, encoding="utf-8")
    if samples:
        (directory / "samples").mkdir()
        (directory / "samples" / "contoh.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    body = "\n".join(f"    def test_{index}(self):\n        self.assertEqual(True, True)" for index in range(tests))
    if failing:
        body += '\n    def test_gagal(self):\n        self.assertEqual(1, 2)'
    (directory / "tests" / "test_alat.py").write_text(TESTS.format(body=body), encoding="utf-8")
    return directory


class CheckProductsTests(unittest.TestCase):
    def test_ready_product_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_product(root)
            results = check_products.check_all(root)
        self.assertEqual(results[0]["problems"], [])
        self.assertEqual(results[0]["tes"], "OK")
        self.assertEqual(results[0]["jumlah_tes"], 9)

    def test_missing_readme_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = make_product(root)
            (directory / "README.md").unlink()
            results = check_products.check_all(root)
        self.assertTrue(any("README.md" in problem for problem in results[0]["problems"]))

    def test_readme_without_command_block_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_product(root, readme="# Alat Uji\n\n## Batas\n\nTidak ada contoh perintah.\n")
            results = check_products.check_all(root)
        self.assertTrue(any("contoh perintah" in problem for problem in results[0]["problems"]))

    def test_readme_without_batas_section_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_product(root, readme="# Alat Uji\n\n```bash\npython3 alat.py\n```\n")
            results = check_products.check_all(root)
        self.assertTrue(any("Batas" in problem for problem in results[0]["problems"]))

    def test_missing_samples_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_product(root, samples=False)
            results = check_products.check_all(root)
        self.assertTrue(any("samples" in problem for problem in results[0]["problems"]))

    def test_too_few_tests_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_product(root, tests=3)
            results = check_products.check_all(root)
        self.assertTrue(any("kurang dari" in problem for problem in results[0]["problems"]))

    def test_failing_tests_are_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_product(root, failing=True)
            results = check_products.check_all(root)
            with redirect_stdout(io.StringIO()):
                code = check_products.main(["--root", str(root)])
        self.assertEqual(results[0]["tes"], "GAGAL")
        self.assertEqual(code, check_products.PROBLEMS)

    def test_json_output_is_machine_readable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_product(root)
            results = check_products.check_all(root)
            payload = json.dumps(results, ensure_ascii=False)
        self.assertIn("alat-uji", payload)

    def test_real_products_directory_passes(self):
        results = check_products.check_all(ROOT)
        self.assertTrue(results, "minimal satu produk harus ada di products/")
        for info in results:
            self.assertEqual(info["problems"], [], f"{info['slug']}: {info['problems']}")


class PackageTests(unittest.TestCase):
    def test_build_writes_zip_with_license_and_usage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_product(root)
            target = build_product_package.build(root, "alat-uji")
            names = zipfile.ZipFile(target).namelist()
            self.assertTrue(target.name.endswith("alat-uji-2.1.0.zip"))
            self.assertIn("alat-uji-2.1.0/LISENSI.txt", names)
            self.assertIn("alat-uji-2.1.0/CARA-PAKAI.txt", names)
            self.assertIn("alat-uji-2.1.0/README.md", names)
            self.assertFalse(any("__pycache__" in name for name in names))

    def test_checksum_file_matches_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_product(root)
            target = build_product_package.build(root, "alat-uji")
            digest = build_product_package.sha256(target)
            sums = (root / "dist" / "SHA256SUMS").read_text(encoding="utf-8")
            name = target.name
        self.assertIn(digest, sums)
        self.assertIn(name, sums)

    def test_rebuild_replaces_previous_checksum_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_product(root)
            build_product_package.build(root, "alat-uji")
            build_product_package.build(root, "alat-uji")
            lines = (root / "dist" / "SHA256SUMS").read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(len(lines), 1)

    def test_failing_tests_block_packaging(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_product(root, failing=True)
            with self.assertRaises(ValueError):
                build_product_package.build(root, "alat-uji")
            self.assertFalse((root / "dist").exists() and any((root / "dist").glob("*.zip")))

    def test_missing_product_reports_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_product(root)
            code = build_product_package.main(["--root", str(root), "--slug", "tidak-ada"])
        self.assertEqual(code, build_product_package.PROBLEMS)

    def test_all_bundles_every_product(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_product(root, "alat-satu")
            make_product(root, "alat-dua")
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                code = build_product_package.main(["--root", str(root), "--all"])
            zips = sorted(path.name for path in (root / "dist").glob("*.zip"))
        self.assertEqual(code, build_product_package.OK)
        self.assertEqual(len(zips), 2)


if __name__ == "__main__":
    unittest.main()
