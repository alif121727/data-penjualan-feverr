# PORTFOLIO-REPORT — PHASE 3

Tanggal: 2026-12-24. STATUS: **PARTIAL** (1 dari 3 portofolio rencana selesai).

## Portofolio 1 — `laporan-excel` (SELESAI)

| Aspek | Isi |
| --- | --- |
| Lokasi | `portfolio/automation/laporan-excel/` |
| Tujuan | Mengubah CSV penjualan menjadi rekap XLSX + laporan HTML |
| Teknologi | Python 3.9+, stdlib saja (`csv`, `zipfile`, XML, `html`) |
| Fitur | Deteksi pemisah CSV, validasi per baris, rekap bulanan, produk teratas, XLSX 2 sheet, laporan HTML + grafik SVG |
| Bukti | 13 tes unit lulus; XLSX hasil uji dibuka ulang dengan `openpyxl` (QA saja); screenshot `screenshots/laporan-penjualan.png` |
| Batasan | Satu file masukan per jalan; tidak membaca `.xlsx` sebagai masukan |
| Kontribusi | 100% ditulis di repo ini, data contoh fiktif, tanpa aset pihak ketiga |

Perintah bukti:
```bash
cd portfolio/automation/laporan-excel
python3 laporan.py --input contoh-penjualan.csv --xlsx rekap.xlsx --html laporan.html
python3 -m unittest discover -s tests
```

## Portofolio berikutnya (belum dikerjakan)
| Prioritas | Proyek | Kategori | Alasan |
| --- | --- | --- | --- |
| 2 | Dashboard data single-file (HTML/CSS/JS tanpa framework) | `portfolio/dashboards/` | Mendukung Gig skor 71.8 (median $90) |
| 3 | Template company profile UMKM responsif | `portfolio/websites/` | Mendukung Gig skor 71.7 (median $82.5) |

## Catatan jujur
- Belum ada portofolio UI/UX dan game; kategori itu juga belum layak diprioritaskan menurut skor.
- Tidak ada testimoni atau proyek klien yang diklaim; semua isi portofolio adalah pekerjaan sendiri.
