# Runbook unggah Gig Fiverr

Dibuat oleh `scripts/build_upload_kit.py`. Fiverr MCP tidak punya tool untuk membuat Gig,
jadi urutan ini dijalankan pemilik di dashboard. Semua teks sudah siap tempel.

## Urutan publikasi (disarankan)

| # | Gig | Basic | Produk pengiriman | Folder |
| --- | --- | --- | --- | --- |
| 1 | Pembersih Data CSV — pasang & sesuaikan | $25 | pembersih-csv | [`pembersih-data-csv/`](pembersih-data-csv/CHECKLIST.md) |
| 2 | Perapi Nama File Massal — pasang & sesuaikan | $25 | rapi-nama-file | [`perapi-nama-file-massal/`](perapi-nama-file-massal/CHECKLIST.md) |
| 3 | Edit Video Reels + Subtitle Rapi Vertikal Siap Unggah | $35 | konverter-subtitle | [`video-reels-subtitle/`](video-reels-subtitle/CHECKLIST.md) |
| 4 | Desain Brand Kit & Template Sosmed Rapi Siap Pakai | $45 | - | [`desain-brand-kit-sosmed/`](desain-brand-kit-sosmed/CHECKLIST.md) |
| 5 | Laporan Penjualan Bulanan dari CSV ke Dashboard HTML | $45 | - | [`bisnis-laporan-penjualan-bulanan/`](bisnis-laporan-penjualan-bulanan/CHECKLIST.md) |
| 6 | Rapikan Audio Podcast — Noise, Level, dan Cue Sheet | $40 | - | [`audio-podcast-rapi/`](audio-podcast-rapi/CHECKLIST.md) |
| 7 | Skrip Python Otomasi Laporan Excel dan CSV Anda | $25 | - | [`skrip-otomasi-laporan/`](skrip-otomasi-laporan/CHECKLIST.md) |
| 8 | Penggabung & Pemecah PDF — pasang & sesuaikan | $25 | - | [`penggabung-pemecah-pdf/`](penggabung-pemecah-pdf/CHECKLIST.md) |
| 9 | Kas Usaha Web App + PWA — pasang & sesuaikan | $55 | - | [`kas-usaha-web-app/`](kas-usaha-web-app/CHECKLIST.md) |
| 10 | OmniDesk AI — Ruang Kerja Lokal — pasang & sesuaikan | $55 | - | [`omnidesk-ai/`](omnidesk-ai/CHECKLIST.md) |

Alasan urutan: tiga Gig pertama sudah punya produk teruji sehingga bisa dikirim hari itu juga;
Gig desain dan bisnis menyusul karena hasilnya jasa dengan contoh visual.

## Langkah per Gig (sekali jalan, sekitar 10 menit)

1. Buka folder Gig di atas, baca `CHECKLIST.md`.
2. Buka Fiverr → Selling → Gigs → Create a new Gig.
3. Salin isi `3-copy.md` berurutan: judul, kategori, tag, deskripsi, paket, requirements, FAQ.
4. Unggah `1-cover.png` (1280x769) sebagai gambar utama.
5. Pratinjau di ponsel, simpan sebagai draft.
6. Setelah pemilik menyetujui, publish lalu catat URL-nya.

## Tabel pelacak

| Gig | Tanggal draft | Tanggal publish | URL | Status repo |
| --- | --- | --- | --- | --- |
| `pembersih-data-csv` | | | | ready |
| `perapi-nama-file-massal` | | | | ready |
| `video-reels-subtitle` | | | | ready |
| `desain-brand-kit-sosmed` | | | | ready |
| `bisnis-laporan-penjualan-bulanan` | | | | ready |
| `audio-podcast-rapi` | | | | ready |
| `skrip-otomasi-laporan` | | | | ready |
| `penggabung-pemecah-pdf` | | | | ready |
| `kas-usaha-web-app` | | | | ready |
| `omnidesk-ai` | | | | ready |

## Setelah publish

```bash
python3 scripts/mark_gig_live.py --slug <slug> --url https://www.fiverr.com/<...>
python3 scripts/build_publish_sheet.py
python3 scripts/build_upload_kit.py
```

Perintah pertama memindahkan Gig ke `gigs/live/`, mencatat URL, dan memperbarui register.
Tanpa URL, status tidak boleh diubah menjadi `live`.
