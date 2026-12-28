"""Catat Gig yang sudah benar-benar tayang: pindah ke `gigs/live/`, simpan URL, perbarui indeks.

    python3 scripts/mark_gig_live.py --slug pembersih-data-csv --url https://www.fiverr.com/share/xxxx

Tanpa URL yang sah, status tidak boleh berubah menjadi `live`. Skrip ini tidak menghubungi Fiverr;
URL berasal dari halaman Gig yang dibuka pemilik, sehingga klaim tayang selalu punya bukti.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
INDEX = Path("gigs") / "index.json"
ALLOWED_HOSTS = {"www.fiverr.com", "fiverr.com"}


def validate_url(url: str) -> str:
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("URL harus diawali https://")
    if parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"URL bukan halaman Fiverr: {parsed.hostname}")
    if len(parsed.path.strip("/")) < 3:
        raise ValueError("URL terlalu pendek untuk sebuah halaman Gig")
    return url.strip()


def find_gig(root: Path, slug: str) -> Path:
    for folder in ("live", "approved", "drafts"):
        candidate = root / "gigs" / folder / slug
        if (candidate / "gig.json").exists():
            return candidate
    raise ValueError(f"Gig {slug} tidak ditemukan di gigs/")


def update_index(root: Path, slug: str, url: str, published_at: str) -> bool:
    path = root / INDEX
    if not path.exists():
        return False
    data = json.loads(path.read_text(encoding="utf-8"))
    changed = False
    for item in data.get("gigs", []):
        if item.get("slug") == slug:
            item["status"] = "live"
            item["fiverr_url"] = url
            item["published_at"] = published_at
            changed = True
    if changed:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return changed


def mark(root: Path, slug: str, url: str, force: bool = False) -> dict:
    url = validate_url(url)
    directory = find_gig(root, slug)
    gig = json.loads((directory / "gig.json").read_text(encoding="utf-8"))
    existing = gig.get("fiverr_url")
    if existing and existing != url and not force:
        raise ValueError(f"Gig sudah punya URL lain ({existing}); pakai --force bila memang berubah")

    published_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    gig["status"] = "live"
    gig["fiverr_url"] = url
    gig["published_at"] = published_at
    (directory / "gig.json").write_text(json.dumps(gig, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    target = root / "gigs" / "live" / slug
    if directory.parent.name != "live":
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            raise ValueError(f"folder tujuan sudah ada: {target}")
        shutil.move(str(directory), str(target))

    index_updated = update_index(root, slug, url, published_at)
    return {"slug": slug, "url": url, "published_at": published_at, "folder": target.as_posix(),
            "index_updated": index_updated}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tandai Gig sudah tayang dan simpan URL-nya")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--slug", required=True)
    parser.add_argument("--url", required=True)
    parser.add_argument("--force", action="store_true", help="izinkan mengganti URL yang sudah tercatat")
    args = parser.parse_args(argv)
    try:
        result = mark(Path(args.root).resolve(), args.slug, args.url, args.force)
    except ValueError as exc:
        print(f"gagal: {exc}", file=sys.stderr)
        return 2
    print(f"{result['slug']} -> live ({result['published_at']})")
    print(f"url: {result['url']}")
    print(f"folder: {result['folder']}")
    if not result["index_updated"]:
        print("catatan: gigs/index.json tidak memuat slug ini")
    print("lanjutkan: python3 scripts/build_publish_sheet.py && python3 scripts/build_upload_kit.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
