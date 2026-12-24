# Laporan QA — Gig `rekap-absensi-jam-kerja`

Tanggal: 2026-12-25. STATUS: **PASS** (siap direview pemilik, belum dipublikasikan).

## Yang diuji dan hasilnya

| Pemeriksaan | Perintah / bukti | Hasil |
| --- | --- | --- |
| Validasi listing | `python3 scripts/validate_gigs.py --slug rekap-absensi-jam-kerja` | PASS — 0 FAIL, 0 WARN |
| Panjang judul | validator | PASS — 59/80 karakter |
| Panjang deskripsi | validator | PASS — 1180/1200 karakter |
| Tag | validator | PASS — 5 tag, semua ≤ 20 karakter, tanpa duplikat |
| Harga paket | validator | PASS — 35 < 55 < 100 USD, dalam 5-995 |
| Waktu pengiriman & revisi | validator | PASS — 3/4/6 hari, 1/2/4 revisi |
| Requirements | validator | PASS — 4 pertanyaan spesifik produk |
| FAQ | validator | PASS — 4 pasangan tanya-jawab |
| Gambar cover | `make_gig_image.py` | PASS — 1280x769 PNG, palet brand |
| Thumbnail | idem | PASS — 550x370 PNG |
| `listing.md` / `listing.json` dibangun ulang | `build_listing.py` | PASS — snapshot validasi `OK` |
| Pemeriksaan workbook produk asli | `python3 tests/check_workbook.py` di salinan `products/rekap-absensi-jam-kerja` | PASS — struktur dua workbook OK, file KOSONG bersih, hasil contoh sesuai README |
| Kesesuaian butir manfaat | dicocokkan dengan `README.md` + `product.json` produk | PASS — semua butir ada di produk |

## Bukti produk asli
- Sumber: repo `alif121727/data-penjualan-gumroad`, `products/rekap-absensi-jam-kerja` (produk tayang, Rp39.000, tidak diubah).
- Berkas: `Rekap-Absensi-Jam-Kerja-KOSONG.xlsx` (62.820 B), `Rekap-Absensi-Jam-Kerja-CONTOH.xlsx` (63.266 B),
  `README.md`, `CARA-PAKAI.md`, `LISENSI.txt`, `DISCLAIMER.txt`, `tests/check_workbook.py`, ZIP paket 68.244 B.
- Hasil pemeriksaan contoh: K001 36,5 jam / Rp975.000; K002 30 jam / Rp660.000; K003 0 jam / Rp0.

## Perbaikan yang dilakukan run ini
- **Bug isi deskripsi:** butir kedua terpotong di tengah kata menjadi "Shift melewati tengah malam didukung (mis".
  Penyebabnya pemotongan kalimat pada `scripts/import_gumroad.py` yang menganggap "mis." sebagai akhir kalimat.
  Skrip diperbaiki (`first_sentence` + daftar singkatan) dan diberi tes regresi
  (`tests/test_operations.py::test_bullets_keep_abbreviation_and_parentheses`).
- Tag lama memakai `python` dan `laporan excel` yang tidak sesuai untuk template Excel; diganti
  `rekap absensi`, `jam kerja`, `lembur otomatis`, `excel absensi`, `spreadsheet`.
- Requirements lama menyebut "versi Python/Excel"; sekarang menyebut aplikasi (Excel/Sheets), pola shift,
  aturan upah, dan contoh data dummy.
- Cover lama memakai butir manfaat dari kategori lain; cover baru menyebut jam kerja/lembur otomatis,
  shift malam 22:00-06:00, dan rekap upah.
- `metadata.gumroad_files` dilengkapi 7 berkas sesuai isi produk.

## Belum diuji (butuh akun Fiverr)
- Pratinjau Gig di dashboard Fiverr dan unggah cover — manual oleh pemilik.
- Penerimaan order dan pengiriman hasil — butuh login dan keputusan pemilik.

## Catatan risiko
- Template menghitung dari data yang diisi pembeli; bukan integrasi mesin absensi. Batas ini sudah ditulis di deskripsi.
- Pembeli bisa mengirim data karyawan asli; requirements dan FAQ mengarahkan ke data dummy.
