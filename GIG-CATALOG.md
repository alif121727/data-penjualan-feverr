# GIG-CATALOG

Diperbarui: 2026-12-24. Sumber kebenaran: `gigs/index.json` + `gig.json` per Gig; kelayakan ditentukan `scripts/validate_gigs.py`.
Status: `draft` -> `ready` (lolos validasi, menunggu publikasi manual) -> `live` (tayang di Fiverr).

Total: **17 Gig** (1 ready, 16 draft).

## Daftar Gig

| Gig | Status | Basic | Standard | Premium | Asal |
| --- | --- | --- | --- | --- | --- |
| `skrip-otomasi-laporan` | ready | $25 | $45 | $85 | portofolio |
| `kas-usaha-web-app` | draft | $55 | $90 | $160 | Gumroad |
| `omnidesk-ai` | draft | $55 | $90 | $160 | Gumroad |
| `audit-kesehatan-spreadsheet` | draft | $35 | $55 | $100 | Gumroad |
| `kalkulator-hpp-harga-jual` | draft | $35 | $55 | $100 | Gumroad |
| `pencatat-kas-usaha` | draft | $35 | $55 | $100 | Gumroad |
| `rekap-absensi-jam-kerja` | draft | $35 | $55 | $100 | Gumroad |
| `generator-invoice-kwitansi-offline` | draft | $25 | $45 | $80 | Gumroad |
| `pembersih-data-csv` | draft | $25 | $45 | $80 | Gumroad |
| `pembuat-backup-zip-terjadwal` | draft | $25 | $40 | $70 | Gumroad |
| `pemeriksa-duplikat-file` | draft | $25 | $40 | $70 | Gumroad |
| `pemeriksa-tautan-massal` | draft | $25 | $40 | $70 | Gumroad |
| `pengarsip-otomatis-folder` | draft | $25 | $40 | $70 | Gumroad |
| `penggabung-pemecah-pdf` | draft | $25 | $45 | $80 | Gumroad |
| `pengoptimal-gambar-massal` | draft | $25 | $45 | $80 | Gumroad |
| `perapi-nama-file-massal` | draft | $25 | $40 | $70 | Gumroad |
| `generator-slip-gaji` | draft | $19 | $39 | $69 | - |

## Catatan per kelompok

### 1. Gig utama (siap review)

- `skrip-otomasi-laporan` - 25/45/85 USD. Portofolio: `portfolio/automation/laporan-excel`. QA: `reports/quality/2026-12-24-qa-gig-skrip-otomasi-laporan.md`.

### 2. Gig hasil konversi 15 produk Gumroad

Dibuat oleh `scripts/import_gumroad.py` dari `product.json` di repo `data-penjualan-gumroad`.
Posisi penawaran: bukan menjual file mentah, tetapi **pemasangan + penyesuaian + pendampingan** dari alat yang sudah jadi.
Harga Fiverr dihitung dari basis per kategori (median riset Fiverr), bukan dari harga Gumroad - harga produk lama tidak berubah.
Rincian: `GUMROAD-TO-FIVERR-REPORT.md` dan `reports/quality/2026-12-24-import-gumroad.md`.

### 3. Contoh format

- `generator-slip-gaji` - contoh struktur `gig.json` lengkap, produk fiktif, tidak untuk dijual.

## Aturan promosi

- `draft` -> `ready` hanya lewat `scripts/promote_gig.py --to ready` setelah validator OK.
- `ready` -> `live` hanya setelah Gig benar-benar tayang di Fiverr (publikasi manual oleh pemilik).
- Maksimal 3 Gig aktif sebelum ada data order nyata (lihat `BUSINESS_STRATEGY.md`).
