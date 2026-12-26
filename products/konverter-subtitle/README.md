# Subtitle Converter — SRT, VTT, ASS, TXT

Convert, retime, split, and quality-check subtitle files with one small command line tool.
No installation, no account, no internet connection. Python 3.9 or newer is the only requirement.

## Product Overview

Editors lose hours fixing subtitles: a video comes back from a client with timings off by two seconds,
a platform rejects the SRT, or a line is too long to read on a phone. This tool fixes those problems
without opening a video editor.

## What's Included

| File | Purpose |
| --- | --- |
| `subtitle_tool.py` | the whole tool, single file, standard library only |
| `tests/test_subtitle_tool.py` | 29 automated tests |
| `samples/reels-mentah.srt` | messy sample: long lines, one line shown for 9 seconds |
| `samples/reels-bersih.srt` | same file after `split`, verified clean |
| `samples/reels-mentah.vtt`, `samples/reels-mentah.ass` | converted output examples |
| `samples/reels-transkrip.txt` | plain transcript output |
| `CHANGELOG.md`, `LICENSE.txt` | version history and license |

## Features

- Convert between SRT, WebVTT, ASS, and plain text transcript.
- Shift all timings by a number of seconds, positive or negative, clamped at zero.
- Scale timings by a factor, for footage that was sped up or slowed down.
- Split long lines by character count and maximum on-screen duration, including overlong single words.
- Quality check: overlap, zero or negative duration, lines that stay too long, empty text.
- Removes styling tags (`<font>`, `{\an8}`) and keeps the readable text.
- Reads UTF-8 (with or without BOM), falls back to cp1252 and latin-1 for old files.

## Specifications

- Formats: SRT, WebVTT, ASS (dialogue lines only), TXT.
- Time precision: milliseconds for SRT/VTT, centiseconds for ASS.
- Encoding output: UTF-8, no BOM.
- Works on Windows, macOS, and Linux.

## Requirements

- Python 3.9 or newer. Nothing else.

## Installation

Copy the folder anywhere. Run the tool from that folder:

```bash
python3 subtitle_tool.py check --in samples/reels-mentah.srt
```

On Windows use `python` instead of `python3` if that is how Python is installed.

## How to Use

```bash
# 1. Convert SRT to WebVTT for a web player
python3 subtitle_tool.py convert --in samples/reels-mentah.srt --to vtt --out samples/reels-mentah.vtt

# 2. Move every line 1.5 seconds earlier
python3 subtitle_tool.py shift --in video.srt --seconds -1.5 --out video-fixed.srt

# 3. Footage played 4% faster
python3 subtitle_tool.py scale --in video.srt --factor 0.96 --out video-fast.srt

# 4. Break long lines for phone screens
python3 subtitle_tool.py split --in samples/reels-mentah.srt --max-chars 42 --out samples/reels-bersih.srt

# 5. Find problems before uploading
python3 subtitle_tool.py check --in samples/reels-bersih.srt --max-chars 42
```

## Examples

Sample run on the messy file, before and after:

```text
$ python3 subtitle_tool.py check --in samples/reels-mentah.srt
4 baris diperiksa, 4 masalah
  - baris 1: 117 karakter, melebihi 42
  - baris 2: 57 karakter, melebihi 42
  - baris 4: tampil 9.2 detik, melebihi 7.0 detik
  - baris 4: 80 karakter, melebihi 42

$ python3 subtitle_tool.py split --in samples/reels-mentah.srt --max-chars 42 --out samples/reels-bersih.srt
4 baris masuk, 8 baris keluar -> samples/reels-bersih.srt

$ python3 subtitle_tool.py check --in samples/reels-bersih.srt --max-chars 42
8 baris diperiksa, 0 masalah
```

`check` exits with code 0 when the file is clean and 1 when it finds a problem, so it can be used in
a script or a pre-upload step.

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `berkas tidak ditemukan` | wrong path | run from the folder that contains the file, or pass a full path |
| `waktu tidak dikenali` | broken timestamp in the source | open the file in a text editor and fix the line format `00:00:01,000 --> 00:00:02,000` |
| Output looks empty | the source had no `-->` lines | check the file really is a subtitle file, not a video |
| Indonesian messages | the tool reports in Indonesian | the messages are informational only; the output files are standard formats |

## Batas Produk (Limits)

- Works on subtitle text files only. It does not burn subtitles into video and does not transcribe
  audio; transcription is a separate service.
- ASS support covers dialogue lines, timing, and basic style. Complex karaoke effects, drawings, and
  multiple style sheets are read as plain text.
- Automatic line splitting respects character count and duration, not the language's grammar, so a
  human still reviews the result.
- No OCR from burned-in subtitles.

## License

MIT for the buyer, see `LICENSE.txt`. You may use it for client work, modify it, and ship it inside
your own projects. You may not resell the tool itself as a competing product.

## Support

Send the file that fails plus the command you ran, through the Fiverr order page. Bug fixes are free
within the revision limit of your package.

## Version

1.0.0 — 2026-12-27
