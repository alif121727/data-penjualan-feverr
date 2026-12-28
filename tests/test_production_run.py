"""Uji `scripts/production_run.py`: jadwal mingguan + promosi Gig yang benar-benar siap."""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import production_run  # noqa: E402

BRIEF = (
    "# Brief Produk: Uji\n\n"
    "## Pembeli yang dituju\n"
    "Pemilik usaha kecil yang merapikan data penjualan tiap minggu dan tidak ingin menulis skrip.\n\n"
    "## Masalah yang diselesaikan\n"
    "Rekap manual memakan waktu dan hasilnya berbeda antar minggu, sehingga sulit dibandingkan.\n\n"
    "## Isi paket\n- Alat siap pakai\n- Panduan pemakaian\n- Uji pada contoh data pembeli\n\n"
    "## Batas\nTidak termasuk pembuatan aplikasi baru dari nol atau hosting di cloud.\n"
)


def gig_payload(slug: str, requirements: list[str] | None = None, faq: list[dict] | None = None) -> dict:
    return {
        "slug": slug,
        "status": "draft",
        "title": "Alat Uji Untuk Produksi Harian",
        "category": "Programming & Tech > Scripts & Utilities",
        "tags": ["uji", "alat", "otomasi"],
        "description": "Alat uji siap pakai untuk merapikan pekerjaan berulang di komputer sendiri. " * 2,
        "packages": {
            "basic": {"name": "Basic", "description": "Paket dasar", "price_usd": 25, "delivery_days": 3, "revisions": 1},
            "standard": {"name": "Standard", "description": "Paket menengah", "price_usd": 40, "delivery_days": 4, "revisions": 2},
        },
        "requirements": requirements or [f"Kebutuhan khusus {slug} satu?", f"Kebutuhan khusus {slug} dua?"],
        "faq": faq or [{"q": f"Pertanyaan khusus {slug}?", "a": "Jawaban khusus untuk gig ini."}],
        "images": {},
    }


ALAT = 'VERSION = "1.0.0"\n\n\ndef ganda(value):\n    return value * 2\n'
ALAT_TES = """
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import alat  # noqa: E402


class AlatTests(unittest.TestCase):
{body}


if __name__ == "__main__":
    unittest.main()
"""


