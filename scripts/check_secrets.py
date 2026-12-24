"""Pindai rahasia pada berkas yang terlacak git. Tidak pernah mencetak nilai yang cocok.

    python3 scripts/check_secrets.py            # exit 1 bila ada temuan
    python3 scripts/check_secrets.py --root .   # untuk pengujian

Keluaran hanya `path:baris` supaya nilai rahasia tidak bocor ke log CI.

Cakupan pola: token GitHub (`ghp_`, `gho_`, `github_pat_`), token Gumroad (`gAAAAA`), kunci gaya
OpenAI (`sk-`), AWS access key (`AKIA`/`ASIA`), token Slack (`xox[baprs]-`), JWT tiga bagian,
private key PEM, dan penugasan `api_key`/`access_token`/`password` bernilai panjang. Pola di luar
daftar ini tidak dideteksi; daftar sengaja konservatif agar tidak membanjiri positif palsu.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PATTERNS = (
    re.compile(
        r"(?:api[_-]?key|api[_-]?token|access[_-]?token|client[_-]?secret|password|passwd)"
        r"\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}",
        re.IGNORECASE,
    ),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"gho_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"gAAAAA[A-Za-z0-9_\-]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"ASIA[0-9A-Z]{16}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"eyJ[A-Za-z0-9_\-]{8,}\.eyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)

# Berkas yang sengaja memuat pola di atas (dokumentasi pola, bukan rahasia).
SKIP_PATHS = {
    "scripts/check_secrets.py",
    "tests/test_check_secrets.py",
    ".gitignore",
}
SKIP_SUFFIXES = (".png", ".jpg", ".jpeg", ".gif", ".zip", ".pdf", ".pyc")


def tracked_files(root: Path) -> list[Path]:
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"],
            check=True, capture_output=True, text=True,
        ).stdout
        return [root / name for name in out.split("\0") if name]
    except (subprocess.CalledProcessError, FileNotFoundError):
        return [p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts]


def scan_file(path: Path, root: Path) -> list[tuple[str, int]]:
    rel = path.relative_to(root).as_posix()
    if rel in SKIP_PATHS or rel.endswith(SKIP_SUFFIXES):
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    hits = []
    for number, line in enumerate(text.splitlines(), start=1):
        if any(pattern.search(line) for pattern in PATTERNS):
            hits.append((rel, number))
    return hits


def scan(root: Path, files: list[Path] | None = None) -> list[tuple[str, int]]:
    found: list[tuple[str, int]] = []
    for path in files if files is not None else tracked_files(root):
        found.extend(scan_file(path, root))
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pindai rahasia pada berkas terlacak git")
    parser.add_argument("--root", default=str(ROOT))
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    hits = scan(root)
    for rel, number in hits:
        print(f"TEMUAN {rel}:{number}")
    if hits:
        print(f"{len(hits)} baris menyerupai rahasia. Nilai tidak dicetak. Periksa manual sebelum commit.")
        return 1
    print("tidak ada pola rahasia pada berkas terlacak")
    return 0


if __name__ == "__main__":
    sys.exit(main())
