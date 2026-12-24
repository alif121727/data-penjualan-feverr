"""Validator draft Gig Fiverr (gigs/drafts, gigs/approved, gigs/published).

Aturan diambil dari config/fiverr.json supaya mudah disesuaikan.
Exit code 1 kalau ada temuan FAIL, 0 kalau hanya WARN/tanpa temuan.

    python3 scripts/validate_gigs.py
    python3 scripts/validate_gigs.py --slug generator-slip-gaji --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gig_paths import GIG_ROOTS, STATUS_FOLDER, iter_gig_files  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "fiverr.json"
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

FAIL = "FAIL"
WARN = "WARN"


def load_config(path: Path | None = None) -> dict:
    with open(path or CONFIG_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def load_json(path: Path) -> dict:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _issue(level: str, field: str, message: str) -> dict:
    return {"level": level, "field": field, "message": message}


def validate_gig(gig: dict, config: dict, base_dir: Path | None = None) -> list[dict]:
    limits = config["limits"]
    statuses = config["statuses"]
    package_order = config["package_order"]
    issues: list[dict] = []

    slug = str(gig.get("slug") or "")
    if not SLUG_PATTERN.match(slug):
        issues.append(_issue(FAIL, "slug", "slug harus huruf kecil, angka, dan tanda hubung"))

    status = gig.get("status")
    if status not in statuses:
        issues.append(_issue(FAIL, "status", f"status harus salah satu dari {', '.join(statuses)}"))

    title = str(gig.get("title") or "").strip()
    if len(title) < limits["title_min"]:
        issues.append(_issue(FAIL, "title", f"judul minimal {limits['title_min']} karakter (sekarang {len(title)})"))
    elif len(title) > limits["title_max"]:
        issues.append(_issue(FAIL, "title", f"judul maksimal {limits['title_max']} karakter (sekarang {len(title)})"))

    description = str(gig.get("description") or "").strip()
    if len(description) < limits["description_min"]:
        issues.append(_issue(FAIL, "description", f"deskripsi minimal {limits['description_min']} karakter (sekarang {len(description)})"))
    elif len(description) > limits["description_max"]:
        issues.append(_issue(FAIL, "description", f"deskripsi maksimal {limits['description_max']} karakter (sekarang {len(description)})"))

    tags = gig.get("tags") or []
    if not isinstance(tags, list) or not tags:
        issues.append(_issue(FAIL, "tags", "isi minimal satu tag pencarian"))
        tags = []
    if len(tags) > limits["tags_max"]:
        issues.append(_issue(FAIL, "tags", f"maksimal {limits['tags_max']} tag (sekarang {len(tags)})"))
    lowered = [str(tag).strip().lower() for tag in tags]
    if len(set(lowered)) != len(lowered):
        issues.append(_issue(FAIL, "tags", "ada tag duplikat"))
    for tag in tags:
        tag_text = str(tag).strip()
        if not tag_text:
            issues.append(_issue(FAIL, "tags", "ada tag kosong"))
        elif len(tag_text) > limits["tag_max_len"]:
            issues.append(_issue(FAIL, "tags", f"tag '{tag_text}' lebih dari {limits['tag_max_len']} karakter"))

    packages = gig.get("packages") or {}
    if not isinstance(packages, dict) or not packages:
        issues.append(_issue(FAIL, "packages", "minimal paket basic harus ada"))
        packages = {}
    unknown = [name for name in packages if name not in package_order]
    if unknown:
        issues.append(_issue(FAIL, "packages", f"nama paket tidak dikenal: {', '.join(sorted(unknown))}"))
    if "basic" not in packages:
        issues.append(_issue(FAIL, "packages", "paket basic wajib ada"))
    if len(packages) > limits["packages_max"]:
        issues.append(_issue(FAIL, "packages", f"maksimal {limits['packages_max']} paket"))

    prices: list[tuple[int, str]] = []
    for name in package_order:
        package = packages.get(name)
        if not package:
            continue
        prefix = f"packages.{name}"
        label = str(package.get("name") or "").strip()
        if not label:
            issues.append(_issue(FAIL, prefix, "nama paket kosong"))
        elif len(label) > limits["package_name_max"]:
            issues.append(_issue(FAIL, prefix, f"nama paket maksimal {limits['package_name_max']} karakter"))
        desc = str(package.get("description") or "").strip()
        if not desc:
            issues.append(_issue(FAIL, prefix, "deskripsi paket kosong"))
        elif len(desc) > limits["package_description_max"]:
            issues.append(_issue(FAIL, prefix, f"deskripsi paket maksimal {limits['package_description_max']} karakter"))
        price = package.get("price_usd")
        if not isinstance(price, (int, float)):
            issues.append(_issue(FAIL, prefix, "harga harus angka (USD)"))
        elif price < limits["price_min_usd"] or price > limits["price_max_usd"]:
            issues.append(_issue(FAIL, prefix, f"harga harus {limits['price_min_usd']}-{limits['price_max_usd']} USD"))
        else:
            prices.append((int(price), name))
        days = package.get("delivery_days")
        if not isinstance(days, int) or not (limits["delivery_days_min"] <= days <= limits["delivery_days_max"]):
            issues.append(_issue(FAIL, prefix, f"waktu pengiriman harus {limits['delivery_days_min']}-{limits['delivery_days_max']} hari"))
        revisions = package.get("revisions", 0)
        if not isinstance(revisions, int) or revisions < 0 or revisions > limits["revisions_max"]:
            issues.append(_issue(FAIL, prefix, f"revisi harus 0-{limits['revisions_max']}"))

    for (lower_price, lower_name), (higher_price, higher_name) in zip(prices, prices[1:]):
        if higher_price < lower_price:
            issues.append(
                _issue(
                    FAIL,
                    "packages",
                    f"harga {higher_name} (${higher_price}) tidak boleh lebih murah dari {lower_name} (${lower_price})",
                )
            )

    requirements = gig.get("requirements") or []
    if not isinstance(requirements, list) or not requirements:
        issues.append(_issue(WARN, "requirements", "belum ada pertanyaan requirements"))
    elif len(requirements) > limits["requirements_max"]:
        issues.append(_issue(FAIL, "requirements", f"maksimal {limits['requirements_max']} pertanyaan"))
    else:
        for index, item in enumerate(requirements, start=1):
            if not str(item or "").strip():
                issues.append(_issue(FAIL, "requirements", f"pertanyaan ke-{index} kosong"))

    faq = gig.get("faq") or []
    if len(faq) > limits["faq_max"]:
        issues.append(_issue(FAIL, "faq", f"maksimal {limits['faq_max']} FAQ"))
    for index, item in enumerate(faq, start=1):
        question = str((item or {}).get("q") or "").strip()
        answer = str((item or {}).get("a") or "").strip()
        if not question or not answer:
            issues.append(_issue(FAIL, "faq", f"FAQ ke-{index} harus punya pertanyaan dan jawaban"))
        else:
            if len(question) > limits["faq_question_max"]:
                issues.append(_issue(WARN, "faq", f"pertanyaan FAQ ke-{index} panjang ({len(question)} karakter)"))
            if len(answer) > limits["faq_answer_max"]:
                issues.append(_issue(WARN, "faq", f"jawaban FAQ ke-{index} panjang ({len(answer)} karakter)"))

    images = gig.get("images") or {}
    for key, value in images.items():
        if not value:
            continue
        if base_dir and not (Path(base_dir) / value).exists():
            issues.append(_issue(WARN, f"images.{key}", f"file {value} belum ada di paket produk"))

    if status in {"ready", "live"}:
        for field, level in (("title", FAIL), ("description", FAIL), ("tags", FAIL), ("packages", FAIL)):
            if any(issue["field"].startswith(field) and issue["level"] == FAIL for issue in issues):
                issues.append(_issue(level, field, f"status {status} tidak boleh selama {field} masih bermasalah"))

    return issues


def validate_all(root: Path | None = None, config: dict | None = None) -> dict[str, dict]:
    root = Path(root or ROOT)
    if config is None:
        root_config = root / "config" / "fiverr.json"
        config = load_config(root_config if root_config.exists() else CONFIG_PATH)
    results: dict[str, dict] = {}
    for product_dir, gig_root in iter_gig_files(root):
        slug = product_dir.name
        try:
            gig = load_json(product_dir / "gig.json")
        except (OSError, json.JSONDecodeError) as exc:
            results[slug] = {"gig": {}, "issues": [_issue(FAIL, "gig.json", f"tidak bisa dibaca: {exc}")], "path": f"{gig_root}/{slug}"}
            continue
        issues = validate_gig(gig, config, base_dir=product_dir)
        if str(gig.get("slug") or "") != slug:
            issues.append(_issue(FAIL, "slug", f"slug di gig.json ({gig.get('slug')}) beda dengan nama folder ({slug})"))
        expected = STATUS_FOLDER.get(gig.get("status"))
        if expected and expected != gig_root:
            issues.append(_issue(WARN, "status", f"status '{gig.get('status')}' sebaiknya berada di {expected}/ (sekarang {gig_root}/)"))
        results[slug] = {"gig": gig, "issues": issues, "path": f"{gig_root}/{slug}"}
    return results


def worst_level(issues: list[dict]) -> str:
    if any(issue["level"] == FAIL for issue in issues):
        return FAIL
    if issues:
        return WARN
    return "OK"


def format_table(results: dict[str, dict]) -> str:
    if not results:
        return "Belum ada Gig di gigs/. Tambah ide lewat scripts/new_product.py."
    lines = ["| Gig | Status | Lokasi | Harga (USD) | Validasi |", "| --- | --- | --- | --- | --- |"]
    for slug, entry in sorted(results.items()):
        gig = entry["gig"]
        prices = [
            f"{name}:{pkg.get('price_usd')}"
            for name, pkg in (gig.get("packages") or {}).items()
            if isinstance(pkg, dict) and pkg.get("price_usd")
        ]
        lines.append(
            f"| {slug} | {gig.get('status', '-')} | {entry.get('path', '-')} | {', '.join(prices) or '-'} | {worst_level(entry['issues'])} |"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validasi paket listing Fiverr")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--slug", default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    root = Path(args.root)
    results = validate_all(root)
    if args.slug:
        results = {args.slug: results[args.slug]} if args.slug in results else {}

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print(format_table(results))
        for slug, entry in sorted(results.items()):
            for issue in entry["issues"]:
                print(f"- {slug} [{issue['level']}] {issue['field']}: {issue['message']}")

    has_fail = any(issue["level"] == FAIL for entry in results.values() for issue in entry["issues"])
    return 1 if has_fail else 0


if __name__ == "__main__":
    sys.exit(main())