def make_product(root: Path, slug: str, tests: int = 9, failing: bool = False) -> None:
    directory = root / "products" / slug
    (directory / "tests").mkdir(parents=True, exist_ok=True)
    (directory / "samples").mkdir(exist_ok=True)
    (directory / "README.md").write_text(
        "# Alat\n\n```bash\npython3 alat.py\n```\n\n## Batas\n\nUji saja.\n", encoding="utf-8"
    )
    (directory / "alat.py").write_text(ALAT, encoding="utf-8")
    (directory / "samples" / "contoh.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    body = "\n".join(f"    def test_{i}(self):\n        self.assertTrue(True)" for i in range(tests))
    if failing:
        body += "\n    def test_gagal(self):\n        self.assertEqual(1, 2)"
    (directory / "tests" / "test_alat.py").write_text(ALAT_TES.format(body=body), encoding="utf-8")


DEFAULT_WINDOW = {"start": "2026-12-25", "end": "2026-12-31", "deadline": "2027-01-02"}


def make_schedule(root: Path, window: dict | None = None) -> None:
    path = root / "config" / "production-schedule.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["window"] = window or DEFAULT_WINDOW
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def build_root(tmp: Path, slugs: list[str], schedule_days: list[dict], *, brief: bool = True,
               qa: str | None = "PASS", shared: bool = False) -> Path:
    root = tmp
    (root / "config").mkdir(parents=True)
    shutil.copy(ROOT / "config" / "fiverr.json", root / "config" / "fiverr.json")
    (root / "config" / "production-schedule.json").write_text(
        json.dumps({"days": schedule_days, "window": DEFAULT_WINDOW}, ensure_ascii=False), encoding="utf-8"
    )
    (root / "reports" / "quality").mkdir(parents=True)
    for slug in slugs:
        folder = root / "gigs" / "drafts" / slug
        folder.mkdir(parents=True)
        requirements = ["Pertanyaan generik satu?", "Pertanyaan generik dua?"] if shared else None
        faq = [{"q": "Pertanyaan generik sama?", "a": "Jawaban generik."}] if shared else None
        (folder / "gig.json").write_text(json.dumps(gig_payload(slug, requirements, faq), ensure_ascii=False), encoding="utf-8")
        if brief:
            (folder / "brief.md").write_text(BRIEF, encoding="utf-8")
        if qa:
            (root / "reports" / "quality" / f"2026-12-25-qa-{slug}.md").write_text(
                f"# Laporan QA — {slug}\n\nSTATUS: **{qa}**\n", encoding="utf-8"
            )
    return root


class ScheduleTests(unittest.TestCase):
    def test_repo_schedule_is_wellformed(self):
        schedule = production_run.load_schedule(ROOT)
        self.assertEqual(production_run.check_schedule(schedule), [])
        slugs = [slug for day in schedule["days"] for slug in day["slugs"]]
        self.assertEqual(len(slugs), len(set(slugs)))
        for slug in slugs:
            self.assertIsNotNone(production_run.gig_dir(ROOT, slug), f"{slug} tidak ada di folder Gig")

    def test_schedule_targets_seven_products(self):
        schedule = production_run.load_schedule(ROOT)
        products = [slug for day in schedule["days"] for slug in day.get("products", [])]
        self.assertGreaterEqual(len(products), 7, "minggu ini minimal 7 produk")
        self.assertEqual(len(products), len(set(products)))

    def test_window_states(self):
        schedule = production_run.load_schedule(ROOT)
        self.assertEqual(production_run.window_state(schedule, "2026-12-25")[0], "kerja")
        self.assertEqual(production_run.window_state(schedule, "2026-12-31")[0], "kerja")
        self.assertEqual(production_run.window_state(schedule, "2027-01-01")[0], "penutupan")
        self.assertEqual(production_run.window_state(schedule, "2027-01-02")[0], "penutupan")
        self.assertEqual(production_run.window_state(schedule, "2027-01-03")[0], "kedaluwarsa")
        self.assertEqual(production_run.window_state(schedule, "2026-12-24")[0], "sebelum")

    def test_deadline_is_two_days_after_work_week(self):
        schedule = production_run.load_schedule(ROOT)
        end = schedule["window"]["end"]
        deadline = schedule["window"]["deadline"]
        self.assertEqual(deadline, (date.fromisoformat(end) + timedelta(days=2)).isoformat())

    def test_closing_day_makes_no_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"], "products": []}])
            make_schedule(root, {"start": "2026-12-25", "end": "2026-12-25", "deadline": "2026-12-27"})
            run = production_run.run_day(root, "2026-12-26")
            code = production_run.main(["--root", str(root), "--date", "2026-12-26"])
            status = json.loads((root / "gigs" / "drafts" / "uji-satu" / "gig.json").read_text(encoding="utf-8"))["status"]
            report = (root / "reports" / "production" / "2026-12-26.md").read_text(encoding="utf-8")
        self.assertTrue(run["closing"])
        self.assertEqual(status, "draft")
        self.assertEqual(code, production_run.OK)
        self.assertIn("penutupan", report.lower())

    def test_expired_date_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"], "products": []}])
            make_schedule(root, {"start": "2026-12-25", "end": "2026-12-25", "deadline": "2026-12-27"})
            code = production_run.main(["--root", str(root), "--date", "2026-12-28"])
        self.assertEqual(code, production_run.EXPIRED)

    def test_window_keys_are_required(self):
        schedule = production_run.load_schedule(ROOT)
        broken = {"days": schedule["days"], "window": {"start": "2026-12-25", "end": "2026-12-31"}}
        problems = production_run.check_schedule(broken)
        self.assertTrue(any("deadline" in problem for problem in problems))

    def test_gap_between_days_is_invalid(self):
        schedule = {"days": [{"date": "2026-12-25", "slugs": []}, {"date": "2026-12-27", "slugs": []}]}
        self.assertTrue(any("bukan 1 hari" in problem for problem in production_run.check_schedule(schedule)))

    def test_duplicate_slug_is_invalid(self):
        schedule = {
            "days": [
                {"date": "2026-12-25", "slugs": ["a"]},
                {"date": "2026-12-26", "slugs": ["a"]},
            ]
        }
        self.assertTrue(any("dua kali" in problem for problem in production_run.check_schedule(schedule)))

    def test_unknown_date_reports_config_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"]}])
            code = production_run.main(["--root", str(root), "--date", "2026-12-28"])
        self.assertEqual(code, production_run.CONFIG_ERROR)


class RunDayTests(unittest.TestCase):
    def test_promotes_gig_when_every_check_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"]}])
            run = production_run.run_day(root, "2026-12-25")
            result = run["results"][0]
            self.assertEqual(result["problems"], [])
            self.assertTrue(result["promoted"])
            self.assertTrue((root / "gigs" / "approved" / "uji-satu" / "gig.json").exists())
            gig = json.loads((root / "gigs" / "approved" / "uji-satu" / "gig.json").read_text())
            self.assertEqual(gig["status"], "ready")

    def test_second_run_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"]}])
            production_run.run_day(root, "2026-12-25")
            second = production_run.run_day(root, "2026-12-25")
        self.assertEqual(second["results"][0]["promoted"], "sudah")
        self.assertEqual(second["results"][0]["problems"], [])

    def test_missing_brief_blocks_promotion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"]}], brief=False)
            run = production_run.run_day(root, "2026-12-25")
            still_draft = (root / "gigs" / "drafts" / "uji-satu" / "gig.json").exists()
        self.assertFalse(run["results"][0]["promoted"])
        self.assertTrue(any("brief.md" in problem for problem in run["results"][0]["problems"]))
        self.assertTrue(still_draft, "Gig yang belum siap tidak boleh pindah folder")

    def test_placeholder_brief_blocks_promotion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"]}])
            (root / "gigs" / "drafts" / "uji-satu" / "brief.md").write_text(BRIEF + "\nHarga: `<harga>`\n", encoding="utf-8")
            run = production_run.run_day(root, "2026-12-25")
        self.assertTrue(any("placeholder" in problem for problem in run["results"][0]["problems"]))

    def test_generic_requirements_block_promotion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(
                Path(tmp),
                ["uji-satu", "uji-dua", "uji-tiga"],
                [{"date": "2026-12-25", "slugs": ["uji-satu", "uji-dua", "uji-tiga"]}],
                shared=True,
            )
            run = production_run.run_day(root, "2026-12-25")
        for result in run["results"]:
            self.assertTrue(any("generik" in problem for problem in result["problems"]), result)
            self.assertFalse(result["promoted"])

    def test_qa_without_pass_blocks_promotion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"]}], qa="GAGAL")
            run = production_run.run_day(root, "2026-12-25")
        self.assertTrue(any("PASS" in problem for problem in run["results"][0]["problems"]))

    def test_missing_qa_report_blocks_promotion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"]}], qa=None)
            run = production_run.run_day(root, "2026-12-25")
        self.assertTrue(any("laporan QA" in problem for problem in run["results"][0]["problems"]))

    def test_product_for_the_day_is_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"], "products": ["alat-uji"]}])
            make_product(root, "alat-uji")
            run = production_run.run_day(root, "2026-12-25")
        self.assertEqual(run["products"][0]["problems"], [])
        self.assertEqual(run["products"][0]["tes"], 9)

    def test_missing_product_blocks_the_day(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"], "products": ["belum-ada"]}])
            run = production_run.run_day(root, "2026-12-25")
        self.assertTrue(any("belum ada" in problem for problem in run["products"][0]["problems"]))

    def test_product_with_failing_tests_blocks_the_day(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"], "products": ["alat-uji"]}])
            make_product(root, "alat-uji", failing=True)
            run = production_run.run_day(root, "2026-12-25")
        self.assertTrue(any("tes gagal" in problem for problem in run["products"][0]["problems"]))

    def test_report_mentions_product_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"], "products": ["alat-uji"]}])
            make_product(root, "alat-uji")
            run = production_run.run_day(root, "2026-12-25")
            text = production_run.render_report(run)
        self.assertIn("Produk hari ini: `alat-uji`", text)

    def test_report_written_and_dry_run_changes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_root(Path(tmp), ["uji-satu"], [{"date": "2026-12-25", "slugs": ["uji-satu"]}])
            run = production_run.run_day(root, "2026-12-25", dry_run=True)
            self.assertEqual(run["results"][0]["promoted"], "rencana")
            self.assertTrue((root / "gigs" / "drafts" / "uji-satu" / "gig.json").exists())
            path = production_run.write_report(root, run)
            self.assertTrue(path.exists())
            self.assertIn("uji-satu", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
