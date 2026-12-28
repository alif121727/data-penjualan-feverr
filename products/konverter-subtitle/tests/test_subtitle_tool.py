"""Uji subtitle_tool: parsing, konversi, geser, skala, pemecahan baris, pemeriksaan."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import subtitle_tool as tool  # noqa: E402

SRT = """1
00:00:01,000 --> 00:00:03,500
Baris pertama

2
00:00:04,000 --> 00:00:06,250
Baris kedua
"""

VTT = """WEBVTT

00:00:01.000 --> 00:00:03.500
Baris pertama
"""

ASS = """[Script Info]
Title: uji

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:01.00,0:00:03.50,Default,,0,0,0,,Baris pertama\\NKedua
"""


class TimeTests(unittest.TestCase):
    def test_parse_srt_time_with_comma(self):
        self.assertEqual(tool.parse_time("00:01:02,500"), 62.5)

    def test_parse_vtt_time_with_dot(self):
        self.assertEqual(tool.parse_time("00:01:02.500"), 62.5)

    def test_parse_ass_time_with_centiseconds(self):
        self.assertAlmostEqual(tool.parse_time("0:00:01.20"), 1.2)

    def test_parse_time_rejects_garbage(self):
        with self.assertRaises(ValueError):
            tool.parse_time("satu detik")

    def test_format_roundtrip_all_styles(self):
        for style in ("srt", "vtt", "ass"):
            self.assertAlmostEqual(tool.parse_time(tool.format_time(3725.678, style)), 3725.678, places=2)

    def test_format_rejects_negative(self):
        with self.assertRaises(ValueError):
            tool.format_time(-1)


class ParseTests(unittest.TestCase):
    def test_parse_srt_counts_and_text(self):
        cues = tool.parse_srt(SRT)
        self.assertEqual(len(cues), 2)
        self.assertEqual(cues[0].text, "Baris pertama")
        self.assertEqual(cues[1].end, 6.25)

    def test_parse_vtt_ignores_header(self):
        cues = tool.parse_vtt(VTT)
        self.assertEqual(len(cues), 1)
        self.assertEqual(cues[0].start, 1.0)

    def test_parse_ass_converts_newlines(self):
        cues = tool.parse_ass(ASS)
        self.assertEqual(len(cues), 1)
        self.assertEqual(cues[0].text, "Baris pertama\nKedua")

    def test_parse_drops_inline_markup(self):
        cue = tool.parse_srt("1\n00:00:00,000 --> 00:00:01,000\n<font color=\"red\">Halo</font>\n")[0]
        self.assertEqual(cue.text, "Halo")

    def test_detect_format(self):
        self.assertEqual(tool.detect_format(SRT), "srt")
        self.assertEqual(tool.detect_format(VTT), "vtt")
        self.assertEqual(tool.detect_format(ASS), "ass")
        self.assertEqual(tool.detect_format("halo dunia"), "txt")


class RenderTests(unittest.TestCase):
    def test_to_srt_numbering(self):
        text = tool.to_srt(tool.parse_srt(SRT))
        self.assertTrue(text.startswith("1\n00:00:01,000 --> 00:00:03,500"))

    def test_to_vtt_starts_with_header(self):
        self.assertTrue(tool.to_vtt(tool.parse_srt(SRT)).startswith("WEBVTT"))

    def test_to_ass_has_events_and_escaped_newline(self):
        text = tool.to_ass([tool.Cue(1.0, 2.0, "satu\ndua")])
        self.assertIn("[Events]", text)
        self.assertIn("satu\\Ndua", text)

    def test_to_txt_flattens_newlines(self):
        self.assertEqual(tool.to_txt([tool.Cue(0, 1, "a\nb")]), "a b\n")


class TransformTests(unittest.TestCase):
    def test_shift_positive(self):
        cues = tool.shift(tool.parse_srt(SRT), 1.5)
        self.assertEqual(cues[0].start, 2.5)
        self.assertEqual(cues[0].end, 5.0)

    def test_shift_negative_clamps_at_zero(self):
        cues = tool.shift(tool.parse_srt(SRT), -5)
        self.assertEqual(cues[0].start, 0.0)
        self.assertGreater(cues[0].end, cues[0].start)

    def test_scale_changes_duration(self):
        cues = tool.scale(tool.parse_srt(SRT), 2)
        self.assertEqual(cues[1].end, 12.5)

    def test_scale_rejects_zero(self):
        with self.assertRaises(ValueError):
            tool.scale(tool.parse_srt(SRT), 0)

    def test_split_breaks_long_line(self):
        cues = tool.split_long([tool.Cue(0, 6, "a" * 50 + " " + "b" * 50)], max_chars=42)
        self.assertGreater(len(cues), 1)
        self.assertTrue(all(len(cue.text) <= 42 for cue in cues))
        self.assertAlmostEqual(cues[0].start, 0.0)
        self.assertAlmostEqual(cues[-1].end, 6.0)

    def test_split_keeps_short_line(self):
        cues = tool.split_long([tool.Cue(0, 2, "pendek")], max_chars=42)
        self.assertEqual(len(cues), 1)


class CheckTests(unittest.TestCase):
    def test_check_clean_file(self):
        self.assertEqual(tool.check(tool.parse_srt(SRT)), [])

    def test_check_flags_overlap_and_long_duration(self):
        cues = [tool.Cue(0, 10, "panjang"), tool.Cue(5, 6, "tumpang")]
        problems = tool.check(cues)
        self.assertTrue(any("melebihi" in problem for problem in problems))
        self.assertTrue(any("tumpang tindih" in problem for problem in problems))

    def test_check_flags_empty(self):
        self.assertEqual(tool.check([]), ["tidak ada teks subtitle yang terbaca"])


class CliTests(unittest.TestCase):
    def test_cli_convert_writes_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "a.srt"
            target = Path(tmp) / "a.vtt"
            source.write_text(SRT, encoding="utf-8")
            code = tool.main(["convert", "--in", str(source), "--to", "vtt", "--out", str(target)])
            self.assertEqual(code, 0)
            self.assertTrue(target.read_text(encoding="utf-8").startswith("WEBVTT"))

    def test_cli_check_returns_one_on_problem(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "a.srt"
            source.write_text("1\n00:00:00,000 --> 00:00:00,000\n\n", encoding="utf-8")
            self.assertEqual(tool.main(["check", "--in", str(source)]), 1)

    def test_cli_missing_file(self):
        self.assertEqual(tool.main(["check", "--in", "/tmp/tidak-ada-subtitle.srt"]), 2)

    def test_cli_split_then_shift_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "a.srt"
            split = Path(tmp) / "b.srt"
            shifted = Path(tmp) / "c.srt"
            source.write_text("1\n00:00:01,000 --> 00:00:05,000\n" + "kata " * 30 + "\n", encoding="utf-8")
            self.assertEqual(tool.main(["split", "--in", str(source), "--max-chars", "30", "--out", str(split)]), 0)
            self.assertEqual(tool.main(["shift", "--in", str(split), "--seconds", "2", "--out", str(shifted)]), 0)
            cues = tool.parse_srt(shifted.read_text(encoding="utf-8"))
            self.assertAlmostEqual(cues[0].start, 3.0)
            self.assertTrue(all(len(cue.text) <= 30 for cue in cues))

    def test_samples_convert_cleanly(self):
        samples = Path(__file__).resolve().parent.parent / "samples"
        cues = tool.parse_srt((samples / "reels-mentah.srt").read_text(encoding="utf-8"))
        self.assertEqual(len(cues), 4)
        self.assertEqual(tool.check(tool.parse_srt((samples / "reels-bersih.srt").read_text(encoding="utf-8"))), [])


if __name__ == "__main__":
    unittest.main()
