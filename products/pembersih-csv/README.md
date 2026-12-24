# Pembersih Data CSV

Alat kecil untuk merapikan berkas CSV hasil ekspor sebelum dipakai di Excel, dashboard, atau
skrip lain. Berjalan di komputer sendiri, tanpa unggahan ke server dan tanpa pustaka tambahan.

Versi: 1.0.0 · Lisensi: pakai pribadi dan komersial oleh pembeli, tanpa izin menjual ulang.

## Yang dikerjakan

- Membuang baris yang seluruh selnya kosong.
- Membuang kolom yang seluruh nilainya kosong.
- Memangkas spasi di awal/akhir setiap sel.
- Merapikan header menjadi `snake_case` dan menjaga nama tetap unik (`harga`, `harga_2`, ...).
- Pratinjau lebih dulu; berkas masukan tidak pernah ditimpa tanpa `--in-place`, dan `--in-place`
  selalu membuat salinan `.bak` lebih dulu.

## Pemakaian

```bash
python3 pembersih_csv.py data.csv                                # pratinjau, tidak menulis apa pun
python3 pembersih_csv.py data.csv --out bersih.csv                # tulis hasil ke berkas baru
python3 pembersih_csv.py data.csv --out bersih.csv --report r.json # sekalian ringkasan JSON
python3 pembersih_csv.py data.csv --in-place                      # timpa asli + simpan data.csv.bak
python3 pembersih_csv.py data.csv --keep-headers                   # jangan ubah nama kolom
```

Contoh keluaran:

```
pemisah terdeteksi: ','
no_pesanan | nama_pembeli | total
INV-001 | Budi Santoso | 150000
baris: 5 -> 3 (buang 2) | kolom: 6 -> 3 (buang 3)
```

## Ringkasan JSON

`--report` menulis jumlah baris/kolom sebelum-sesudah, jumlah yang dibuang, dan daftar header yang
berubah dalam bentuk `[{"dari": ..., "menjadi": ...}]`. Cocok dilampirkan sebagai bukti kerja.

## Syarat sistem

- Python 3.8 atau lebih baru. Tidak perlu `pip install` apa pun.
- Berkas masukan UTF-8 (BOM otomatis dibuang). Untuk ekspor Excel lama, simpan ulang sebagai
  "CSV UTF-8" lebih dulu.

## Batas

- Satu berkas per pemanggilan; untuk banyak berkas, jalankan berulang lewat perulangan shell.
- Pemisah `,` `;` tab dan `|` dideteksi otomatis; pemisah lain perlu disesuaikan di kode.
- Tidak menggabungkan beberapa CSV, tidak mengubah tipe data, tidak menyentuh isi sel selain spasi.

## Tes

```bash
python3 -m unittest discover -s tests -v
```

16 tes: baris/kolom kosong, header ganda, BOM, pemisah `;`, pratinjau tanpa menulis, `--out` tidak
merusak masukan, `--in-place` membuat `.bak`, laporan JSON, dan pemakaian sebagai skrip lepas.

## Dukungan

Kirim berkas contoh (boleh dummy) beserta hasil yang diharapkan. Perubahan di luar batas di atas
dihitung sebagai pekerjaan terpisah.
