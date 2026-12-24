# Brief Produk: Pembersih Data CSV

## Ringkas
- Slug: `pembersih-data-csv`
- Jenis produk: alat Python siap pakai + jasa pemasangan dan penyesuaian
- Bahasa materi: Indonesia

## Pembeli yang dituju
Admin toko online, staf operasional, analis pemula, dan pemilik usaha kecil yang menerima
ekspor CSV dari marketplace, sistem kasir, atau formulir daring lalu harus merapikannya setiap
minggu. Biasanya mereka bekerja dengan Excel dan tidak ingin menulis skrip sendiri.

## Masalah yang diselesaikan
Ekspor CSV hampir selalu kotor: baris kosong di ekor file, kolom tanpa nama, header dengan spasi
dan huruf besar-kecil campur, serta nilai ganda. Merapikannya manual di Excel memakan 20-40 menit
per file, tidak konsisten antar minggu, dan rawan salah hapus kolom. Kalau file harus masuk ke
dashboard atau alat analisis, satu header salah sudah cukup membuat unggahan gagal.

## Isi paket (deliverable)
- Alat `pembersih_csv.py` yang menjalankan: buang baris/kolom kosong, rapikan header menjadi
  snake_case unik, dan mode pratinjau sebelum menulis hasil
- Pemasangan dan uji jalan di komputer pembeli (Windows, macOS, atau Linux)
- Panduan pemakaian Bahasa Indonesia berisi contoh perintah dan penjelasan keluaran
- Pendampingan singkat 1 sesi tulis untuk pemakaian pertama
- Berkas hasil tidak pernah menimpa masukan tanpa izin tertulis dari pembeli

## Keunggulan dibanding cara manual
- Satu perintah untuk file yang sama setiap minggu, hasilnya konsisten
- Mode pratinjau: pembeli melihat perubahan sebelum file apa pun ditulis
- Berjalan lokal; data tidak diunggah ke layanan pihak ketiga mana pun

## Tingkat harga (USD, harga paket)
- Basic: `25` — pemasangan alat apa adanya, uji pada 1 contoh file, 1 revisi, 3 hari
- Standard: `45` — ditambah penyesuaian aturan header/kolom untuk data pembeli, uji 3 file, 2 revisi, 4 hari
- Premium: `80` — ditambah aturan khusus (pemisah, encoding, kolom wajib) dan sesi tanya jawab 30 menit, 4 revisi, 6 hari

## Pengiriman dan revisi
- Waktu pengiriman: 3 / 4 / 6 hari sesuai paket
- Jumlah revisi: 1 / 2 / 4
- Format hasil: ZIP berisi alat, contoh sebelum-sesudah, panduan, dan catatan pemasangan

## Yang dibutuhkan dari pembeli (requirements)
- Sistem operasi dan versi Python yang terpasang (atau minta dipasangkan sekalian)
- 1-3 contoh file CSV asli, boleh data dummy, beserta penjelasan singkat tiap kolom
- Kolom yang ingin dibuang, diganti nama, atau diwajibkan
- Format keluaran yang diinginkan: CSV saja, CSV + ringkasan perubahan, atau XLSX

## Yang tidak termasuk
- Membuat aplikasi baru dari nol atau dashboard web
- Membersihkan data yang aturannya berubah tiap file tanpa pola yang jelas
- Berlangganan, biaya per pemakaian, atau penyimpanan cloud

## Kata kunci penting
pembersih csv, rapikan data, data cleaning, csv ke excel, otomasi data, python

## Risiko dan mitigasi
- Data pembeli bisa memuat informasi pribadi: minta versi dummy lebih dulu, dan tegaskan alat
  berjalan lokal.
- Aturan pembersihan bisa berbeda antar file: sepakati aturan tertulis di awal agar revisi
  tidak melebar.
