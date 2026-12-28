# Brief Produk: Generator Invoice & Kwitansi Offline

## Ringkas
- Slug: `generator-invoice-kwitansi-offline`
- Jenis produk: aplikasi HTML satu file (pembuat invoice, kwitansi, nota)
- Bahasa materi: Indonesia

## Pembeli yang dituju
Pemilik usaha kecil, freelancer, dan penyedia jasa yang menerbitkan invoice atau kwitansi
beberapa kali sebulan dan tidak ingin berlangganan aplikasi keuangan.

## Masalah yang diselesaikan
Membuat invoice di Word atau Excel menyita waktu: nomor harus diurutkan manual, terbilang
diketik ulang, dan berkas mudah tertukar antar klien. Aplikasi daring menambah biaya bulanan
dan menaruh data pelanggan di server pihak lain.

## Isi paket (deliverable)
- `invoice-kwitansi-offline.html` — aplikasi satu file, dibuka di browser desktop, bekerja offline.
- `README.md`, `LICENSE.txt` — panduan (termasuk tips cetak PDF) dan lisensi.
- `contoh-backup.json` — contoh data untuk mencoba impor.
- `tests/test_core.js` — 7 pengujian inti perhitungan.

## Keunggulan dibanding cara manual
- Tiga jenis dokumen (invoice/faktur, kwitansi, nota) dengan tata letak A4 siap cetak.
- Nomor otomatis per bulan, terbilang rupiah otomatis, PPN, diskon per item, DP, sisa tagihan.
- Riwayat dokumen: buka, duplikat, tandai lunas, cari; draf isian pulih saat file dibuka lagi.
- Cetak/simpan PDF lewat dialog browser; backup dan pindah komputer via JSON, rekap via CSV.
- Offline penuh: tanpa permintaan jaringan, tanpa pelacakan, data di localStorage komputer sendiri.

## Tingkat harga (USD, harga paket)
- Basic: `25` — paket siap pakai, pemasangan, uji coba, panduan (3 hari, 1 revisi).
- Standard: `45` — ditambah penyesuaian kop, penomoran, dan PPN dengan data pembeli
  (4 hari, 2 revisi).
- Premium: `80` — ditambah kustomisasi tata letak lanjutan, sesi tanya jawab 30 menit,
  dokumentasi tambahan (6 hari, 4 revisi).

## Pengiriman dan revisi
- Waktu pengiriman: 3 / 4 / 6 hari sesuai paket. Revisi: 1 / 2 / 4.
- Format hasil: berkas HTML yang sudah disesuaikan + panduan + contoh backup.

## Yang dibutuhkan dari pembeli (requirements)
- Browser dan sistem operasi yang dipakai.
- Data kop usaha: nama, alamat, telepon, email, rekening.
- Format nomor dokumen dan apakah PPN dipakai.
- Satu contoh item atau dokumen lama sebagai acuan tata letak.

## Kata kunci penting
invoice, kwitansi, nota, offline, html.

## Larangan dan catatan khusus
- Tanpa klaim "terbaik/nomor 1", tanpa nama klien, tanpa data pribadi.
- Tanpa tautan keluar Fiverr dan tanpa ajakan transaksi di luar Fiverr.
- Jangan menyebut produk sebagai aplikasi akuntansi/stok atau menjanjikan sinkronisasi cloud.

## Hasil verifikasi (2026-12-25)
- Sumber: produk tayang `alif121727/data-penjualan-gumroad`
  (`products/generator-invoice-kwitansi-offline`, harga Gumroad Rp59.000 — tidak diubah).
- `node --test tests/test_core.js` di salinan produk: **7 tes lulus** (parseAngka,
  terbilangRupiah, hitungItem, hitungTotal, nomorBerikut, validDokumen).
- Tanpa permintaan jaringan pada berkas HTML (tidak ada `fetch`/`XMLHttpRequest` ke server).
- Butir manfaat di `gig.json` dicocokkan dengan `README.md`, versi 1.1.0.
