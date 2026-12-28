# PROJECT_CONTEXT — data-penjualan-feverr

## Apa proyek ini

Operasional penjualan jasa freelance **ALIF DIGITAL STUDIO** di Fiverr, ditambah toko cadangan
Gumroad. Repo adalah sumber kebenaran untuk katalog Gig, harga, riset pasar, dan bukti portofolio.

## Bentuk teknis

- Python 3.13 standar (stdlib), tanpa dependensi pihak ketiga untuk core.
- Data Gig: `gigs/{drafts,approved,published}/<slug>/gig.json` + `gigs/index.json`.
- Pipeline: `scripts/new_product.py` → `validate_gigs.py` → `build_listing.py` →
  `make_gig_image.py` → `promote_gig.py`.
- Pemeriksaan otomatis: `scripts/validate_gigs.py`, `scripts/check_docs.py`,
  `scripts/check_secrets.py`, `python3 -m unittest discover -s tests`.
- Studio: `alif-digital-studio/` (design system HTML/CSS/JS vanilla, tanpa build step).

## Keadaan per 2026-12-24

- 17 Gig: 4 `ready` (`skrip-otomasi-laporan`, `omnidesk-ai`, `kas-usaha-web-app`,
  `penggabung-pemecah-pdf`), 13 `draft` (12 hasil konversi produk Gumroad + 1 contoh format).
- 64 tes lulus di branch P2 (55 di `main`).
- Blocker yang diketahui: Fiverr MCP tidak punya tool tulis Gig; token OAuth hanya tersedia di
  platform, bukan di lingkungan skrip; GitHub Actions di repo ini tidak pernah memberi runner.
