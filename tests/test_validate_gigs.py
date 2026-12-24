import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from validate_gigs import FAIL, WARN, load_config, validate_all, validate_gig, worst_level  # noqa: E402


def sample_gig(**overrides):
    gig = {
        "slug": "generator-slip-gaji",
        "status": "ready",
        "title": "Generator Slip Gaji Otomatis dari Excel",
        "tags": ["slip gaji", "excel otomatis", "payroll"],
        "description": "Alat Excel siap pakai untuk membuat slip gaji bulanan dengan potongan otomatis. " * 2,
        "packages": {
            "basic": {"name": "Basic", "description": "1 file Excel", "price_usd": 19, "delivery_days": 2, "revisions": 1},
            "standard": {"name": "Standard", "description": "Excel + panduan", "price_usd": 39, "delivery_days": 3, "revisions": 2},
        },
        "requirements": ["Berapa jumlah karyawan?", "Format nomor slip?"],
        "faq": [{"q": "Bisa dipakai di Google Sheets?", "a": "Bisa, file kompatibel."}],
        "images": {},
    }
    gig.update(overrides)
    return gig


class ValidateGigTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config()
        self.limits = self.config["limits"]

    def fields_with_fail(self, issues):
        return {issue["field"] for issue in issues if issue["level"] == FAIL}

    def test_valid_gig_has_no_fail(self):
        issues = validate_gig(sample_gig(), self.config)
        self.assertEqual(self.fields_with_fail(issues), set())
        self.assertEqual(worst_level(issues), "OK")

    def test_title_too_long(self):
        issues = validate_gig(sample_gig(title="x" * 81), self.config)
        self.assertIn("title", self.fields_with_fail(issues))

    def test_description_too_short(self):
        issues = validate_gig(sample_gig(description="terlalu pendek"), self.config)
        self.assertIn("description", self.fields_with_fail(issues))

    def test_unknown_status(self):
        issues = validate_gig(sample_gig(status="arsip"), self.config)
        self.assertIn("status", self.fields_with_fail(issues))

    def test_bad_slug(self):
        issues = validate_gig(sample_gig(slug="Slug Salah!"), self.config)
        self.assertIn("slug", self.fields_with_fail(issues))

    def test_duplicate_and_long_tags(self):
        issues = validate_gig(sample_gig(tags=["slip gaji", "Slip Gaji", "t" * 21]), self.config)
        messages = " ".join(issue["message"] for issue in issues if issue["field"] == "tags")
        self.assertIn("duplikat", messages)
        self.assertIn("21 karakter", messages.replace("lebih dari 20 karakter", "21 karakter"))

    def test_price_below_minimum(self):
        gig = sample_gig()
        gig["packages"]["basic"]["price_usd"] = 3
        issues = validate_gig(gig, self.config)
        self.assertIn("packages.basic", self.fields_with_fail(issues))

    def test_package_price_must_ascend(self):
        gig = sample_gig()
        gig["packages"]["standard"]["price_usd"] = 10
        issues = validate_gig(gig, self.config)
        self.assertTrue(any("tidak boleh lebih murah" in issue["message"] for issue in issues))

    def test_missing_basic_package(self):
        gig = sample_gig()
        gig["packages"] = {"standard": gig["packages"]["standard"]}
        issues = validate_gig(gig, self.config)
        self.assertIn("packages", self.fields_with_fail(issues))

    def test_delivery_days_out_of_range(self):
        gig = sample_gig()
        gig["packages"]["basic"]["delivery_days"] = 0
        issues = validate_gig(gig, self.config)
        self.assertIn("packages.basic", self.fields_with_fail(issues))

    def test_missing_requirements_is_warning_only(self):
        issues = validate_gig(sample_gig(requirements=[]), self.config)
        self.assertEqual(worst_level(issues), WARN)
        self.assertIn("requirements", {issue["field"] for issue in issues if issue["level"] == WARN})

    def test_ready_status_blocked_when_field_still_fails(self):
        issues = validate_gig(sample_gig(title="pendek"), self.config)
        self.assertGreaterEqual(sum(1 for issue in issues if issue["field"] == "title" and issue["level"] == FAIL), 2)

    def test_missing_image_file_warns(self):
        with tempfile.TemporaryDirectory() as tmp:
            issues = validate_gig(sample_gig(images={"cover": "assets/not-there.png"}), self.config, base_dir=Path(tmp))
        self.assertIn("images.cover", {issue["field"] for issue in issues if issue["level"] == WARN})


class ValidateAllTests(unittest.TestCase):
    def test_slug_mismatch_and_broken_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config").mkdir()
            (root / "gigs" / "drafts").mkdir(parents=True)
            (root / "config" / "fiverr.json").write_text(json.dumps(load_config()), encoding="utf-8")
            good = root / "gigs" / "drafts" / "produk-a"
            good.mkdir(parents=True, exist_ok=True)
            (good / "gig.json").write_text(json.dumps(sample_gig(slug="produk-b")), encoding="utf-8")
            broken = root / "gigs" / "drafts" / "produk-c"
            broken.mkdir(parents=True)
            (broken / "gig.json").write_text("{bukan json", encoding="utf-8")

            results = validate_all(root)
        self.assertIn("produk-a", results)
        self.assertTrue(any(issue["field"] == "slug" for issue in results["produk-a"]["issues"]))
        self.assertEqual(results["produk-c"]["issues"][0]["level"], FAIL)

    def test_empty_root_returns_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(validate_all(Path(tmp)), {})


if __name__ == "__main__":
    unittest.main()
