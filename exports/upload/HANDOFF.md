# Handoff — mengirim Gig ke Fiverr

Dokumen ini untuk agen atau orang yang mengunggah Gig ke Fiverr. Sumber kebenaran: berkas di
folder ini dan `gigs/` di repo. Jangan mengarang isi yang tidak ada di sini.

## Isi folder

| Berkas | Isi |
| --- | --- |
| `RUNBOOK.md` | urutan publikasi dan tabel pelacak |
| `<slug>/0-payload.json` | data Gig siap konsumsi mesin (judul, kategori, tag, deskripsi, paket, requirements, FAQ, berkas) |
| `<slug>/3-copy.md` | teks siap tempel untuk manusia |
| `<slug>/CHECKLIST.md` | langkah per Gig |
| `<slug>/1-cover.png`, `2-thumb.png` | gambar 1280x769 dan 550x370 |
| `<slug>/4-delivery/` | ZIP produk + SHA256SUMS untuk pengiriman order |
| `all-gigs.json` | seluruh payload dalam satu berkas |

Gambar dan ZIP tidak disimpan di git (`.gitignore`). Jalankan `python3 scripts/build_upload_kit.py`
di repo untuk membuatnya ulang dari `gigs/*/*/assets/` dan `dist/`.

## Aturan pengiriman data

1. Pakai `0-payload.json` apa adanya. Jangan mengubah harga, judul, atau isi paket tanpa
   persetujuan pemilik.
2. Batas Fiverr sudah diperiksa (`limits_check.ok` harus `true`). Kalau `false`, jangan unggah;
   laporkan `issues` ke pemilik.
3. Gambar: `1-cover.png` (1280x769) sebagai gambar utama, `2-thumb.png` bila diminta thumbnail.
4. Simpan sebagai **draft** lebih dulu. Publikasi hanya setelah pemilik menyetujui.
5. Jangan mengklaim berhasil sebelum halaman Gig terbuka dan URL-nya tercatat.
6. Setelah publish, catat URL di repo:
   `python3 scripts/mark_gig_live.py --slug <slug> --url <URL>`, lalu jalankan
   `python3 scripts/build_publish_sheet.py` dan `python3 scripts/build_upload_kit.py`.

## Ringkasan Gig

| Slug | Judul | Basic | Kategori | Payload |
| --- | --- | --- | --- | --- |
| `pembersih-data-csv` | Pembersih Data CSV — rapikan data & hapus duplikat | $25 | Programming & Tech > Data Processing | [`0-payload.json`](pembersih-data-csv/0-payload.json) |
| `perapi-nama-file-massal` | Perapi Nama File Massal — rename aman, ada undo | $25 | Programming & Tech > Software Development | [`0-payload.json`](perapi-nama-file-massal/0-payload.json) |
| `video-reels-subtitle` | Edit Video Reels + Subtitle Rapi Vertikal Siap Unggah | $35 | Video & Animation > Video Editing | [`0-payload.json`](video-reels-subtitle/0-payload.json) |
| `desain-brand-kit-sosmed` | Desain Brand Kit & Template Sosmed Rapi Siap Pakai | $45 | Graphics & Design > Social Media Design | [`0-payload.json`](desain-brand-kit-sosmed/0-payload.json) |
| `bisnis-laporan-penjualan-bulanan` | Laporan Penjualan Bulanan dari CSV ke Dashboard HTML | $45 | Programming & Tech > Data Processing & Management | [`0-payload.json`](bisnis-laporan-penjualan-bulanan/0-payload.json) |
| `audio-podcast-rapi` | Rapikan Audio Podcast — Noise, Level, dan Cue Sheet | $40 | Music & Audio > Audio Editing | [`0-payload.json`](audio-podcast-rapi/0-payload.json) |
| `skrip-otomasi-laporan` | Skrip Python Otomasi Laporan Excel dan CSV Anda | $25 | Programming & Tech > Software Development > Scripts & Utilities | [`0-payload.json`](skrip-otomasi-laporan/0-payload.json) |
| `penggabung-pemecah-pdf` | Penggabung & Pemecah PDF — pasang & sesuaikan | $25 | Programming & Tech > Scripts & Utilities | [`0-payload.json`](penggabung-pemecah-pdf/0-payload.json) |
| `kas-usaha-web-app` | Kas Usaha Web App + PWA — pasang & sesuaikan | $55 | Programming & Tech > Website Development | [`0-payload.json`](kas-usaha-web-app/0-payload.json) |
| `omnidesk-ai` | OmniDesk AI — Ruang Kerja Lokal — pasang & sesuaikan | $55 | Programming & Tech > Website Development | [`0-payload.json`](omnidesk-ai/0-payload.json) |
| `generator-invoice-kwitansi-offline` | Generator Invoice & Kwitansi Offline — satu file HTML | $25 | Programming & Tech > Software Development | [`0-payload.json`](generator-invoice-kwitansi-offline/0-payload.json) |
| `kalkulator-hpp-harga-jual` | Kalkulator HPP & Harga Jual — template Excel siap pakai | $35 | Programming & Tech > Software Development | [`0-payload.json`](kalkulator-hpp-harga-jual/0-payload.json) |
| `pemeriksa-tautan-massal` | Pemeriksa Tautan Massal — temukan tautan mati & redirect | $25 | Programming & Tech > Software Development | [`0-payload.json`](pemeriksa-tautan-massal/0-payload.json) |
| `rekap-absensi-jam-kerja` | Template Rekap Absensi & Jam Kerja — hitung lembur otomatis | $35 | Programming & Tech > Software Development | [`0-payload.json`](rekap-absensi-jam-kerja/0-payload.json) |

## Yang tidak boleh dilakukan

- Mengubah harga Gig yang sudah tayang, atau menaikkan/menurunkan tanpa perintah pemilik.
- Menulis klaim seperti 'sudah tayang' sebelum URL ada.
- Mengunggah ulang produk pihak lain atau gambar dari internet.
- Menyentuh pengaturan akun, payout, atau identitas.
