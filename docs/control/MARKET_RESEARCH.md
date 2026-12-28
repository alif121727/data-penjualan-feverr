# 01 — Market Research (FIVERR)

Tanggal riset: 24 dan 26 Desember 2026. Sumber: Fiverr MCP resmi
(`find_freelancers` + `get_freelancer_overview`, data publik), dijalankan lewat
`scripts/market_research.py`. Data mentah: `research/opportunities/raw/*.json`.
Ringkasan otomatis: `research/opportunities/2026-12-26-summary.md`.

## Angka harga pembanding

| Topik | Seller | Gig | Min | Median | Max |
| --- | --- | --- | --- | --- | --- |
| bug-fixing-web | 5 | 33 | $5 | $75 | $200 |
| dashboard-admin | 5 | 36 | $20 | $90 | $1.500 |
| game-godot | 5 | 13 | $10 | $30 | $50 |
| otomasi-excel-python | 5 | 43 | $5 | $40 | $200 |
| ui-ux-landing-page | 5 | 36 | $5 | $75 | $1.495 |
| website-umkm | 5 | 40 | $20 | $82 | $250 |
| animasi-logo | 5 | 22 | $5 | $40 | $220 |
| audio-musik | 5 | 22 | $10 | $45 | $300 |
| bisnis-excel | 5 | 38 | $5 | $30 | $400 |
| desain-sosmed | 5 | 45 | $5 | $120 | $1.490 |
| jingle-musik | 5 | 27 | $25 | $70 | $995 |
| otomasi-python | 5 | 32 | $10 | $40 | $200 |
| video-edit | 5 | 31 | $5 | $30 | $2.000 |

Catatan pembacaan: "harga" adalah harga awal Gig (paket Basic), bukan harga transaksi. Banyak Gig
memasang 5 dolar untuk paket sangat kecil, sehingga median lebih berguna daripada rata-rata. Angka
pendapatan penjual, jumlah order, dan konversi **tidak** dapat dibaca dari data publik, jadi tidak
dicantumkan.

## Temuan per kategori

### Design
Median 120 dolar pada kata kunci social media design, rentang ekstrem 5-1.490 dolar. Seller besar
menjual brand identity dengan harga 500 dolar ke atas; celah yang bisa diambil: paket brand kit
terjangkau untuk usaha kecil dengan hasil file sumber (SVG), bukan hanya PNG.

### Video & Animation
Median video editing 30 dolar, animasi logo 40 dolar. Persaingan terpadat di segmen potong-tempel
murah; celah: subtitle yang diperiksa manual dan penyerahan SRT/VTT, karena keluhan umum pelanggan
adalah subtitle otomatis yang salah pada nama merek.

### Programming & Technology
Median otomasi Python 40 dolar, otomasi Excel 40 dolar, perbaikan bug 75 dolar, dashboard admin 90
dolar. Ini kategori terkuat untuk studio ini karena produknya nyata, bisa diuji, dan bisa dikirim
sebagai paket terpasang.

### Music & Audio
Median audio editing 45 dolar, jingle 70 dolar. Jingle menuntut orisinalitas dan kemampuan produksi
musik; audio editing podcast lebih realistis karena hanya butuh ketelitian dan alat gratis.

### Business
Median bookkeeping/dashboard 30 dolar dengan rentang lebar 5-400 dolar. Celah: laporan penjualan
bulanan berbentuk HTML mandiri tanpa langganan, sesuatu yang tidak ditawarkan Gig murah.

## Keterbatasan riset

- Hanya 5-6 seller teratas per topik yang diambil karena batas tool; bukan sensus pasar.
- Tidak ada akses ke data impresi, konversi, atau volume order.
- Kebijakan Fiverr yang relevan belum diverifikasi penuh baris per baris; yang terbaca dari halaman
  resmi baru daftar kategori (lihat `QA_REPORT.md` bagian kepatuhan).
