# Memori proyek: data-penjualan-feverr

- Repo privat `alif121727/data-penjualan-feverr` (Fiverr), dibuat 2026-12-24.
- Fiverr MCP `https://mcp.fiverr.com/mcp`: anonim OK (~23-25 tool); tool login butuh OAuth.
- `auth.fiverr.com` .well-known diblokir (403) dari sandbox → OAuth harus lewat browser pemilik.
- MCP Fiverr tidak punya tool tulis Gig; publikasi manual di dashboard.
- MCP server terdaftar di user settings OpenHands (`agent_settings_diff.mcp_config`).
- Skrip utama: `scripts/{fiverr_mcp,sync_fiverr,new_product,validate_gigs,build_listing,make_gig_image}.py`.
- Tes: `python3 -m unittest discover -s tests` (35 tes, stub MCP lokal di `tests/mcp_stub.py`).
- Gambar Gig dirender Chromium headless (`/usr/bin/chromium`), bukan Pillow (tidak terpasang).
- Alur: inbox/*.md → new_product → gig.json → validate (OK) → build_listing → gambar → status ready → publish manual.
- Jangan ubah `data/*.json` manual; jangan simpan token; repo wajib privat (ada PII inbox/order).
- Saat ini MCP anonim menyediakan 23 tool (termasuk tool attachment); tool login tetap butuh OAuth lewat browser pemilik.
- Username GitHub pemilik (`alif121727`) **bukan** username Fiverr: `list_seller_gigs` menjawab 404. Jangan menebak username Fiverr.
- Urutan build yang benar: `validate` → `make_gig_image` → `build_listing` → `validate` lagi, supaya snapshot `validation` di `listing.json` = OK (build sebelum gambar menulis WARN permanen di listing.json).
- State mingguan: issue `[Fiverr Factory] YYYY-Www`. W52 = issue **#1** (dibuat 2026-12-24, Kamis). `gh` CLI belum login → pakai `curl` + `$GITHUB_TOKEN`.
- Working tree `MEMORY.md` sering tertimpa memori proyek Gumroad (repo sebelah) → `git checkout -- .openhands/memory/MEMORY.md` dulu.
- Log run: `.openhands/memory/2026-12-24.md`, `.openhands/memory/2026-12-25.md`.

## Verifikasi produk & promosi (2026-12-25)
- Produk sumber: repo privat `alif121727/data-penjualan-gumroad`. Baca tanpa clone penuh lewat
  `curl -H "Authorization: Bearer $GITHUB_TOKEN" https://api.github.com/repos/.../tarball/main` → ekstrak ke
  `/tmp` (jangan pernah masuk repo). `contents/products/<slug>/product.json` untuk metadata per produk.
- `tests/check_workbook.py` butuh `openpyxl` (tidak terpasang di image) → `pip install openpyxl` hanya untuk QA,
  jangan dijadikan dependensi skrip repo. Produk `pembersih-data-csv` memakai unittest murni (21 tes).
- Bug lama `bullets_from_html` memotong kalimat di `". "` (mis. "…(mis") → sudah diperbaiki dengan
  `first_sentence()` + `ABBREVIATIONS`; ada tes regresi di `tests/test_operations.py`.
- Syarat naik ke `ready` (dipakai 2026-12-25): `brief.md` lengkap + butir manfaat dicocokkan dengan produk asli
  + `reports/quality/YYYY-MM-DD-qa-<slug>.md` + cover dirender ulang dengan butir akurat + build_listing + validate OK.
- Draft hasil impor massal punya cacat berulang: tag generik (`python`, `laporan excel`) untuk produk Excel,
  requirements generik, cover dengan butir manfaat kategori lain. Perbaiki per gig saat verifikasi.
- Status per 2026-12-25: 17 Gig (7 ready: kalkulator-hpp-harga-jual, kas-usaha-web-app, omnidesk-ai,
  pembersih-data-csv, penggabung-pemecah-pdf, rekap-absensi-jam-kerja, skrip-otomasi-laporan; 10 draft).
- `GIG-CATALOG.md` harus dibuat ulang dari state `gig.json` (versi lama tidak sinkron dengan folder).

## Verifikasi & promosi (2026-12-25, run ketiga)
- Verifikasi produk pakai node juga: `node --test tests/test_core.js` (7 tes) untuk produk HTML;
  `node --test tests/` gagal karena Node 24 memperlakukan argumen direktori sebagai berkas uji.
- `promote_gig.py` hanya memindahkan folder + `gigs/index.json`; `services/<slug>.json` (kategori,
  harga, status) harus diperbarui manual agar cocok.
- Urutan final: `validate` → `make_gig_image` → `build_listing` → `promote` → `build_listing` lagi
  (listing.md menulis "Status di repo" dari `gig.json`, jadi harus dibangun ulang setelah promosi).
- Status per 2026-12-25 (setelah run ketiga): 17 Gig = **10 ready, 7 draft**. Draft yang belum
  diverifikasi: audit-kesehatan-spreadsheet, pencatat-kas-usaha, pembuat-backup-zip-terjadwal,
  pemeriksa-duplikat-file, pengarsip-otomatis-folder, pengoptimal-gambar-massal, generator-slip-gaji
  (fiktif, jangan dijual).
- Butuh `openpyxl` untuk QA `audit-kesehatan-spreadsheet` (`tests/test_workbook.py` atau
  `tests/test_audit_xlsx.py`) → `pip install openpyxl` hanya sementara, bukan dependensi repo.

