"""Bungkus satu produk menjadi ZIP siap kirim ke pembeli.

    python3 scripts/build_product_package.py --slug pembersih-csv
    python3 scripts/build_product_package.py --all

Isi ZIP: berkas alat, README.md, `samples/`, `tests/`, plus `LISENSI.txt` dan `CARA-PAKAI.txt`
yang dibuat dari README. Hasil ditulis ke `dist/<slug>-<versi>.zip` dan sidik jarinya ke
`dist/SHA256SUMS`. Produk yang tesnya gagal tidak dibungkus.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRODUCTS = Path("products")
DIST = Path("dist")
VERSION_PATTERN = re.compile(r"^VERSION\s*=\s*\"([^\"]+)\"", re.MULTILINE)
SKIP_DIRS = {"__pycache__", ".pytest_cache"}

LICENSE = """LISENSI PEMAKAIAN

Produk ini boleh dipakai untuk keperluan pribadi dan komersial oleh pembeli.
Dilarang menjual ulang, menyebarkan ulang sebagai produk sendiri, atau mengemasnya
menjadi layanan berbayar tanpa izin tertulis dari ALIF DIGITAL STUDIO.

Perangkat lunak diberikan apa adanya, tanpa jaminan apa pun. Uji lebih dulu pada salinan data.
"""

USAGE = """CARA PAKAI

1. Pastikan Python 3.8+ terpasang (cek: python3 --version).
2. Buka folder hasil ekstrak ZIP.
3. Ikuti contoh perintah di README.md.
4. Jalankan tes bila ingin memastikan alat berjalan di komputer Anda:
   python3 -m unittest discover -s tests

Masalah atau permintaan penyesuaian: hubungi penjual lewat pesan order Fiverr.
"""

OK = 0
PROBLEMS = 1
CONFIG_ERROR = 2


def product_version(directory: Path) -> str:
    for tool in sorted(directory.glob("*.py")):
        match = VERSION_PATTERN.search(tool.read_text(encoding="utf-8"))
        if match:
            return match.group(1)
    return "0.0.0"


def run_tests(directory: Path) -> tuple[bool, str]:
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
        cwd=directory,
        capture_output=True,
        text=True,
    )
    tail = (result.stdout + result.stderr).strip().splitlines()
    return result.returncode == 0, tail[-1] if tail else ""


def collect_files(directory: Path) -> list[Path]:
    files = []
    for path in sorted(directory.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        files.append(path)
    return files


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build(root: Path, slug: str, check_tests: bool = True) -> Path:
    directory = root / PRODUCTS / slug
    if not directory.is_dir():
        raise ValueError(f"produk '{slug}' tidak ada di {PRODUCTS}/")
    if not (directory / "README.md").exists():
        raise ValueError(f"produk '{slug}' belum punya README.md")
    if check_tests:
        passed, tail = run_tests(directory)
        if not passed:
            raise ValueError(f"tes produk '{slug}' gagal: {tail}")

    version = product_version(directory)
    dist = root / DIST
    dist.mkdir(parents=True, exist_ok=True)
    target = dist / f"{slug}-{version}.zip"
    prefix = f"{slug}-{version}"

    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in collect_files(directory):
            archive.write(path, f"{prefix}/{path.relative_to(directory).as_posix()}")
        archive.writestr(f"{prefix}/LISENSI.txt", LICENSE)
        archive.writestr(f"{prefix}/CARA-PAKAI.txt", USAGE)

    sums = dist / "SHA256SUMS"
    lines = []
    if sums.exists():
        lines = [line for line in sums.read_text(encoding="utf-8").splitlines() if not line.endswith(f"  {target.name}")]
    lines.append(f"{sha256(target)}  {target.name}")
    sums.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bungkus produk jadi ZIP siap kirim")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--slug", action="append", help="slug produk (bisa diulang)")
    parser.add_argument("--all", action="store_true", help="bungkus semua produk di products/")
    parser.add_argument("--skip-tests", action="store_true", help="jangan jalankan tes lebih dulu")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    if args.all:
        slugs = [path.name for path in sorted((root / PRODUCTS).iterdir()) if path.is_dir()]
    elif args.slug:
        slugs = args.slug
    else:
        print("pilih --slug <nama> atau --all", file=sys.stderr)
        return CONFIG_ERROR
    if not slugs:
        print("tidak ada produk untuk dibungkus", file=sys.stderr)
        return CONFIG_ERROR

    failed = 0
    for slug in slugs:
        try:
            target = build(root, slug, check_tests=not args.skip_tests)
        except ValueError as exc:
            print(f"GAGAL {slug}: {exc}", file=sys.stderr)
            failed += 1
            continue
        size = target.stat().st_size
        print(f"OK {slug}: {target.relative_to(root).as_posix()} ({size} bita, sha256 {sha256(target)[:16]}...)")
    return OK if failed == 0 else PROBLEMS


if __name__ == "__main__":
    sys.exit(main())
