# Pricing Analysis — FIVERR

Sumber harga pembanding: Fiverr MCP, data publik 24-26 Des 2026 (`research/opportunities/raw`).
Komisi Fiverr dihitung 20% dari harga (angka umum yang dipakai perencanaan; verifikasi tarif final
akun ada di dashboard pemilik). Pendapatan bersih = harga x 0,8 sebelum pajak.

| Gig | Pembanding riset | Min | Median | Max | Basic | Standard | Premium | Bersih Basic | Bersih Standard |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `audio-podcast-rapi` | audio-musik (22 Gig) | $10 | $45 | $300 | $40 | $85 | $160 | $32 | $68 |
| `bisnis-laporan-penjualan-bulanan` | bisnis-excel (38 Gig) | $5 | $30 | $400 | $45 | $90 | $170 | $36 | $72 |
| `desain-brand-kit-sosmed` | desain-sosmed (45 Gig) | $5 | $120 | $1490 | $45 | $95 | $180 | $36 | $76 |
| `kas-usaha-web-app` | website-umkm (40 Gig) | $20 | $82 | $250 | $55 | $90 | $160 | $44 | $72 |
| `omnidesk-ai` | dashboard-admin (36 Gig) | $20 | $90 | $1500 | $55 | $90 | $160 | $44 | $72 |
| `pembersih-data-csv` | otomasi-python (32 Gig) | $10 | $40 | $200 | $25 | $45 | $80 | $20 | $36 |
| `penggabung-pemecah-pdf` | otomasi-python (32 Gig) | $10 | $40 | $200 | $25 | $45 | $80 | $20 | $36 |
| `perapi-nama-file-massal` | otomasi-python (32 Gig) | $10 | $40 | $200 | $25 | $40 | $70 | $20 | $32 |
| `skrip-otomasi-laporan` | otomasi-excel-python (43 Gig) | $5 | $40 | $200 | $25 | $45 | $85 | $20 | $36 |
| `video-reels-subtitle` | video-edit (31 Gig) | $5 | $30 | $2000 | $35 | $75 | $140 | $28 | $60 |

## Alasan penetapan

- **Programming & Tech**: median pasar 40 dolar. Basic 25 dolar dipakai sebagai pintu masuk karena
  yang dijual adalah alat siap pakai + pemasangan, bukan pembangunan dari nol; Standard 40-45 dolar
  berada di median; Premium 70-85 dolar untuk kustomisasi dan pendampingan.
- **Desain (brand kit)**: median 120 dolar. Basic 45 dolar sengaja di bawah median karena portofolio
  Fiverr belum punya ulasan; Premium 180 dolar untuk paket lengkap dengan guideline.
- **Video (reels)**: median 30 dolar tetapi banyak Gig 5 dolar untuk potongan sangat kecil. Basic 35
  dolar menempatkan penawaran di atas Gig murah agar tidak bertarung di harga terendah.
- **Audio (podcast)**: median 45 dolar. Basic 40 dolar untuk 15 menit; Premium 160 dolar untuk 90
  menit plus tiga klip promosi.
- **Bisnis (laporan penjualan)**: median 30 dolar untuk jasa pembukuan, sedangkan Gig dashboard
  serupa berada di 40-100 dolar. Basic 45 dolar masuk di rentang itu.

## Batas perhitungan

- Belum ada data konversi atau penjualan nyata; angka ini rencana, bukan hasil.
- Belum menghitung biaya alat (hanya perangkat lunak gratis), pajak, atau biaya penarikan dana.
- Harga boleh berubah setelah 20-30 hari data impresi dan klik tersedia dari dashboard pemilik.
