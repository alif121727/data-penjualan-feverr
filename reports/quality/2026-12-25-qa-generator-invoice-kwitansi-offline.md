# Laporan QA — Gig `generator-invoice-kwitansi-offline`

Tanggal: 2026-12-25. STATUS: **PASS** (siap direview pemilik, belum dipublikasikan).

## Yang diuji dan hasilnya

| Pemeriksaan | Perintah / bukti | Hasil |
| --- | --- | --- |
| Validasi listing | `python3 scripts/validate_gigs.py --slug generator-invoice-kwitansi-offline` | PASS — 0 FAIL, 0 WARN |
| Panjang judul | validator | PASS — 53/80 karakter |
| Panjang deskripsi | validator | PASS — 1176/1200 karakter |
| Tag | validator | PASS — 5 tag, semua ≤ 20 karakter, tanpa duplikat |
| Harga paket | validator | PASS — 25 < 45 < 80 USD, naik basic → premium, dalam 5-995 |
| Waktu pengiriman & revisi | validator | PASS — 3/4/6 hari, 1/2/4 revisi |
| Requirements | validator | PASS — 4 pertanyaan spesifik produk |
| FAQ | validator | PASS — 4 pasangan tanya-jawab |
| Gambar cover | `make_gig_image.py` | PASS — 1280x769 PNG, 331639 B |
| Thumbnail | idem | PASS — 550x370 PNG, 96599 B |
| `listing.md` / `listing.json` | `build_listing.py` | PASS — dibangun setelah gambar final, snapshot validasi `OK` |
| Tes produk asli | `node --test tests/test_core.js` di salinan produk: **7 tes lulus** (parseAngka, terbilangRupiah, hitungItem, hitungTotal, nomorBerikut, validDokumen); berkas HTML diperiksa tanpa `fetch`/`XMLHttpRequest` | PASS |
| Kesesuaian butir manfaat | dicocokkan dengan `README.md` + `product.json` produk | PASS — semua butir ada di produk |

## Bukti produk asli
- Sumber: repo `alif121727/data-penjualan-gumroad`, `products/generator-invoice-kwitansi-offline` (produk tayang, Rp59.000, tidak diubah).
- Berkas: `invoice-kwitansi-offline.html`, `README.md`, `LICENSE.txt`, `contoh-backup.json`, `tests/test_core.js`.

## Perbaikan yang dilakukan run ini
- Deskripsi lama menyebut "versi Python/Excel" pada requirements padahal produk berupa aplikasi HTML; requirements diganti ke browser, kop usaha, format nomor, dan contoh dokumen.
- Tag lama `python`, `otomasi`, `generate pdf`, `dokumen`, `skrip python` tidak cocok untuk aplikasi HTML; diganti `invoice`, `kwitansi`, `nota`, `offline`, `html`.
- Deskripsi kini menyebut tiga jenis dokumen, penomoran otomatis per bulan, terbilang, PPN/DP, riwayat, cetak PDF, backup JSON/CSV, serta batas (bukan aplikasi akuntansi, data di localStorage).
- FAQ menambahkan jawaban soal instalasi/akun, privasi data, dan backup antar komputer.
- Cover baru memakai butir akurat dan menyebut aplikasi satu file.
- `metadata.gumroad_files` dilengkapi 5 berkas sesuai isi produk.

## Belum diuji (butuh akun Fiverr)
- Pratinjau Gig di dashboard Fiverr dan unggah cover — manual oleh pemilik.
- Penerimaan order dan pengiriman hasil — butuh login dan keputusan pemilik.

## Catatan risiko
- Data tersimpan di localStorage browser tertentu; pembeli yang membersihkan data browser kehilangan isian, jadi ekspor JSON perlu ditekankan. Jangan menjanjikan sinkronisasi cloud atau multi-perangkat.
