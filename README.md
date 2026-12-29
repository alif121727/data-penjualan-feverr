# data-penjualan-feverr — ALIF DIGITAL STUDIO × Fiverr

Repo privat untuk menjalankan bisnis jasa digital di **Fiverr**: riset pasar, portofolio,
draft Gig, data inbox/order, dan laporan operasional.

Pemilik: `alif121727`. Bahasa materi: Indonesia. Mata uang listing: USD.

## Mulai di sini

| Dokumen | Isi |
| --- | --- |
| [`STATUS.md`](STATUS.md) | Kondisi repo sekarang: katalog, blocker, prioritas |
| [`reports/history/`](reports/history/README.md) | Riwayat fase 0-7 (7 laporan, isi utuh) |
| `BUSINESS_PROFILE.md` | Identitas, palet warna, layanan yang dijual, batasan |
| `BUSINESS_STRATEGY.md` | Sasaran 4 minggu + aturan produksi |
| `GIG-CATALOG.md` | Status setiap Gig dan antrean berikutnya |
| `docs/production-week.md` | Jadwal produksi 1 minggu (25-31 Des 2026) + cara menjalankan |
| `products/` | Alat siap kirim ke pembeli (kode + tes + README + contoh data) |
| `docs/fiverr/PUBLISH-SHEET.md` | Urutan publikasi Gig manual di dashboard Fiverr (per tema, dengan harga) |
| `docs/integrations/fiverr.md` | Kemampuan & batas Fiverr MCP |
| `reports/market-research/` | Laporan riset pasar (data publik Fiverr) |
| `reports/quality/` | Laporan QA per Gig |
| `reports/summary.md` | Ringkasan otomatis: koneksi, katalog, inbox/order |

## Struktur

```
config/fiverr.json            batas karakter/harga, daftar tool, status
config/research-topics.json   topik riset pasar
templates/                    brief, gig.json, struktur deskripsi, pesan, delivery
inbox/                        brief produk baru dari pemilik
research/trends|competitors|opportunities/   hasil riset (raw + skor)
gigs/drafts|approved|published/<slug>/       draft -> siap -> tayang
gigs/index.json               daftar Gig
portfolio/websites|dashboards|ui-ux|automation|games/   proyek bukti kerja
client-projects/              proyek pesanan klien (per ID)
reports/{daily,weekly,monthly,quality,market-research}/ + reports/history/   riwayat fase
docs/                         checklist kualitas + dokumentasi integrasi
data/                         hasil sync Fiverr (inbox, order, status)
archive/                      materi yang sudah tidak dipakai
scripts/  tests/
reports/production/           laporan produksi harian dari jadwal mingguan
```

## Alur membuat Gig

```bash
python3 scripts/new_product.py --slug <slug> --title "<judul>"
# isi gigs/drafts/<slug>/brief.md, lengkapi gigs/drafts/<slug>/gig.json
python3 scripts/validate_gigs.py --slug <slug>          # harus OK
python3 scripts/build_listing.py --slug <slug>          # listing.md siap tempel
python3 scripts/make_gig_image.py --slug <slug> --eyebrow '...' --title '...' \
  --bullet '...' --price 'Mulai $25'
python3 scripts/promote_gig.py --slug <slug> --to ready  # pindah ke gigs/approved
```

Publikasi Gig dilakukan **manual** oleh pemilik di dashboard Fiverr; setelah tayang:

```bash
python3 scripts/promote_gig.py --slug <slug> --to live
```

## Skrip

| Skrip | Fungsi |
| --- | --- |
| `scripts/fiverr_mcp.py` | Klien MCP stdlib: `doctor`, `tools`, `call <tool> '<json>'` |
| `scripts/sync_fiverr.py` | Tarik inbox/order, tulis `data/` + `reports/summary.md` |
| `scripts/market_research.py` | Riset pasar via MCP → `research/opportunities/` |
| `scripts/score_opportunities.py` | Skor kelayakan peluang (bobot tetap) |
| `scripts/new_product.py` | Scaffold Gig baru dari template |
| `scripts/validate_gigs.py` | Validasi judul/deskripsi/tag/paket/FAQ/gambar |
| `scripts/build_listing.py` | Hasilkan `listing.md` + `listing.json` |
| `scripts/make_gig_image.py` | Render cover 1280x769 + thumb 550x370 (Chromium) |
| `scripts/promote_gig.py` | Pindah Gig antar status, tolak bila masih FAIL |
| `scripts/gig_paths.py` | Lokasi Gig, katalog, baca/tulis `gig.json` |
| `scripts/import_gumroad.py` | Konversi produk Gumroad jadi draft Gig + `services/` |

## Tes

```bash
python3 -m unittest discover -s tests                                      # semua tes repo
python3 -m unittest discover -s portfolio/automation/laporan-excel/tests   # 13 tes portofolio
```

## Batasan keras

- Fiverr MCP hanya bisa **membaca**; tidak ada tool membuat/mengubah/menerbitkan Gig.
- Login Fiverr (OAuth) harus diselesaikan pemilik; tanpa itu inbox/order kosong.
- `www.fiverr.com` diblokir dari sandbox (403) → riset memakai MCP, bukan scraping.
- Tidak ada `zip`/`unzip` di image; pakai modul `zipfile` Python.
- Repo wajib privat: `data/inbox.json` dan `data/orders.json` dapat memuat data pembeli.

## Ringkasan katalog (otomatis)

<!-- BEGIN:GIG-SUMMARY (auto) -->
Total: **21 Gig** (16 ready, 5 draft).
<!-- END:GIG-SUMMARY -->

Angka di atas dihasilkan dari `gigs/*/*/gig.json`. Jangan diedit tangan: jalankan `python3 scripts/check_docs.py --fix`.

