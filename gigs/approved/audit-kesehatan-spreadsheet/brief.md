# Brief Produk: Audit Kesehatan Spreadsheet

## Ringkas
- Slug: `audit-kesehatan-spreadsheet`
- Jenis produk: pemeriksa struktur workbook Excel (skor kesehatan 0–100) + jasa pemasangan di Fiverr
- Bahasa materi: Indonesia

## Pembeli yang dituju
Admin gudang, staf keuangan, operator produksi, dan pemilik usaha kecil yang memakai satu workbook
Excel bersama-sama: stok, penjualan, kas, atau absensi. PKL/PKL akhir tahun, staf baru yang mewarisi
file lama, dan konsultan yang diminta merapikan workbook klien juga memesan jasa ini.

## Masalah yang diselesaikan
Workbook yang dipakai bertahun-tahun hampir selalu punya masalah tersembunyi: sel kosong yang
seharusnya terisi, tanggal tersimpan sebagai teks, angka terbaca teks karena titik ribuan, kolom
yang seluruhnya kosong, header ganda, dan formula `#REF!`/`#DIV/0!`. Menemukannya dengan mata
memakan waktu berjam-jam dan tetap terlewat. Tanpa daftar temuan yang bisa ditelusuri, perbaikan
manual juga rawan merusak formula lain.

## Isi paket (deliverable)
- Alat `audit_kesehatan_spreadsheet.py` yang membaca berkas `.xlsx` lalu memberi skor 0–100 dengan
  nilai A–D, ringkasan per sheet, dan daftar temuan berisi lokasi `Sheet!Sel` serta saran perbaikan
  berbahasa Indonesia.
- Laporan HTML/teks siap dibagikan ke atasan atau tim, sehingga hasil audit bisa dilampirkan.
- Pemasangan dan uji jalan di komputer pembeli (Windows/macOS/Linux, Python 3.9+).
- Panduan pemakaian Bahasa Indonesia yang menjelaskan arti setiap jenis temuan dan cara menindaknya.

## Keunggulan dibanding cara manual
- Memeriksa seluruh workbook sekaligus, bukan per sheet yang sedang dibuka.
- Lokasi temuan presisi ke `Sheet!A1` sehingga perbaikan bisa langsung ditelusuri.
- Pembobotan temuan tetap: dua orang mengaudit file yang sama akan mendapat skor yang sama.
- Pembeli mengetahui nilai workbook-nya sebelum dan sesudah perbaikan (angka, bukan kesan).

## Tingkat harga (USD, harga paket)
- Basic: `35` — pemasangan alat siap pakai, uji jalan pada satu workbook pembeli, panduan (3 hari, 1 revisi).
- Standard: `55` — ditambah penyesuaian aturan/ambang skor ke struktur kolom pembeli dan uji pada
  contoh data kedua (4 hari, 2 revisi).
- Premium: `100` — ditambah kustomisasi temuan khusus (rumus milik usaha pembeli), sesi tanya jawab
  30 menit, dan dokumentasi tambahan (6 hari, 4 revisi).

## Pengiriman dan revisi
- Waktu pengiriman: 3 / 4 / 6 hari sesuai paket.
- Jumlah revisi: 1 / 2 / 4.
- Format hasil: alat Python + laporan contoh (HTML dan teks) + panduan, dikirim sebagai paket berkas
  di pesan order Fiverr.
- Alat berjalan offline di komputer pembeli; tidak ada data yang dikirim ke server.

## Yang dibutuhkan dari pembeli (requirements)
- Versi Python (minimal 3.9) dan sistem operasi yang dipakai.
- Satu workbook `.xlsx` contoh (boleh data dummy/tersamarkan) atau daftar nama sheet + kolom.
- Bagian yang paling dicurigai bermasalah (mis. tanggal, stok, rekap).
- Nama sheet mana yang harus diprioritaskan bila workbook berisi lebih dari 10 sheet.

## Batas cakupan
- Hanya berkas `.xlsx`. File `.xls` lawas, Google Sheets, dan file terproteksi kata sandi harus
  dikonversi/ dibuka lebih dulu oleh pembeli.
- Alat membaca dan menilai; tidak menulis ulang/memperbaiki isi workbook pembeli.
- Tidak mengganti makro VBA, baik membaca maupun mengubahnya.
- Bukan pembuatan aplikasi baru dari nol; permintaan di luar temuan bawaan dihitung order terpisah
  (mulai 100 USD) dan disampaikan lebih dulu.

## Kata kunci penting
audit excel, cek kesehatan spreadsheet, temuan formula error, skor spreadsheet, rapikan workbook.

## Larangan dan catatan khusus
- Tanpa klaim "terbaik/nomor 1/pasti untung", tanpa nama klien, tanpa memuat data pribadi pembeli.
- Tanpa tautan keluar Fiverr dan tanpa ajakan transaksi di luar Fiverr.
- Tanpa janji pemrosesan data di server kami; semua di komputer pembeli.

## Risiko yang diketahui
- XLSX berisi formula yang dihitung Excel tetapi tidak tersimpan hasilnya bisa membuat temuan
  terbatas; laporan akan menyebut hal ini alih-alih menebak skor.
- Workbook sangat besar (ratusan ribu baris) lebih lambat; batas aman yang diuji dicantumkan di panduan.

## Hasil verifikasi (2026-12-30)
- Sumber: produk tayang `alif121727/data-penjualan-gumroad` (`products/audit-kesehatan-spreadsheet`,
  harga Gumroad Rp79.000 — tidak diubah).
- Butir manfaat di deskripsi Gig (skor 0–100 A–D, lokasi `Sheet!Sel`, saran Bahasa Indonesia)
  dicocokkan dengan README produk asli; tidak ada butir yang tidak ada di produk.
