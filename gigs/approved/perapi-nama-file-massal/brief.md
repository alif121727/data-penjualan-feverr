# Brief Produk: Perapi Nama File Massal

## Ringkas
- Slug: `perapi-nama-file-massal`
- Jenis produk: skrip CLI Python satu file (penamaan ulang berkas massal)
- Bahasa materi: Indonesia

## Pembeli yang dituju
Fotografer, staf administrasi, guru, dan pemilik usaha kecil yang menerima ratusan berkas
dari kamera, pemindai, unduhan, atau ekspor aplikasi dengan nama berantakan.

## Masalah yang diselesaikan
Nama seperti `IMG_2031.JPG`, `Dokumen (3).pdf`, atau `laporan fix FINAL.pdf` menyulitkan
pencarian dan pengurutan. Mengganti nama satu per satu lambat, dan alat rename tanpa pratinjau
berisiko merusak urutan atau menimpa berkas.

## Isi paket (deliverable)
- `rapikan_nama.py` — program utama, Python 3.8+, pustaka standar saja, tanpa internet.
- `README.md`, `LICENSE.txt`, `DISCLAIMER.txt` — panduan, lisensi, batas tanggung jawab.
- `tests/test_rapikan_nama.py` — 19 pengujian otomatis.

## Keunggulan dibanding cara manual
- Pratinjau lebih dulu; tanpa `--apply` tidak ada berkas yang berubah.
- Aturan lengkap: cari-ganti, besar/kecil huruf, slug, awalan tanggal, awalan/akhiran, nomor urut.
- Sortir nama/waktu ubah/ukuran, opsi rekursif, filter ekstensi, penanganan bentrok `-2`, `-3`.
- Catatan rename di folder `.rapikan_nama` dan pembatalan lewat `--undo`.

## Tingkat harga (USD, harga paket)
- Basic: `25` — paket siap pakai, pemasangan, uji jalan, panduan (3 hari, 1 revisi).
- Standard: `40` — ditambah penyesuaian aturan nama dengan data pembeli (4 hari, 2 revisi).
- Premium: `70` — ditambah kustomisasi lanjutan, sesi tanya jawab 30 menit, dokumentasi tambahan
  (6 hari, 4 revisi).

## Pengiriman dan revisi
- Waktu pengiriman: 3 / 4 / 6 hari sesuai paket. Revisi: 1 / 2 / 4.
- Format hasil: paket berkas alat + hasil pratinjau pada salinan folder pembeli + panduan.

## Yang dibutuhkan dari pembeli (requirements)
- Sistem operasi dan versi Python (minimal 3.8).
- Contoh daftar nama berkas dan struktur folder.
- Aturan nama akhir yang diinginkan.
- Apakah subfolder ikut diproses dan ekstensi apa yang disentuh.

## Kata kunci penting
rename file, rapikan nama file, otomasi file, python, cli.

## Larangan dan catatan khusus
- Tanpa klaim "terbaik/nomor 1", tanpa nama klien, tanpa data pribadi.
- Tanpa tautan keluar Fiverr dan tanpa ajakan transaksi di luar Fiverr.
- Jangan menjanjikan pemindahan isi berkas atau pengubahan ekstensi.

## Hasil verifikasi (2026-12-25)
- Sumber: produk tayang `alif121727/data-penjualan-gumroad` (`products/perapi-nama-file-massal`,
  harga Gumroad Rp29.000 — tidak diubah).
- `python3 -m unittest discover -s tests` di salinan produk: **19 tes lulus**.
- Butir manfaat di `gig.json` dicocokkan dengan `README.md` dan berkas asli produk.
