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
- Log run: `.openhands/memory/2026-12-24.md`.
