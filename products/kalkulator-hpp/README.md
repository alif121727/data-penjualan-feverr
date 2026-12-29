# Kalkulator HPP & Harga Jual

Alat kecil untuk menghitung biaya pokok penjualan (HPP) per unit, menentukan harga jual dari margin
atau markup, dan menguji dampak diskon serta potongan marketplace. Berjalan di komputer sendiri,
tanpa unggahan data, tanpa pustaka tambahan.

Versi: 1.0.0 · Lisensi: pakai pribadi dan komersial oleh pembeli, tanpa izin menjual ulang.

## Yang dikerjakan

- Menghitung HPP per unit dari komponen biaya `per_batch` (sekali untuk satu produksi) dan
  `per_unit` (dikalikan jumlah unit), lengkap dengan rincian kontribusi tiap komponen.
- Menentukan harga jual dengan dua metode:
  - **margin** = persen laba dihitung dari harga jual (`harga = HPP / (1 - margin)`);
  - **markup** = persen laba dihitung dari HPP (`harga = HPP x (1 + markup)`).
- Membulatkan harga **ke atas** ke kelipatan tertentu (default 100) sehingga pembulatan tidak pernah
  memotong laba.
- Menghitung laba dan margin nyata setelah diskon dan potongan platform (potongan dihitung dari harga
  setelah diskon).
- Menghitung harga minimum agar target margin tetap tercapai meski sedang diskon dan kena potongan.

## Pemakaian

```bash
# HPP per unit + harga jual margin 30%, dibulatkan ke 100
python3 kalkulator_hpp.py hitung --data samples/sambal-botol.json

# Harga jual dengan markup 40%
python3 kalkulator_hpp.py hitung --data samples/kaos-sablon.json --metode markup --nilai 40

# Jangan bulatkan harga (kelipatan 0), dan minta hasil JSON untuk diolah lagi
python3 kalkulator_hpp.py hitung --data samples/sambal-botol.json --bulat 0 --json

# Simulasi diskon 10% + potongan platform 8%
python3 kalkulator_hpp.py simulasi --hpp 9175 --harga 15000 --diskon 10 --biaya-platform 8

# Harga minimum untuk margin 30% saat diskon 10% dan potongan platform 8%
python3 kalkulator_hpp.py harga-minimum --hpp 9175 --margin 30 --diskon 10 --biaya-platform 8
```

Contoh keluaran `hitung`:

```
Produk     : Sambal Bawang Botol 200 ml
Hasil      : 40 unit per batch
Biaya batch: Rp367.000

Komponen                     Jenis         Total batch     Per unit
Bahan baku cabai & bawang    per_batch       Rp180.000      Rp4.500
Botol + label                per_unit         Rp48.000      Rp1.200
...
HPP per unit: Rp9.175
Harga jual  : Rp13.200 (margin 30%, dibulatkan ke 100)
Laba/unit   : Rp4.025 | margin 30.5% | markup 43.9%
```

## Format berkas masukan

```json
{
  "nama": "Sambal Bawang Botol 200 ml",
  "hasil_unit": 40,
  "komponen": [
    {"nama": "Bahan baku", "jenis": "per_batch", "biaya": 180000},
    {"nama": "Botol + label", "jenis": "per_unit", "biaya": 1200}
  ]
}
```

`hasil_unit` harus bilangan bulat minimal 1. Semua `biaya` minimal 0. Bila ada angka yang tidak masuk
akal, alat berhenti dengan pesan berawalan `Cek input:` dan kode keluar 2 — bukan menebak.

## Syarat sistem

- Python 3.8 atau lebih baru. Tidak perlu `pip install` apa pun.
- Angka dalam rupiah tanpa pemisah; persentase ditulis sebagai angka 0–100 (`30` berarti 30 persen).

## Batas

- Satu produk per berkas. Untuk banyak produk, jalankan berulang lewat perulangan shell.
- Potongan platform dihitung dari harga **setelah** diskon. Bila marketplace Anda memotong dari harga
  sebelum diskon, gunakan `simulasi` dengan `--diskon 0` dan masukkan harga aslinya.
- Belum menghitung pajak (PPN/PPh), biaya iklan, ongkos kirim ke pelanggan, dan retur.
- Tidak menyimpan riwayat; setiap pemanggilan menghitung dari berkas/kode yang diberikan.
- Bukan pembukuan atau laporan keuangan: hanya perhitungan HPP dan harga jual.

## Tes

```bash
python3 -m unittest discover -s tests -v
```

28 tes: perhitungan `per_batch`/`per_unit`, pembulatan ke atas, margin vs markup, simulasi diskon +
potongan platform, harga minimum, penolakan masukan tidak masuk akal (jenis komponen salah, biaya
negatif, `hasil_unit` 0, margin/diskon 100), keluaran JSON, dan kode keluar CLI.

## Dukungan

Kirim berkas JSON contoh (boleh dummy) beserta hasil yang diharapkan. Perubahan di luar batas di atas
dihitung sebagai pekerjaan terpisah.
