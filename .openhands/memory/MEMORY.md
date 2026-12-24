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
