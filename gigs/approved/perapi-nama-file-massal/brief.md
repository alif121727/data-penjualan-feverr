# Brief Produk: Perapi Nama File Massal

## Ringkas
- Slug: `perapi-nama-file-massal`
- Jenis produk: alat Python siap pakai + jasa pemasangan dan penyesuaian
- Bahasa materi: Indonesia

## Pembeli yang dituju
Staf administrasi, pengelola arsip dokumen, fotografer, dan guru/dosen yang menyimpan ratusan
sampai ribuan berkas dengan nama berantakan hasil pindai atau unduhan massal. Mereka biasanya
memakai Windows dan merapikan nama file satu per satu dengan klik kanan.

## Masalah yang diselesaikan
Nama file hasil pindai atau unduhan massal sering berurutan acak, mengandung spasi ganda, atau
memuat nomor dokumen yang harus dipindah posisinya. Mengganti nama 300 file secara manual butuh
satu sampai dua jam, mudah terlewat, dan rawan salah ketik. Kalau nama file dipakai sebagai kunci
di sistem arsip, satu nama keliru membuat pencarian dokumen gagal.

## Isi paket (deliverable)
- Alat `rapi_nama.py` dengan tiga kemampuan: pratinjau tanpa mengubah apa pun, penomoran urut
  (jumlah digit dan nomor awal bisa diatur), serta cari-ganti teks pada nama file
- Pemasangan dan uji jalan pada folder contoh milik pembeli
- Panduan pemakaian Bahasa Indonesia, termasuk contoh perintah aman (pratinjau lebih dulu)
- Pendampingan singkat untuk pemakaian pertama

## Keunggulan dibanding cara manual
- Tanpa `--apply` tidak ada file yang berubah; pembeli bisa membaca rencana perubahan lebih dulu
- Aturan penomoran seragam, jadi urutan arsip konsisten antar batch
- Berjalan lokal dan hanya menyentuh nama file, bukan isi berkas

## Tingkat harga (USD, harga paket)
- Basic: `25` — pemasangan alat apa adanya, uji pada 1 folder contoh (≤100 file), 1 revisi, 3 hari
- Standard: `40` — ditambah pola nama khusus (prefix/suffix, format tanggal, nomor urut), uji 3 folder, 2 revisi, 4 hari
- Premium: `70` — ditambah aturan lanjutan (ekstensi berbeda, pemetaan nama dari daftar Excel) dan sesi tanya jawab 30 menit, 4 revisi, 6 hari

## Pengiriman dan revisi
- Waktu pengiriman: 3 / 4 / 6 hari sesuai paket
- Jumlah revisi: 1 / 2 / 4
- Format hasil: ZIP berisi alat, contoh daftar nama sebelum-sesudah, panduan, dan catatan pemasangan

## Yang dibutuhkan dari pembeli (requirements)
- Sistem operasi dan versi Python (atau minta dipasangkan sekalian)
- Jumlah file dan contoh 10 nama file lama beserta nama tujuan yang diinginkan
- Aturan penomoran: jumlah digit, nomor awal, dan apakah nomor ikut di depan atau di belakang
- Apakah perlu cadangan otomatis (salinan nama lama) sebelum perubahan

## Yang tidak termasuk
- Mengubah isi dokumen, menggabungkan PDF, atau mengoreksi hasil pindai
- Menyentuh file di luar folder yang disepakati
- Berlangganan atau pemrosesan di cloud

## Kata kunci penting
rename massal, rapikan nama file, otomasi file, skrip python, arsip dokumen

## Risiko dan mitigasi
- Salah pola bisa membuat nama file sulit dikembalikan: wajib pratinjau dan sepakati cadangan
  nama lama sebelum `--apply`.
- Folder pembeli bisa berisi file penting: batasi folder kerja dan minta konfirmasi daftar file
  sebelum eksekusi.
