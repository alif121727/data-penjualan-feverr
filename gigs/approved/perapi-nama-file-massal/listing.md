# Paket Listing Fiverr: Perapi Nama File Massal — rename aman, ada undo

- Status di repo: `ready`
- Hasil validasi: `OK`
- Dibuat: 2026-12-24 17:36 UTC

Tempel tiap blok ke kolom yang sesuai di halaman pembuatan Gig Fiverr.

## 1. Judul (47/80 karakter)

```text
Perapi Nama File Massal — rename aman, ada undo
```

## 2. Kategori

`Programming & Tech > Software Development`

## 3. Tag pencarian (5/5)

- `rename file` (11/20)
- `rapikan nama file` (17/20)
- `otomasi file` (12/20)
- `python` (6/20)
- `cli` (3/20)

## 4. Deskripsi (1167/1200 karakter)

```text
Ratusan file dari kamera, hasil scan, unduhan, atau ekspor aplikasi biasanya bernama berantakan seperti IMG_2031.JPG atau Dokumen (3).pdf. Mengganti namanya satu per satu lambat dan rawan salah.

Saya memasang alat Perapi Nama File Massal yang sudah jadi dan teruji (19 pengujian otomatis lulus), lalu menyesuaikan aturan penamaan dengan kebutuhan Anda.

Yang Anda dapat:
- rapikan_nama.py, satu file, Python 3.8+, tanpa pip install, tanpa internet
- Pratinjau lebih dulu: tanpa --apply tidak ada berkas yang berubah
- Aturan nama: cari-ganti teks, besar/kecil huruf, slug, awalan tanggal, awalan/akhiran, nomor urut
- Sortir menurut nama, waktu ubah, atau ukuran; opsi rekursif dan filter ekstensi
- Penanganan bentrok nama (-2, -3) dan catatan rename di folder .rapikan_nama agar bisa dibatalkan dengan --undo
- Pemasangan, uji jalan pada salinan folder Anda, dan panduan Bahasa Indonesia

Cara kerja: kirim contoh nama file dan aturan yang diinginkan; saya pasang dan kirim hasil pratinjau; Anda cek, saya perbaiki sesuai revisi paket.

Batas: hanya mengganti nama berkas, tidak memindahkan isi atau mengubah ekstensi. Pembuatan alat baru dari nol di luar cakupan.
```

## 5. Paket

| Paket | Nama | Harga | Pengiriman | Revisi |
| --- | --- | --- | --- | --- |
| basic | Basic | $25 | 3 hari | 1 |
| standard | Standard | $40 | 4 hari | 2 |
| premium | Premium | $70 | 6 hari | 4 |

### Basic: Basic

Paket siap pakai + pemasangan

- Paket alat lengkap
- Pemasangan dan uji jalan
- Panduan pemakaian

### Standard: Standard

Paket + penyesuaian data kerja Anda

- Semua di Basic
- Penyesuaian aturan/opsi sesuai data Anda
- Uji pada contoh data Anda

### Premium: Premium

Paket + kustomisasi lanjutan + pendampingan

- Semua di Standard
- Kustomisasi fitur/format khusus
- Sesi tanya jawab 30 menit
- Dokumentasi tambahan

## 6. Requirements (ditanyakan ke pembeli)

1. Sebutkan sistem operasi dan versi Python Anda (minimal Python 3.8)
2. Lampirkan contoh daftar nama file (boleh disamarkan) dan struktur foldernya
3. Sebutkan aturan nama akhir yang diinginkan: awalan, nomor urut, huruf besar/kecil, atau teks yang diganti
4. Sebutkan apakah subfolder perlu ikut diproses dan jenis ekstensi yang disentuh

## 7. FAQ

**Apakah nama file saya bisa kembali seperti semula?**

Bisa. Setiap eksekusi dengan --apply dicatat di folder .rapikan_nama, dan --undo membatalkan perubahan terakhir.

**Kalau saya salah aturan, file langsung berubah?**

Tidak. Tanpa --apply alat hanya menampilkan pratinjau nama lama ke nama baru, jadi Anda bisa memeriksa dulu.

**Apakah data file diunggah ke server Anda?**

Tidak. Alat berjalan di komputer Anda dan tidak mengirim berkas ke mana pun.

**Berapa revisi yang saya dapat?**

Basic 1, Standard 2, Premium 4 revisi untuk penyesuaian aturan yang masih dalam cakupan paket.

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
