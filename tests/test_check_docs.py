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
    (tmp / "STATUS.md").write_text(f"# Status\n\n{summary}\n", encoding="utf-8")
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

class LinkCheckTests(unittest.TestCase):
    """Pemeriksaan tautan lokal: tanpa jaringan, tanpa klaim tentang tautan eksternal."""

    def test_valid_local_link_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            (root / "docs").mkdir()
            (root / "docs" / "panduan.md").write_text("# Panduan\n", encoding="utf-8")
            (root / "README.md").write_text(
                f"# Repo\n\n{SUMMARY}\n\nLihat [panduan](docs/panduan.md) dan [status](STATUS.md).\n",
                encoding="utf-8",
            )
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.OK)
        self.assertEqual(problems, [])

    def test_dead_local_link_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            (root / "README.md").write_text(
                f"# Repo\n\n{SUMMARY}\n\nLihat [hilang](docs/tidak-ada.md).\n", encoding="utf-8"
            )
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.MISMATCH)
        self.assertTrue(any("tautan mati" in p and "docs/tidak-ada.md" in p for p in problems), problems)

    def test_link_to_existing_file_outside_repo_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            root = build_repo(parent / "repo")
            (parent / "outside.md").write_text("# outside\\n", encoding="utf-8")
            (root / "README.md").write_text(
                f"# Repo\\n\\n{SUMMARY}\\n\\n[keluar](../outside.md)\\n",
                encoding="utf-8",
            )
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.MISMATCH)
        self.assertTrue(any("keluar dari repo" in p and "../outside.md" in p for p in problems), problems)

    def test_external_and_anchor_links_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            (root / "README.md").write_text(
                f"# Repo\n\n{SUMMARY}\n\n"
                "[situs](https://contoh.example/halaman) [surat](mailto:a@b.c) [jangkar](#bagian) "
                "[data](data:text/plain,halo)\n",
                encoding="utf-8",
            )
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.OK, problems)

    def test_link_inside_code_fence_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            (root / "README.md").write_text(
                f"# Repo\n\n{SUMMARY}\n\n```\n[contoh](tidak-ada.md)\n```\n", encoding="utf-8"
            )
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.OK, problems)

    def test_relative_link_from_subdirectory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            (root / "docs").mkdir()
            (root / "docs" / "catatan.md").write_text("[naik](../README.md)\n", encoding="utf-8")
            code, problems = check_docs.run(root)
            self.assertEqual(code, check_docs.OK, problems)
            (root / "docs" / "catatan.md").write_text("[naik](../hilang.md)\n", encoding="utf-8")
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.MISMATCH)
        self.assertTrue(any("hilang.md" in p for p in problems))

    def test_stub_pointing_to_moved_report_is_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            history = root / "reports" / "history"
            history.mkdir(parents=True)
            (history / "AUDIT-REPORT.md").write_text("# Audit\n", encoding="utf-8")
            (root / "AUDIT-REPORT.md").write_text(
                "Dipindahkan ke [`reports/history/AUDIT-REPORT.md`](reports/history/AUDIT-REPORT.md).\n",
                encoding="utf-8",
            )
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.OK, problems)

    def test_missing_status_page_is_broken(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            (root / "STATUS.md").unlink()
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.BROKEN)
        self.assertTrue(any("STATUS.md" in p for p in problems))

    def test_angle_bracket_link_with_anchor(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            (root / "docs").mkdir()
            (root / "docs" / "guide.md").write_text("# Panduan\n", encoding="utf-8")
            (root / "README.md").write_text(
                f"# Repo\n\n{SUMMARY}\n\nLihat [panduan](<docs/guide.md#setup>).\n", encoding="utf-8"
            )
            code, problems = check_docs.run(root)
            self.assertEqual(code, check_docs.OK, problems)
            self.assertEqual(check_docs.local_link_targets("[x](<docs/guide.md#setup>)"), ["docs/guide.md"])

            (root / "README.md").write_text(
                f"# Repo\n\n{SUMMARY}\n\nLihat [panduan](<docs/hilang.md#setup>).\n", encoding="utf-8"
            )
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.MISMATCH)
        self.assertTrue(any("docs/hilang.md" in p for p in problems), problems)

    def test_title_and_parentheses_and_image_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            (root / "docs").mkdir()
            (root / "assets").mkdir()
            (root / "docs" / "a(1).md").write_text("# Satu\n", encoding="utf-8")
            (root / "assets" / "x.png").write_bytes(b"\x89PNG")
            (root / "README.md").write_text(
                f"# Repo\n\n{SUMMARY}\n\n"
                '[satu](docs/a(1).md) [dua](docs/a(1).md "Judul") ![gambar](assets/x.png)\n',
                encoding="utf-8",
            )
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.OK, problems)
        self.assertEqual(
            check_docs.local_link_targets('[a](docs/x.md "Judul") ![b](assets/y.png)'),
            ["docs/x.md", "assets/y.png"],
        )

    def test_reference_style_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            (root / "docs").mkdir()
            (root / "docs" / "panduan.md").write_text("# Panduan\n", encoding="utf-8")
            (root / "README.md").write_text(
                f"# Repo\n\n{SUMMARY}\n\nLihat [panduan][p].\n\n[p]: docs/panduan.md\n", encoding="utf-8"
            )
            code, problems = check_docs.run(root)
            self.assertEqual(code, check_docs.OK, problems)

            (root / "README.md").write_text(
                f"# Repo\n\n{SUMMARY}\n\nLihat [panduan][p].\n\n[p]: docs/hilang.md\n", encoding="utf-8"
            )
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.MISMATCH)
        self.assertTrue(any("docs/hilang.md" in p for p in problems), problems)

    def test_shortcut_reference_not_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = build_repo(Path(tmp))
            (root / "README.md").write_text(
                f"# Repo\n\n{SUMMARY}\n\nTeks biasa [tanpa tujuan] dan `kode [x](y)` di inline code.\n",
                encoding="utf-8",
            )
            code, problems = check_docs.run(root)
        self.assertEqual(code, check_docs.OK, problems)

    def test_anchor_in_local_link_is_stripped(self):
        self.assertEqual(
            check_docs.local_link_targets("lihat [x](docs/a.md#bagian) dan [y](https://e.x)"),
            ["docs/a.md"],
        )


if __name__ == "__main__":
    unittest.main()
