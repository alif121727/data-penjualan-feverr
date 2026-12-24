"""Periksa kesiapan produk di `products/<slug>/` dan jalankan tesnya.

    python3 scripts/check_products.py
    python3 scripts/check_products.py --slug pembersih-csv
    python3 scripts/check_products.py --json

Syarat satu produk dianggap "dapat dipakai pembeli":

1. ada README.md, berkas alat utama, contoh data di `samples/`, dan tes di `tests/`;
2. README menyebut cara pemakaian (blok perintah) dan batas cakupan;
3. seluruh tes produk lulus (`python3 -m unittest discover -s tests`).

Kegagalan dilaporkan per produk; skrip keluar 1 bila ada produk yang tidak lolos.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRODUCTS = Path("products")
MIN_SAMPLES = 1
MIN_TESTS = 8
TEST_COUNT = re.compile(r"Ran (\d+) tests?")

OK = 0
PROBLEMS = 1
CONFIG_ERROR = 2


def product_dirs(root: Path) -> list[Path]:
    base = root / PRODUCTS
    if not base.exists():
        return []
    return [path for path in sorted(base.iterdir()) if path.is_dir() and not path.name.startswith(".")]


def describe(directory: Path) -> dict:
    readme = directory / "README.md"
    samples = sorted((directory / "samples").glob("*")) if (directory / "samples").is_dir() else []
    tests = sorted((directory / "tests").glob("test_*.py")) if (directory / "tests").is_dir() else []
    tools = sorted(
        path for path in directory.glob("*.py") if path.name != "__init__.py"
    )
    problems = []
    if not readme.exists():
        problems.append("README.md belum ada")
    else:
        text = readme.read_text(encoding="utf-8")
        if "```" not in text:
            problems.append("README tidak memuat contoh perintah")
        if "## Batas" not in text:
            problems.append("README tidak memuat bagian Batas")
    if not tools:
        problems.append("berkas alat utama (.py) belum ada")
    if len(samples) < MIN_SAMPLES:
        problems.append("contoh data di samples/ belum ada")
    if not tests:
        problems.append("berkas tes di tests/ belum ada")
    return {
        "slug": directory.name,
        "tools": [p.name for p in tools],
        "samples": len(samples),
        "berkas_tes": len(tests),
        "problems": problems,
    }


def run_tests(directory: Path) -> tuple[bool, int, str]:
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
        cwd=directory,
        capture_output=True,
        text=True,
    )
    output = (result.stdout + result.stderr).strip()
    match = TEST_COUNT.search(output)
    count = int(match.group(1)) if match else 0
    tail = output.splitlines()[-1] if output else ""
    return result.returncode == 0, count, tail


def check_all(root: Path, slugs: list[str] | None = None) -> list[dict]:
    results = []
    for directory in product_dirs(root):
        if slugs and directory.name not in slugs:
            continue
        info = describe(directory)
        passed, count, tail = run_tests(directory)
        info["tes"] = "OK" if passed else "GAGAL"
        info["jumlah_tes"] = count
        info["ringkas_tes"] = tail
        if not passed:
            info["problems"].append(f"tes gagal: {tail}")
        elif count < MIN_TESTS:
            info["problems"].append(f"tes kurang dari {MIN_TESTS} ({count})")
        results.append(info)
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Periksa produk yang siap dipakai pembeli")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--slug", action="append", help="batasi ke slug tertentu (bisa diulang)")
    parser.add_argument("--json", action="store_true", help="cetak ringkasan mesin")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    results = check_all(root, args.slug)
    if not results:
        print("belum ada produk di products/", file=sys.stderr)
        return CONFIG_ERROR

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print("| Produk | Tes | Jumlah | Contoh | Catatan |")
        print("| --- | --- | --- | --- | --- |")
        for info in results:
            notes = "; ".join(info["problems"]) if info["problems"] else "siap"
            print(f"| `{info['slug']}` | {info['tes']} | {info['jumlah_tes']} | {info['samples']} | {notes} |")
        siap = sum(1 for info in results if not info["problems"])
        print(f"\n{len(results)} produk diperiksa, {siap} siap dipakai pembeli.")
    return OK if all(not info["problems"] for info in results) else PROBLEMS


if __name__ == "__main__":
    sys.exit(main())
