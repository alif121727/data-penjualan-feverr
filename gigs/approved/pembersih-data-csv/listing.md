# Paket Listing Fiverr: Pembersih Data CSV — rapikan data & hapus duplikat

- Status di repo: `ready`
- Hasil validasi: `OK`
- Dibuat: 2026-12-24 17:07 UTC

Tempel tiap blok ke kolom yang sesuai di halaman pembuatan Gig Fiverr.

## 1. Judul (50/80 karakter)

```text
Pembersih Data CSV — rapikan data & hapus duplikat
```

## 2. Kategori

`Programming & Tech > Data Processing`

## 3. Tag pencarian (5/5)

- `data cleaning` (13/20)
- `csv` (3/20)
- `rapikan data` (12/20)
- `hapus duplikat` (14/20)
- `excel` (5/20)

## 4. Deskripsi (1196/1200 karakter)

```text
Data CSV dari aplikasi sering berantakan: spasi ganda, email campur huruf besar, nomor HP tidak seragam, baris duplikat, dan kolom kosong. Merapikannya manual di Excel lambat dan rawan.

Saya memasang alat Pembersih Data CSV yang sudah jadi dan teruji (21 pengujian otomatis lulus), lalu menyesuaikan aturan normalisasinya dengan data Anda.

Yang Anda dapat:
- Skrip Python satu file pembersih_data_csv.py, contoh data kotor untuk latihan, README, dan lisensi
- Buang spasi dan karakter tak terlihat, email jadi huruf kecil, nomor HP format +62, tanggal ISO 8601, nilai ya/tidak diseragamkan
- Hapus duplikat per kolom kunci, buang baris/kolom kosong, header jadi snake_case, deteksi encoding dan delimiter
- Laporan JSON (baris masuk/keluar, duplikat dibuang, sel dinormalisasi) dan mode pratinjau agar file asli tidak tertimpa
- Pemasangan, uji jalan dengan data Anda, dan panduan Bahasa Indonesia

Cara kerja: kirim satu contoh CSV dan aturan yang Anda mau; saya pasang, jalankan, dan kirim hasilnya; Anda cek, saya perbaiki sesuai revisi paket.

Batas: bukan pembuatan tool baru dari nol. Berjalan offline (Python 3.9+) di Windows, macOS, Linux; tanpa langganan, tanpa upload ke pihak ketiga.
```

## 5. Paket

| Paket | Nama | Harga | Pengiriman | Revisi |
| --- | --- | --- | --- | --- |
| basic | Basic | $25 | 3 hari | 1 |
| standard | Standard | $45 | 4 hari | 2 |
| premium | Premium | $80 | 6 hari | 4 |

### Basic: Basic

Paket siap pakai + pemasangan

- Paket aplikasi lengkap
- Pemasangan dan uji jalan
- Panduan pemakaian

### Standard: Standard

Paket + penyesuaian data kerja Anda

- Semua di Basic
- Penyesuaian format/kolom sesuai data Anda
- Uji pada contoh data Anda

### Premium: Premium

Paket + kustomisasi lanjutan + pendampingan

- Semua di Standard
- Kustomisasi fitur/format khusus
- Sesi tanya jawab 30 menit
- Dokumentasi tambahan

## 6. Requirements (ditanyakan ke pembeli)

1. Sebutkan sistem operasi dan versi Python yang dipakai (minimal Python 3.9)
2. Lampirkan satu contoh file CSV (boleh data dummy) dan sebutkan kolom yang perlu dirapikan
3. Sebutkan aturan yang diinginkan: format nomor HP, format tanggal, dan kolom kunci untuk hapus duplikat
4. Ceritakan hasil akhir yang diinginkan (nama file keluaran dan isi laporan yang perlu)

## 7. FAQ

**Apakah ini alat yang sudah jadi?**

Ya. Pembersih Data CSV sudah selesai dan diuji (21 tes otomatis). Order di sini untuk pemasangan, penyesuaian aturan dengan data Anda, dan pendampingan pakai.

**Data saya dikirim ke server?**

Tidak. Alat berjalan di komputer Anda sendiri dan tidak mengunggah berkas ke pihak ketiga.

**Format file hasilnya apa?**

Satu file CSV bersih plus laporan JSON berisi jumlah baris masuk/keluar, duplikat yang dibuang, dan sel yang dinormalisasi.

**Berapa revisi yang saya dapat?**

Basic 1 revisi, Standard 2 revisi, Premium 4 revisi untuk penyesuaian yang masih dalam cakupan paket.

## 8. Gambar

- Cover: `assets/gig-cover-1280x769.png` (1280x769 px)
- Thumbnail: `assets/gig-thumb-550x370.png` (550x370 px)

## 9. Checklist publikasi (manual di dashboard Fiverr)

- [ ] Buka Fiverr > Selling > Gigs > Create a new Gig
- [ ] Tempel judul, kategori, tag, deskripsi, harga paket
- [ ] Isi requirements dan FAQ
- [ ] Unggah cover dan thumbnail
- [ ] Cek pratinjau, lalu terbitkan
- [ ] Setelah tayang: ubah `status` di gig.json jadi `live` dan commit
