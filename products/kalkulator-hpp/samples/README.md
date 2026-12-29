# Contoh data

| Berkas | Isi | HPP per unit |
| --- | --- | --- |
| `sambal-botol.json` | produksi 40 botol sambal 200 ml, campuran biaya per batch dan per unit | Rp9.175 |
| `kaos-sablon.json` | produksi 24 kaos sablon, biaya bahan per unit + setup screen per batch | Rp61.700 |

Jalankan dari folder induk:

```bash
python3 kalkulator_hpp.py hitung --data samples/sambal-botol.json
python3 kalkulator_hpp.py hitung --data samples/kaos-sablon.json --metode markup --nilai 40
```

Ganti angka di berkas JSON dengan biaya Anda sendiri. `per_batch` dihitung sekali untuk seluruh
batch, `per_unit` dikalikan jumlah unit. Setelah punya HPP, coba `simulasi` dan `harga-minimum`
dengan angka HPP hasil `hitung`.
