"""Scaffold produk baru dari template brief + gig.

    python3 scripts/new_product.py --slug generator-slip-gaji --title "Generator Slip Gaji Otomatis"
    python3 scripts/new_product.py --slug audit-stok --title "Audit Stok" --brief inbox/audit-stok.md
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG_SAFE = set("abcdefghijklmnopqrstuvwxyz0123456789-")


def load_index(root: Path) -> dict:
    path = root / "products" / "index.json"
    if not path.exists():
        return {"products": []}
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    data.setdefault("products", [])
    return data


def save_index(root: Path, index: dict) -> None:
    path = root / "products" / "index.json"
    path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def scaffold_product(root: Path, slug: str, title: str, brief_text: str | None = None) -> dict:
    if not slug or any(char not in SLUG_SAFE for char in slug) or slug.startswith("-") or slug.endswith("-"):
        raise ValueError("slug hanya boleh huruf kecil, angka, dan tanda hubung di tengah")
    product_dir = root / "products" / slug
    if (product_dir / "gig.json").exists():
        raise ValueError(f"produk '{slug}' sudah ada")

    (product_dir / "assets").mkdir(parents=True, exist_ok=True)

    template_brief = (root / "templates" / "brief.md").read_text(encoding="utf-8")
    if brief_text:
        brief = brief_text
    else:
        brief = template_brief.replace("<judul produk>", title).replace("`<slug>`", f"`{slug}`")
    (product_dir / "brief.md").write_text(brief, encoding="utf-8")

    gig = json.loads((root / "templates" / "gig.json").read_text(encoding="utf-8"))
    gig["slug"] = slug
    gig["title"] = title[:80]
    gig["metadata"]["created_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    (product_dir / "gig.json").write_text(json.dumps(gig, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    index = load_index(root)
    if not any(item.get("slug") == slug for item in index["products"]):
        index["products"].append(
            {"slug": slug, "title": title, "status": "draft", "added_at": datetime.now(timezone.utc).date().isoformat()}
        )
    index["products"].sort(key=lambda item: item.get("slug", ""))
    save_index(root, index)

    return {"product_dir": str(product_dir), "brief": str(product_dir / "brief.md"), "gig": str(product_dir / "gig.json")}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Buat kerangka produk Fiverr baru")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--slug", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--brief", default=None, help="File brief yang sudah ditulis (mis. inbox/foo.md)")
    args = parser.parse_args(argv)

    root = Path(args.root)
    brief_text = None
    if args.brief:
        brief_path = Path(args.brief)
        if not brief_path.is_absolute():
            brief_path = root / brief_path
        brief_text = brief_path.read_text(encoding="utf-8")

    try:
        paths = scaffold_product(root, args.slug, args.title, brief_text)
    except ValueError as exc:
        print(f"gagal: {exc}", file=sys.stderr)
        return 1

    print(f"dibuat: {paths['product_dir']}")
    print("langkah berikut: isi products/%s/brief.md lalu gig.json" % args.slug)
    return 0


if __name__ == "__main__":
    sys.exit(main())
