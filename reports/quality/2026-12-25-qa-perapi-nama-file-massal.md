# Laporan QA — Gig `perapi-nama-file-massal`

Tanggal: 2026-12-25. STATUS: **PASS** (siap direview pemilik, belum dipublikasikan).

## Yang diuji dan hasilnya

| Pemeriksaan | Perintah / bukti | Hasil |
| --- | --- | --- |
| Validasi listing | `python3 scripts/validate_gigs.py --slug perapi-nama-file-massal` | PASS — 0 FAIL, 0 WARN |
| Panjang judul | validator | PASS — 47/80 karakter |
| Panjang deskripsi | validator | PASS — 1167/1200 karakter |
| Tag | validator | PASS — 5 tag, semua ≤ 20 karakter, tanpa duplikat |
| Harga paket | validator | PASS — 25 < 40 < 70 USD, naik basic → premium, dalam 5-995 |
| Waktu pengiriman & revisi | validator | PASS — 3/4/6 hari, 1/2/4 revisi |
| Requirements | validator | PASS — 4 pertanyaan spesifik produk |
| FAQ | validator | PASS — 4 pasangan tanya-jawab |
| Gambar cover | `make_gig_image.py` | PASS — 1280x769 PNG, 322590 B |
| Thumbnail | idem | PASS — 550x370 PNG, 93103 B |
| `listing.md` / `listing.json` | `build_listing.py` | PASS — dibangun setelah gambar final, snapshot validasi `OK` |
| Tes produk asli | `python3 -m unittest discover -s tests` di salinan produk: **19 tes lulus** | PASS |
| Kesesuaian butir manfaat | dicocokkan dengan `README.md` + `product.json` produk | PASS — semua butir ada di produk |

## Bukti produk asli
- Sumber: repo `alif121727/data-penjualan-gumroad`, `products/perapi-nama-file-massal` (produk tayang, Rp29.000, tidak diubah).
- Berkas: `rapikan_nama.py`, `README.md`, `LICENSE.txt`, `DISCLAIMER.txt`, `tests/test_rapikan_nama.py`.

## Perbaikan yang dilakukan run ini
- Deskripsi lama memuat 3 butir tanpa menyebut batas cakupan; sekarang menyebut nama berkas alat, versi Python, pratinjau vs `--apply`, aturan nama, sortir/filter, penanganan bentrok, dan `--undo`.
- Tag lama sama dengan gig lain (`python`, `otomasi`, `skrip python`, `excel otomatis`, `alat kerja`); diganti `rename file`, `rapikan nama file`, `otomasi file`, `python`, `cli`.
- Requirements lama generik; sekarang menyebut contoh nama berkas, aturan nama akhir, rekursif, dan ekstensi.
- FAQ lama tidak menyebut undo; sekarang menjelaskan pratinjau, pembatalan, dan privasi berkas.
- Cover baru memakai butir akurat (pratinjau, nomor urut/cari-ganti/awalan tanggal, undo) + "Mulai $25".
- `metadata.gumroad_files` dilengkapi 5 berkas sesuai isi produk.

## Belum diuji (butuh akun Fiverr)
- Pratinjau Gig di dashboard Fiverr dan unggah cover — manual oleh pemilik.
- Penerimaan order dan pengiriman hasil — butuh login dan keputusan pemilik.

## Catatan risiko
- Alat hanya mengganti nama (stem) dan mempertahankan ekstensi. Jangan menjanjikan pemindahan isi berkas. Pembeli perlu salinan/backup untuk percobaan pertama.
