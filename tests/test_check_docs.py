"""Uji `scripts/check_docs.py`: dokumen wajib sinkron dengan data Gig."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import check_docs  # noqa: E402

SUMMARY = f"{check_docs.SUMMARY_BEGIN}\nTotal: **1 Gig** (1 ready, 0 draft).\n{check_docs.SUMMARY_END}"
TABLE = (
    f"{check_docs.TABLE_BEGIN}\n"
    "| Gig | Status | Basic | Standard | Premium | Asal |\n"
    "| --- | --- | --- | --- | --- | --- |\n"
    "| `uji-gig` | ready | $25 | $45 | $85 | Gumroad |\n"
    f"{check_docs.TABLE_END}"
)


def gig_payload(slug: str = "uji-gig", status: str = "ready") -> dict:
    return {
        "slug": slug,
        "status": status,
        "packages": {
            "basic": {"price_usd": 25},
            "standard": {"price_usd": 45},
            "premium": {"price_usd": 85},
        },
        "metadata": {"source": f"gumroad:{slug}"},
    }


def build_repo(tmp: Path, *, summary: str = SUMMARY, table: str = TABLE) -> Path:
    gig_dir = tmp / "gigs" / "approved" / "uji-gig"
    gig_dir.mkdir(parents=True)
    (gig_dir / "gig.json").write_text(json.dumps(gig_payload()), encoding="utf-8")
    (tmp / "GIG-CATALOG.md").write_text(f"# Katalog\n\n{summary}\n\n## Daftar\n\n{table}\n", encoding="utf-8")
    (tmp / "README.md").write_text(f"# Repo\n\n{summary}\n", encoding="utf-8")
    return tmp


class CheckDocsTests(unittest.TestCase):
    def test_synced_docs_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.OK)
        self.assertEqual(problems, [])

    def test_stale_summary_detected(self):
        stale = f"{check_docs.SUMMARY_BEGIN}\nTotal: **9 Gig** (0 ready, 9 draft).\n{check_docs.SUMMARY_END}"
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp), summary=stale)
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.MISMATCH)
        self.assertTrue(any("GIG-CATALOG.md" in p for p in problems))
        self.assertTrue(any("README.md" in p for p in problems))

    def test_fix_rewrites_blocks(self):
        stale = f"{check_docs.SUMMARY_BEGIN}\nTotal: **9 Gig** (0 ready, 9 draft).\n{check_docs.SUMMARY_END}"
        stale_table = f"{check_docs.TABLE_BEGIN}\n| lama |\n{check_docs.TABLE_END}"
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp), summary=stale, table=stale_table)
            check_docs.run(root, fix=True)
            catalog = (root / "GIG-CATALOG.md").read_text(encoding="utf-8")
            code, problems = check_docs.run(root)
        self.assertIn("Total: **1 Gig** (1 ready, 0 draft).", catalog)
        self.assertIn("| `uji-gig` | ready | $25 | $45 | $85 | Gumroad |", catalog)
        self.assertEqual((code, problems), (check_docs.OK, []))

    def test_missing_marker_is_broken(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp), summary="tanpa penanda", table="tanpa tabel")
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.BROKEN)
        self.assertTrue(any("penanda" in p for p in problems))

    def test_status_change_breaks_sync(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            gig_file = root / "gigs" / "approved" / "uji-gig" / "gig.json"
            gig_file.write_text(json.dumps(gig_payload(status="draft")), encoding="utf-8")
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.MISMATCH)
        self.assertTrue(problems)


class MarkerPairTests(unittest.TestCase):
    """Blok wajib tepat satu pasang penanda; ganda atau terbalik = BROKEN."""

    def test_duplicate_summary_block_is_broken(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            text = (root / "GIG-CATALOG.md").read_text(encoding="utf-8")
            (root / "GIG-CATALOG.md").write_text(text + f"\n{SUMMARY}\n", encoding="utf-8")
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.BROKEN)
        self.assertTrue(any("tepat satu pasang" in p for p in problems), problems)

    def test_duplicate_table_block_is_broken(self):
        stale = f"{check_docs.TABLE_BEGIN}\n| lama |\n{check_docs.TABLE_END}"
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            text = (root / "GIG-CATALOG.md").read_text(encoding="utf-8")
            (root / "GIG-CATALOG.md").write_text(text + f"\n{stale}\n", encoding="utf-8")
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.BROKEN)
        self.assertTrue(any("GIG-TABLE" in p and "tepat satu pasang" in p for p in problems), problems)

    def test_reversed_markers_are_broken(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            (root / "README.md").write_text(
                f"# Repo\n\n{check_docs.SUMMARY_END}\nTotal: **1 Gig** (1 ready, 0 draft).\n"
                f"{check_docs.SUMMARY_BEGIN}\n",
                encoding="utf-8",
            )
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.BROKEN)
        self.assertTrue(any("urutan penanda salah" in p for p in problems), problems)

    def test_single_pair_still_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.OK, problems)


if __name__ == "__main__":
    unittest.main()
