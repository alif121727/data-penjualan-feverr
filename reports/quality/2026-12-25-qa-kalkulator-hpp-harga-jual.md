# Laporan QA — Gig `kalkulator-hpp-harga-jual`

Tanggal: 2026-12-25. STATUS: **PASS** (siap direview pemilik, belum dipublikasikan).

## Yang diuji dan hasilnya

| Pemeriksaan | Perintah / bukti | Hasil |
| --- | --- | --- |
| Validasi listing | `python3 scripts/validate_gigs.py --slug kalkulator-hpp-harga-jual` | PASS — 0 FAIL, 0 WARN |
| Panjang judul | validator | PASS — 55/80 karakter |
| Panjang deskripsi | validator | PASS — 1160/1200 karakter |
| Tag | validator | PASS — 5 tag, semua ≤ 20 karakter, tanpa duplikat |
| Harga paket | validator | PASS — 35 < 55 < 100 USD, dalam 5-995 |
| Waktu pengiriman & revisi | validator | PASS — 3/4/6 hari, 1/2/4 revisi |
| Requirements | validator | PASS — 4 pertanyaan spesifik produk |
| FAQ | validator | PASS — 4 pasangan tanya-jawab |
| Gambar cover | `make_gig_image.py` | PASS — 1280x769 PNG, palet brand |
| Thumbnail | idem | PASS — 550x370 PNG |
| `listing.md` / `listing.json` dibangun ulang | `build_listing.py` | PASS — snapshot validasi `OK` |
| Pemeriksaan workbook produk asli | `python3 tests/check_workbook.py` di salinan `products/kalkulator-hpp-harga-jual` | PASS — struktur dua workbook OK, HPP/harga/margin/status contoh sesuai README |
| Kesesuaian butir manfaat | dicocokkan dengan `README.md` + `product.json` produk | PASS — semua butir ada di produk |

## Bukti produk asli
- Sumber: repo `alif121727/data-penjualan-gumroad`, `products/kalkulator-hpp-harga-jual` (produk tayang, Rp49.000, tidak diubah).
- Berkas: `Kalkulator-HPP-Harga-Jual-KOSONG.xlsx` (29.113 B), `Kalkulator-HPP-Harga-Jual-CONTOH.xlsx` (29.816 B),
  `README.md`, `CARA-PAKAI.md`, `LISENSI.txt`, `DISCLAIMER.txt`, `tests/check_workbook.py`, ZIP paket 57.435 B.

## Perbaikan yang dilakukan run ini
- Tag lama memakai `python` dan `laporan excel` yang tidak relevan; diganti `harga jual`, `hpp`,
  `kalkulator hpp`, `excel bisnis`, `margin keuntungan`.
- Requirements lama generik; sekarang menyebut aplikasi (Excel/Sheets), jenis usaha, komponen biaya,
  target margin, dan biaya marketplace.
- Cover lama memakai butir manfaat dari kategori lain; cover baru menyebut HPP per unit, dua metode harga,
  dan simulasi diskon/biaya marketplace.
- `metadata.gumroad_files` dilengkapi 7 berkas sesuai isi produk.
- Batas cakupan dipertegas: template membantu perhitungan, bukan jasa akuntansi atau penetapan harga resmi.

## Belum diuji (butuh akun Fiverr)
- Pratinjau Gig di dashboard Fiverr dan unggah cover — manual oleh pemilik.
- Penerimaan order dan pengiriman hasil — butuh login dan keputusan pemilik.

## Catatan risiko
- Klaim "dua metode harga" dan "simulasi diskon & biaya marketplace" ada di README produk; sudah diverifikasi
  lewat pemeriksaan workbook, bukan uji manual tiap rumus.
- Produk juga tayang di Gumroad (Rp49.000); Gig Fiverr menawarkan pemasangan + penyesuaian, bukan penjualan ulang berkas.
