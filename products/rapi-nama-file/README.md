# Perapi Nama File Massal

Ganti nama ratusan berkas dengan aturan yang jelas, lihat rencananya dulu, dan batalkan kalau
hasilnya tidak sesuai. Berjalan lokal, tanpa pustaka tambahan.

Versi: 1.0.0 · Lisensi: pakai pribadi dan komersial oleh pembeli, tanpa izin menjual ulang.

## Yang dikerjakan

- Pratinjau: tanpa `--apply` tidak ada berkas yang berubah.
- Aturan nama: `--prefix`, `--postfix`, nomor urut (`--number` dengan `--start` dan `--digits`),
  serta cari-ganti teks (`--find` / `--replace`).
- Filter berkas dengan `--pattern "*.jpg"` dan `--recursive` untuk subfolder.
- Setiap eksekusi menulis manifest `rapi-nama-<waktu>.json`; `--undo` mengembalikan nama lama.
- Bentrokan nama membatalkan seluruh operasi, bukan separuh jalan.

## Pemakaian

```bash
python3 rapi_nama.py folder/                                            # pratinjau semua berkas
python3 rapi_nama.py folder/ --pattern "*.jpg" --find "IMG-" --replace "foto-"
python3 rapi_nama.py folder/ --pattern "*.jpg" --find "IMG-" --replace "foto-" --apply
python3 rapi_nama.py folder/ --prefix nota --number --start 1 --digits 3 --apply
python3 rapi_nama.py folder/ --undo rapi-nama-20261225-101500.json
```

Contoh keluaran:

```
IMG-0001.jpg -> foto-0001.jpg
IMG-0002.jpg -> foto-0002.jpg
pratinjau 3 berkas; tambahkan --apply untuk menjalankan
```

## Manifest dan undo

Manifest menyimpan pasangan nama lama dan baru beserta waktu eksekusi. `--undo` memakai berkas itu
untuk mengembalikan nama semula; berkas yang sudah hilang atau namanya sudah dipakai akan dilewati
dengan pesan jelas, tidak dipaksa.

## Syarat sistem

- Python 3.8 atau lebih baru, tanpa `pip install`.
- Windows, macOS, atau Linux. Nama berkas mengikuti aturan sistem operasi; karakter `\ / : * ? " < > |`
  sebaiknya dihindari di Windows.

## Batas

- Hanya mengubah **nama** berkas, bukan isi dokumen.
- Satu folder (atau satu pohon folder dengan `--recursive`) per pemanggilan.
- Tidak memindahkan berkas antar folder dan tidak menghapus berkas.
- Bila dua berkas akan mendapat nama sama, seluruh operasi dibatalkan.

## Tes

```bash
python3 -m unittest discover -s tests -v
```

12 tes: pratinjau tanpa perubahan, penomoran, cari-ganti, filter pola, pembatalan saat bentrokan,
manifest + undo, rekursif, folder kosong, dan pemakaian sebagai skrip lepas.

## Dukungan

Kirim 10 contoh nama lama beserta nama tujuan. Pola khusus (misal nomor dokumen dipindah ke depan)
dikerjakan sebagai penyesuaian.
