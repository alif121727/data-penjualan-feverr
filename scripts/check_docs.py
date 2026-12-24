"""Periksa konsistensi angka katalog Gig di dokumen terhadap data Gig.

Blok yang diperiksa ditandai penanda HTML di dalam markdown:

    <!-- BEGIN:GIG-SUMMARY (auto) -->
    ...
    <!-- END:GIG-SUMMARY -->

    <!-- BEGIN:GIG-TABLE (auto) -->
    ...
    <!-- END:GIG-TABLE -->

Setiap blok wajib memiliki **tepat satu** pasangan penanda; blok ganda atau urutan terbalik
dianggap rusak (BROKEN), bukan lolos.

    python3 scripts/check_docs.py            # exit 1 kalau dokumen tidak sinkron
    python3 scripts/check_docs.py --fix      # tulis ulang blok dari data
    python3 scripts/check_docs.py --root .   # untuk pengujian

Sumber kebenaran: berkas `gigs/{drafts,approved,published}/<slug>/gig.json`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gig_paths import iter_gig_files  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SUMMARY_BEGIN = "<!-- BEGIN:GIG-SUMMARY (auto) -->"
SUMMARY_END = "<!-- END:GIG-SUMMARY -->"
TABLE_BEGIN = "<!-- BEGIN:GIG-TABLE (auto) -->"
TABLE_END = "<!-- END:GIG-TABLE -->"

OK = 0
MISMATCH = 1
BROKEN = 2


def collect_gigs(root: Path) -> list[dict]:
    rows = []
    for gig_dir, _ in iter_gig_files(root):
        gig = json.loads((gig_dir / "gig.json").read_text(encoding="utf-8"))
        packages = gig.get("packages") or {}
        source = str((gig.get("metadata") or {}).get("source") or "")
        if source.startswith("gumroad:"):
            origin = "Gumroad"
        elif "portfolio" in source:
            origin = "portofolio"
        else:
            origin = "-"
        rows.append(
            {
                "slug": gig["slug"],
                "status": gig["status"],
                "basic": packages.get("basic", {}).get("price_usd", "-"),
                "standard": packages.get("standard", {}).get("price_usd", "-"),
                "premium": packages.get("premium", {}).get("price_usd", "-"),
                "origin": origin,
            }
        )
    rows.sort(key=lambda row: (row["status"] != "ready", -int(row["basic"]), row["slug"]))
    return rows


def summary_block(rows: list[dict]) -> str:
    ready = sum(1 for row in rows if row["status"] == "ready")
    draft = sum(1 for row in rows if row["status"] == "draft")
    return f"Total: **{len(rows)} Gig** ({ready} ready, {draft} draft)."


def table_block(rows: list[dict]) -> str:
    lines = ["| Gig | Status | Basic | Standard | Premium | Asal |", "| --- | --- | --- | --- | --- | --- |"]
    lines += [
        f"| `{row['slug']}` | {row['status']} | ${row['basic']} | ${row['standard']} | ${row['premium']} | {row['origin']} |"
        for row in rows
    ]
    return "\n".join(lines)


def extract_block(text: str, begin: str, end: str) -> str | None:
    start = text.find(begin)
    if start == -1:
        return None
    start += len(begin)
    stop = text.find(end, start)
    if stop == -1:
        return None
    return text[start:stop].strip("\n")


def marker_pair_problem(text: str, begin: str, end: str) -> str | None:
    """Kembalikan alasan bila pasangan penanda tidak tepat satu dan berurutan benar."""
    begins = text.count(begin)
    ends = text.count(end)
    if begins == 0 or ends == 0:
        return f"penanda {begin} ... {end} tidak ditemukan"
    if begins != 1 or ends != 1:
        return f"penanda {begin} ... {end} harus tepat satu pasang (ditemukan {begins} begin, {ends} end)"
    if text.index(end) < text.index(begin):
        return f"urutan penanda salah: {end} muncul sebelum {begin}"
    return None


def replace_block(text: str, begin: str, end: str, new_body: str) -> str:
    start = text.find(begin)
    stop = text.find(end, start)
    return f"{text[: start + len(begin)]}\n{new_body}\n{text[stop:]}"


def check_file(path: Path, blocks: dict[str, str]) -> tuple[list[str], int]:
    """Kembalikan (keluhan, jumlah blok yang diganti untuk --fix)."""
    problems: list[str] = []
    if not path.exists():
        return [f"{path}: berkas tidak ada"], 0
    text = path.read_text(encoding="utf-8")
    updated = text
    for (begin, end), expected in blocks.items():
        flaw = marker_pair_problem(text, begin, end)
        if flaw is not None:
            problems.append(f"{path.name}: {flaw}")
            continue
        current = extract_block(text, begin, end)
        if current != expected:
            problems.append(f"{path.name}: isi blok {begin} tidak sinkron dengan data Gig")
            updated = replace_block(updated, begin, end, expected)
    if updated != text:
        path.write_text(updated, encoding="utf-8")
    return problems, int(updated != text)


TARGETS = (
    ("GIG-CATALOG.md", ("summary", "table")),
    ("README.md", ("summary",)),
)


def run(root: Path, fix: bool = False) -> tuple[int, list[str]]:
    rows = collect_gigs(root)
    summary = summary_block(rows)
    table = table_block(rows)
    builders = {"summary": (SUMMARY_BEGIN, SUMMARY_END, summary), "table": (TABLE_BEGIN, TABLE_END, table)}

    problems: list[str] = []
    broken = False
    for filename, wanted in TARGETS:
        path = root / filename
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        if not text:
            broken = True
            problems.append(f"{filename}: berkas tidak ada")
            continue
        blocks = {}
        for key in wanted:
            begin, end, expected = builders[key]
            flaw = marker_pair_problem(text, begin, end)
            if flaw is not None:
                broken = True
                problems.append(f"{filename}: {flaw}")
                continue
            blocks[(begin, end)] = expected
        if not blocks:
            continue
        if fix:
            updated = text
            for (begin, end), expected in blocks.items():
                if extract_block(text, begin, end) != expected:
                    updated = replace_block(updated, begin, end, expected)
            if updated != text:
                path.write_text(updated, encoding="utf-8")
        else:
            for (begin, end), expected in blocks.items():
                if extract_block(text, begin, end) != expected:
                    problems.append(f"{filename}: blok {begin} tidak sinkron (jalankan --fix)")

    if broken:
        return BROKEN, problems
    return (MISMATCH if problems else OK), problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Periksa konsistensi angka katalog Gig di dokumen")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--fix", action="store_true", help="tulis ulang blok dokumen dari data")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    code, problems = run(Path(args.root), fix=args.fix)
    for problem in problems:
        print(("PERBAIKAN " if args.fix else "TIDAK SINKRON ") + problem)
    if not args.quiet:
        if code == OK:
            rows = collect_gigs(Path(args.root))
            print(f"dokumen sinkron: {len(rows)} Gig ({summary_block(rows)})")
        elif args.fix and code != BROKEN:
            print("dokumen diperbarui dari data Gig")
    return code


if __name__ == "__main__":
    sys.exit(main())
