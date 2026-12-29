# Brief Produk: Pencatat Kas Usaha Secara Mudah

## Ringkas
- Slug: `pencatat-kas-usaha`
- Jenis produk: workbook Excel kas usaha (dasbor, penjualan & piutang, riwayat pembayaran) + jasa pemasangan
- Bahasa materi: Indonesia

## Pembeli yang dituju
Pemilik warung, toko bangunan, katering, konveksi, dan jasa kecil yang mencatat penjualan harian di
buku tulis atau satu sheet Excel, lalu kesulitan menjawab "piutang saya berapa?" dan "bulan ini
untung berapa?". Termasuk admin yang merangkap pencatat keuangan dan tidak memakai aplikasi akuntansi
berbayar.

## Masalah yang diselesaikan
Penjualan yang dibayar belakangan sering tercampur dengan penjualan tunai, sehingga total piutang
hanya diketahui dari ingatan. Pembayaran cicilan dicatat di tempat berbeda, tanggal uang benar-benar
diterima tidak tercatat, dan laporan bulanan baru disusun saat tutup buku — sering dengan selisih.
Workbook ini menempatkan penjualan, piutang, dan penerimaan pembayaran di satu alur yang saling
terhubung.

## Isi paket (deliverable)
- Workbook `Pencatat-Kas-Usaha.xlsx` dengan sheet: Dasbor, Penjualan, Piutang, Riwayat Pembayaran,
  dan Pengaturan.
- Dasbor ringkasan: total penjualan, total diterima, sisa piutang, dan grafik per bulan.
- Penjualan & piutang dengan ID tagihan, jatuh tempo, dan status otomatis (Lunas, Sebagian, Belum
  dibayar, Lewat jatuh tempo).
- Riwayat pembayaran terpisah: setiap cicilan dicatat pada tanggal uang benar-benar diterima, lalu
  sisa piutang dihitung ulang.
- Pemasangan dan uji jalan di komputer pembeli (Excel atau LibreOffice, Python tidak wajib).
- Panduan pemakaian Bahasa Indonesia + contoh data dummy untuk latihan.

## Keunggulan dibanding cara manual
- ID tagihan membuat satu penjualan bisa dicicil beberapa kali tanpa tertukar.
- Status piutang berubah otomatis dari riwayat pembayaran, bukan dihitung tangan.
- Laporan bulanan dan rekap belum dibayar bisa dicetak kapan saja.
- Tidak perlu langganan; berkas milik pembeli dan tersimpan di komputernya sendiri.

## Tingkat harga (USD, harga paket)
- Basic: `35` — workbook siap pakai, pemasangan, uji jalan, panduan (3 hari, 1 revisi).
- Standard: `55` — ditambah penyesuaian kolom produk/pelanggan dan uji pada data pembeli (4 hari, 2 revisi).
- Premium: `100` — ditambah laporan tambahan sesuai kebutuhan usaha, sesi tanya jawab 30 menit, dan
  dokumentasi tambahan (6 hari, 4 revisi).

## Pengiriman dan revisi
- Waktu pengiriman: 3 / 4 / 6 hari sesuai paket.
- Jumlah revisi: 1 / 2 / 4.
- Format hasil: XLSX + panduan + contoh data dummy, dikirim sebagai paket berkas di pesan order Fiverr.
- Semua pengerjaan di komputer pembeli; tidak ada unggahan otomatis ke pihak ketiga.

## Yang dibutuhkan dari pembeli (requirements)
- Aplikasi yang dipakai: Microsoft Excel (versi berapa), LibreOffice, atau Google Sheets.
- Jenis usaha dan contoh 5–10 transaksi nyata (boleh disamarkan) termasuk yang dibayar mencicil.
- Apakah ada pajak atau biaya platform yang perlu dihitung terpisah dari nilai penjualan.
- Format tanggal dan mata uang yang biasa dipakai.

## Batas cakupan
- Bukan aplikasi akuntansi lengkap: tidak menyusun neraca, laporan laba-rugi formal, atau pajak.
- Tidak menyambung otomatis ke marketplace, bank, atau aplikasi kasir; data dimasukkan manual.
- Tidak mengganti makro VBA yang sudah ada di berkas pembeli.
- Perubahan besar di luar fitur bawaan dihitung order terpisah (mulai 100 USD) dan disampaikan lebih dulu.

## Kata kunci penting
catat kas usaha, buku kas excel, piutang usaha, laporan penjualan harian, cicilan pembayaran.

## Larangan dan catatan khusus
- Tanpa klaim "terbaik/nomor 1/dijamin untung" dan tanpa angka testimoni karangan.
- Tanpa nama pelanggan nyata, tanpa data pribadi pembeli, tanpa tautan keluar Fiverr.
- Tanpa ajakan transaksi di luar Fiverr.

## Risiko yang diketahui
- Pembeli yang membuka workbook di Google Sheets bisa kehilangan sebagian pemformatan grafik;
  panduan mencantumkan pemetaan ulang yang perlu dilakukan.
- Bila pembeli menambah baris di luar area tabel, status otomatis tidak ikut; panduan menjelaskan cara
  memperluas tabel dengan aman.

## Hasil verifikasi (2026-12-30)
- Sumber: produk tayang `alif121727/data-penjualan-gumroad` (`products/pencatat-kas-usaha`,
  harga Gumroad Rp49.000 — tidak diubah).
- Butir manfaat di deskripsi Gig (dasbor, piutang dengan ID tagihan, riwayat pembayaran terpisah)
  diambil dari deskripsi hasil impor produk dan tidak menambahkan janji di luar fitur yang tercatat.
- Catatan: `metadata.gumroad_files` pada `gig.json` masih berisi nilai kosong dari impor; isi berkas
  asli belum bisa dicocokkan ulang karena salinan repo produk tidak tersedia di lingkungan run ini.
  Tidak menghalangi Gig: daftar berkas dikirim ke pembeli saat order berjalan.
