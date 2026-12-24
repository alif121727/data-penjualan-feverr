"""Scaffold Gig baru dari template brief + gig, langsung di gigs/drafts/<slug>/.

    python3 scripts/new_product.py --slug generator-slip-gaji --title "Generator Slip Gaji Otomatis"
    python3 scripts/new_product.py --slug audit-stok --title "Audit Stok" --brief inbox/audit-stok.md
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gig_paths import STATUS_FOLDER, upsert_index  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SLUG_SAFE = set("abcdefghijklmnopqrstuvwxyz0123456789-")


def scaffold_product(root: Path, slug: str, title: str, brief_text: str | None = None, status: str = "draft") -> dict:
    if not slug or any(char not in SLUG_SAFE for char in slug) or slug.startswith("-") or slug.endswith("-"):
        raise ValueError("slug hanya boleh huruf kecil, angka, dan tanda hubung di tengah")
    product_dir = root / STATUS_FOLDER.get(status, "gigs/drafts") / slug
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

    upsert_index(slug, status, title, root)

    return {"product_dir": str(product_dir), "brief": str(product_dir / "brief.md"), "gig": str(product_dir / "gig.json")}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Buat kerangka produk Fiverr baru")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--slug", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--brief", default=None, help="File brief yang sudah ditulis (mis. inbox/foo.md)")
    parser.add_argument("--status", default="draft", choices=["draft", "ready"], help="Folder tujuan: draft atau ready")
    args = parser.parse_args(argv)

    root = Path(args.root)
    brief_text = None
    if args.brief:
        brief_path = Path(args.brief)
        if not brief_path.is_absolute():
            brief_path = root / brief_path
        brief_text = brief_path.read_text(encoding="utf-8")

    try:
        paths = scaffold_product(root, args.slug, args.title, brief_text, args.status)
    except ValueError as exc:
        print(f"gagal: {exc}", file=sys.stderr)
        return 1

    print(f"dibuat: {paths['product_dir']}")
    print(f"langkah berikut: isi {paths['brief']} lalu {paths['gig']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
