"""Pindahkan Gig antar folder status: drafts -> approved -> published.

    python3 scripts/promote_gig.py --slug generator-slip-gaji --to ready
    python3 scripts/promote_gig.py --slug generator-slip-gaji --to live

Promosi ke `ready` ditolak kalau validator masih menemukan FAIL.
Promosi ke `live` hanya boleh dilakukan setelah Gig benar-benar tayang di Fiverr.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gig_paths import ROOT, STATUS_FOLDER, load_gig, save_gig, upsert_index  # noqa: E402
from validate_gigs import FAIL, load_config, validate_all  # noqa: E402


def promote(root: Path, slug: str, to_status: str) -> Path:
    results = validate_all(root, load_config(root / "config" / "fiverr.json"))
    if slug not in results:
        raise ValueError(f"Gig '{slug}' tidak ditemukan")
    entry = results[slug]
    if to_status in {"ready", "live"}:
        fails = [issue for issue in entry["issues"] if issue["level"] == FAIL]
        if fails:
            detail = "; ".join(f"{issue['field']}: {issue['message']}" for issue in fails[:3])
            raise ValueError(f"masih ada FAIL, perbaiki dulu -> {detail}")

    source = root / entry["path"]
    target = root / STATUS_FOLDER[to_status] / slug
    if source == target:
        return target

    gig = load_gig(source / "gig.json")
    gig["status"] = to_status
    gig.setdefault("metadata", {})["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    save_gig(source / "gig.json", gig)

    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(source), str(target))
    upsert_index(slug, to_status, gig.get("title", ""), root)
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Promosikan Gig ke folder status berikutnya")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--slug", required=True)
    parser.add_argument("--to", required=True, choices=["draft", "ready", "live"])
    args = parser.parse_args(argv)

    try:
        target = promote(Path(args.root), args.slug, args.to)
    except ValueError as exc:
        print(f"gagal: {exc}", file=sys.stderr)
        return 1
    print(f"{args.slug} -> {target.relative_to(Path(args.root))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
