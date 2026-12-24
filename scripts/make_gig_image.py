"""Render gambar Gig (cover 1280x769 + thumbnail 550x370) memakai Chromium headless.

    python3 scripts/make_gig_image.py --slug generator-slip-gaji \\
        --eyebrow "ALAT EXCEL" --title "Generator Slip Gaji Otomatis" \\
        --bullet "Slip gaji PDF dari satu file Excel" --bullet "Rumus pajak & potongan siap pakai" \\
        --price "Mulai $19"

Butuh Chromium di PATH (default /usr/bin/chromium).
"""

from __future__ import annotations

import argparse
import html
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gig_paths import GIG_ROOTS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CHROMIUM = "/usr/bin/chromium"
COVER = (1280, 769)
THUMB = (550, 370)


def chromium_path() -> str:
    for candidate in (DEFAULT_CHROMIUM, shutil.which("chromium") or "", shutil.which("chromium-browser") or "", shutil.which("google-chrome") or ""):
        if candidate and Path(candidate).exists():
            return candidate
    raise RuntimeError("Chromium tidak ditemukan; pasang chromium atau ubah DEFAULT_CHROMIUM")


def build_html(title: str, eyebrow: str, bullets: list[str], price: str, footer: str, width: int, height: int) -> str:
    bullet_html = "".join(f"<li>{html.escape(item)}</li>" for item in bullets[:3])
    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: {width}px; height: {height}px; }}
  body {{
    font-family: "DejaVu Sans", Arial, sans-serif;
    background: radial-gradient(120% 120% at 15% 0%, #145347 0%, #0F3D33 55%, #092C25 100%);
    color: #FCFBF8; padding: {int(height * 0.09)}px {int(width * 0.07)}px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .eyebrow {{ font-size: {int(height * 0.028)}px; letter-spacing: .22em; text-transform: uppercase; color: #F2C94C; }}
  h1 {{ font-size: {int(height * 0.085)}px; line-height: 1.1; margin-top: {int(height * 0.03)}px; max-width: 92%; }}
  ul {{ list-style: none; margin-top: {int(height * 0.04)}px; }}
  li {{ font-size: {int(height * 0.033)}px; color: #DCE4DA; margin-bottom: {int(height * 0.018)}px; padding-left: {int(height * 0.055)}px; position: relative; }}
  li::before {{ content: "->"; position: absolute; left: 0; color: #D9B75B; font-weight: 700; }}
  .bottom {{ display: flex; align-items: center; justify-content: space-between; }}
  .price {{ background: #F2C94C; color: #0F3D33; font-weight: 700; font-size: {int(height * 0.036)}px; padding: {int(height * 0.018)}px {int(height * 0.035)}px; border-radius: 999px; }}
  .footer {{ font-size: {int(height * 0.024)}px; color: #82968D; letter-spacing: .12em; text-transform: uppercase; }}
</style>
</head>
<body>
  <div>
    <div class="eyebrow">{html.escape(eyebrow)}</div>
    <h1>{html.escape(title)}</h1>
    <ul>{bullet_html}</ul>
  </div>
  <div class="bottom">
    <div class="price">{html.escape(price)}</div>
    <div class="footer">{html.escape(footer)}</div>
  </div>
</body>
</html>
"""


def png_dimensions(path: Path) -> tuple[int, int]:
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise RuntimeError(f"{path} bukan file PNG yang valid")
    return struct.unpack(">II", header[16:24])


def render(html_text: str, out_path: Path, size: tuple[int, int]) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "gig.html"
        page.write_text(html_text, encoding="utf-8")
        command = [
            chromium_path(),
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            f"--window-size={size[0]},{size[1]}",
            f"--screenshot={out_path}",
            page.as_uri(),
        ]
        result = subprocess.run(command, capture_output=True, text=True, timeout=120)
    if not out_path.exists():
        raise RuntimeError(f"Chromium gagal merender: {result.stderr[-400:]}")
    width, height = png_dimensions(out_path)
    if (width, height) != size:
        raise RuntimeError(f"ukuran hasil {width}x{height}, seharusnya {size[0]}x{size[1]}")
    return out_path


def make_images(out_dir: Path, title: str, eyebrow: str, bullets: list[str], price: str, footer: str) -> dict:
    cover_path = out_dir / "gig-cover-1280x769.png"
    thumb_path = out_dir / "gig-thumb-550x370.png"
    render(build_html(title, eyebrow, bullets, price, footer, *COVER), cover_path, COVER)
    render(build_html(title, eyebrow, bullets, price, footer, *THUMB), thumb_path, THUMB)
    return {"cover": str(cover_path), "thumb": str(thumb_path)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render cover dan thumbnail Gig Fiverr")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--slug", default=None, help="Simpan ke folder Gig (gigs/<status>/<slug>/assets/)")
    parser.add_argument("--out-dir", default=None)
    parser.add_argument("--title", required=True)
    parser.add_argument("--eyebrow", default="FILE SIAP PAKAI")
    parser.add_argument("--bullet", action="append", default=[])
    parser.add_argument("--price", default="Mulai $19")
    parser.add_argument("--footer", default="Dikirim lewat order Fiverr")
    args = parser.parse_args(argv)

    if args.out_dir:
        out_dir = Path(args.out_dir)
    elif args.slug:
        root = Path(args.root)
        matches = [root / gig_root / args.slug for gig_root in GIG_ROOTS if (root / gig_root / args.slug).is_dir()]
        if not matches:
            parser.error(f"Gig '{args.slug}' tidak ditemukan di gigs/")
        out_dir = matches[0] / "assets"
    else:
        parser.error("pakai --slug atau --out-dir")

    try:
        paths = make_images(out_dir, args.title, args.eyebrow, args.bullet, args.price, args.footer)
    except RuntimeError as exc:
        print(f"gagal: {exc}", file=sys.stderr)
        return 1
    for label, value in paths.items():
        print(f"{label}: {value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
