"""Lokasi Gig di workspace: gigs/{drafts,approved,published}/<slug>/gig.json."""

from __future__ import annotations

import json
from datetime import date, timezone, datetime
from pathlib import Path

GIG_ROOTS = ("gigs/drafts", "gigs/approved", "gigs/published")
STATUS_FOLDER = {"draft": "gigs/drafts", "ready": "gigs/approved", "live": "gigs/published"}
ROOT = Path(__file__).resolve().parent.parent


def iter_gig_files(root: Path | None = None) -> list[tuple[Path, str]]:
    """Kembalikan (folder_produk, nama_folder_gig) untuk semua gig.json yang ada."""
    root = Path(root or ROOT)
    found: list[tuple[Path, str]] = []
    for gig_root in GIG_ROOTS:
        base = root / gig_root
        if not base.is_dir():
            continue
        for gig_path in sorted(base.glob("*/gig.json")):
            found.append((gig_path.parent, gig_root))
    return found


def load_gig(path: Path) -> dict:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def save_gig(path: Path, gig: dict) -> None:
    path.write_text(json.dumps(gig, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_index(root: Path | None = None) -> dict:
    path = Path(root or ROOT) / "gigs" / "index.json"
    if not path.exists():
        return {"gigs": []}
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    data.setdefault("gigs", [])
    return data


def save_index(index: dict, root: Path | None = None) -> None:
    path = Path(root or ROOT) / "gigs" / "index.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    index["gigs"].sort(key=lambda item: item.get("slug", ""))
    path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def upsert_index(slug: str, status: str, title: str, root: Path | None = None) -> None:
    index = load_index(root)
    for item in index["gigs"]:
        if item.get("slug") == slug:
            item["status"] = status
            item["title"] = title
            break
    else:
        index["gigs"].append(
            {
                "slug": slug,
                "title": title,
                "status": status,
                "added_at": datetime.now(timezone.utc).date().isoformat(),
            }
        )
    save_index(index, root)
