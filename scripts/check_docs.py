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

Selain blok angka, skrip ini memeriksa **tautan lokal** di semua berkas markdown: setiap tautan
relatif harus menunjuk berkas/direktori yang ada. Tautan eksternal (http, mailto) tidak diperiksa
dan tidak diklaim valid — pemeriksaan berjalan tanpa jaringan.

Bentuk tautan yang didukung: `[teks](path)`, `![gambar](path)`, `[teks](<path dengan spasi.md>)`,
`[teks](path(1).md)`, `[teks](path "judul")`, `[teks](path#jangkar)`, dan referensi
`[teks][ref]` dengan definisi `[ref]: path`. Isi blok kode berpagar dan kode inline diabaikan.
Referensi singkat `[teks]` dan tautan HTML `<a href>` **tidak** diperiksa.

    python3 scripts/check_docs.py            # exit 1 kalau dokumen tidak sinkron atau tautan mati
    python3 scripts/check_docs.py --fix      # tulis ulang blok dari data
    python3 scripts/check_docs.py --root .   # untuk pengujian

Sumber kebenaran: berkas `gigs/{drafts,approved,published}/<slug>/gig.json`.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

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
    ("STATUS.md", ("summary",)),
)

FENCE_PATTERN = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_PATTERN = re.compile(r"`[^`\n]*`")
REF_DEFINITION = re.compile(r"^\[([^\]]+)\]:\s*<?([^\s>]+)>?", re.MULTILINE)
REF_USAGE = re.compile(r"\[([^\]]*)\]\[([^\]]*)\]")
SKIP_DIRS = {".git", "__pycache__", ".openhands", "node_modules", ".mypy_cache", ".pytest_cache"}
EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "tel:", "#", "data:")


def iter_markdown_files(root: Path) -> list[Path]:
    files = []
    for path in sorted(root.rglob("*.md")):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        files.append(path)
    return files


def _inline_payloads(text: str) -> list[str]:
    """Ambil isi `(...)` pada `[teks](...)`, menghormati sudut `<...>`, kutipan judul, dan kurung di path."""
    payloads: list[str] = []
    cursor = 0
    while True:
        start = text.find("](", cursor)
        if start == -1:
            break
        index = start + 2
        depth = 1
        in_angle = False
        quote: str | None = None
        while index < len(text):
            char = text[index]
            if quote:
                if char == quote:
                    quote = None
            elif in_angle:
                if char == ">":
                    in_angle = False
            elif char == "<":
                in_angle = True
            elif char in {'"', "'"}:
                quote = char
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth == 0:
                    break
            index += 1
        if depth != 0:
            break
        payloads.append(text[start + 2 : index])
        cursor = index + 1
    return payloads


def _clean_payload(raw: str) -> str:
    """Buang pembungkus sudut dan judul opsional, lalu buang fragmen jangkar."""
    value = raw.strip()
    if value.startswith("<"):
        closing = value.find(">")
        if closing != -1:
            value = value[1:closing]
    else:
        depth = 0
        for position, char in enumerate(value):
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
            elif char.isspace() and depth == 0:
                value = value[:position]
                break
    return value.split("#", 1)[0].strip()


def local_link_targets(text: str) -> list[str]:
    """Tautan relatif yang didukung: inline `[x](path)`, `![x](path)`, dan referensi `[x][ref]`.

    Bentuk yang tidak diperiksa: referensi singkat `[x]` (ambigu dengan teks biasa), HTML `<a href>`,
    dan tautan eksternal. Tautan dibaca dari definisi `[ref]: path` di berkas yang sama.
    """
    stripped = INLINE_CODE_PATTERN.sub("", FENCE_PATTERN.sub("", text))
    raw_targets = [_clean_payload(payload) for payload in _inline_payloads(stripped)]
    definitions = {name.lower(): target for name, target in REF_DEFINITION.findall(stripped)}
    for label, reference in REF_USAGE.findall(stripped):
        key = (reference or label).lower()
        if key in definitions:
            raw_targets.append(_clean_payload(definitions[key]))
    targets = []
    for target in raw_targets:
        if not target or target.startswith(EXTERNAL_PREFIXES):
            continue
        targets.append(unquote(target))
    return targets


def check_links(root: Path) -> list[str]:
    problems = []
    resolved_root = root.resolve()
    for path in iter_markdown_files(root):
        for target in local_link_targets(path.read_text(encoding="utf-8")):
            resolved = (path.parent / target).resolve()
            try:
                resolved.relative_to(resolved_root)
            except ValueError:
                problems.append(
                    f"{path.relative_to(root).as_posix()}: tautan keluar dari repo ke '{target}'"
                )
                continue
            if not resolved.exists():
                problems.append(f"{path.relative_to(root).as_posix()}: tautan mati ke '{target}'")
    return problems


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

    problems.extend(check_links(root))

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
            links = sum(len(local_link_targets(p.read_text(encoding="utf-8"))) for p in iter_markdown_files(Path(args.root)))
            print(f"dokumen sinkron: {len(rows)} Gig ({summary_block(rows)}), {links} tautan lokal valid")
        elif args.fix and code != BROKEN:
            print("dokumen diperbarui dari data Gig")
    return code


if __name__ == "__main__":
    sys.exit(main())
