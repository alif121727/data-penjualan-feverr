# Brief Produk: Pemeriksa Tautan Massal

## Ringkas
- Slug: `pemeriksa-tautan-massal`
- Jenis produk: skrip CLI Python satu file (pemeriksa tautan)
- Bahasa materi: Indonesia

## Pembeli yang dituju
Pemilik situs, pengelola konten, dan tim SEO yang punya ratusan tautan di halaman, katalog,
atau sitemap dan perlu tahu mana yang mati atau salah arah.

## Masalah yang diselesaikan
Tautan mati (404), error server (5xx), dan redirect berantai merugikan pembaca dan mutu situs,
tetapi memeriksanya dengan klik satu per satu tidak realistis untuk daftar panjang. Alat
pemeriksa daring berbayar menambah biaya bulanan dan sering membatasi jumlah tautan.

## Isi paket (deliverable)
- `cek_tautan.py` — program utama, Python 3.10+, pustaka standar saja.
- `contoh/tautan.txt`, `contoh/daftar-tautan.csv`, `contoh/sitemap-contoh.xml` — contoh input.
- `README.md`, `LISENSI.txt`, `DISCLAIMER.txt` — panduan, lisensi, batas tanggung jawab.
- `tests/test_cek_tautan.py` — 20 pengujian otomatis.

## Keunggulan dibanding cara manual
- Input TXT, CSV (kolom `url`), sitemap XML, atau URL sitemap yang diunduh otomatis, plus stdin.
- Pemeriksaan paralel dengan `--workers`, `--timeout`, `--retries`; HEAD lalu GET otomatis.
- Hasil dikelompokkan ok / redirect / broken / error, lengkap dengan status HTTP.
- Laporan CSV dan HTML, serta kode keluar 0/1/2 agar bisa dipakai di cron.

## Tingkat harga (USD, harga paket)
- Basic: `25` — paket siap pakai, pemasangan, uji jalan, panduan (3 hari, 1 revisi).
- Standard: `45` — ditambah penyesuaian opsi dan laporan dengan data pembeli (4 hari, 2 revisi).
- Premium: `80` — ditambah kustomisasi lanjutan, sesi tanya jawab 30 menit, dokumentasi tambahan
  (6 hari, 4 revisi).

## Pengiriman dan revisi
- Waktu pengiriman: 3 / 4 / 6 hari sesuai paket. Revisi: 1 / 2 / 4.
- Format hasil: paket berkas alat + contoh laporan CSV/HTML dari data pembeli + panduan.

## Yang dibutuhkan dari pembeli (requirements)
- Sistem operasi dan versi Python (minimal 3.10).
- Contoh daftar tautan (TXT, CSV, atau URL sitemap).
- Opsi yang dibutuhkan: jumlah pekerja, timeout, format laporan.
- Rencana pemakaian: manual, cron harian, atau bagian alur kerja lain.

## Kata kunci penting
cek tautan mati, broken link, cek redirect, seo, python.

## Larangan dan catatan khusus
- Tanpa klaim "terbaik/nomor 1", tanpa nama klien, tanpa data pribadi.
- Tanpa tautan keluar Fiverr dan tanpa ajakan transaksi di luar Fiverr.
- Jangan menjanjikan crawler penjelajah situs: cakupan hanya tautan yang diberikan atau isi sitemap.

## Hasil verifikasi (2026-12-25)
- Sumber: produk tayang `alif121727/data-penjualan-gumroad` (`products/pemeriksa-tautan-massal`,
  harga Gumroad Rp29.000 — tidak diubah).
- `python3 -m unittest discover -s tests` di salinan produk: **20 tes lulus**.
- CLI dijalankan pada `contoh/tautan.txt` (server lokal uji): kategori ok/broken tampil benar.
- Butir manfaat di `gig.json` dicocokkan dengan `README.md` dan berkas asli produk.
