import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import gig_paths  # noqa: E402
import market_research  # noqa: E402
import score_opportunities  # noqa: E402
from promote_gig import promote  # noqa: E402
from validate_gigs import FAIL, load_config  # noqa: E402


def valid_gig(slug: str, status: str = "draft") -> dict:
    return {
        "slug": slug,
        "status": status,
        "title": "Generator Slip Gaji Otomatis dari Excel",
        "tags": ["slip gaji", "excel otomatis"],
        "description": "Alat Excel siap pakai untuk membuat slip gaji bulanan dengan potongan otomatis. " * 2,
        "packages": {
            "basic": {"name": "Basic", "description": "1 file Excel", "price_usd": 25, "delivery_days": 2, "revisions": 1},
        },
        "requirements": ["Berapa jumlah karyawan?"],
        "faq": [{"q": "Bisa di Sheets?", "a": "Bisa."}],
        "images": {},
        "metadata": {},
    }


def make_workspace(tmp: str) -> Path:
    root = Path(tmp)
    for name in ("config", "gigs/drafts", "gigs/approved", "gigs/published"):
        (root / name).mkdir(parents=True, exist_ok=True)
    (root / "config" / "fiverr.json").write_text(json.dumps(load_config()), encoding="utf-8")
    return root


class GigPathsTests(unittest.TestCase):
    def test_iter_finds_all_status_folders(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_workspace(tmp)
            for folder, status in (("drafts", "draft"), ("approved", "ready"), ("published", "live")):
                target = root / "gigs" / folder / f"gig-{folder}"
                target.mkdir()
                (target / "gig.json").write_text(json.dumps(valid_gig(f"gig-{folder}", status)), encoding="utf-8")
            found = {path.name: folder for path, folder in gig_paths.iter_gig_files(root)}
        self.assertEqual(found, {"gig-drafts": "gigs/drafts", "gig-approved": "gigs/approved", "gig-published": "gigs/published"})

    def test_upsert_index_inserts_then_updates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_workspace(tmp)
            (root / "gigs" / "index.json").write_text('{"gigs": []}', encoding="utf-8")
            gig_paths.upsert_index("a", "draft", "Judul A", root)
            gig_paths.upsert_index("a", "ready", "Judul A2", root)
            gig_paths.upsert_index("b", "draft", "Judul B", root)
            index = gig_paths.load_index(root)
        self.assertEqual([item["slug"] for item in index["gigs"]], ["a", "b"])
        self.assertEqual(index["gigs"][0]["status"], "ready")
        self.assertEqual(index["gigs"][0]["title"], "Judul A2")


class PromoteTests(unittest.TestCase):
    def _workspace(self, tmp: str, gig: dict) -> Path:
        root = make_workspace(tmp)
        target = root / gig_paths.STATUS_FOLDER[gig["status"]] / gig["slug"]
        target.mkdir(parents=True)
        (target / "gig.json").write_text(json.dumps(gig), encoding="utf-8")
        return root

    def test_draft_to_ready_moves_and_updates_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._workspace(tmp, valid_gig("gig-a"))
            target = promote(root, "gig-a", "ready")
            moved = json.loads((target / "gig.json").read_text(encoding="utf-8"))
            draft_gone = not (root / "gigs" / "drafts" / "gig-a").exists()
            index = gig_paths.load_index(root)
        self.assertEqual(target, root / "gigs" / "approved" / "gig-a")
        self.assertEqual(moved["status"], "ready")
        self.assertTrue(draft_gone)
        self.assertEqual(index["gigs"][0]["status"], "ready")

    def test_ready_to_live(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._workspace(tmp, valid_gig("gig-b", "ready"))
            target = promote(root, "gig-b", "live")
            status = json.loads((target / "gig.json").read_text(encoding="utf-8"))["status"]
        self.assertEqual(target, root / "gigs" / "published" / "gig-b")
        self.assertEqual(status, "live")

    def test_refuses_promotion_with_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            broken = valid_gig("gig-c")
            broken["title"] = "pendek"
            root = self._workspace(tmp, broken)
            with self.assertRaises(ValueError) as ctx:
                promote(root, "gig-c", "ready")
            still_draft = (root / "gigs" / "drafts" / "gig-c").exists()
        self.assertIn("FAIL", str(ctx.exception))
        self.assertTrue(still_draft)

    def test_unknown_slug(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_workspace(tmp)
            with self.assertRaises(ValueError):
                promote(root, "tidak-ada", "ready")


class ScoringTests(unittest.TestCase):
    def payload(self, **overrides):
        scores = {"demand": 90, "competition": 60, "capability": 80, "margin": 70, "speed": 90, "differentiation": 80, "risk": 80}
        scores.update(overrides)
        return {"opportunities": [{"slug": "uji", "name": "Uji", "scores": scores}]}

    def test_weighted_total(self):
        row = score_opportunities.rank(self.payload())[0]
        expected = sum(
            value * score_opportunities.WEIGHTS[factor] / 100
            for factor, value in self.payload()["opportunities"][0]["scores"].items()
        )
        self.assertAlmostEqual(row["total"], round(expected, 1))
        self.assertEqual(row["recommendation"], "layak dikembangkan")
        self.assertAlmostEqual(row["total"], 79.0)

    def test_risk_flag_lowers_priority_note(self):
        row = score_opportunities.rank(self.payload(risk=20))[0]
        self.assertIn("risiko tinggi", row["flags"][0])

    def test_band_boundaries(self):
        self.assertEqual(score_opportunities.rank(self.payload(demand=65, competition=65, capability=65, margin=65, speed=65, differentiation=65, risk=65))[0]["recommendation"], "layak dikembangkan")
        self.assertEqual(score_opportunities.rank(self.payload(demand=10, competition=10, capability=10, margin=10, speed=10, differentiation=10, risk=10))[0]["recommendation"], "jangan diprioritaskan")

    def test_missing_factor_raises(self):
        payload = self.payload()
        del payload["opportunities"][0]["scores"]["margin"]
        with self.assertRaises(ValueError):
            score_opportunities.rank(payload)

    def test_markdown_has_rank_table(self):
        text = score_opportunities.to_markdown(score_opportunities.rank(self.payload()))
        self.assertIn("| 1 | Uji (`uji`) |", text)


class MarketResearchTests(unittest.TestCase):
    def test_parse_sellers(self):
        self.assertEqual(market_research.parse_sellers("Found 5 sellers: a, b, c, d, e"), ["a", "b", "c", "d", "e"])
        self.assertEqual(market_research.parse_sellers("Found 1 seller: solo"), ["solo"])
        self.assertEqual(market_research.parse_sellers("tidak ada hasil"), [])

    def test_resource_payload(self):
        result = {
            "content": [
                {"type": "text", "text": "Freelancer overview"},
                {"type": "resource", "resource": {"text": '{"username":"x","gigs":[]}'}},
            ]
        }
        self.assertEqual(market_research.resource_payload(result)["username"], "x")
        self.assertEqual(market_research.resource_payload({"content": []}), {})

    def test_topic_stats(self):
        sellers = [
            {
                "username": "a",
                "reviews": {"average": 4.9, "total": 10},
                "gigs": [
                    {"starting_price_usd": 20.0, "category": "Website Development"},
                    {"starting_price_usd": 40.0, "category": "Website Development"},
                ],
            },
            {"username": "b", "reviews": {"average": 4.7, "total": 30}, "gigs": [{"starting_price_usd": 90.0, "category": "Software Development"}]},
        ]
        stats = market_research.topic_stats(sellers)
        self.assertEqual(stats["sellers"], 2)
        self.assertEqual(stats["gigs"], 3)
        self.assertEqual(stats["price_min_usd"], 20.0)
        self.assertEqual(stats["price_median_usd"], 40.0)
        self.assertEqual(stats["price_max_usd"], 90.0)
        self.assertEqual(stats["median_reviews"], 20)
        self.assertEqual(stats["average_rating"], 4.8)
        self.assertEqual(stats["categories"]["Website Development"], 2)

    def test_topic_stats_without_data(self):
        stats = market_research.topic_stats([{"username": "x", "reviews": {}, "gigs": []}])
        self.assertIsNone(stats["price_median_usd"])
        self.assertIsNone(stats["average_rating"])


if __name__ == "__main__":
    unittest.main()
