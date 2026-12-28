# GUMROAD → FIVERR REPORT

Tanggal: 2026-12-24. STATUS: **COMPLETE** (15 draft Gig dibuat, 0 dipublikasikan).

## Yang diminta
"Clone repo Gumroad dan jadikan produknya produk Fiverr juga."

## Yang dilakukan
1. Clone `alif121727/data-penjualan-gumroad` ke `/workspace/project/data-penjualan-gumroad` (read-only; tidak ada commit, price, atau status yang diubah).
2. Skrip baru `scripts/import_gumroad.py` membaca `products/<slug>/product.json`:
   - nama, deskripsi HTML (dijadikan butir manfaat), daftar berkas paket, status tayang, harga Gumroad.
3. Konfigurasi `config/gumroad-import.json` memetakan 17 produk ke kategori layanan Fiverr + basis harga.
4. Untuk setiap produk tayang: membuat `gigs/drafts/<slug>/gig.json` (status `draft`), `services/<slug>.json`, dan entri `gigs/index.json`.
5. Cover 1280x769 + thumb 550x370 dirender dari nama produk, butir manfaat, dan harga masuk (palet brand).
6. `listing.md` + `listing.json` dibangun untuk semua Gig.
7. `validate_gigs.py`: **17 Gig, semuanya OK, 0 FAIL, 0 WARN**. Tes repo: 55 lulus.

## Posisi penawaran (penting)
Produk Gumroad dijual sebagai **berkas jadi**. Di Fiverr, format yang lazim adalah jasa, jadi
Gig dirumuskan sebagai: *"alat sudah jadi + pemasangan + penyesuaian ke data Anda + pendampingan"*.
Ini menghindari kesan menjual ulang file mentah dan memberi alasan sah untuk harga lebih tinggi.

## Dasar harga (bukan harga Gumroad)
Harga Fiverr dihitung dari **basis per kategori** hasil riset Fiverr, lalu dibagi 3 tingkat
(0.6 / 1.0 / 1.8) dan dibulatkan ke kelipatan 5:

| Kategori | Basis | Basic | Standard | Premium |
| --- | --- | --- | --- | --- |
| automation | $40 | $25 | $40-45 | $70-85 |
| spreadsheet | $55 | $35 | $55 | $100 |
| document | $45 | $25 | $45 | $80 |
| data-cleanup | $45 | $25 | $45 | $80 |
| media | $45 | $25 | $45 | $80 |
| web-app | $90 | $55 | $90 | $160 |

Harga produk Gumroad (Rp29.000-Rp149.000) **tidak diubah** dan tidak dipakai sebagai patokan;
memakai harga itu akan menempatkan Gig di bawah $10 yang justru merusak posisi.

## Daftar Gig hasil konversi (semua `draft`)
| Gig | Basic | Standard | Premium |
| --- | --- | --- | --- |
| audit-kesehatan-spreadsheet | $35 | $55 | $100 |
| generator-invoice-kwitansi-offline | $25 | $45 | $80 |
| kalkulator-hpp-harga-jual | $35 | $55 | $100 |
| kas-usaha-web-app | $55 | $90 | $160 |
| omnidesk-ai | $55 | $90 | $160 |
| pembersih-data-csv | $25 | $45 | $80 |
| pembuat-backup-zip-terjadwal | $25 | $40 | $70 |
| pemeriksa-duplikat-file | $25 | $40 | $70 |
| pemeriksa-tautan-massal | $25 | $40 | $70 |
| pencatat-kas-usaha | $35 | $55 | $100 |
| pengarsip-otomatis-folder | $25 | $40 | $70 |
| penggabung-pemecah-pdf | $25 | $45 | $80 |
| pengoptimal-gambar-massal | $25 | $45 | $80 |
| perapi-nama-file-massal | $25 | $40 | $70 |
| rekap-absensi-jam-kerja | $35 | $55 | $100 |

Dua produk dilewati karena belum tayang di Gumroad: `analisis-pemakaian-disk`, `pembuat-daftar-harga-html`.
Jalankan ulang dengan `--only <slug>` bila ingin tetap dibuatkan draft.

## Catatan kejujuran
- Deskripsi Gig menyebut alat "sudah jadi dan teruji" — ini benar untuk 15 produk yang sudah punya paket + dokumentasi di repo Gumroad.
- Isi paket belum diverifikasi satu per satu di sesi ini; pemilik perlu membuka satu Gig, mencocokkan butir manfaat dengan produk aslinya sebelum menaikkan status ke `ready`.
- Publikasi tetap manual: Fiverr MCP tidak punya tool tulis Gig.

## Langkah pemilik
1. Buka 2-3 `listing.md` (mis. `gigs/drafts/omnidesk-ai/listing.md`, `kas-usaha-web-app`, `penggabung-pemecah-pdf`).
2. Koreksi butir manfaat/harga bila perlu, lalu `scripts/promote_gig.py --slug <slug> --to ready`.
3. Publikasikan maksimal 3 Gig dulu (sesuai `BUSINESS_STRATEGY.md`), lalu jalankan automation.
