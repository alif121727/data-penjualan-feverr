# laporan.py — rekap penjualan CSV menjadi XLSX + laporan HTML

Alat kecil tanpa dependensi: membaca CSV penjualan, membersihkan data, lalu menulis
dua keluaran sekaligus — file Excel (XLSX) dan laporan HTML dengan grafik.

Dipakai sebagai contoh hasil kerja (portofolio) untuk layanan otomasi laporan.

## Coba cepat

```bash
python3 laporan.py --input contoh-penjualan.csv --xlsx rekap.xlsx --html laporan.html
```

Keluaran:

- `rekap.xlsx` — sheet **Data** (baris bersih + kolom omzet) dan **Rekap Bulanan**.
- `laporan.html` — kartu ringkasan, grafik omzet per bulan, tabel rekap, produk teratas.

## Format masukan

```csv
tanggal,produk,jumlah,harga
2026-01-05,Kopi Arabika 250g,12,85000
```

- Kolom wajib: `tanggal`, `produk`, `jumlah`, `harga` (urutan bebas, huruf besar/kecil bebas).
- Pemisah koma atau titik koma dideteksi otomatis; BOM Excel diabaikan.
- Tanggal: `YYYY-MM-DD`, `DD/MM/YYYY`, atau `DD-MM-YYYY`.
- Harga: `85000`, `Rp 85.000`, atau `85.000,50`.
- Baris bermasalah dilaporkan dengan nomor baris; file keluaran tidak dibuat kalau ada error.

## Opsi

| Opsi | Arti | Default |
| --- | --- | --- |
| `--input` | File CSV masukan | wajib |
| `--xlsx` | Nama file Excel keluaran | `rekap-penjualan.xlsx` |
| `--html` | Nama file laporan HTML | `laporan-penjualan.html` |
| `--top` | Jumlah produk teratas | `5` |

## Kebutuhan sistem

- Python 3.9+ (tanpa pustaka tambahan; XLSX ditulis dengan `zipfile` + XML).
- Pembaca XLSX: Excel 2016+, LibreOffice Calc, Google Sheets.
- Peramban apa pun untuk membuka laporan HTML.

## Uji

```bash
python3 -m unittest discover -s tests -v
```

13 tes: parsing tanggal/harga, deteksi pemisah, kumpulan error per baris, agregasi
bulanan, produk teratas, struktur XLSX (semua bagian XML valid), keluaran HTML,
serta jalur sukses/gagal CLI.

## Struktur

```
laporan.py            skrip utama (CLI + penulis XLSX + penulis HTML)
contoh-penjualan.csv  data contoh 3 bulan
tests/test_laporan.py 13 tes unit
screenshots/          tangkapan layar laporan HTML
```

## Batasan

- Satu file masukan per kali jalan.
- Tidak membaca `.xlsx` sebagai masukan; konversi dulu ke CSV.
- Angka memakai format Indonesia (pemisah ribuan titik) pada laporan HTML.

## Lisensi

MIT — bebas dipakai dan diubah. Data contoh bersifat fiktif.
