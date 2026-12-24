"""Bangun paket listing siap-tempel dari products/<slug>/gig.json.

Hasil per produk:
  products/<slug>/listing.md   ringkasan teks siap copy-paste ke editor Gig
  products/<slug>/listing.json data terstruktur untuk dipakai skrip lain

    python3 scripts/build_listing.py --slug generator-slip-gaji
    python3 scripts/build_listing.py --all
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from validate_gigs import format_table, load_config, load_json, validate_all, worst_level  # noqa: E402


def _count(value: str | None) -> int:
    return len((value or "").strip())


def build_listing_markdown(gig: dict, config: dict, issues: list[dict] | None = None) -> str:
    limits = config["limits"]
    package_order = config["package_order"]
    issues = issues or []
    level = worst_level(issues)

    lines = [f"# Paket Listing Fiverr: {gig.get('title') or gig.get('slug')}", ""]
    lines.append(f"- Status di repo: `{gig.get('status', '-')}`")
    lines.append(f"- Hasil validasi: `{level}`")
    lines.append(f"- Dibuat: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append("")
    lines.append("Tempel tiap blok ke kolom yang sesuai di halaman pembuatan Gig Fiverr.")
    lines.append("")

    title = (gig.get("title") or "").strip()
    lines += [f"## 1. Judul ({_count(title)}/{limits['title_max']} karakter)", "", "```text", title, "```", ""]

    lines += ["## 2. Kategori", "", f"`{gig.get('category', '-')}`", ""]

    tags = gig.get("tags") or []
    lines.append(f"## 3. Tag pencarian ({len(tags)}/{limits['tags_max']})")
    lines.append("")
    for tag in tags:
        lines.append(f"- `{tag}` ({_count(str(tag))}/{limits['tag_max_len']})")
    if not tags:
        lines.append("- (belum ada tag)")
    lines.append("")

    description = (gig.get("description") or "").strip()
    lines += [
        f"## 4. Deskripsi ({_count(description)}/{limits['description_max']} karakter)",
        "",
        "```text",
        description,
        "```",
        "",
    ]

    packages = gig.get("packages") or {}
    lines += ["## 5. Paket", "", "| Paket | Nama | Harga | Pengiriman | Revisi |", "| --- | --- | --- | --- | --- |"]
    for name in package_order:
        package = packages.get(name)
        if not package:
            continue
        lines.append(
            f"| {name} | {package.get('name', '-')} | ${package.get('price_usd')} | "
            f"{package.get('delivery_days')} hari | {package.get('revisions')} |"
        )
    lines.append("")
    for name in package_order:
        package = packages.get(name)
        if not package:
            continue
        lines.append(f"### {name.title()}: {package.get('name', '')}")
        lines.append("")
        lines.append(package.get("description", ""))
        if package.get("features"):
            lines.append("")
            for feature in package["features"]:
                lines.append(f"- {feature}")
        lines.append("")

    requirements = gig.get("requirements") or []
    lines += ["## 6. Requirements (ditanyakan ke pembeli)", ""]
    if requirements:
        for index, item in enumerate(requirements, start=1):
            lines.append(f"{index}. {item}")
    else:
        lines.append("- (belum ada)")
    lines.append("")

    faq = gig.get("faq") or []
    lines += ["## 7. FAQ", ""]
    if faq:
        for item in faq:
            lines.append(f"**{item.get('q', '')}**")
            lines.append("")
            lines.append(item.get("a", ""))
            lines.append("")
    else:
        lines += ["- (belum ada)", ""]

    images = gig.get("images") or {}
    image_limits = limits["image"]
    lines += [
        "## 8. Gambar",
        "",
        f"- Cover: `{images.get('cover', '-')}` ({image_limits['width']}x{image_limits['height']} px)",
        f"- Thumbnail: `{images.get('thumb', '-')}` ({image_limits['thumb_width']}x{image_limits['thumb_height']} px)",
        "",
        "## 9. Checklist publikasi (manual di dashboard Fiverr)",
        "",
        "- [ ] Buka Fiverr > Selling > Gigs > Create a new Gig",
        "- [ ] Tempel judul, kategori, tag, deskripsi, harga paket",
        "- [ ] Isi requirements dan FAQ",
        "- [ ] Unggah cover dan thumbnail",
        "- [ ] Cek pratinjau, lalu terbitkan",
        "- [ ] Setelah tayang: ubah `status` di gig.json jadi `live` dan commit",
        "",
    ]

    if issues:
        lines += ["## Catatan validasi", ""]
        for issue in issues:
            lines.append(f"- [{issue['level']}] {issue['field']}: {issue['message']}")
        lines.append("")

    return "\n".join(lines)


def build_listing_payload(gig: dict, issues: list[dict] | None = None) -> dict:
    issues = issues or []
    return {
        "slug": gig.get("slug"),
        "status": gig.get("status"),
        "title": gig.get("title"),
        "category": gig.get("category"),
        "tags": gig.get("tags") or [],
        "character_counts": {
            "title": _count(gig.get("title")),
            "description": _count(gig.get("description")),
            "tags": [_count(str(tag)) for tag in gig.get("tags") or []],
        },
        "packages": [
            {
                "tier": name,
                "name": package.get("name"),
                "price_usd": package.get("price_usd"),
                "delivery_days": package.get("delivery_days"),
                "revisions": package.get("revisions"),
            }
            for name, package in (gig.get("packages") or {}).items()
            if isinstance(package, dict)
        ],
        "images": gig.get("images") or {},
        "validation": {
            "level": worst_level(issues),
            "issues": issues,
        },
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def write_listing(root: Path, slug: str, gig: dict, issues: list[dict], config: dict) -> dict:
    product_dir = root / "products" / slug
    markdown_path = product_dir / "listing.md"
    json_path = product_dir / "listing.json"
    markdown_path.write_text(build_listing_markdown(gig, config, issues), encoding="utf-8")
    payload = build_listing_payload(gig, issues)
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"markdown": str(markdown_path), "json": str(json_path), "validation": payload["validation"]["level"]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bangun paket listing siap-tempel")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--slug", default=None)
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args(argv)

    root = Path(args.root)
    config = load_config(root / "config" / "fiverr.json")
    results = validate_all(root, config)

    if args.slug:
        if args.slug not in results:
            print(f"Produk '{args.slug}' tidak ditemukan di {root / 'products'}", file=sys.stderr)
            return 1
        targets = {args.slug: results[args.slug]}
    elif args.all or len(results) == 1:
        targets = results
    else:
        print("Pilih --slug <slug> atau --all untuk semua produk.", file=sys.stderr)
        print(format_table(results))
        return 1

    for slug, entry in targets.items():
        written = write_listing(root, slug, entry["gig"], entry["issues"], config)
        print(f"{slug}: listing.md + listing.json ditulis (validasi {written['validation']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
