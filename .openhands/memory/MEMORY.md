# User memory — Gumroad & sales data

## Toko & repo
- Store https://aliffadilah.gumroad.com, user id `2434410823867`. Token hanya dari secret `GUMROAD_ACCESS_TOKEN` (token lama bocor, dicabut 2026-12-09).
- Repo privat `alif121727/data-penjualan-gumroad`, kerja di `/workspace/project/data-penjualan-gumroad`. `scripts/sync_gumroad.py` menulis `data/*.json` + `reports/summary.md`; jangan edit `data/` manual. `data/sales.json` berisi PII → repo wajib privat.
- `scripts/check_no_secrets.py --all` sebelum commit. `scripts/export_product_data.py` mengisi `products/<slug>/product.json` + `products/index.json`. `scripts/audit_affiliate_packages.py` menulis `PACKAGE-MANIFEST.json` + laporan audit.
- Kebijakan owner: run yang membuat/menerbitkan produk langsung commit+push ke `main` (data, reports, memory, cover, gallery, produk). Commit: `feat(products): <nama> (<harga>)`.

## Produk (18 per 2026-12-23 UTC, semua tayang)
| Slug | Harga | ID |
|---|---|---|
| pencatat-kas-usaha | 49.000 | `HllcNv_QwfbXXYEh2bqnbw==` |
| gvtod (studio-agen-ai) | 49.000 | `VDs4m6AOKe-hsYp74AOVog==` |
| generator-invoice-kwitansi-offline | 59.000 | `D_LVtzTsNWbwaKrS04og9g==` |
| kalkulator-hpp-harga-jual | 49.000 | `fkOr5QFOiBDBKRWcBOeEyA==` |
| perapi-nama-file-massal | 29.000 | `GEFO49VEbc2lBJgzRiSYGg==` |
| pembersih-data-csv | 29.000 | `wxFs_BhdnId9nPGZWih_Cw==` |
| pemeriksa-duplikat-file | 29.000 | `hEw6CCKX6MoOQ27lIVe8Kg==` |
| kas-usaha-web-app | 79.000 | `IsSQnBjQ4szVwvFL6rS_AQ==` |
| pemeriksa-tautan-massal | 29.000 | `-6lNqJvw5Czo3zc2Mw4WcA==` |
| rekap-absensi-jam-kerja | 39.000 | `G31Mpm-QsGwJ60fx_u0W5A==` |
| pengarsip-otomatis-folder | 29.000 | `o7IcN3hdw8zZeJlpp3p97g==` |
| pembuat-backup-zip-terjadwal | 49.000 | `ai8jgPWQmKuje8nm_8L69A==` |
| omnidesk-ai | 149.000 | `3zxmgQS-BqVOT2Eg63fdKA==` |
| analisis-pemakaian-disk | 59.000 | `l8pYCvQSQpSsCvX8ScE0Pg==` |
| pembuat-daftar-harga-html | 59.000 | `KbpouDKgfMV67aOwWjn6CA==` |
| pengoptimal-gambar-massal | 59.000 | `ZEaibX71ER4thtPYtebluQ==` |
| penggabung-pemecah-pdf | 59.000 | `BadsNMQIYdQbVlgpfal0Ew==` |
| audit-kesehatan-spreadsheet | 79.000 | `hAiuidugC5optBVQbA7b9Q==` |
| penggabung-pemecah-pdf | 59.000 | `BadsNMQIYdQbVlgpfal0Ew==` |
- Harga lama diturunkan owner (10 produk < floor Rp50.000). Jangan ubah harga/produk lama.
- `studio-agen-ai` tidak punya paket lokal → tidak masuk `products/index.json`; audit melewatinya.

