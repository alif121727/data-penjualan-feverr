# Brief Produk: Template Rekap Absensi & Jam Kerja

## Ringkas
- Slug: `rekap-absensi-jam-kerja`
- Jenis produk: template spreadsheet Excel (dua workbook: KOSONG + CONTOH)
- Bahasa materi: Indonesia

## Pembeli yang dituju
Pemilik usaha kecil, admin, dan supervisor yang mencatat kehadiran karyawan di Excel dan
menghitung jam kerja, lembur, serta upah secara manual.

## Masalah yang diselesaikan
Absensi yang dicatat di spreadsheet biasanya berakhir hitung manual: selisih jam masuk dan
keluar, potong istirahat, pisahkan lembur, lalu jumlahkan upah satu per satu. Untuk shift yang
melewati tengah malam dan karyawan dengan tarif berbeda, cara ini lambat dan rawan salah.

## Isi paket (deliverable)
- `Rekap-Absensi-Jam-Kerja-KOSONG.xlsx` — template siap diisi.
- `Rekap-Absensi-Jam-Kerja-CONTOH.xlsx` — contoh lengkap dengan data fiktif.
- `README.md` — panduan, aturan hitung, contoh, dan pemecahan masalah.
- `CARA-PAKAI.md` — langkah pemakaian singkat.
- `LISENSI.txt` dan `DISCLAIMER.txt` — ketentuan penggunaan dan batas penafian.
- `tests/check_workbook.py` — pemeriksaan struktur dan hasil contoh (opsional untuk pembeli).

## Keunggulan dibanding cara manual
- Jam kerja dihitung otomatis (jam keluar - jam masuk - istirahat), termasuk shift melewati tengah malam.
- Lembur otomatis di atas jam normal dengan pengali upah yang bisa diatur.
- Rekap per periode: hadir, izin, sakit, cuti, alpha, total jam, lembur, dan upah.
- Dropdown kode karyawan dan status, plus penanda "Kode tidak dikenal" untuk mencegah salah input.
- Pengaturan periode, jam normal, pengali lembur, dan pembulatan upah di satu tempat.

## Tingkat harga (USD, harga paket)
- Basic: `35` — template siap pakai, pemasangan, uji jalan, panduan (3 hari, 1 revisi).
- Standard: `55` — ditambah penyesuaian aturan shift/tarif dengan data pembeli (4 hari, 2 revisi).
- Premium: `100` — ditambah kustomisasi lanjutan, sesi tanya jawab 30 menit, dokumentasi tambahan
  (6 hari, 4 revisi).

## Pengiriman dan revisi
- Waktu pengiriman: 3 / 4 / 6 hari sesuai paket.
- Jumlah revisi: 1 / 2 / 4.
- Format file hasil: XLSX (KOSONG + CONTOH) beserta panduan, dikirim di order Fiverr.

## Yang dibutuhkan dari pembeli (requirements)
- Aplikasi yang dipakai: Microsoft Excel (versi berapa) atau Google Sheets.
- Pola shift: jam masuk/keluar, durasi istirahat, ada tidaknya shift melewati tengah malam.
- Aturan upah: tarif per jam, pengali lembur, pembulatan upah.
- Contoh data kehadiran satu periode (boleh data dummy tanpa nama asli).

## Kata kunci penting
rekap absensi, jam kerja otomatis, lembur otomatis, absensi excel, rekap upah, shift malam.

## Larangan dan catatan khusus
- Tanpa klaim "terbaik/nomor 1/pasti untung", tanpa nama klien, tanpa data pribadi.
- Jangan meminta data karyawan asli; arahkan pembeli memakai data dummy.
- Tanpa tautan keluar Fiverr dan tanpa ajakan transaksi di luar Fiverr.

## Hasil verifikasi (2026-12-25)
- Sumber: produk tayang `alif121727/data-penjualan-gumroad` (`products/rekap-absensi-jam-kerja`,
  harga Gumroad Rp39.000 — tidak diubah).
- `python3 tests/check_workbook.py` di salinan produk: struktur dua workbook OK, file KOSONG bersih,
  hasil contoh sesuai README (K001 36,5 jam/Rp975.000; K002 30 jam/Rp660.000; K003 0).
- Butir manfaat `gig.json` dicocokkan dengan README dan berkas asli produk.
