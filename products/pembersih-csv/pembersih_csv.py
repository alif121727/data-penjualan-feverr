#!/usr/bin/env python3
"""Pembersih Data CSV — rapikan ekspor CSV tanpa merusak berkas asli.

    python3 pembersih_csv.py data.csv                      # pratinjau (tidak menulis apa pun)
    python3 pembersih_csv.py data.csv --out bersih.csv      # tulis hasil ke berkas baru
    python3 pembersih_csv.py data.csv --out bersih.csv --report ringkasan.json
    python3 pembersih_csv.py data.csv --in-place            # timpa asli, simpan salinan .bak

Aturan yang dijalankan:
- baris yang seluruh selnya kosong dibuang;
- kolom yang seluruh nilainya kosong dibuang;
- spasi di awal/akhir sel dipangkas;
- header dirapikan menjadi snake_case unik (opsional via --keep-headers);
- berkas masukan tidak pernah ditimpa tanpa --in-place, dan --in-place selalu
  membuat salinan `<nama>.bak` lebih dulu.

Tanpa dependensi pihak ketiga: cukup Python 3.8+.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

VERSION = "1.0.0"
NON_ALNUM = re.compile(r"[^0-9a-zA-Z]+")


def read_rows(path: Path) -> tuple[list[list[str]], str]:
    """Baca CSV, deteksi pemisah, buang BOM. Kembalikan (baris, pemisah)."""
    raw = path.read_text(encoding="utf-8-sig")
    if not raw.strip():
        return [], ","
    try:
        dialect = csv.Sniffer().sniff(raw[:4096], delimiters=",;\t|")
        delimiter = dialect.delimiter
    except csv.Error:
        delimiter = ","
    rows = list(csv.reader(raw.splitlines(), delimiter=delimiter))
    return rows, delimiter


def snake_case(headers: list[str]) -> list[str]:
    """Ubah header menjadi snake_case unik; kolom tanpa nama menjadi `kolom_<n>`."""
    result: list[str] = []
    used: set[str] = set()
    for index, header in enumerate(headers, start=1):
        name = NON_ALNUM.sub("_", header.strip().lower()).strip("_") or f"kolom_{index}"
        candidate = name
        suffix = 2
        while candidate in used:
            candidate = f"{name}_{suffix}"
            suffix += 1
        used.add(candidate)
        result.append(candidate)
    return result


def clean(rows: list[list[str]], keep_headers: bool = False) -> tuple[list[list[str]], dict]:
    """Terapkan aturan pembersihan. Kembalikan (baris bersih, ringkasan)."""
    if not rows:
        return [], {
            "baris_masuk": 0,
            "baris_keluar": 0,
            "kolom_masuk": 0,
            "kolom_keluar": 0,
            "baris_kosong_dibuang": 0,
            "kolom_kosong_dibuang": 0,
            "header_diubah": [],
        }

    original_header = [cell.strip() for cell in rows[0]]
    body = [[cell.strip() for cell in row] for row in rows[1:]]
    width = max([len(original_header)] + [len(row) for row in body])
    original_header += [""] * (width - len(original_header))
    body = [row + [""] * (width - len(row)) for row in body]

    non_empty_rows = [row for row in body if any(cell for cell in row)]
    dropped_rows = len(body) - len(non_empty_rows)

    keep_columns = [index for index in range(width) if any(row[index] for row in non_empty_rows)]
    dropped_columns = width - len(keep_columns)

    kept_headers = [original_header[index] for index in keep_columns]
    new_header = kept_headers if keep_headers else snake_case(kept_headers)
    header_changes = [
        {"dari": old or f"kolom_{position + 1}", "menjadi": new}
        for position, (old, new) in enumerate(zip(kept_headers, new_header))
        if old != new
    ]
    cleaned_body = [[row[index] for index in keep_columns] for row in non_empty_rows]

    summary = {
        "baris_masuk": len(body),
        "baris_keluar": len(cleaned_body),
        "kolom_masuk": width,
        "kolom_keluar": len(keep_columns),
        "baris_kosong_dibuang": dropped_rows,
        "kolom_kosong_dibuang": dropped_columns,
        "header_diubah": header_changes,
    }
    return [new_header] + cleaned_body, summary


def write_csv(path: Path, rows: list[list[str]], delimiter: str = ",") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter=delimiter)
        writer.writerows(rows)


def preview(rows: list[list[str]], limit: int = 10) -> str:
    lines = [" | ".join(row) for row in rows[: limit + 1]]
    if len(rows) > limit + 1:
        lines.append(f"... {len(rows) - limit - 1} baris lagi")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Rapikan berkas CSV tanpa merusak aslinya")
    parser.add_argument("input", type=Path, help="berkas CSV masukan")
    parser.add_argument("--out", type=Path, help="berkas hasil (default: pratinjau saja)")
    parser.add_argument("--in-place", action="store_true", help="timpa masukan, simpan salinan .bak")
    parser.add_argument("--keep-headers", action="store_true", help="jangan ubah header")
    parser.add_argument("--report", type=Path, help="tulis ringkasan perubahan sebagai JSON")
    parser.add_argument("--limit", type=int, default=10, help="jumlah baris pratinjau")
    parser.add_argument("--version", action="version", version=f"pembersih-csv {VERSION}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.input.exists():
        print(f"berkas tidak ditemukan: {args.input}", file=sys.stderr)
        return 2
    if args.out and args.in_place:
        print("pilih salah satu: --out atau --in-place", file=sys.stderr)
        return 2

    rows, delimiter = read_rows(args.input)
    cleaned, summary = clean(rows, keep_headers=args.keep_headers)

    print(f"pemisah terdeteksi: {delimiter!r}")
    print(preview(cleaned, args.limit))
    print(
        f"baris: {summary['baris_masuk']} -> {summary['baris_keluar']} "
        f"(buang {summary['baris_kosong_dibuang']}) | "
        f"kolom: {summary['kolom_masuk']} -> {summary['kolom_keluar']} "
        f"(buang {summary['kolom_kosong_dibuang']})"
    )

    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"ringkasan: {args.report}")

    if args.in_place:
        backup = args.input.with_suffix(args.input.suffix + ".bak")
        backup.write_bytes(args.input.read_bytes())
        write_csv(args.input, cleaned, delimiter)
        print(f"ditulis di tempat: {args.input} (salinan: {backup})")
    elif args.out:
        write_csv(args.out, cleaned, delimiter)
        print(f"hasil: {args.out}")
    else:
        print("pratinjau saja; tambahkan --out untuk menulis berkas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
