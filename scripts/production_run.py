"""Jalankan target produksi harian dari `config/production-schedule.json`.

    python3 scripts/production_run.py --list
    python3 scripts/production_run.py                 # tanggal hari ini (Asia/Jakarta)
    python3 scripts/production_run.py --date 2026-12-26
    python3 scripts/production_run.py --date 2026-12-26 --dry-run

Untuk setiap Gig pada jadwal hari itu, skrip memeriksa syarat "siap":

1. `brief.md` ada dan tidak menyisakan placeholder `<...>`;
2. `requirements` dan `faq` bukan salinan set generik yang dipakai banyak Gig lain;
3. ada laporan QA `reports/quality/*-qa-<slug>.md` berstatus PASS;
4. validator tidak menemukan FAIL.

Kalau semua lolos dan status masih `draft`, Gig dipromosikan ke `ready` lewat `promote_gig`.
Hasilnya ditulis ke `reports/production/<tanggal>.md`. Skrip idempoten: menjalankan ulang hari
yang sama tidak mengubah apa pun. Publikasi ke Fiverr tetap manual oleh pemilik.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_products import check_all as check_all_products  # noqa: E402
from gig_paths import STATUS_FOLDER, load_gig  # noqa: E402
from promote_gig import promote  # noqa: E402
from validate_gigs import FAIL, load_config, validate_all  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
JAKARTA = timezone(timedelta(hours=7))
SCHEDULE = Path("config") / "production-schedule.json"
QUALITY_DIR = Path("reports") / "quality"
REPORT_DIR = Path("reports") / "production"
GENERIC_MIN_GIGS = 3
PLACEHOLDER = re.compile(r"<[^>\n]{1,60}>")

OK = 0
BLOCKED = 1
CONFIG_ERROR = 2


def load_schedule(root: Path) -> dict:
    path = root / SCHEDULE
    if not path.exists():
        raise ValueError(f"jadwal tidak ditemukan: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def schedule_dates(schedule: dict) -> list[str]:
    return [day["date"] for day in schedule.get("days", [])]


EXPIRED = 3


def window_state(schedule: dict, day: str) -> tuple[str, str]:
    """Kembalikan (mode, keterangan): `kerja`, `penutupan`, `kedaluwarsa`, atau `sebelum`."""
    window = schedule.get("window", {})
    start, end, deadline = window.get("start"), window.get("end"), window.get("deadline")
    if not (start and end and deadline):
        raise ValueError("jadwal belum memuat window.start/end/deadline")
    if day < start:
        return "sebelum", f"jadwal baru mulai {start}"
    if day <= end:
        return "kerja", f"masa kerja {start} s/d {end}"
    if day <= deadline:
        return "penutupan", f"penutupan {end} s/d {deadline}"
    return "kedaluwarsa", f"tenggat {deadline} sudah lewat"


def day_entry(schedule: dict, day: str) -> dict:
    for entry in schedule.get("days", []):
        if entry.get("date") == day:
            return entry
    raise ValueError(f"tanggal {day} tidak ada di jadwal ({', '.join(schedule_dates(schedule))})")


def gig_dir(root: Path, slug: str) -> Path | None:
    for folder in STATUS_FOLDER.values():
        candidate = root / folder / slug
        if (candidate / "gig.json").exists():
            return candidate
    return None


def generic_sets(root: Path) -> tuple[set[str], set[str]]:
    """Set requirements/FAQ yang dipakai banyak Gig sekaligus — indikasi isi generik hasil impor."""
    requirement_counts: dict[str, list[str]] = {}
    faq_counts: dict[str, list[str]] = {}
    for folder in STATUS_FOLDER.values():
        for gig_file in sorted((root / folder).glob("*/gig.json")):
            gig = json.loads(gig_file.read_text(encoding="utf-8"))
            req_key = "|".join(gig.get("requirements") or [])
            faq_key = "|".join(item.get("q", "") for item in gig.get("faq") or [])
            if req_key:
                requirement_counts.setdefault(req_key, []).append(gig_file.parent.name)
            if faq_key:
                faq_counts.setdefault(faq_key, []).append(gig_file.parent.name)
    generic_req = {key for key, slugs in requirement_counts.items() if len(slugs) >= GENERIC_MIN_GIGS}
    generic_faq = {key for key, slugs in faq_counts.items() if len(slugs) >= GENERIC_MIN_GIGS}
    return generic_req, generic_faq


def brief_problem(directory: Path) -> str | None:
    brief = directory / "brief.md"
    if not brief.exists():
        return "brief.md belum ada"
    text = brief.read_text(encoding="utf-8")
    placeholder = PLACEHOLDER.search(text)
    if placeholder:
        return f"brief.md masih memuat placeholder {placeholder.group(0)}"
    if len(text.strip()) < 200:
        return "brief.md terlalu pendek (<200 karakter)"
    return None


def content_problems(directory: Path, generic: tuple[set[str], set[str]]) -> list[str]:
    gig = load_gig(directory / "gig.json")
    req_key = "|".join(gig.get("requirements") or [])
    faq_key = "|".join(item.get("q", "") for item in gig.get("faq") or [])
    generic_req, generic_faq = generic
    problems = []
    if req_key in generic_req:
        problems.append("requirements masih set generik yang dipakai banyak Gig")
    if faq_key in generic_faq:
        problems.append("FAQ masih set generik yang dipakai banyak Gig")
    return problems


def qa_problem(root: Path, slug: str) -> str | None:
    reports = sorted((root / QUALITY_DIR).glob(f"*qa-{slug}.md"))
    if not reports:
        return f"laporan QA belum ada ({QUALITY_DIR}/<tanggal>-qa-{slug}.md)"
    text = reports[-1].read_text(encoding="utf-8")
    if "PASS" not in text:
        return f"{reports[-1].name} belum menyatakan PASS"
    return None


def validation_problems(root: Path, slug: str) -> list[str]:
    results = validate_all(root, load_config(root / "config" / "fiverr.json"))
    entry = results.get(slug)
    if entry is None:
        return ["Gig tidak ditemukan validator"]
    return [
        f"{issue['field']}: {issue['message']}"
        for issue in entry["issues"]
        if issue["level"] == FAIL
    ]


def check_gig(root: Path, slug: str, generic: tuple[set[str], set[str]]) -> dict:
    directory = gig_dir(root, slug)
    if directory is None:
        return {"slug": slug, "status": "HILANG", "problems": ["folder Gig tidak ada"], "promoted": False}
    gig = load_gig(directory / "gig.json")
    problems = [item for item in (brief_problem(directory), qa_problem(root, slug)) if item]
    problems.extend(content_problems(directory, generic))
    problems.extend(validation_problems(root, slug))
    return {
        "slug": slug,
        "status": gig.get("status", "?"),
        "problems": problems,
        "promoted": False,
    }


def check_product(root: Path, slug: str) -> dict:
    """Produk harus ada, lolos gate, dan punya minimal 8 tes yang lulus."""
    matches = check_all_products(root, [slug])
    if not matches:
        return {"slug": slug, "problems": [f"produk products/{slug}/ belum ada"], "tes": 0}
    info = matches[0]
    return {"slug": slug, "problems": list(info["problems"]), "tes": info.get("jumlah_tes", 0)}


def run_day(root: Path, day: str, dry_run: bool = False) -> dict:
    schedule = load_schedule(root)
    mode, note = window_state(schedule, day)
    if mode in {"sebelum", "kedaluwarsa"}:
        raise ValueError(f"di luar masa berlaku: {note}")
    if mode == "penutupan":
        return {"date": day, "theme": "Penutupan", "mode": mode, "note": note,
                "products": [], "results": [], "closing": True}
    entry = day_entry(schedule, day)
    generic = generic_sets(root)
    products = [check_product(root, slug) for slug in entry.get("products", [])]
    results = []
    for slug in entry.get("slugs", []):
        result = check_gig(root, slug, generic)
        if not result["problems"] and result["status"] == "draft":
            if dry_run:
                result["promoted"] = "rencana"
            else:
                promote(root, slug, "ready")
                result["status"] = "ready"
                result["promoted"] = True
        elif not result["problems"] and result["status"] == "ready":
            result["promoted"] = "sudah"
        results.append(result)
    return {"date": day, "theme": entry.get("theme", ""), "mode": mode, "note": note,
            "products": products, "results": results}


def render_report(run: dict) -> str:
    if run.get("closing"):
        return f"""# Laporan produksi — {run['date']}

