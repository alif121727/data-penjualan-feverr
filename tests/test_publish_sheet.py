"""Uji `scripts/build_publish_sheet.py`: pengelompokan tema, harga, dan berkas keluaran."""

from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_publish_sheet as sheet  # noqa: E402


def make_gig(root: Path, folder: str, slug: str, category: str, prices: tuple[int, int, int],
             with_cover: bool = True) -> None:
    directory = root / "gigs" / folder / slug
    directory.mkdir(parents=True)
    (directory / "listing.md").write_text(f"# {slug}\n", encoding="utf-8")
    if with_cover:
        (directory / "assets").mkdir()
        (directory / "assets" / "gig-cover-1280x769.png").write_bytes(b"png")
    gig = {
        "slug": slug,
        "status": "ready" if folder == "approved" else "draft",
        "title": f"Gig {slug}",
        "category": category,
        "tags": ["uji", "contoh"],
        "description": "x" * 200,
        "packages": {
            "basic": {"price_usd": prices[0], "delivery_days": 2},
            "standard": {"price_usd": prices[1], "delivery_days": 3},
            "premium": {"price_usd": prices[2], "delivery_days": 5},
        },
        "requirements": ["a"],
        "faq": [{"q": "a?", "a": "b"}],
    }
    (directory / "gig.json").write_text(json.dumps(gig, ensure_ascii=False), encoding="utf-8")


class PublishSheetTests(unittest.TestCase):
    def test_theme_grouping(self):
        self.assertEqual(sheet.theme_of("Graphics & Design > Social Media Design"), "Desain")
        self.assertEqual(sheet.theme_of("Video & Animation > Video Editing"), "Video & Animasi")
        self.assertEqual(sheet.theme_of("Music & Audio > Audio Editing"), "Musik & Audio")
        self.assertEqual(sheet.theme_of("Business > Data & Analytics"), "Bisnis")
        self.assertEqual(sheet.theme_of("Programming & Tech > Scripts & Utilities"), "Programming & Teknologi")
        self.assertEqual(sheet.theme_of("Writing & Translation > Articles"), "Lainnya")

    def test_drafts_excluded_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_gig(root, "approved", "siap", "Graphics & Design > X", (10, 20, 30))
            make_gig(root, "drafts", "draf", "Music & Audio > Y", (5, 10, 15))
            ready_only = sheet.load_gigs(root, include_drafts=False)
            with_drafts = sheet.load_gigs(root, include_drafts=True)
        self.assertEqual([gig["slug"] for gig in ready_only], ["siap"])
        self.assertEqual(sorted(gig["slug"] for gig in with_drafts), ["draf", "siap"])

    def test_rows_capture_prices_and_missing_cover(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_gig(root, "approved", "siap", "Business > Z", (45, 90, 170), with_cover=False)
            data = sheet.rows(sheet.load_gigs(root, False), root)
        self.assertEqual(data[0]["basic_usd"], "$45")
        self.assertEqual(data[0]["premium_usd"], "$170")
        self.assertEqual(data[0]["delivery_hari"], "2/3/5")
        self.assertEqual(data[0]["cover"], "belum ada")

    def test_main_writes_doc_and_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_gig(root, "approved", "siap", "Graphics & Design > X", (45, 95, 180))
            make_gig(root, "approved", "dua", "Programming & Tech > Y", (25, 45, 80))
            code = sheet.main(["--root", str(root)])
            doc = (root / "docs" / "fiverr" / "PUBLISH-SHEET.md").read_text(encoding="utf-8")
            with (root / "docs" / "fiverr" / "publish-sheet.csv").open(encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
        self.assertEqual(code, 0)
        self.assertIn("Gig siap tayang: **2**", doc)
        self.assertIn("## Desain", doc)
        self.assertIn("## Programming & Teknologi", doc)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["tema"], "Desain")

    def test_doc_lists_publication_steps(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_gig(root, "approved", "siap", "Video & Animation > X", (35, 75, 140))
            sheet.main(["--root", str(root)])
            doc = (root / "docs" / "fiverr" / "PUBLISH-SHEET.md").read_text(encoding="utf-8")
        self.assertIn("Langkah publikasi", doc)
        self.assertIn("$35 / $75 / $140", doc)
        self.assertIn("gig-cover-1280x769.png", doc)

    def test_empty_catalog_returns_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = sheet.main(["--root", tmp])
        self.assertEqual(code, 2)

    def test_repo_sheet_is_current(self):
        """Lembar di docs/ harus sama dengan hasil generator untuk isi repo saat ini."""
        gigs = sheet.load_gigs(ROOT, include_drafts=False)
        expected = sheet.render(sheet.rows(gigs, ROOT), sum(1 for gig in gigs if gig.get("status") == "ready"))
        actual = (ROOT / "docs" / "fiverr" / "PUBLISH-SHEET.md").read_text(encoding="utf-8")
        self.assertEqual(actual.strip(), expected.strip(), "jalankan scripts/build_publish_sheet.py")


if __name__ == "__main__":
    unittest.main()
