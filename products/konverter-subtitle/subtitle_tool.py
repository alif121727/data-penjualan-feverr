"""Subtitle Converter — SRT, VTT, and ASS in one small tool. No dependencies beyond Python 3.9+.

    python3 subtitle_tool.py convert --in video.srt --to vtt --out video.vtt
    python3 subtitle_tool.py shift --in video.srt --seconds -1.5 --out shifted.srt
    python3 subtitle_tool.py scale --in video.srt --factor 1.04 --out faster.srt
    python3 subtitle_tool.py split --in video.srt --max-chars 42 --out split.srt
    python3 subtitle_tool.py check --in video.srt
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, replace
from pathlib import Path

VERSION = "1.0.0"
FORMATS = ("srt", "vtt", "ass", "txt")
TIME_RE = re.compile(r"^(?:(?P<h>\d+):)?(?P<m>\d{1,2}):(?P<s>\d{1,2})(?:[,.](?P<ms>\d{1,3}))?$")
TAG_RE = re.compile(r"<[^>]+>|\{\\[^}]*\}")
INDEX_RE = re.compile(r"^\d+$")
ASS_NEWLINE = "\\N"


@dataclass(frozen=True)
class Cue:
    start: float
    end: float
    text: str

    @property
    def duration(self) -> float:
        return round(self.end - self.start, 3)


def parse_time(value: str) -> float:
    """Parse 00:00:01,200 / 00:00:01.200 / 0:00:01.20 / 1:02.5 into seconds."""
    match = TIME_RE.match(value.strip())
    if not match:
        raise ValueError(f"waktu tidak dikenali: {value!r}")
    hours = int(match.group("h") or 0)
    minutes = int(match.group("m"))
    seconds = int(match.group("s"))
    fraction = match.group("ms") or "0"
    millis = int(fraction.ljust(3, "0")[:3])
    return round(hours * 3600 + minutes * 60 + seconds + millis / 1000, 3)


def format_time(seconds: float, style: str = "srt") -> str:
    if seconds < 0:
        raise ValueError("waktu negatif tidak bisa ditulis")
    if style == "ass":
        centis = int(round(seconds * 100))
        hours, rest = divmod(centis, 360_000)
        minutes, rest = divmod(rest, 6_000)
        whole, centis = divmod(rest, 100)
        return f"{hours:d}:{minutes:02d}:{whole:02d}.{centis:02d}"
    total = int(round(seconds * 1000))
    hours, rest = divmod(total, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    whole, millis = divmod(rest, 1000)
    if style == "srt":
        return f"{hours:02d}:{minutes:02d}:{whole:02d},{millis:03d}"
    if style == "vtt":
        return f"{hours:02d}:{minutes:02d}:{whole:02d}.{millis:03d}"
    raise ValueError(f"format waktu tidak dikenal: {style}")


def clean_text(text: str) -> str:
    return TAG_RE.sub("", text).strip()


def _blocks(payload: str) -> list[list[str]]:
    normalized = payload.replace("\r\n", "\n").replace("\r", "\n")
    return [block.split("\n") for block in re.split(r"\n\s*\n", normalized) if block.strip()]


def _cue_from_timing(lines: list[str]) -> Cue:
    start_raw, end_raw = [part.strip() for part in lines[0].split("-->")[:2]]
    return Cue(parse_time(start_raw.split()[0]), parse_time(end_raw.split()[0]), clean_text("\n".join(lines[1:])))


def parse_srt(payload: str) -> list[Cue]:
    cues = []
    for block in _blocks(payload.lstrip("\ufeff")):
        lines = [line for line in block if line.strip()]
        if not lines:
            continue
        if INDEX_RE.match(lines[0].strip()):
            lines = lines[1:]
        if lines and "-->" in lines[0]:
            cues.append(_cue_from_timing(lines))
    return cues


def parse_vtt(payload: str) -> list[Cue]:
    text = re.sub(r"^WEBVTT[^\n]*\n", "", payload.lstrip("\ufeff"))
    cues = []
    for block in _blocks(text):
        lines = [line for line in block if line.strip() and not line.strip().startswith("NOTE")]
        if lines and "-->" in lines[0]:
            cues.append(_cue_from_timing(lines))
    return cues


def parse_ass(payload: str) -> list[Cue]:
    cues = []
    in_events = False
    for raw in payload.replace("\r\n", "\n").split("\n"):
        line = raw.strip()
        if line.startswith("["):
            in_events = line.lower().startswith("[events]")
            continue
        if not in_events or not line.lower().startswith("dialogue:"):
            continue
        fields = line.split(":", 1)[1].split(",", 9)
        if len(fields) < 10:
            continue
        text = fields[9].replace(ASS_NEWLINE, "\n").replace("\\n", "\n")
        cues.append(Cue(parse_time(fields[1]), parse_time(fields[2]), clean_text(text)))
    return cues


def parse(payload: str, fmt: str) -> list[Cue]:
    if fmt == "srt":
        return parse_srt(payload)
    if fmt == "vtt":
        return parse_vtt(payload)
    if fmt == "ass":
        return parse_ass(payload)
    if fmt == "txt":
        return [Cue(0, 0, line.strip()) for line in payload.split("\n") if line.strip()]
    raise ValueError(f"format tidak dikenal: {fmt}")


def to_srt(cues: list[Cue]) -> str:
    blocks = [
        f"{index}\n{format_time(cue.start)} --> {format_time(cue.end)}\n{cue.text}"
        for index, cue in enumerate(cues, start=1)
    ]
    return "\n\n".join(blocks) + "\n"


def to_vtt(cues: list[Cue]) -> str:
    blocks = [
        f"{format_time(cue.start, 'vtt')} --> {format_time(cue.end, 'vtt')}\n{cue.text}" for cue in cues
    ]
    return "WEBVTT\n\n" + "\n\n".join(blocks) + "\n"


def to_ass(cues: list[Cue], title: str = "ALIF Digital Studio") -> str:
    header = [
        "[Script Info]",
        f"Title: {title}",
        "ScriptType: v4.00+",
        "WrapStyle: 0",
        "PlayResX: 1920",
        "PlayResY: 1080",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Default,DejaVu Sans,64,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,"
        "1,3,1,2,80,80,60,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    lines = [
        f"Dialogue: 0,{format_time(cue.start, 'ass')},{format_time(cue.end, 'ass')},Default,,0,0,0,,"
        f"{cue.text.replace(chr(10), ASS_NEWLINE)}"
        for cue in cues
    ]
    return "\n".join(header + lines) + "\n"


def to_txt(cues: list[Cue]) -> str:
    return "\n".join(cue.text.replace("\n", " ") for cue in cues) + "\n"


def render(cues: list[Cue], fmt: str) -> str:
    if fmt == "srt":
        return to_srt(cues)
    if fmt == "vtt":
        return to_vtt(cues)
    if fmt == "ass":
        return to_ass(cues)
    if fmt == "txt":
        return to_txt(cues)
    raise ValueError(f"format tidak dikenal: {fmt}")


def shift(cues: list[Cue], seconds: float) -> list[Cue]:
    shifted = []
    for cue in cues:
        start = max(0.0, round(cue.start + seconds, 3))
        end = max(start + 0.001, round(cue.end + seconds, 3))
        shifted.append(replace(cue, start=start, end=end))
    return shifted


def scale(cues: list[Cue], factor: float) -> list[Cue]:
    if factor <= 0:
        raise ValueError("factor harus lebih dari 0")
    return [replace(cue, start=round(cue.start * factor, 3), end=round(cue.end * factor, 3)) for cue in cues]


def split_long(cues: list[Cue], max_chars: int = 42, max_seconds: float = 7.0) -> list[Cue]:
    if max_chars < 10:
        raise ValueError("max_chars minimal 10")
    result: list[Cue] = []
    for cue in cues:
        text = " ".join(cue.text.split())
        if len(text) <= max_chars and cue.duration <= max_seconds:
            result.append(replace(cue, text=text))
            continue
        chunks: list[str] = []
        current = ""
        words: list[str] = []
        for word in text.split(" "):
            while len(word) > max_chars:
                words.append(word[:max_chars])
                word = word[max_chars:]
            words.append(word)
        for word in words:
            candidate = f"{current} {word}".strip()
            if current and len(candidate) > max_chars:
                chunks.append(current)
                current = word
            else:
                current = candidate
        if current:
            chunks.append(current)
        duration = cue.duration / len(chunks) if chunks else cue.duration
        for index, chunk in enumerate(chunks):
            start = round(cue.start + index * duration, 3)
            end = round(min(cue.end, start + duration), 3)
            result.append(Cue(start, end, chunk))
    return result


def check(cues: list[Cue], max_chars: int = 42, max_seconds: float = 7.0) -> list[str]:
    if not cues:
        return ["tidak ada teks subtitle yang terbaca"]
    problems: list[str] = []
    previous_end = -1.0
    for index, cue in enumerate(cues, start=1):
        if cue.start < 0 or cue.end < 0:
            problems.append(f"baris {index}: waktu negatif")
        if cue.end <= cue.start:
            problems.append(f"baris {index}: durasi tidak masuk akal ({cue.start} - {cue.end})")
        if cue.start < previous_end - 0.001:
            problems.append(f"baris {index}: mulai sebelum baris sebelumnya selesai (tumpang tindih)")
        if cue.duration > max_seconds + 0.001:
            problems.append(f"baris {index}: tampil {cue.duration} detik, melebihi {max_seconds} detik")
        if len(cue.text) > max_chars:
            problems.append(f"baris {index}: {len(cue.text)} karakter, melebihi {max_chars}")
        if not cue.text.strip():
            problems.append(f"baris {index}: teks kosong")
        previous_end = max(previous_end, cue.end)
    return problems


def read(path: Path) -> str:
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"tidak bisa membaca {path}")


def detect_format(payload: str) -> str:
    head = payload.lstrip("\ufeff").lstrip()
    if head.upper().startswith("WEBVTT"):
        return "vtt"
    if "[Script Info]" in payload or "[Events]" in payload:
        return "ass"
    if "-->" in payload:
        return "srt"
    return "txt"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Konversi subtitle SRT / VTT / ASS / TXT")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_common(target: argparse.ArgumentParser) -> None:
        target.add_argument("--in", dest="source", required=True, type=Path)
        target.add_argument("--out", dest="target", type=Path)

    convert_cmd = sub.add_parser("convert", help="ganti format")
    add_common(convert_cmd)
    convert_cmd.add_argument("--to", required=True, choices=FORMATS)

    shift_cmd = sub.add_parser("shift", help="geser waktu")
    add_common(shift_cmd)
    shift_cmd.add_argument("--seconds", type=float, required=True)

    scale_cmd = sub.add_parser("scale", help="skalakan waktu")
    add_common(scale_cmd)
    scale_cmd.add_argument("--factor", type=float, required=True)

    split_cmd = sub.add_parser("split", help="pecah baris panjang")
    add_common(split_cmd)
    split_cmd.add_argument("--max-chars", type=int, default=42)
    split_cmd.add_argument("--max-seconds", type=float, default=7.0)
    split_cmd.add_argument("--to", default=None, choices=FORMATS)

    check_cmd = sub.add_parser("check", help="periksa kualitas subtitle")
    add_common(check_cmd)
    check_cmd.add_argument("--max-chars", type=int, default=42)
    check_cmd.add_argument("--max-seconds", type=float, default=7.0)

    args = parser.parse_args(argv)
    source: Path = args.source
    if not source.exists():
        print(f"berkas tidak ditemukan: {source}", file=sys.stderr)
        return 2

    payload = read(source)
    source_format = source.suffix.lstrip(".").lower()
    if source_format not in FORMATS:
        source_format = detect_format(payload)
    cues = parse(payload, source_format)

    if args.command == "check":
        problems = check(cues, args.max_chars, args.max_seconds)
        print(f"{len(cues)} baris diperiksa, {len(problems)} masalah")
        for problem in problems:
            print(f"  - {problem}")
        return 0 if not problems else 1

    if args.command == "convert":
        fmt = args.to
        result: list[Cue] = cues
    elif args.command == "shift":
        fmt = source_format
        result = shift(cues, args.seconds)
    elif args.command == "scale":
        fmt = source_format
        result = scale(cues, args.factor)
    else:
        fmt = args.to or source_format
        result = split_long(cues, args.max_chars, args.max_seconds)

    target: Path = args.target or source.with_suffix(f".{fmt}")
    target.write_text(render(result, fmt), encoding="utf-8")
    print(f"{len(cues)} baris masuk, {len(result)} baris keluar -> {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
