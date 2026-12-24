# Laporan QA — Gig `pembersih-data-csv`

Tanggal: 2026-12-25. STATUS: **PASS** (siap direview pemilik, belum dipublikasikan).

## Yang diuji dan hasilnya

| Pemeriksaan | Perintah / bukti | Hasil |
| --- | --- | --- |
| Validasi listing | `python3 scripts/validate_gigs.py --slug pembersih-data-csv` | PASS — 0 FAIL, 0 WARN |
| Panjang judul | validator | PASS — 50/80 karakter |
| Panjang deskripsi | validator | PASS — 1196/1200 karakter |
| Tag | validator | PASS — 5 tag, semua ≤ 20 karakter, tanpa duplikat |
| Harga paket | validator | PASS — 25 < 45 < 80 USD, dalam 5-995 |
| Waktu pengiriman & revisi | validator | PASS — 3/4/6 hari, 1/2/4 revisi |
| Requirements | validator | PASS — 4 pertanyaan spesifik produk |
| FAQ | validator | PASS — 4 pasangan tanya-jawab |
| Gambar cover | `make_gig_image.py` | PASS — 1280x769 PNG, palet brand |
| Thumbnail | idem | PASS — 550x370 PNG |
| `listing.md` / `listing.json` dibangun ulang | `build_listing.py` | PASS — snapshot validasi `OK` |
| Tes produk asli | `python3 -m unittest discover -s tests` di salinan `products/pembersih-data-csv` | PASS — 21 tes lulus |
| Kesesuaian butir manfaat | dicocokkan dengan `README.md` + `product.json` produk | PASS — semua butir ada di produk |

## Bukti produk asli
- Sumber: repo `alif121727/data-penjualan-gumroad`, `products/pembersih-data-csv` (produk tayang, Rp29.000, tidak diubah).
- Berkas: `pembersih_data_csv.py` (23.507 B), `contoh_data_kotor.csv`, `README.md`, `CARA-PAKAI.md`,
  `LICENSE.txt`, `DISCLAIMER.txt`, `tests/test_pembersih_data_csv.py`, ZIP paket 14.214 B.

## Perbaikan yang dilakukan run ini
- Deskripsi lama hanya memuat 3 butir acak dari hasil impor dan menyebut "Panduan pemakaian" tanpa rincian;
  sekarang memuat deliverable nyata (nama skrip, contoh data, laporan JSON, deteksi encoding) dan batas cakupan.
- Tag lama memakai `python` + `otomasi` (generik); diganti istilah yang dicari pembeli: `data cleaning`,
  `csv`, `rapikan data`, `hapus duplikat`, `excel`.
- Requirements lama generik ("versi Python/Excel"); sekarang spesifik: versi Python minimal 3.9, aturan
  normalisasi, kolom kunci duplikat.
- Cover lama memakai butir manfaat dari kategori lain ("Laporan JSON dan CSV siap dibuka di Excel" sudah ada,
  tetapi butir lain tidak menyebut fitur utama); cover baru menyebut 3 manfaat utama + "Mulai $25".
- `metadata.gumroad_files` sebelumnya hanya 3 berkas; dilengkapi 7 berkas sesuai isi produk.

## Belum diuji (butuh akun Fiverr)
- Pratinjau Gig di dashboard Fiverr dan unggah cover — manual oleh pemilik.
- Penerimaan order dan pengiriman hasil — butuh login dan keputusan pemilik.

## Catatan risiko
- Klaim "21 pengujian otomatis lulus" diverifikasi di salinan repo produk, bukan di ZIP yang diunduh pembeli;
  isi ZIP dicatat 14.214 B dan berisi paket yang sama menurut manifest.
- Produk dijual juga di Gumroad dengan harga Rp29.000; Gig Fiverr adalah jasa pemasangan + penyesuaian,
  bukan penjualan ulang berkas. Pemilik perlu memastikan tidak ada janji eksklusivitas di deskripsi.
