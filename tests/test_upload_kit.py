"""Uji kit unggah (`build_upload_kit`) dan pencatat Gig tayang (`mark_gig_live`)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_upload_kit as kit  # noqa: E402
import mark_gig_live as live  # noqa: E402

LIMITS = {
    "title_min": 10,
    "title_max": 80,
    "description_min": 120,
    "description_max": 1200,
    "tags_max": 5,
    "tag_max_len": 20,
    "packages_max": 3,
    "package_name_max": 30,
    "package_description_max": 100,
    "price_min_usd": 5,
    "price_max_usd": 995,
    "delivery_days_min": 1,
    "delivery_days_max": 90,
    "revisions_max": 9,
    "faq_max": 10,
    "faq_question_max": 80,
    "faq_answer_max": 300,
    "requirements_max": 10,
}


def gig_payload(slug: str = "uji-gig", **overrides) -> dict:
    data = {
        "slug": slug,
        "status": "ready",
        "title": "Alat Uji Yang Cukup Panjang Untuk Fiverr",
        "category": "Programming & Tech > Data Processing",
        "tags": ["uji", "contoh"],
        "description": "x" * 200,
        "packages": {
            "basic": {"name": "Basic", "description": "paket dasar", "price_usd": 25,
                      "delivery_days": 3, "revisions": 1, "features": ["fitur"]},
            "standard": {"name": "Standard", "description": "paket menengah", "price_usd": 45,
                         "delivery_days": 4, "revisions": 2, "features": ["fitur"]},
        },
        "requirements": ["satu", "dua"],
        "faq": [{"q": "Bisa?", "a": "Bisa."}],
    }
    data.update(overrides)
    return data


def make_repo(tmp: Path, gig: dict, *, with_cover: bool = True, with_zip: bool = False) -> Path:
    root = tmp
    (root / "config").mkdir(parents=True)
    (root / "config" / "fiverr.json").write_text(json.dumps({"limits": LIMITS}), encoding="utf-8")
    folder = root / "gigs" / "approved" / gig["slug"]
    folder.mkdir(parents=True)
    (folder / "gig.json").write_text(json.dumps(gig, ensure_ascii=False), encoding="utf-8")
    if with_cover:
        (folder / "assets").mkdir()
        (folder / "assets" / "gig-cover-1280x769.png").write_bytes(b"png")
        (folder / "assets" / "gig-thumb-550x370.png").write_bytes(b"png")
    (root / "gigs" / "index.json").write_text(
        json.dumps({"gigs": [{"slug": gig["slug"], "status": "ready"}]}), encoding="utf-8"
    )
    if with_zip:
        (root / "dist").mkdir()
        product = kit.PRODUCT_OF.get(gig["slug"])
        if product:
            (root / "dist" / f"{product}-1.0.0.zip").write_bytes(b"zip")
            (root / "dist" / "SHA256SUMS").write_text(f"abc  {product}-1.0.0.zip\n", encoding="utf-8")
    return root


class PayloadLimitTests(unittest.TestCase):
    def test_clean_gig_has_no_issue(self):
        self.assertEqual(kit.payload_issues(gig_payload(), LIMITS), [])

    def test_long_title_flagged(self):
        issues = kit.payload_issues(gig_payload(title="x" * 90), LIMITS)
        self.assertTrue(any("judul" in issue for issue in issues))

    def test_too_many_tags_flagged(self):
        issues = kit.payload_issues(gig_payload(tags=["a", "b", "c", "d", "e", "f"]), LIMITS)
        self.assertTrue(any("tag" in issue for issue in issues))

    def test_price_out_of_range_flagged(self):
        gig = gig_payload()
        gig["packages"]["basic"]["price_usd"] = 2
        issues = kit.payload_issues(gig, LIMITS)
        self.assertTrue(any("harga" in issue for issue in issues))

    def test_payload_marks_not_ok(self):
        data = kit.payload(gig_payload(description="pendek"), LIMITS, [])
        self.assertFalse(data["limits_check"]["ok"])
        self.assertTrue(data["limits_check"]["issues"])


class KitBuildTests(unittest.TestCase):
    def test_build_writes_payload_and_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(Path(tmp), gig_payload())
            result = kit.build(root)
            folder = root / "exports" / "upload" / "uji-gig"
            payload = json.loads((folder / "0-payload.json").read_text(encoding="utf-8"))
            copy = (folder / "3-copy.md").read_text(encoding="utf-8")
            runbook = (root / "exports" / "upload" / "RUNBOOK.md").read_text(encoding="utf-8")
            handoff = (root / "exports" / "upload" / "HANDOFF.md").read_text(encoding="utf-8")
            bundle = json.loads((root / "exports" / "upload" / "all-gigs.json").read_text(encoding="utf-8"))
        self.assertEqual(result["gig"], 1)
        self.assertTrue(payload["limits_check"]["ok"])
        self.assertEqual(payload["fiverr"]["packages"]["basic"]["price_usd"], 25)
        self.assertIn("## 1. Judul", copy)
        self.assertIn("Alat Uji Yang Cukup Panjang Untuk Fiverr", runbook)
        self.assertIn("mark_gig_live.py", handoff)
        self.assertEqual(bundle["gig"], 1)

    def test_delivery_zip_copied(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(Path(tmp), gig_payload(slug="pembersih-data-csv"), with_zip=True)
            result = kit.build(root)
            delivery = root / "exports" / "upload" / "pembersih-data-csv" / "4-delivery"
            names = sorted(path.name for path in delivery.iterdir())
        self.assertIn("pembersih-csv-1.0.0.zip", names)
        self.assertIn("SHA256SUMS.txt", names)
        self.assertIn("pembersih-csv-1.0.0.zip", result["detail"][0]["delivery"])

    def test_delivery_empty_when_product_absent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(Path(tmp), gig_payload())
            result = kit.build(root)
            delivery = root / "exports" / "upload" / "uji-gig" / "4-delivery"
        self.assertEqual(result["detail"][0]["delivery"], [])
        self.assertFalse(delivery.exists())

    def test_missing_cover_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(Path(tmp), gig_payload(), with_cover=False)
            result = kit.build(root)
        self.assertFalse(result["detail"][0]["cover"])


class MarkLiveTests(unittest.TestCase):
    def test_moves_gig_and_records_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(Path(tmp), gig_payload())
            result = live.mark(root, "uji-gig", "https://www.fiverr.com/share/abcd1234")
            moved = root / "gigs" / "live" / "uji-gig" / "gig.json"
            gig = json.loads(moved.read_text(encoding="utf-8"))
            index = json.loads((root / "gigs" / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(result["slug"], "uji-gig")
        self.assertEqual(gig["status"], "live")
        self.assertEqual(gig["fiverr_url"], "https://www.fiverr.com/share/abcd1234")
        self.assertTrue(gig["published_at"])
        self.assertEqual(index["gigs"][0]["status"], "live")

    def test_rejects_non_fiverr_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(Path(tmp), gig_payload())
            with self.assertRaises(ValueError):
                live.mark(root, "uji-gig", "https://example.com/gig/123")
            self.assertTrue((root / "gigs" / "approved" / "uji-gig" / "gig.json").exists())

    def test_rejects_short_path(self):
        with self.assertRaises(ValueError):
            live.validate_url("https://www.fiverr.com/")

    def test_cli_returns_two_on_bad_url(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(Path(tmp), gig_payload())
            code = live.main(["--root", str(root), "--slug", "uji-gig", "--url", "ftp://x"])
        self.assertEqual(code, 2)

    def test_second_url_requires_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(Path(tmp), gig_payload())
            live.mark(root, "uji-gig", "https://www.fiverr.com/share/aaaa1111")
            with self.assertRaises(ValueError):
                live.mark(root, "uji-gig", "https://www.fiverr.com/share/bbbb2222")
            result = live.mark(root, "uji-gig", "https://www.fiverr.com/share/bbbb2222", force=True)
        self.assertEqual(result["url"], "https://www.fiverr.com/share/bbbb2222")


if __name__ == "__main__":
    unittest.main()
