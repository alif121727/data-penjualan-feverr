import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from build_listing import build_listing_markdown, build_listing_payload  # noqa: E402
from gig_paths import load_index  # noqa: E402
from new_product import scaffold_product  # noqa: E402
from validate_gigs import load_config  # noqa: E402


def sample_gig():
    return {
        "slug": "generator-slip-gaji",
        "status": "ready",
        "title": "Generator Slip Gaji Otomatis dari Excel",
        "category": "Programming & Tech > Software Development",
        "tags": ["slip gaji", "excel otomatis"],
        "description": "Alat Excel siap pakai untuk membuat slip gaji bulanan dengan potongan otomatis.",
        "packages": {
            "basic": {"name": "Basic", "description": "1 file Excel", "price_usd": 19, "delivery_days": 2, "revisions": 1, "features": ["Rumus siap pakai"]},
            "standard": {"name": "Standard", "description": "Excel + panduan", "price_usd": 39, "delivery_days": 3, "revisions": 2},
        },
        "requirements": ["Berapa jumlah karyawan?"],
        "faq": [{"q": "Bisa di Google Sheets?", "a": "Bisa."}],
        "images": {"cover": "assets/gig-cover-1280x769.png", "thumb": "assets/gig-thumb-550x370.png"},
    }


class ListingMarkdownTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config()
        self.gig = sample_gig()

    def test_markdown_contains_all_blocks(self):
        text = build_listing_markdown(self.gig, self.config)
        self.assertIn("Generator Slip Gaji Otomatis dari Excel", text)
        self.assertIn(f"## 1. Judul ({len(self.gig['title'])}/{self.config['limits']['title_max']} karakter)", text)
        self.assertIn("`excel otomatis` (14/20)", text)
        self.assertIn("| basic | Basic | $19 | 2 hari | 1 |", text)
        self.assertIn("| standard | Standard | $39 | 3 hari | 2 |", text)
        self.assertIn("1. Berapa jumlah karyawan?", text)
        self.assertIn("**Bisa di Google Sheets?**", text)
        self.assertIn("Checklist publikasi", text)

    def test_markdown_lists_validation_notes(self):
        issues = [{"level": "WARN", "field": "faq", "message": "FAQ sedikit"}]
        text = build_listing_markdown(self.gig, self.config, issues)
        self.assertIn("[WARN] faq: FAQ sedikit", text)
        self.assertIn("Hasil validasi: `WARN`", text)

    def test_empty_gig_still_renders(self):
        text = build_listing_markdown({"slug": "kosong"}, self.config)
        self.assertIn("(belum ada tag)", text)
        self.assertIn("(belum ada)", text)

    def test_payload_counts_and_packages(self):
        payload = build_listing_payload(self.gig, [{"level": "FAIL", "field": "title", "message": "x"}])
        self.assertEqual(payload["character_counts"]["title"], len(self.gig["title"]))
        self.assertEqual(payload["character_counts"]["tags"], [9, 14])
        self.assertEqual([pkg["tier"] for pkg in payload["packages"]], ["basic", "standard"])
        self.assertEqual(payload["validation"]["level"], "FAIL")


class NewProductTests(unittest.TestCase):
    def test_scaffold_creates_files_and_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("templates", "gigs/drafts"):
                (root / name).mkdir(parents=True)
            (root / "templates" / "brief.md").write_text("# Brief: <judul produk>\nslug `<slug>`\n", encoding="utf-8")
            (root / "templates" / "gig.json").write_text(json.dumps({"slug": "<slug>", "title": "", "metadata": {}}), encoding="utf-8")

            paths = scaffold_product(root, "audit-stok", "Audit Stok Otomatis")
            product_dir = Path(paths["product_dir"])
            gig = json.loads((product_dir / "gig.json").read_text(encoding="utf-8"))
            brief = (product_dir / "brief.md").read_text(encoding="utf-8")
            index = load_index(root)

        self.assertEqual(gig["slug"], "audit-stok")
        self.assertEqual(gig["title"], "Audit Stok Otomatis")
        self.assertIn("Audit Stok Otomatis", brief)
        self.assertIn("audit-stok", brief)
        self.assertEqual(index["gigs"][0]["slug"], "audit-stok")

    def test_scaffold_rejects_duplicate_and_bad_slug(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("templates", "gigs/drafts"):
                (root / name).mkdir(parents=True)
            (root / "templates" / "brief.md").write_text("template", encoding="utf-8")
            (root / "templates" / "gig.json").write_text(json.dumps({"slug": "<slug>", "metadata": {}}), encoding="utf-8")
            scaffold_product(root, "produk-a", "Produk A")
            with self.assertRaises(ValueError):
                scaffold_product(root, "produk-a", "Produk A")
            with self.assertRaises(ValueError):
                scaffold_product(root, "Produk A", "Produk A")

    def test_custom_brief_is_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("templates", "gigs/drafts"):
                (root / name).mkdir(parents=True)
            (root / "templates" / "brief.md").write_text("template", encoding="utf-8")
            (root / "templates" / "gig.json").write_text(json.dumps({"slug": "<slug>", "metadata": {}}), encoding="utf-8")
            custom = "# Brief asli pemilik\nIsi bebas.\n"
            paths = scaffold_product(root, "produk-b", "Produk B", brief_text=custom)
            self.assertEqual(Path(paths["brief"]).read_text(encoding="utf-8"), custom)


if __name__ == "__main__":
    unittest.main()