## Gumroad API (v2)
- `price` satuan sen; untuk IDR wajib `price_currency_type=idr` (param `currency` diabaikan → divalidasi USD).
- Upload: `POST /v2/files/presign` (`filename`, `file_size`) → flat `upload_id`, `key`, `file_url`, `parts[]`; PUT bytes ke `parts[0].presigned_url`, ambil header `ETag`; `POST /v2/files/complete` dengan form array `parts[][part_number]` + `parts[][etag]`; attach `files[][url]` via `PUT /v2/products/:id`.
- `PUT /v2/products/:id` mengganti seluruh koleksi `files`/`tags` bila dikirim → sertakan ulang yang ada.
- Draft: `POST /v2/products` + `draft=true` → `published:false` (halaman draft bisa HTTP 200; cek API). Publish: `PUT /v2/products/:id/enable` (POST 404).
- Cover/thumb hanya dari URL publik: `scripts/attach_cover.py --product-id <id> --cover <png> --thumb <png>` (upload tmpfiles.org). Cover baru masuk urutan akhir; jadikan utama dengan `PUT cover_ids[]`. `GET` menaruh thumbnail di `thumbnail_url`; cover di `covers[]` + `main_cover_id`.
- Setelah ganti `files[][url]`, `files[].size` bisa `null`; verifikasi lewat unduhan `files[].url` (bandingkan SHA-256).
- Product ID bisa berawalan `-` → pakai `--product-id=<id>`.
- `GET /v2/products` bisa mengembalikan hanya 10 produk terbaru (perilaku berubah 2026-12-21); `sync_gumroad.py` menambal lewat `add_unlisted_products()` (refetch per ID dari snapshot lama, buang `deleted`). Produk di luar halaman pertama sering punya `files: null` walau file terpasang → verifikasi lampiran lewat `file_info.Size` (> 0), bukan panjang array `files`.
- Tag `produktivitas` dinormalisasi Gumroad jadi `produktivitás` (quirk).

## Aset & lingkungan
- `scripts/make_cover.py --title ... --slug ... --motif invoice|code|sheet|generic|web|absensi|arsip|backup|desk --eyebrow ...` → cover 1280×720 + thumb 600×600. `--price` opsional; cover terbaru tanpa badge harga (badge netral "FILE SIAP PAKAI"). Motif `code`/`sheet`/`csv` memakai mockup produk lain → untuk produk baru pakai `generic` + `--eyebrow` khusus.
- Galeri: `docs/gumroad/guides/data/<slug>.json` + `scripts/make_product_gallery.py --slug <slug>` → 3 slide 1280×900 di `assets/gallery/<slug>/` (butuh Chromium di `/usr/bin/chromium`). Motif `pdf` (2026-12-23) merender daftar berkas + perintah gabung, motif `audit` (2026-12-24) merender kartu skor + tabel temuan; motif `generic` panelnya kosong → hindari untuk produk baru.
- Tidak ada `zip`/`unzip` di image; pakai `python3 -m zipfile` atau modul `zipfile`. Pillow/openpyxl dipasang via `pip install`.
- `MEMORY.md` di working tree kadang kembali ke versi lama → `git checkout -- .openhands/memory/MEMORY.md` sebelum menambah catatan.

## Standar produk
- Brief dulu: target pengguna, masalah, alternatif, fitur wajib, harga, risiko. "Final" = fitur lengkap, edge case, tes lulus, dokumentasi + sample + lisensi/disclaimer, cover, QA end-to-end. Tanpa TODO/placeholder.
- Harga baru ≥ Rp50.000 (floor). Bahasa Indonesia. Bukan ebook/kursus/jasa. Maks 5 produk baru/minggu, 1 publish/run.
- QA sebelum publish: tes paket lulus (juga dari ZIP hasil unduhan), audit paket tidak FAIL, `check_no_secrets.py --all`, `check_affiliate_docs.py`, produk lama tidak berubah.

