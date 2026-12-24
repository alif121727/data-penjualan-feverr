#!/usr/bin/env python3
"""Perapi Nama File Massal — ganti nama banyak berkas dengan pratinjau dan bisa dibatalkan.

    python3 rapi_nama.py folder/                                  # pratinjau saja
    python3 rapi_nama.py folder/ --prefix nota --start 1 --digits 3 --apply
    python3 rapi_nama.py folder/ --find "IMG-" --replace "foto-" --apply
    python3 rapi_nama.py folder/ --undo manifest.json             # kembalikan nama lama

Cara kerja:
- tanpa `--apply` tidak ada berkas yang berubah;
- setiap eksekusi menulis manifest `rapi-nama-<waktu>.json` berisi pasangan nama lama -> baru;
- `--undo` memakai manifest itu untuk mengembalikan nama semula;
- bentrokan nama (target sudah ada atau dua berkas menuju nama sama) membatalkan seluruh operasi.

Tanpa dependensi pihak ketiga: cukup Python 3.8+.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

VERSION = "1.0.0"


def collect(folder: Path, pattern: str, recursive: bool) -> list[Path]:
    iterator = folder.rglob(pattern) if recursive else folder.glob(pattern)
    files = [path for path in iterator if path.is_file()]
    return sorted(files, key=lambda path: path.name.lower())


def rename_target(path: Path, index: int, args: argparse.Namespace) -> str:
    stem = path.stem
    if args.find:
        stem = stem.replace(args.find, args.replace or "")
    suffix_text = path.suffix
    parts: list[str] = []
    if args.prefix:
        parts.append(args.prefix)
    parts.append(stem)
    if args.number:
        parts.append(str(args.start + index).zfill(args.digits))
    if args.postfix:
        parts.append(args.postfix)
    new_stem = args.separator.join(part for part in parts if part)
    return f"{new_stem}{suffix_text}"


def plan(files: list[Path], args: argparse.Namespace) -> list[tuple[Path, Path]]:
    pairs = []
    for index, path in enumerate(files):
        target = path.with_name(rename_target(path, index, args))
        pairs.append((path, target))
    return pairs


def plan_problems(pairs: list[tuple[Path, Path]], existing: set[Path]) -> list[str]:
    problems = []
    targets: dict[Path, Path] = {}
    for source, target in pairs:
        if source.name == target.name and source.parent == target.parent:
            continue
        if target in existing and target != source:
            problems.append(f"target sudah ada: {target.name}")
        if target in targets and targets[target] != source:
            problems.append(f"dua berkas menuju nama sama: {target.name}")
        targets[target] = source
    return problems


def default_manifest_path(folder: Path) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return folder / f"rapi-nama-{stamp}.json"


def manifest_payload(folder: Path, pairs: list[tuple[Path, Path]]) -> dict:
    return {
        "versi": VERSION,
        "folder": str(folder),
        "waktu": datetime.now().isoformat(timespec="seconds"),
        "berkas": [
            {"dari": source.name, "menjadi": target.name}
            for source, target in pairs
            if source.name != target.name or source.parent != target.parent
        ],
    }


def apply_pairs(pairs: list[tuple[Path, Path]]) -> int:
    changed = 0
    for source, target in pairs:
        if source.name == target.name and source.parent == target.parent:
            continue
        source.rename(target)
        changed += 1
    return changed


def undo(manifest: Path) -> int:
    payload = json.loads(manifest.read_text(encoding="utf-8"))
    folder = manifest.parent
    changed = 0
    for item in payload.get("berkas", []):
        current = folder / item["menjadi"]
        original = folder / item["dari"]
        if not current.exists():
            print(f"lewat: {item['menjadi']} tidak ditemukan", file=sys.stderr)
            continue
        if original.exists():
            print(f"lewat: {item['dari']} sudah ada", file=sys.stderr)
            continue
        current.rename(original)
        changed += 1
    return changed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Ganti nama banyak berkas dengan pratinjau dan undo")
    parser.add_argument("folder", type=Path, help="folder berisi berkas")
    parser.add_argument("--pattern", default="*", help="pola berkas, misal '*.jpg' (default: semua)")
    parser.add_argument("--recursive", action="store_true", help="ikut subfolder")
    parser.add_argument("--prefix", default="", help="teks di awal nama")
    parser.add_argument("--postfix", default="", help="teks sebelum ekstensi")
    parser.add_argument("--number", action="store_true", help="tambah nomor urut")
    parser.add_argument("--start", type=int, default=1, help="nomor awal (default 1)")
    parser.add_argument("--digits", type=int, default=3, help="jumlah digit nomor (default 3)")
    parser.add_argument("--find", default="", help="teks yang dicari pada nama")
    parser.add_argument("--replace", default="", help="pengganti teks")
    parser.add_argument("--separator", default="-", help="pemisah antar bagian (default '-')")
    parser.add_argument("--apply", action="store_true", help="jalankan perubahan (default: pratinjau)")
    parser.add_argument("--manifest", type=Path, help="lokasi manifest (default: di dalam folder)")
    parser.add_argument("--undo", type=Path, help="kembalikan nama dari manifest")
    parser.add_argument("--version", action="version", version=f"rapi-nama-file {VERSION}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.undo:
        changed = undo(args.undo)
        print(f"di kembalikan: {changed} berkas")
        return 0

    if not args.folder.is_dir():
        print(f"folder tidak ditemukan: {args.folder}", file=sys.stderr)
        return 2
    if not any([args.prefix, args.postfix, args.number, args.find]):
        print("tidak ada aturan: pakai --prefix/--postfix/--number/--find", file=sys.stderr)
        return 2
    if args.digits < 1:
        print("--digits minimal 1", file=sys.stderr)
        return 2

    files = collect(args.folder, args.pattern, args.recursive)
    if not files:
        print("tidak ada berkas yang cocok", file=sys.stderr)
        return 1

    pairs = plan(files, args)
    existing = {path for path in args.folder.rglob("*") if path.is_file()}
    problems = plan_problems(pairs, existing)
    if problems:
        for problem in problems:
            print(f"BATAL: {problem}", file=sys.stderr)
        return 1

    for source, target in pairs:
        if source.name == target.name:
            continue
        print(f"{source.name} -> {target.name}")

    if not args.apply:
        print(f"pratinjau {len(files)} berkas; tambahkan --apply untuk menjalankan")
        return 0

    manifest_path = args.manifest or default_manifest_path(args.folder)
    changed = apply_pairs(pairs)
    manifest_path.write_text(
        json.dumps(manifest_payload(args.folder, pairs), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"selesai: {changed} berkas diganti nama")
    print(f"manifest: {manifest_path} (undo: --undo {manifest_path.name})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
