# GIG-CATALOG

Diperbarui: 2026-12-25. Sumber kebenaran: `gigs/index.json` + `gig.json` per Gig; kelayakan ditentukan `scripts/validate_gigs.py`.
Status: `draft` -> `ready` (lolos validasi, menunggu publikasi manual) -> `live` (tayang di Fiverr).

<!-- BEGIN:GIG-SUMMARY (auto) -->
Total: **21 Gig** (16 ready, 5 draft).
<!-- END:GIG-SUMMARY -->

## Daftar Gig

<!-- BEGIN:GIG-TABLE (auto) -->
| Gig | Status | Basic | Standard | Premium | Asal |
| --- | --- | --- | --- | --- | --- |
| `kas-usaha-web-app` | ready | $55 | $90 | $160 | Gumroad |
| `omnidesk-ai` | ready | $55 | $90 | $160 | Gumroad |
| `bisnis-laporan-penjualan-bulanan` | ready | $45 | $90 | $170 | - |
| `desain-brand-kit-sosmed` | ready | $45 | $95 | $180 | - |
| `audio-podcast-rapi` | ready | $40 | $85 | $160 | - |
| `audit-kesehatan-spreadsheet` | ready | $35 | $55 | $100 | Gumroad |
| `kalkulator-hpp-harga-jual` | ready | $35 | $55 | $100 | Gumroad |
| `pencatat-kas-usaha` | ready | $35 | $55 | $100 | Gumroad |
| `rekap-absensi-jam-kerja` | ready | $35 | $55 | $100 | Gumroad |
| `video-reels-subtitle` | ready | $35 | $75 | $140 | - |
| `generator-invoice-kwitansi-offline` | ready | $25 | $45 | $80 | Gumroad |
| `pembersih-data-csv` | ready | $25 | $45 | $80 | Gumroad |
| `pemeriksa-tautan-massal` | ready | $25 | $45 | $80 | Gumroad |
| `penggabung-pemecah-pdf` | ready | $25 | $45 | $80 | Gumroad |
| `perapi-nama-file-massal` | ready | $25 | $40 | $70 | Gumroad |
| `skrip-otomasi-laporan` | ready | $25 | $45 | $85 | portofolio |
| `pembuat-backup-zip-terjadwal` | draft | $25 | $40 | $70 | Gumroad |
| `pemeriksa-duplikat-file` | draft | $25 | $40 | $70 | Gumroad |
| `pengarsip-otomatis-folder` | draft | $25 | $40 | $70 | Gumroad |
| `pengoptimal-gambar-massal` | draft | $25 | $45 | $80 | Gumroad |
| `generator-slip-gaji` | draft | $19 | $39 | $69 | - |
<!-- END:GIG-TABLE -->

## Catatan per kelompok

### 1. Gig ready (menunggu publikasi manual)

- `skrip-otomasi-laporan` - 25/45/85 USD, portofolio `portfolio/automation/laporan-excel`, publish sheet tersedia.
- `omnidesk-ai` - 55/90/160 USD, produk web app lokal dengan asisten AI (Ollama).
- `kas-usaha-web-app` - 55/90/160 USD, aplikasi kas usaha + PWA.
- `penggabung-pemecah-pdf` - 25/45/80 USD, alat PDF offline.
- `pembersih-data-csv` - 25/45/80 USD, skrip CLI perapi CSV, 21 tes produk lulus, brief + QA 2026-12-25.
- `rekap-absensi-jam-kerja` - 35/55/100 USD, template Excel absensi/lembur/upah, pemeriksaan workbook lulus, brief + QA 2026-12-25.
- `kalkulator-hpp-harga-jual` - 35/55/100 USD, template Excel HPP & harga jual, pemeriksaan workbook lulus, brief + QA 2026-12-25.
- `pemeriksa-tautan-massal` - 25/45/80 USD, skrip CLI cek tautan (20 tes lulus), brief + QA 2026-12-25.
- `perapi-nama-file-massal` - 25/40/70 USD, skrip CLI rename berkas dengan undo (19 tes lulus), brief + QA 2026-12-25.
- `generator-invoice-kwitansi-offline` - 25/45/80 USD, aplikasi HTML satu file invoice/kwitansi (7 tes inti lulus), brief + QA 2026-12-25.

Catatan: Fiverr MCP tidak punya tool tulis Gig, jadi publikasi tetap manual di dashboard.

### 2. Gig draft hasil konversi produk Gumroad

Dibuat oleh `scripts/import_gumroad.py`; harga dari basis kategori riset Fiverr, bukan harga Gumroad.
Rincian: [`reports/history/GUMROAD-TO-FIVERR-REPORT.md`](reports/history/GUMROAD-TO-FIVERR-REPORT.md).
Dari 9 draft hasil konversi, 2 sudah naik ke `ready` pada 2026-12-30 dengan brief, requirements/FAQ
spesifik, dan QA PASS (`audit-kesehatan-spreadsheet`, `pencatat-kas-usaha`). 5 draft sisa masih
memakai butir manfaat hasil impor otomatis (tag generik, requirements umum) dan **belum diverifikasi**
terhadap produk aslinya; verifikasi dilakukan per batch pada run berikutnya sebelum naik ke `ready`
(sisa: `pembuat-backup-zip-terjadwal`, `pemeriksa-duplikat-file`, `pengarsip-otomatis-folder`,
`pengoptimal-gambar-massal`, `generator-slip-gaji`).

### 3. Contoh format

- `generator-slip-gaji` - contoh struktur `gig.json` lengkap, produk fiktif, tidak untuk dijual.

## Aturan promosi

- `draft` -> `ready` hanya lewat `scripts/promote_gig.py --to ready` setelah validator OK.
- Sebelum promosi: `brief.md` lengkap, butir manfaat dicocokkan dengan produk asli, QA report di `reports/quality/`, cover dirender ulang.
- `ready` -> `live` hanya setelah Gig benar-benar tayang di Fiverr.
- Maksimal 3-4 Gig aktif sebelum ada data order nyata (lihat `BUSINESS_STRATEGY.md`).