## Automation
- `Gumroad Product Factory (Harian 7x/minggu)` id `ff704c18-7dcd-41d5-bf43-0cb237828d5e`, cron `1 0 * * *` Asia/Jakarta, timeout 1800s.
- State di issue `[Product Factory] YYYY-Www` (jangan duplikat); ringkasan di UI + komentar issue; tutup issue hari Minggu.
- W50 (#1) & W51 (#2) ditutup. W52 issue **#3** (OPEN).

## Storefront
- `storefront/profile.html` (halaman profil kustom live) kini **18 kartu** (=18 produk tayang), sumber cover memakai `covers[0]` dari `data/products.json` (URL `public-files.gumroad.com`, semua HTTP 200). Hitungan yang harus ikut berubah saat menambah kartu: eyebrow hero, trust-list, float-pill, section-note katalog, chip filter (Semua/keuangan/dokumen/file/ai), dan `catalog-count`. Deploy: `gumroad pages push profile storefront/profile.html` (CLI `~/.local/bin/gumroad`) — **belum di-deploy**, menunggu approval.
- Harga di storefront dilokalkan Gumroad sesuai mata uang pengunjung.

## Afiliasi & status publikasi
- Program affiliate **NOT ACTIVATED**. Owner memilih **Gumroad Affiliates global 10%** (account-wide, dashboard: Analytics → Affiliates → matikan "Opt out"). Direct 35% hanya 4 kandidat (Kalkulator, Backup, Generator, Kas Web); OmniDesk dikecualikan; produk Rp29.000 tidak ditawarkan. Tidak ada API untuk toggle global.
- Laporan: `docs/gumroad/AFFILIATE-READINESS-REMEDIATION-REPORT.md`, `FINAL-PUBLICATION-CANDIDATE-REPORT.md`, `reports/gumroad-live-sync-2026-12-18.md`. `check_affiliate_docs.py`: 13 produk affiliate, 27 docs, snapshot ≥13 produk tayang.
- Cover live produk lama masih cover lama (endpoint cover butuh URL publik); upload dashboard belum dilakukan.
- Payout pertama masih review Gumroad; identitas/payout tidak disentuh agen.

## W52 (2026-12-21 s/d 27)
- Run 1 Senin: issue #3, dua draft `analisis-pemakaian-disk` + `pembuat-daftar-harga-html` (Rp59.000). Run 2 Selasa: keduanya ditemukan **sudah tayang** (diaktifkan di luar run; QA ulang lulus, unduhan identik) dan `pengoptimal-gambar-massal` dibuat + **diterbitkan** (33 tes, ZIP 47.406 B SHA `b3509233…`). Run 3 Rabu: `penggabung-pemecah-pdf` dibuat + **diterbitkan** (39 tes, ZIP 17.656 B SHA `65410be5…`). Run 4 Kamis: `audit-kesehatan-spreadsheet` (Rp79.000) dibuat + **diterbitkan** (56 tes, ZIP 42.583 B SHA `89c16e64…`, 21 pemeriksaan, motif galeri baru `audit`).
- Status minggu: **5/5** produk baru — batas tercapai, tidak ada produk baru lagi sampai W53. Run tambahan Kamis malam (21.3x WIB): maintenance — verifikasi 18 produk live + refresh `storefront/profile.html` ke 18 kartu (deploy belum).
- Run 5 Jumat (00.0x WIB): maintenance read-only — `audit_live_products.py` 8 PASS / 9 WARN (semua `price_below_floor` produk lama) / 0 FAIL, 18/18 halaman HTTP 200, 16 tes repo OK. Rencana W53 ditulis di `docs/briefs/w53-candidates.md` (Pembanding Dua Versi XLSX Rp79.000, Penggabung Banyak XLSX Rp69.000, Konverter XLSX→CSV per Sheet Rp59.000). Riset pasar web tidak tersedia (Tavily kuota habis).
- Run 5b Jumat (00.1x WIB, lanjutan run paralel): 15 slide galeri di-attach ke 5 produk W52 (`attach_gallery.py`, 5 ID W52 ditambahkan) → semua 18 produk kini `covers=4`, `main_cover_id` tetap, `file_match=True`. `products/index.json` disegarkan; 2 produk yang tercatat `published=false` kini `true`.
- Detail: `.openhands/memory/2026-12-21.md`, `2026-12-22.md`, `2026-12-23.md`, `2026-12-24.md`, `2026-12-25.md`.

## W53 (2026-12-28 s/d 2027-01-03)
- Run 1 Kamis 31 Des (00.0x WIB): issue W52 #3 ditutup, issue **#4** W53 dibuat. Produk 1 rencana W53 `pembanding-dua-versi-xlsx` (**Pembanding Dua Versi XLSX**, Rp79.000) dibuat + **diterbitkan**: 75 tes OK (juga dari salinan ZIP), ZIP 65.402 B SHA `9caa7e0f…`, 16 berkas, unduhan Gumroad identik. Kuota minggu: **1/5**.
- Motif baru: cover `diff` (`make_cover.py`) dan galeri `diff` (`make_product_gallery.py`) — kartu merah/hijau baris "Lama → Baru"; dipakai pertama di produk ini.
- Detail: `.openhands/memory/2026-12-31.md`.
