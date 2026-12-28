# Brief Produk: Pembersih Data CSV

## Ringkas
- Slug: `pembersih-data-csv`
- Jenis produk: skrip CLI Python satu file (alat perapi data)
- Bahasa materi: Indonesia

## Pembeli yang dituju
Admin toko online, staf data, freelancer, dan pemilik usaha kecil yang menerima ekspor CSV
dari aplikasi (marketplace, kasir, formulir) lalu mengolahnya di Excel atau Google Sheets.

## Masalah yang diselesaikan
Data CSV hasil ekspor biasanya kotor: spasi ganda, spasi di awal/akhir, BOM dan karakter tak
terlihat, email campur huruf besar, nomor HP dengan format berbeda, tanggal tidak seragam,
baris duplikat, serta kolom kosong. Membersihkannya manual di Excel memakan waktu dan rawan
salah, terutama saat file berisi ribuan baris.

## Isi paket (deliverable)
- `pembersih_data_csv.py` (23 KB) — alat utama, satu file, tanpa dependensi tambahan.
- `contoh_data_kotor.csv` — contoh data untuk latihan langsung.
- `README.md` — panduan pemakaian dan aturan normalisasi tiap kolom.
- `CARA-PAKAI.md` — langkah singkat dari pemasangan sampai hasil.
- `LICENSE.txt` dan `DISCLAIMER.txt` — lisensi pemakaian dan batas tanggung jawab.
- `tests/test_pembersih_data_csv.py` — 21 pengujian otomatis yang bisa dijalankan pembeli.

## Keunggulan dibanding cara manual
- Aturan normalisasi konsisten untuk semua file, tidak bergantung ketelitian tangan.
- Mode pratinjau: file masukan tidak pernah ditimpa tanpa izin.
- Laporan JSON berisi jumlah baris masuk/keluar, duplikat yang dibuang, dan sel yang dinormalisasi.
- Deteksi otomatis encoding (UTF-8, CP1252, Latin-1) dan delimiter (koma, titik koma, tab, pipa).

## Tingkat harga (USD, harga paket)
- Basic: `25` — paket siap pakai, pemasangan, uji jalan, panduan (3 hari, 1 revisi).
- Standard: `45` — ditambah penyesuaian aturan/kolom dengan data pembeli (4 hari, 2 revisi).
- Premium: `80` — ditambah kustomisasi lanjutan, sesi tanya jawab 30 menit, dokumentasi tambahan
  (6 hari, 4 revisi).

## Pengiriman dan revisi
- Waktu pengiriman: 3 / 4 / 6 hari sesuai paket.
- Jumlah revisi: 1 / 2 / 4.
- Format file hasil: CSV bersih + laporan JSON + panduan (dikirim sebagai paket file di order Fiverr).

## Yang dibutuhkan dari pembeli (requirements)
- Sistem operasi dan versi Python (minimal 3.9).
- Satu contoh CSV (boleh dummy) dan kolom yang perlu dirapikan.
- Aturan yang diinginkan: format nomor HP, format tanggal, kolom kunci hapus duplikat.
- Hasil akhir yang diinginkan: nama file keluaran dan isi laporan yang perlu.

## Kata kunci penting
data cleaning, rapikan CSV, hapus duplikat, normalisasi nomor HP, format tanggal ISO, excel.

## Larangan dan catatan khusus
- Tanpa klaim "terbaik/nomor 1/pasti untung", tanpa nama klien, tanpa data pribadi.
- Tanpa tautan keluar Fiverr dan tanpa ajakan transaksi di luar Fiverr.
- Produk berjalan offline; jangan menjanjikan pemrosesan data di server kami.

## Hasil verifikasi (2026-12-25)
- Sumber: produk tayang `alif121727/data-penjualan-gumroad` (`products/pembersih-data-csv`,
  harga Gumroad Rp29.000 — tidak diubah).
- `python3 -m unittest discover -s tests` di salinan produk: **21 tes lulus**.
- Isi paket dan butir manfaat di `gig.json` dicocokkan dengan README dan berkas asli produk.