Mode: penutupan ({run['note']}).

Masa kerja produk sudah selesai. Tidak ada Gig yang dipromosikan dan tidak ada produk baru
dibuat. Semua pekerjaan hanya verifikasi: jalankan `python3 -m unittest discover -s tests`,
`python3 scripts/check_products.py`, dan perbarui ringkasan minggu.

Publikasi ke Fiverr tetap manual oleh pemilik.
"""
    lines = [
        f"# Laporan produksi — {run['date']}",
        "",
        f"Tema: {run['theme'] or '-'}",
        "",
        "| Gig | Status | Dipromosikan | Catatan |",
        "| --- | --- | --- | --- |",
    ]
    for result in run["results"]:
        notes = "; ".join(result["problems"]) if result["problems"] else "siap"
        promoted = {True: "ya", False: "tidak", "rencana": "rencana", "sudah": "sudah"}[result["promoted"]]
        lines.append(f"| `{result['slug']}` | {result['status']} | {promoted} | {notes} |")
    blocked = [result for result in run["results"] if result["problems"]]
    lines += ["", f"Ringkas: {len(run['results']) - len(blocked)}/{len(run['results'])} Gig lolos semua syarat."]
    if run.get("products"):
        lines.append("")
    for product in run.get("products", []):
        state = "GAGAL" if product["problems"] else "siap"
        lines.append(f"Produk hari ini: `{product['slug']}` — {state} ({product['tes']} tes).")
        for problem in product["problems"]:
            lines.append(f"- {problem}")
    if blocked:
        lines += ["", "## Blocker", ""]
        lines += [f"- `{result['slug']}`: {'; '.join(result['problems'])}" for result in blocked]
    lines += ["", "Publikasi ke Fiverr tetap manual oleh pemilik.", ""]
    return "\n".join(lines)


def write_report(root: Path, run: dict) -> Path:
    path = root / REPORT_DIR / f"{run['date']}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_report(run), encoding="utf-8")
    return path


def today_jakarta() -> str:
    return datetime.now(JAKARTA).date().isoformat()


def check_schedule(schedule: dict) -> list[str]:
    problems = []
    days = schedule.get("days") or []
    if not days:
        return ["jadwal tidak punya entri hari"]
    dates = [day["date"] for day in days]
    if dates != sorted(dates):
        problems.append("tanggal jadwal tidak berurutan")
    for earlier, later in zip(dates, dates[1:]):
        if date.fromisoformat(later) - date.fromisoformat(earlier) != timedelta(days=1):
            problems.append(f"jarak tanggal {earlier} -> {later} bukan 1 hari")
    slugs = [slug for day in days for slug in day.get("slugs", [])]
    if len(slugs) != len(set(slugs)):
        problems.append("ada Gig yang dijadwalkan dua kali")
    products = [slug for day in days for slug in day.get("products", [])]
    if len(products) != len(set(products)):
        problems.append("ada produk yang dijadwalkan dua kali")
    window = schedule.get("window", {})
    for key in ("start", "end", "deadline"):
        if not window.get(key):
            problems.append(f"window.{key} belum diisi")
    if window.get("start") and window.get("end") and window["start"] > window["end"]:
        problems.append("window.start setelah window.end")
    if window.get("end") and window.get("deadline") and window["deadline"] < window["end"]:
        problems.append("window.deadline sebelum window.end")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Jalankan target produksi harian dari jadwal")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--date", default=None, help="YYYY-MM-DD (default: hari ini Asia/Jakarta)")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--list", action="store_true", help="cetak jadwal minggu")
    parser.add_argument("--check-schedule", action="store_true", help="periksa bentuk jadwal saja")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    try:
        schedule = load_schedule(root)
        if args.list:
            for day in schedule["days"]:
                print(f"{day['date']} | {day.get('theme','-'):28} | {', '.join(day.get('slugs', []))}")
            return OK
        problems = check_schedule(schedule)
        if problems:
            for problem in problems:
                print(f"JADWAL TIDAK VALID {problem}")
            return CONFIG_ERROR
        if args.check_schedule:
            window = schedule.get("window", {})
            print(f"jadwal valid: {len(schedule['days'])} hari "
                  f"(kerja {window.get('start')} s/d {window.get('end')}, tenggat {window.get('deadline')})")
            return OK
        run = run_day(root, args.date or today_jakarta(), dry_run=args.dry_run)
    except ValueError as exc:
        print(f"tidak bisa dijalankan: {exc}", file=sys.stderr)
        return EXPIRED if "di luar masa berlaku" in str(exc) else CONFIG_ERROR

    if not args.dry_run:
        path = write_report(root, run)
        print(f"laporan: {path.relative_to(root).as_posix()}")
    if run.get("closing"):
        print(f"PENUTUPAN {run['date']}: {run['note']} — tanpa Gig/produk baru")
        print(json.dumps({"tanggal": run["date"], "mode": "penutupan", "blocker": 0}, ensure_ascii=False))
        return OK
    for result in run["results"]:
        state = "BLOCKED" if result["problems"] else "OK"
        print(f"{state:8} {result['slug']:34} status={result['status']:6} promosi={result['promoted']}")
        for problem in result["problems"]:
            print(f"         - {problem}")
    for product in run.get("products", []):
        state = "BLOCKED" if product["problems"] else "OK"
        print(f"{state:8} produk:{product['slug']:24} tes={product['tes']}")
        for problem in product["problems"]:
            print(f"         - {problem}")
    blocked = sum(1 for result in run["results"] if result["problems"])
    blocked += sum(1 for product in run.get("products", []) if product["problems"])
    print(json.dumps({"tanggal": run["date"], "gig": len(run["results"]), "blocker": blocked}, ensure_ascii=False))
    return OK if blocked == 0 else BLOCKED


if __name__ == "__main__":
    sys.exit(main())
