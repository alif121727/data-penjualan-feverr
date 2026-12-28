"""Susun satu lembar publikasi dari semua Gig `ready` (dan `draft` bila diminta).

    python3 scripts/build_publish_sheet.py
    python3 scripts/build_publish_sheet.py --include-drafts

Hasil:
- `docs/fiverr/PUBLISH-SHEET.md` — urutan kerja publikasi manual di dashboard Fiverr, dikelompokkan
  per tema, lengkap dengan harga, durasi, revisi, dan tautan `listing.md` tiap Gig.
- `docs/fiverr/publish-sheet.csv` — satu baris per Gig untuk dilacak di spreadsheet.

Fiverr MCP tidak punya tool untuk membuat/menerbitkan Gig, jadi lembar ini yang dipakai pemilik
saat menempel isi Gig di dashboard.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GIGS = Path("gigs")
OUT_DOC = Path("docs") / "fiverr" / "PUBLISH-SHEET.md"
OUT_CSV = Path("docs") / "fiverr" / "publish-sheet.csv"

THEMES = [
    ("Desain", ("Graphics & Design",)),
    ("Video & Animasi", ("Video & Animation",)),
    ("Musik & Audio", ("Music & Audio",)),
    ("Bisnis", ("Business",)),
    ("Programming & Teknologi", ("Programming & Tech",)),
    ("Lainnya", ()),
]

COLUMNS = [
    "tema",
    "slug",
    "status",
    "judul",
    "kategori",
    "tag",
    "basic_usd",
    "standard_usd",
    "premium_usd",
    "delivery_hari",
    "cover",
    "listing",
]


def theme_of(category: str) -> str:
    for name, prefixes in THEMES:
        if any(category.startswith(prefix) for prefix in prefixes):
            return name
    return "Lainnya"


def load_gigs(root: Path, include_drafts: bool) -> list[dict]:
    folders = ["approved"] + (["drafts"] if include_drafts else [])
    gigs = []
    for folder in folders:
        for gig_file in sorted((root / GIGS / folder).glob("*/gig.json")):
            gig = json.loads(gig_file.read_text(encoding="utf-8"))
            directory = gig_file.parent
            gig["_dir"] = directory
            gig["_folder"] = folder
            gigs.append(gig)
    return gigs


def price(gig: dict, tier: str) -> str:
    package = gig.get("packages", {}).get(tier)
    return f"${package['price_usd']}" if package else "-"


def delivery(gig: dict) -> str:
    days = [str(package.get("delivery_days", "-")) for package in gig.get("packages", {}).values()]
    return "/".join(days) if days else "-"


def rows(gigs: list[dict], root: Path) -> list[dict]:
    result = []
    for gig in gigs:
        assets = gig["_dir"] / "assets"
        cover = assets / "gig-cover-1280x769.png"
        result.append(
            {
                "tema": theme_of(gig.get("category", "")),
                "slug": gig["slug"],
                "status": gig.get("status", ""),
                "judul": gig.get("title", ""),
                "kategori": gig.get("category", ""),
                "tag": ", ".join(gig.get("tags", [])),
                "basic_usd": price(gig, "basic"),
                "standard_usd": price(gig, "standard"),
                "premium_usd": price(gig, "premium"),
                "delivery_hari": delivery(gig),
                "cover": cover.relative_to(root).as_posix() if cover.exists() else "belum ada",
                "listing": (gig["_dir"] / "listing.md").relative_to(root).as_posix(),
            }
        )
    order = {name: index for index, (name, _) in enumerate(THEMES)}
    result.sort(key=lambda row: (order.get(row["tema"], 99), row["judul"]))
    return result


def render(rows_in: list[dict], total_ready: int) -> str:
    themes = {}
    for row in rows_in:
        themes.setdefault(row["tema"], []).append(row)

    lines = [
        "# Lembar Publikasi Gig Fiverr",
        "",
        "Dibuat otomatis oleh `scripts/build_publish_sheet.py` dari `gigs/*/*/gig.json`.",
        "Fiverr MCP tidak punya tool untuk membuat atau menerbitkan Gig, jadi halaman ini adalah",
        "urutan kerja manual di dashboard Fiverr: buka Gig, tempel blok dari `listing.md`, unggah",
        "gambar dari folder `assets/`, lalu terbitkan.",
        "",
        f"Gig siap tayang: **{total_ready}**. Total baris di lembar ini: **{len(rows_in)}**.",
        "",
        "## Ringkasan harga",
        "",
        "| Tema | Gig | Basic | Standard | Premium |",
        "| --- | --- | --- | --- | --- |",
    ]
    for name, _ in THEMES:
        items = themes.get(name, [])
        if not items:
            continue
        lines.append(f"| {name} | {len(items)} | {items[0]['basic_usd']} | {items[0]['standard_usd']} | {items[0]['premium_usd']} |")

    for name, _ in THEMES:
        items = themes.get(name, [])
        if not items:
            continue
        lines += ["", f"## {name}", "", "| Gig | Status | Basic | Standard | Premium | Hari | Listing |", "| --- | --- | --- | --- | --- | --- | --- |"]
        for row in items:
            lines.append(
                f"| {row['judul']} | {row['status']} | {row['basic_usd']} | {row['standard_usd']} | "
                f"{row['premium_usd']} | {row['delivery_hari']} | [`listing.md`](../../{row['listing']}) |"
            )
        lines += ["", "### Langkah publikasi", ""]
        for index, row in enumerate(items, start=1):
            lines += [
                f"{index}. **{row['judul']}** (`{row['slug']}`)",
                f"   - Kategori: `{row['kategori']}`; tag: {row['tag']}.",
                f"   - Harga: {row['basic_usd']} / {row['standard_usd']} / {row['premium_usd']} "
                f"(Basic / Standard / Premium), pengiriman {row['delivery_hari']} hari.",
                f"   - Gambar: `{row['cover']}` dan thumbnail `gig-thumb-550x370.png` di folder yang sama.",
                f"   - Teks siap tempel: [`listing.md`](../../{row['listing']}).",
            ]
        lines.append("")

    lines += [
        "## Catatan",
        "",
        "- Harga mengikuti riset pasar Fiverr 26 Des 2026 (median harga awal per kata kunci tercatat di",
        "  `brief.md` masing-masing Gig). Ubah bila pemilik ingin strategi harga lain; itu keputusan pemilik.",
        "- Publikasi, perubahan harga, dan pengaturan akun tetap manual di dashboard Fiverr.",
        "- Setelah tayang, ubah status Gig di repo menjadi `live` agar laporan tidak menghitungnya sebagai",
        "  siap-tayang.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Susun lembar publikasi Gig Fiverr")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--include-drafts", action="store_true", help="ikutkan Gig yang masih draft")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    gigs = load_gigs(root, args.include_drafts)
    if not gigs:
        print("tidak ada Gig untuk disusun", file=sys.stderr)
        return 2

    data = rows(gigs, root)
    total_ready = sum(1 for gig in gigs if gig.get("status") == "ready")

    doc = root / OUT_DOC
    doc.parent.mkdir(parents=True, exist_ok=True)
    doc.write_text(render(data, total_ready), encoding="utf-8")

    with (root / OUT_CSV).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(data)

    print(f"lembar: {doc.relative_to(root).as_posix()} ({len(data)} Gig, {total_ready} siap tayang)")
    print(f"csv: {OUT_CSV.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
