# Usulan 3 Gig baru — minggu 4 s.d. 10 Januari 2027

Disusun 2026-12-31 sebagai bagian penutupan minggu produksi 25–31 Des 2026.
Dasar pemilihan: Gig tema data-cleaning terbukti paling cepat lolos validasi dan punya produk
pendukung (`pembersih-csv`, `rapi-nama-file`), sedangkan tiga Gig ini menutup celah yang belum
dilayani katalog (rekonsiliasi dua versi data, penggabungan banyak berkas, pembersihan data kontak).
Ketiganya bisa dibangun dengan **Python stdlib saja**, sesuai aturan repo.

Tidak ada Gig `draft` atau `live` yang bertabrakan dengan ketiga usulan ini.

---

## 1. `pembanding-dua-versi-csv`

**Judul (≤80 karakter):** Bandingkan Dua Versi CSV — laporan selisih baris otomatis

- **Pembeli sasaran:** admin keuangan/operasional yang menerima ekspor data bulanan dari sistem
  berbeda (POS, marketplace, bank) dan harus menemukan baris yang berubah, hilang, atau bertambah.
- **Masalah:** membandingkan dua berkas CSV secara manual di Excel memakan waktu, mudah terlewat,
  dan tidak menghasilkan bukti audit.
- **Isi paket:** alat Python yang membandingkan dua CSV berdasarkan kunci (mis. `order_id`),
  menghasilkan `selisih.csv` (baris baru, hilang, berubah per kolom) + `ringkasan.md`; README dengan
  contoh perintah dan bagian `## Batas`; `samples/` dua versi data fiktif; `tests/` ≥10 tes.
- **Keunggulan:** laporan selisih per kolom (bukan hanya "beda"), toleransi pemisah `,`/`;` dan
  encoding, bisa dijalankan berulang untuk audit bulanan.
- **Harga paket (USD):** basic `25` (alat + panduan), standard `45` (+ penyesuaian nama kolom/kunci
  pada data pembeli), premium `80` (+ laporan HTML selisih dan sesi tanya jawab 30 menit).
- **Pengiriman/revisi:** 2 / 3 / 5 hari, 1 / 2 / 3 revisi.
- **Requirements:** dua contoh berkas (boleh data dummy), kolom kunci, kolom yang ingin dibandingkan.
- **Batas cakupan:** hanya CSV/TSV; tidak membandingkan XLSX (butuh pustaka pihak ketiga).
- **Risiko:** data pembeli sensitif → arahkan memakai data dummy; perbedaan format angka harus
  dinyatakan eksplisit oleh pembeli.
- **Perkiraan usaha:** 1 sesi (alat + tes + README + ZIP).

## 2. `penggabung-banyak-csv`

**Judul:** Gabung Banyak CSV jadi Satu Berkas — peta kolom otomatis

- **Pembeli sasaran:** pemilik usaha dengan beberapa cabang/toko yang mengekspor CSV terpisah tiap
  bulan dan butuh satu berkas gabungan untuk laporan.
- **Masalah:** menyalin-tempel puluhan CSV rawan salah kolom, duplikat header, dan urutan kolom
  berbeda antar ekspor.
- **Isi paket:** alat Python yang menggabungkan banyak CSV ke satu berkas, memetakan kolom lewat
  berkas pemetaan (`kolom.csv`), membuang header berulang, menandai berkas bermasalah; README +
  `## Batas`; `samples/` lima CSV cabang; `tests/` ≥10 tes.
- **Keunggulan:** pemetaan kolom eksplisit (tidak menebak), laporan berkas yang dilewati beserta
  alasannya, aman untuk ribuan baris tanpa membuka Excel.
- **Harga paket (USD):** basic `25`, standard `45` (+ pemetaan kolom data pembeli), premium `80`
  (+ penggabungan berjadwal dan dokumentasi tambahan).
- **Pengiriman/revisi:** 2 / 3 / 5 hari, 1 / 2 / 3 revisi.
- **Requirements:** contoh CSV tiap sumber, daftar kolom target, aturan kolom tambahan (mis. nama
  cabang).
- **Batas cakupan:** hanya CSV/TSV; tidak menggabungkan XLSX atau PDF.
- **Risiko:** kolom bernama sama dengan arti berbeda → wajib pemetaan eksplisit; encoding campuran
  harus dicatat.
- **Perkiraan usaha:** 1 sesi.

## 3. `pemvalidasi-data-kontak`

**Judul:** Validasi & Bersihkan Data Kontak — email, telepon, duplikat

- **Pembeli sasaran:** tim pemasaran/penjualan yang mengelola daftar kontak hasil ekspor formulir,
  marketplace, atau acara dan ingin memakainya untuk kampanye.
- **Masalah:** daftar kontak berisi email salah format, nomor telepon tidak konsisten, dan baris
  duplikat; mengirim ke daftar kotor menurunkan hasil kampanye.
- **Isi paket:** alat Python yang memvalidasi format email/nomor telepon, menormalkan nomor
  (mis. `08xx` → `+62`), mendeteksi duplikat berdasarkan email/telepon, menghasilkan
  `kontak-bersih.csv` + `laporan-validasi.md`; README + `## Batas`; `samples/` daftar kontak fiktif;
  `tests/` ≥10 tes.
- **Keunggulan:** laporan per alasan penolakan (format salah, duplikat, kosong), normalisasi nomor
  Indonesia, tidak mengirim data ke mana pun (berjalan lokal).
- **Harga paket (USD):** basic `25`, standard `45` (+ aturan validasi khusus pembeli), premium `80`
  (+ deduplikasi lintas beberapa berkas dan laporan HTML).
- **Pengiriman/revisi:** 2 / 3 / 5 hari, 1 / 2 / 3 revisi.
- **Requirements:** contoh daftar kontak (dummy), kolom email/telepon, aturan format yang dipakai.
- **Batas cakupan:** validasi format, bukan verifikasi bahwa email/nomor benar-benar aktif; tidak
  memakai layanan pihak ketiga.
- **Risiko:** data kontak adalah data pribadi → alat berjalan lokal, README menegaskan tidak ada
  unggahan; pembeli diminta memakai data dummy saat konsultasi.
- **Perkiraan usaha:** 1 sesi.

---

## Ringkas prioritas

| Urutan | Slug | Alasan prioritas |
| --- | --- | --- |
| 1 | `pembanding-dua-versi-csv` | kebutuhan audit bulanan berulang, kompetisi rendah di katalog sendiri |
| 2 | `penggabung-banyak-csv` | paling sering diminta pada usaha multi-cabang |
| 3 | `pemvalidasi-data-kontak` | melengkapi `pembersih-data-csv` tanpa tumpang tindih |

Semua usulan menunggu persetujuan pemilik sebelum `brief.md` dan `gig.json` dibuat.
