"""Ubah produk Gumroad yang sudah jadi menjadi draft Gig Fiverr.

    python3 scripts/import_gumroad.py --source ../data-penjualan-gumroad/products

Sumber: `product.json` tiap produk (nama, deskripsi HTML, daftar file, status tayang).
Keluaran:
    services/<slug>.json        catatan penawaran (harga Gumroad asli + paket Fiverr)
    gigs/drafts/<slug>/gig.json  draft Gig (status draft, belum dipublikasikan)

Yang TIDAK diubah: produk Gumroad, harganya, dan status tayangnya. Harga Fiverr
dihitung dari basis per kategori (config/gumroad-import.json), bukan dari harga Gumroad.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gig_paths import upsert_index  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "gumroad-import.json"
TAG_RE = re.compile(r"<[^>]+>")
BULLET_RE = re.compile(r"<li>\s*(.*?)\s*</li>", re.DOTALL | re.IGNORECASE)
WS_RE = re.compile(r"\s+")
LEAD_RE = re.compile(r"^(?:\*\*|__)(.+?)(?:\*\*|__)[.:]?\s*", re.DOTALL)
# Hanya potong di akhir kalimat sungguhan: "mis. 22:00" bukan batas kalimat.
SENTENCE_END_RE = re.compile(r"([A-Za-z0-9]+)\.\s+(?=[A-Z])")
ABBREVIATIONS = {"mis", "dsb", "dll", "dst", "no", "hal", "sdr", "ybs", "a.n"}


def clean_text(value: str) -> str:
    text = TAG_RE.sub(" ", value or "")
    return WS_RE.sub(" ", html.unescape(text)).strip()


def first_sentence(text: str) -> str:
    text = text.strip()
    for match in SENTENCE_END_RE.finditer(text):
        if match.group(1).lower() in ABBREVIATIONS:
            continue
        head = text[: match.start(1) + len(match.group(1))].strip()
        if head.count("(") != head.count(")"):
            continue
        return head
    return text


def bullets_from_html(description_html: str, limit: int = 4) -> list[str]:
    items = []
    for raw in BULLET_RE.findall(description_html or ""):
        text = clean_text(raw)
        if not text:
            continue
        stripped = LEAD_RE.sub("", text)
        sentence = first_sentence(stripped)
        if sentence and len(sentence) <= 110:
            items.append(sentence)
        if len(items) >= limit:
            break
    return items


def round_usd(value: float, step: int) -> int:
    return int(round(value / step) * step)


def build_packages(base_usd: float, spec: dict) -> dict:
    step = spec["rounding_usd"]
    basic = max(round_usd(base_usd * spec["tiers"]["basic"], step), step)
    standard = max(round_usd(base_usd * spec["tiers"]["standard"], step), basic + step)
    premium = max(round_usd(base_usd * spec["tiers"]["premium"], step), standard + step)
    days = spec["delivery_days"]
    revs = spec["revisions"]
    return {
        "basic": {
            "name": "Basic",
            "description": "Paket siap pakai + pemasangan",
            "price_usd": basic,
            "delivery_days": days["basic"],
            "revisions": revs["basic"],
            "features": ["Paket aplikasi lengkap", "Pemasangan dan uji jalan", "Panduan pemakaian"],
        },
        "standard": {
            "name": "Standard",
            "description": "Paket + penyesuaian data kerja Anda",
            "price_usd": standard,
            "delivery_days": days["standard"],
            "revisions": revs["standard"],
            "features": ["Semua di Basic", "Penyesuaian format/kolom sesuai data Anda", "Uji pada contoh data Anda"],
        },
        "premium": {
            "name": "Premium",
            "description": "Paket + kustomisasi lanjutan + pendampingan",
            "price_usd": premium,
            "delivery_days": days["premium"],
            "revisions": revs["premium"],
            "features": ["Semua di Standard", "Kustomisasi fitur/format khusus", "Sesi tanya jawab 30 menit", "Dokumentasi tambahan"],
        },
    }


def build_title(name: str, limit: int = 80) -> str:
    suffix = " — pasang & sesuaikan"
    room = limit - len(suffix)
    core = name if len(name) <= room else name[: room - 1].rstrip() + "…"
    return f"{core}{suffix}"


def build_description(name: str, bullets: list[str], category_key: str, packages: dict) -> str:
    feature_lines = "\n".join(f"- {item}" for item in bullets[:3]) or "- Fitur utama sesuai paket aplikasi"
    pitch = {
        "automation": "alat otomasi siap pakai",
        "spreadsheet": "alat Excel siap pakai",
        "document": "alat pembuat dokumen siap pakai",
        "data-cleanup": "alat perapi data siap pakai",
        "media": "alat olah media siap pakai",
        "web-app": "aplikasi web siap pasang",
    }[category_key]
    return (
        f"{name} sudah jadi dan teruji: {pitch} yang berjalan di komputer Anda sendiri.\n\n"
        "Saya tidak menjual janji prototipe. Yang Anda terima adalah paket yang sudah ada, "
        "saya pasang, saya sesuaikan dengan data kerja Anda, lalu kita uji bersama.\n\n"
        f"Yang Anda dapat:\n{feature_lines}\n"
        "- Pemasangan dan uji jalan di mesin Anda\n"
        "- Panduan pemakaian Bahasa Indonesia\n"
        "- Pendampingan singkat untuk pemakaian pertama\n\n"
        "Cara kerja: kirim kebutuhan dan satu contoh data (boleh dummy); saya kirim hasil pasang "
        "beserta panduan; Anda uji dan beri catatan; saya perbaiki sesuai batas revisi paket.\n\n"
        f"Batas: bukan pembuatan aplikasi baru dari nol. Perubahan besar di luar fitur bawaan "
        f"dihitung sebagai order terpisah (mulai ${packages['premium']['price_usd']}). "
        "Tanpa langganan, tanpa cloud, tanpa biaya per pemakaian."
    )


def build_gig(product: dict, category_key: str, spec: dict) -> dict:
    name = product["name"]
    base = spec["category_base_usd"][category_key]
    packages = build_packages(base, spec)
    bullets = bullets_from_html(product.get("description_html", ""))
    description = build_description(name, bullets, category_key, packages)
    files = [item.get("name") for item in (product.get("package") or {}).get("contents") or []][:3]
    return {
        "slug": product["slug"],
        "status": "draft",
        "title": build_title(name),
        "category": spec["fiverr_category"][category_key],
        "tags": spec["tags"][category_key],
        "description": description,
        "packages": packages,
        "requirements": [
            "Sebutkan sistem operasi dan versi Python/Excel yang dipakai",
            "Lampirkan satu contoh data (boleh data dummy) beserta penjelasan kolomnya",
            "Ceritakan hasil akhir yang Anda inginkan (format file dan isi laporan)",
        ],
        "faq": [
            {
                "q": "Apakah ini produk baru atau alat yang sudah jadi?",
                "a": f"Ini {name}, alat yang sudah selesai dan diuji. Order di Fiverr untuk pemasangan, penyesuaian, dan pendampingan pakainya.",
            },
            {"q": "Data saya dikirim ke server?", "a": "Tidak. Alat berjalan di komputer Anda sendiri; tidak ada unggahan otomatis ke pihak ketiga."},
            {
                "q": "Bisa minta fitur tambahan?",
                "a": "Bisa untuk penyesuaian kecil. Perubahan besar di luar fitur bawaan saya hitung terpisah dan saya sampaikan lebih dulu.",
            },
        ],
        "images": {"cover": "assets/gig-cover-1280x769.png", "thumb": "assets/gig-thumb-550x370.png"},
        "metadata": {
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "updated_at": "",
            "source": f"gumroad:{product['slug']}",
            "source_url": product.get("url", ""),
            "gumroad_price_idr_cents": product.get("price"),
            "gumroad_published": product.get("published"),
            "gumroad_files": files,
            "pricing_basis": f"{category_key}: ${base} (median riset Fiverr)",
        },
    }


def service_record(product: dict, category_key: str, gig: dict) -> dict:
    return {
        "slug": product["slug"],
        "name": product["name"],
        "category": category_key,
        "gumroad": {
            "url": product.get("url", ""),
            "price_display": product.get("price_display", ""),
            "published": product.get("published"),
            "sales_count": product.get("sales_count", 0),
        },
        "fiverr": {
            "gig_slug": gig["slug"],
            "category": gig["category"],
            "price_usd": {name: package["price_usd"] for name, package in gig["packages"].items()},
            "status": gig["status"],
        },
        "exported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def import_products(source: Path, root: Path, spec: dict, only: list[str] | None = None) -> list[dict]:
    created = []
    for slug, category_key in spec["products"].items():
        if only and slug not in only:
            continue
        product_path = source / slug / "product.json"
        if not product_path.exists():
            print(f"lewati {slug}: product.json tidak ada", file=sys.stderr)
            continue
        product = json.loads(product_path.read_text(encoding="utf-8"))
        if not product.get("published") and not only:
            print(f"lewati {slug}: belum tayang di Gumroad", file=sys.stderr)
            continue

        gig = build_gig(product, category_key, spec)
        gig_dir = root / "gigs" / "drafts" / slug
        (gig_dir / "assets").mkdir(parents=True, exist_ok=True)
        (gig_dir / "gig.json").write_text(json.dumps(gig, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        services_dir = root / "services"
        services_dir.mkdir(parents=True, exist_ok=True)
        (services_dir / f"{slug}.json").write_text(
            json.dumps(service_record(product, category_key, gig), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        upsert_index(slug, "draft", gig["title"], root)
        created.append({"slug": slug, "title": gig["title"], "basic": gig["packages"]["basic"]["price_usd"]})
    return created


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Impor produk Gumroad → draft Gig Fiverr")
    parser.add_argument("--source", required=True, help="Folder products/ dari repo Gumroad")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--only", nargs="*", default=None, help="Batasi ke beberapa slug")
    args = parser.parse_args(argv)

    root = Path(args.root)
    spec = json.loads((root / "config" / "gumroad-import.json").read_text(encoding="utf-8"))
    created = import_products(Path(args.source), root, spec, args.only)
    for item in created:
        print(f"{item['slug']:<34} ${item['basic']:>3}  {item['title']}")
    print(f"{len(created)} draft Gig dibuat di gigs/drafts/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
