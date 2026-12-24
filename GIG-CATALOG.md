# GIG-CATALOG

Diperbarui: 2026-12-25. Sumber kebenaran: `gigs/index.json` + `gig.json` per Gig; kelayakan ditentukan `scripts/validate_gigs.py`.
Status: `draft` -> `ready` (lolos validasi, menunggu publikasi manual) -> `live` (tayang di Fiverr).

Total: **17 Gig** (6 ready, 11 draft).

## Daftar Gig

| Gig | Status | Basic | Standard | Premium | Asal |
| --- | --- | --- | --- | --- | --- |
| `kas-usaha-web-app` | ready | $55 | $90 | $160 | Gumroad |
| `omnidesk-ai` | ready | $55 | $90 | $160 | Gumroad |
| `pembersih-data-csv` | ready | $25 | $45 | $80 | Gumroad |
| `penggabung-pemecah-pdf` | ready | $25 | $45 | $80 | Gumroad |
| `perapi-nama-file-massal` | ready | $25 | $40 | $70 | Gumroad |
| `skrip-otomasi-laporan` | ready | $25 | $45 | $85 | portofolio |
| `audit-kesehatan-spreadsheet` | draft | $35 | $55 | $100 | Gumroad |
| `kalkulator-hpp-harga-jual` | draft | $35 | $55 | $100 | Gumroad |
| `pencatat-kas-usaha` | draft | $35 | $55 | $100 | Gumroad |
| `rekap-absensi-jam-kerja` | draft | $35 | $55 | $100 | Gumroad |
| `generator-invoice-kwitansi-offline` | draft | $25 | $45 | $80 | Gumroad |
| `pembuat-backup-zip-terjadwal` | draft | $25 | $40 | $70 | Gumroad |
| `pemeriksa-duplikat-file` | draft | $25 | $40 | $70 | Gumroad |
| `pemeriksa-tautan-massal` | draft | $25 | $40 | $70 | Gumroad |
| `pengarsip-otomatis-folder` | draft | $25 | $40 | $70 | Gumroad |
| `pengoptimal-gambar-massal` | draft | $25 | $45 | $80 | Gumroad |
| `generator-slip-gaji` | draft | $19 | $39 | $69 | - |

## Catatan per kelompok

### 1. Gig ready (menunggu publikasi manual)

- `skrip-otomasi-laporan` - 25/45/85 USD, portofolio `portfolio/automation/laporan-excel`, publish sheet tersedia.
- `omnidesk-ai` - 55/90/160 USD, produk web app lokal dengan asisten AI (Ollama).
- `kas-usaha-web-app` - 55/90/160 USD, aplikasi kas usaha + PWA.
- `penggabung-pemecah-pdf` - 25/45/80 USD, alat PDF offline.

Catatan: Fiverr MCP tidak punya tool tulis Gig, jadi publikasi tetap manual di dashboard.

### 2. Gig draft hasil konversi produk Gumroad

Dibuat oleh `scripts/import_gumroad.py`; harga dari basis kategori riset Fiverr, bukan harga Gumroad.
Rincian: `GUMROAD-TO-FIVERR-REPORT.md`.

### 3. Contoh format

- `generator-slip-gaji` - contoh struktur `gig.json` lengkap, produk fiktif, tidak untuk dijual.

## Aturan promosi

- `draft` -> `ready` hanya lewat `scripts/promote_gig.py --to ready` setelah validator OK.
- `ready` -> `live` hanya setelah Gig benar-benar tayang di Fiverr.
- Maksimal 3-4 Gig aktif sebelum ada data order nyata (lihat `BUSINESS_STRATEGY.md`).
