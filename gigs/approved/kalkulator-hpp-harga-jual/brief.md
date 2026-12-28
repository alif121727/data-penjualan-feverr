# Brief Produk: Kalkulator HPP & Harga Jual

## Ringkas
- Slug: `kalkulator-hpp-harga-jual`
- Jenis produk: template spreadsheet Excel (dua workbook: KOSONG + CONTOH)
- Bahasa materi: Indonesia

## Pembeli yang dituju
Pemilik usaha makanan, kerajinan, dan produk fisik small-batch yang menjual lewat toko sendiri,
marketplace, atau reseller, serta admin yang menyusun harga jual.

## Masalah yang diselesaikan
Harga jual sering ditentukan dengan menebak atau meniru pesaing. Akibatnya laba tipis bahkan rugi
karena biaya tenaga kerja, kemasan, dan overhead tidak ikut dihitung, dan diskon marketplace tidak
pernah diuji dampaknya ke margin.

## Isi paket (deliverable)
- `Kalkulator-HPP-Harga-Jual-KOSONG.xlsx` — template siap diisi untuk produk sendiri.
- `Kalkulator-HPP-Harga-Jual-CONTOH.xlsx` — versi berisi data fiktif untuk belajar alurnya.
- `README.md` — panduan lengkap, daftar rumus, contoh, dan pemecahan masalah.
- `CARA-PAKAI.md` — langkah pemakaian singkat.
- `LISENSI.txt` dan `DISCLAIMER.txt` — ketentuan penggunaan dan batas penafian.
- `tests/check_workbook.py` — pemeriksaan struktur dan hasil contoh (opsional untuk pembeli).

## Keunggulan dibanding cara manual
- HPP per unit otomatis dari bahan, tenaga kerja, kemasan, dan overhead; resep per batch.
- Harga per satuan dihitung dari harga beli dan isi kemasan.
- Dua metode harga: margin (dari harga jual) atau markup (dari HPP), dengan pembulatan yang bisa diatur.
- Simulasi diskon dan biaya marketplace, harga minimum untuk target margin, dasbor ringkasan produk.
- Validasi input dengan pesan "Cek input" agar angka tidak masuk akal tidak lolos.

## Tingkat harga (USD, harga paket)
- Basic: `35` — template siap pakai, pemasangan, uji jalan, panduan (3 hari, 1 revisi).
- Standard: `55` — ditambah penyesuaian komponen biaya/produk pembeli (4 hari, 2 revisi).
- Premium: `100` — ditambah kustomisasi lanjutan, sesi tanya jawab 30 menit, dokumentasi tambahan
  (6 hari, 4 revisi).

## Pengiriman dan revisi
- Waktu pengiriman: 3 / 4 / 6 hari sesuai paket.
- Jumlah revisi: 1 / 2 / 4.
- Format file hasil: XLSX (KOSONG + CONTOH) beserta panduan, dikirim di order Fiverr.

## Yang dibutuhkan dari pembeli (requirements)
- Aplikasi yang dipakai: Microsoft Excel (versi berapa) atau Google Sheets.
- Jenis usaha dan produk yang dihitung.
- Komponen biaya yang ingin dihitung: bahan, tenaga kerja, kemasan, overhead.
- Target margin, metode harga (margin atau markup), dan biaya marketplace bila ada.

## Kata kunci penting
hitung HPP, harga jual, margin keuntungan, kalkulator harga produk, excel bisnis, UMKM.

## Larangan dan catatan khusus
- Tanpa klaim "pasti untung", tanpa nama klien, tanpa data pribadi.
- Bukan jasa akuntansi; keputusan harga akhir milik pembeli.
- Tanpa tautan keluar Fiverr dan tanpa ajakan transaksi di luar Fiverr.

## Hasil verifikasi (2026-12-25)
- Sumber: produk tayang `alif121727/data-penjualan-gumroad` (`products/kalkulator-hpp-harga-jual`,
  harga Gumroad Rp49.000 — tidak diubah).
- `python3 tests/check_workbook.py` di salinan produk: struktur dua workbook OK, HPP/harga/margin/
  status pada file CONTOH sesuai README.
- Butir manfaat `gig.json` dicocokkan dengan README dan berkas asli produk.
