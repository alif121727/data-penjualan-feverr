"""Siapkan kit unggah Gig Fiverr: gambar, teks siap tempel, paket pengiriman, dan runbook.

    python3 scripts/build_upload_kit.py
    python3 scripts/build_upload_kit.py --slug video-reels-subtitle

Fiverr MCP tidak punya tool untuk membuat Gig, jadi kit ini yang dipakai pemilik saat menempel isi
Gig di dashboard. Hasil di `exports/upload/`:

    exports/upload/RUNBOOK.md            urutan publikasi + tabel pelacak
    exports/upload/<slug>/CHECKLIST.md   langkah per Gig
    exports/upload/<slug>/3-copy.md      teks siap tempel, urut sesuai formulir Fiverr
    exports/upload/<slug>/1-cover.png    gambar utama 1280x769
    exports/upload/<slug>/2-thumb.png    thumbnail 550x370
    exports/upload/<slug>/4-delivery/    ZIP produk + lisensi untuk pengiriman order
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path("exports") / "upload"
LIMITS = Path("config") / "fiverr.json"
GIG_FOLDERS = ("approved", "live")
PRODUCT_OF = {
    "pembersih-data-csv": "pembersih-csv",
    "perapi-nama-file-massal": "rapi-nama-file",
    "video-reels-subtitle": "konverter-subtitle",
}
PRIORITY = [
    "pembersih-data-csv",
    "perapi-nama-file-massal",
    "video-reels-subtitle",
    "desain-brand-kit-sosmed",
    "bisnis-laporan-penjualan-bulanan",
    "audio-podcast-rapi",
    "skrip-otomasi-laporan",
    "penggabung-pemecah-pdf",
    "kas-usaha-web-app",
    "omnidesk-ai",
]


def load_ready(root: Path) -> list[dict]:
    gigs = []
    for folder in GIG_FOLDERS:
        for path in sorted((root / "gigs" / folder).glob("*/gig.json")):
            gig = json.loads(path.read_text(encoding="utf-8"))
            gig["_dir"] = path.parent
            gig["_folder"] = folder
            gigs.append(gig)
    order = {slug: index for index, slug in enumerate(PRIORITY)}
    gigs.sort(key=lambda gig: order.get(gig["slug"], len(PRIORITY)))
    return gigs


def package_copy(gig: dict) -> list[str]:
    lines = []
    for tier, label in (("basic", "Basic"), ("standard", "Standard"), ("premium", "Premium")):
        package = gig["packages"].get(tier)
        if not package:
            continue
        lines += [
            f"### {label} — ${package['price_usd']}",
            "",
            f"- Nama paket: {package['name']}",
            f"- Deskripsi: {package['description']}",
            f"- Pengiriman: {package.get('delivery_days')} hari",
            f"- Revisi: {package.get('revisions')}",
        ]
        for feature in package.get("features", []):
            lines.append(f"- Fitur: {feature}")
        lines.append("")
    return lines


def load_limits(root: Path) -> dict:
    path = root / LIMITS
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8")).get("limits", {})


def payload_issues(gig: dict, limits: dict) -> list[str]:
    issues = []
    title = gig.get("title", "")
    if not (limits.get("title_min", 0) <= len(title) <= limits.get("title_max", 10_000)):
        issues.append(f"judul {len(title)} karakter, batas {limits.get('title_min')}-{limits.get('title_max')}")
    description = gig.get("description", "")
    if not (limits.get("description_min", 0) <= len(description) <= limits.get("description_max", 10_000)):
        issues.append(
            f"deskripsi {len(description)} karakter, batas {limits.get('description_min')}-{limits.get('description_max')}"
        )
    tags = gig.get("tags", [])
    if len(tags) > limits.get("tags_max", 5):
        issues.append(f"{len(tags)} tag, batas {limits.get('tags_max')}")
    for tag in tags:
        if len(tag) > limits.get("tag_max_len", 20):
            issues.append(f"tag '{tag}' {len(tag)} karakter, batas {limits.get('tag_max_len')}")
    packages = gig.get("packages", {})
    if len(packages) > limits.get("packages_max", 3):
        issues.append(f"{len(packages)} paket, batas {limits.get('packages_max')}")
    for tier, package in packages.items():
        if len(package.get("name", "")) > limits.get("package_name_max", 30):
            issues.append(f"nama paket {tier} terlalu panjang")
        if len(package.get("description", "")) > limits.get("package_description_max", 100):
            issues.append(f"deskripsi paket {tier} terlalu panjang")
        price = package.get("price_usd", 0)
        if not (limits.get("price_min_usd", 5) <= price <= limits.get("price_max_usd", 995)):
            issues.append(f"harga {tier} ${price} di luar batas")
        days = package.get("delivery_days", 0)
        if not (limits.get("delivery_days_min", 1) <= days <= limits.get("delivery_days_max", 90)):
            issues.append(f"pengiriman {tier} {days} hari di luar batas")
        if package.get("revisions", 0) > limits.get("revisions_max", 9):
            issues.append(f"revisi {tier} melebihi batas")
    if len(gig.get("requirements", [])) > limits.get("requirements_max", 10):
        issues.append("requirements melebihi batas")
    faq = gig.get("faq", [])
    if len(faq) > limits.get("faq_max", 10):
        issues.append("FAQ melebihi batas")
    for item in faq:
        if len(item.get("q", "")) > limits.get("faq_question_max", 80):
            issues.append(f"pertanyaan FAQ terlalu panjang: {item.get('q', '')[:40]}...")
        if len(item.get("a", "")) > limits.get("faq_answer_max", 300):
            issues.append(f"jawaban FAQ terlalu panjang: {item.get('q', '')[:40]}...")
    return issues


def payload(gig: dict, limits: dict, delivery: list[str]) -> dict:
    return {
        "slug": gig["slug"],
        "status": gig.get("status"),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "fiverr": {
            "title": gig["title"],
            "category": gig["category"],
            "tags": gig["tags"],
            "description": gig["description"],
            "packages": {
                tier: {
                    "name": package["name"],
                    "description": package["description"],
                    "price_usd": package["price_usd"],
                    "delivery_days": package["delivery_days"],
                    "revisions": package["revisions"],
                    "features": package.get("features", []),
                }
                for tier, package in gig["packages"].items()
            },
            "requirements": gig["requirements"],
            "faq": [{"question": item["q"], "answer": item["a"]} for item in gig["faq"]],
            "images": {"cover": "1-cover.png", "thumb": "2-thumb.png"},
            "delivery_files": delivery,
        },
        "limits_check": {"ok": not payload_issues(gig, limits), "issues": payload_issues(gig, limits)},
    }


def handoff_markdown(gigs: list[dict], root: Path) -> str:
    lines = [
        "# Handoff — mengirim Gig ke Fiverr",
        "",
        "Dokumen ini untuk agen atau orang yang mengunggah Gig ke Fiverr. Sumber kebenaran: berkas di",
        "folder ini dan `gigs/` di repo. Jangan mengarang isi yang tidak ada di sini.",
        "",
        "## Isi folder",
        "",
        "| Berkas | Isi |",
        "| --- | --- |",
        "| `RUNBOOK.md` | urutan publikasi dan tabel pelacak |",
        "| `<slug>/0-payload.json` | data Gig siap konsumsi mesin (judul, kategori, tag, deskripsi, paket, requirements, FAQ, berkas) |",
        "| `<slug>/3-copy.md` | teks siap tempel untuk manusia |",
        "| `<slug>/CHECKLIST.md` | langkah per Gig |",
        "| `<slug>/1-cover.png`, `2-thumb.png` | gambar 1280x769 dan 550x370 |",
        "| `<slug>/4-delivery/` | ZIP produk + SHA256SUMS untuk pengiriman order |",
        "| `all-gigs.json` | seluruh payload dalam satu berkas |",
        "",
        "Gambar dan ZIP tidak disimpan di git (`.gitignore`). Jalankan `python3 scripts/build_upload_kit.py`",
        "di repo untuk membuatnya ulang dari `gigs/*/*/assets/` dan `dist/`.",
        "",
        "## Aturan pengiriman data",
        "",
        "1. Pakai `0-payload.json` apa adanya. Jangan mengubah harga, judul, atau isi paket tanpa",
        "   persetujuan pemilik.",
        "2. Batas Fiverr sudah diperiksa (`limits_check.ok` harus `true`). Kalau `false`, jangan unggah;",
        "   laporkan `issues` ke pemilik.",
        "3. Gambar: `1-cover.png` (1280x769) sebagai gambar utama, `2-thumb.png` bila diminta thumbnail.",
        "4. Simpan sebagai **draft** lebih dulu. Publikasi hanya setelah pemilik menyetujui.",
        "5. Jangan mengklaim berhasil sebelum halaman Gig terbuka dan URL-nya tercatat.",
        "6. Setelah publish, catat URL di repo:",
        "   `python3 scripts/mark_gig_live.py --slug <slug> --url <URL>`, lalu jalankan",
        "   `python3 scripts/build_publish_sheet.py` dan `python3 scripts/build_upload_kit.py`.",
        "",
        "## Ringkasan Gig",
        "",
        "| Slug | Judul | Basic | Kategori | Payload |",
        "| --- | --- | --- | --- | --- |",
    ]
    for gig in gigs:
        lines.append(
            f"| `{gig['slug']}` | {gig['title']} | ${gig['packages']['basic']['price_usd']} | "
            f"{gig['category']} | [`0-payload.json`]({gig['slug']}/0-payload.json) |"
        )
    lines += [
        "",
        "## Yang tidak boleh dilakukan",
        "",
        "- Mengubah harga Gig yang sudah tayang, atau menaikkan/menurunkan tanpa perintah pemilik.",
        "- Menulis klaim seperti 'sudah tayang' sebelum URL ada.",
        "- Mengunggah ulang produk pihak lain atau gambar dari internet.",
        "- Menyentuh pengaturan akun, payout, atau identitas.",
        "",
    ]
    return "\n".join(lines)


def copy_markdown(gig: dict) -> str:
    lines = [
        f"# Teks Gig — {gig['title']}",
        "",
        f"Slug: `{gig['slug']}` · status repo: `{gig.get('status')}`",
        "",
        "Tempel berurutan sesuai formulir pembuatan Gig Fiverr.",
        "",
        "## 1. Judul",
        "",
        "```text",
        gig["title"],
        "```",
        "",
        "## 2. Kategori",
        "",
        "```text",
        gig["category"],
        "```",
        "",
        "## 3. Tag pencarian",
        "",
        "```text",
        "\n".join(gig["tags"]),
        "```",
        "",
        "## 4. Deskripsi",
        "",
        "```text",
        gig["description"],
        "```",
        "",
        "## 5. Paket harga",
        "",
        *package_copy(gig),
        "## 6. Pertanyaan untuk pembeli (requirements)",
        "",
        "```text",
        "\n".join(f"- {item}" for item in gig["requirements"]),
        "```",
        "",
        "## 7. FAQ",
        "",
    ]
    for item in gig["faq"]:
        lines += [f"**{item['q']}**", "", item["a"], ""]
    return "\n".join(lines)


def checklist_markdown(gig: dict, delivery: list[str]) -> str:
    lines = [
        f"# Checklist unggah — {gig['title']}",
        "",
        f"Slug: `{gig['slug']}`",
        "",
        "Centang satu per satu di dashboard Fiverr (Creating a new Gig):",
        "",
        "- [ ] Buka Fiverr → Selling → Gigs → Create a new Gig.",
        f"- [ ] Judul: salin dari `3-copy.md` bagian 1 ({len(gig['title'])} karakter).",
        f"- [ ] Kategori: `{gig['category']}`.",
        "- [ ] Tag: salin bagian 3, tepat 5 tag.",
        "- [ ] Deskripsi: salin bagian 4.",
        "- [ ] Paket: isi Basic, Standard, Premium sesuai bagian 5 (harga, hari, revisi, fitur).",
        "- [ ] Requirements: salin bagian 6.",
        "- [ ] FAQ: salin bagian 7.",
        "- [ ] Unggah `1-cover.png` sebagai gambar utama dan `2-thumb.png` bila diminta thumbnail.",
        "- [ ] Pratinjau di layar ponsel: pastikan judul dan cover terbaca.",
        "- [ ] Simpan sebagai draft, lalu minta persetujuan pemilik sebelum publish.",
        "- [ ] Setelah publish: salin URL Gig dan jalankan",
        "      `python3 scripts/mark_gig_live.py --slug "
        f"{gig['slug']} --url <URL Gig>`.",
        "",
    ]
    if delivery:
        lines += [
            "## Paket pengiriman order",
            "",
            "Berkas di `4-delivery/` siap dilampirkan saat mengirim hasil order:",
            "",
            *[f"- `{name}`" for name in delivery],
            "",
        ]
    else:
        lines += [
            "## Paket pengiriman order",
            "",
            "Belum ada produk ZIP untuk Gig ini. Hasil order masih dibuat manual sesuai brief;",
            "jangan menjanjikan berkas yang belum ada.",
            "",
        ]
    return "\n".join(lines)


def ensure_package(product: str, root: Path) -> None:
    """dist/ tidak disimpan di git, jadi bangun ZIP produk saat pertama dibutuhkan."""
    if list((root / "dist").glob(f"{product}-*.zip")):
        return
    script = root / "scripts" / "build_product_package.py"
    if not (root / "products" / product).is_dir() or not script.exists():
        return
    subprocess.run(
        [sys.executable, str(script), "--slug", product, "--root", str(root)],
        check=False,
        capture_output=True,
    )


def delivery_files(gig: dict, root: Path, target: Path) -> list[str]:
    product = PRODUCT_OF.get(gig["slug"])
    if not product:
        return []
    ensure_package(product, root)
    zips = sorted((root / "dist").glob(f"{product}-*.zip"))
    if not zips:
        return []
    target.mkdir(parents=True, exist_ok=True)
    copied = []
    for path in zips:
        shutil.copy2(path, target / path.name)
        copied.append(path.name)
    sums = root / "dist" / "SHA256SUMS"
    if sums.exists():
        keep = [line for line in sums.read_text(encoding="utf-8").splitlines() if product in line]
        if keep:
            (target / "SHA256SUMS.txt").write_text("\n".join(keep) + "\n", encoding="utf-8")
            copied.append("SHA256SUMS.txt")
    return copied


def runbook(gigs: list[dict], root: Path) -> str:
    lines = [
        "# Runbook unggah Gig Fiverr",
        "",
        "Dibuat oleh `scripts/build_upload_kit.py`. Fiverr MCP tidak punya tool untuk membuat Gig,",
        "jadi urutan ini dijalankan pemilik di dashboard. Semua teks sudah siap tempel.",
        "",
        "## Urutan publikasi (disarankan)",
        "",
        "| # | Gig | Basic | Produk pengiriman | Folder |",
        "| --- | --- | --- | --- | --- |",
    ]
    for index, gig in enumerate(gigs, start=1):
        product = PRODUCT_OF.get(gig["slug"], "-")
        lines.append(
            f"| {index} | {gig['title']} | ${gig['packages']['basic']['price_usd']} | {product} | "
            f"[`{gig['slug']}/`]({gig['slug']}/CHECKLIST.md) |"
        )

    lines += [
        "",
        "Alasan urutan: tiga Gig pertama sudah punya produk teruji sehingga bisa dikirim hari itu juga;",
        "Gig desain dan bisnis menyusul karena hasilnya jasa dengan contoh visual.",
        "",
        "## Langkah per Gig (sekali jalan, sekitar 10 menit)",
        "",
        "1. Buka folder Gig di atas, baca `CHECKLIST.md`.",
        "2. Buka Fiverr → Selling → Gigs → Create a new Gig.",
        "3. Salin isi `3-copy.md` berurutan: judul, kategori, tag, deskripsi, paket, requirements, FAQ.",
        "4. Unggah `1-cover.png` (1280x769) sebagai gambar utama.",
        "5. Pratinjau di ponsel, simpan sebagai draft.",
        "6. Setelah pemilik menyetujui, publish lalu catat URL-nya.",
        "",
        "## Tabel pelacak",
        "",
        "| Gig | Tanggal draft | Tanggal publish | URL | Status repo |",
        "| --- | --- | --- | --- | --- |",
    ]
    for gig in gigs:
        lines.append(f"| `{gig['slug']}` | | | | {gig.get('status')} |")

    lines += [
        "",
        "## Setelah publish",
        "",
        "```bash",
        "python3 scripts/mark_gig_live.py --slug <slug> --url https://www.fiverr.com/<...>",
        "python3 scripts/build_publish_sheet.py",
        "python3 scripts/build_upload_kit.py",
        "```",
        "",
        "Perintah pertama memindahkan Gig ke `gigs/live/`, mencatat URL, dan memperbarui register.",
        "Tanpa URL, status tidak boleh diubah menjadi `live`.",
        "",
    ]
    return "\n".join(lines)


def build(root: Path, only: str | None = None) -> dict:
    gigs = load_ready(root)
    if only:
        gigs = [gig for gig in gigs if gig["slug"] == only]
    if not gigs:
        raise SystemExit("tidak ada Gig siap unggah")

    out = root / OUT
    out.mkdir(parents=True, exist_ok=True)
    limits = load_limits(root)
    built = []
    payloads = []
    for gig in gigs:
        folder = out / gig["slug"]
        folder.mkdir(parents=True, exist_ok=True)
        assets = gig["_dir"] / "assets"
        cover = assets / "gig-cover-1280x769.png"
        thumb = assets / "gig-thumb-550x370.png"
        if cover.exists():
            shutil.copy2(cover, folder / "1-cover.png")
        if thumb.exists():
            shutil.copy2(thumb, folder / "2-thumb.png")
        (folder / "3-copy.md").write_text(copy_markdown(gig), encoding="utf-8")
        delivery = delivery_files(gig, root, folder / "4-delivery")
        (folder / "CHECKLIST.md").write_text(checklist_markdown(gig, delivery), encoding="utf-8")
        data = payload(gig, limits, delivery)
        (folder / "0-payload.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        payloads.append(data)
        built.append(
            {
                "slug": gig["slug"],
                "delivery": delivery,
                "cover": cover.exists(),
                "payload_ok": data["limits_check"]["ok"],
            }
        )

    if not only:
        (out / "RUNBOOK.md").write_text(runbook(gigs, root), encoding="utf-8")
        (out / "HANDOFF.md").write_text(handoff_markdown(gigs, root), encoding="utf-8")
        (out / "all-gigs.json").write_text(
            json.dumps({"gig": len(payloads), "items": payloads}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return {"gig": len(built), "detail": built}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Siapkan kit unggah Gig Fiverr")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--slug", default=None)
    args = parser.parse_args(argv)
    result = build(Path(args.root).resolve(), args.slug)
    print(f"kit siap: {result['gig']} Gig -> {(Path(args.root).resolve() / OUT).as_posix()}")
    for item in result["detail"]:
        paket = ", ".join(item["delivery"]) or "tanpa ZIP"
        print(
            f"  {item['slug']:34} cover={'ada' if item['cover'] else 'tidak'} "
            f"payload={'OK' if item['payload_ok'] else 'PERIKSA'} pengiriman={paket}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
