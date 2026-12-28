# CLAUDE.md — instruksi kerja di repo ini

Repo: `alif121727/data-penjualan-feverr` (privat). Proyek: **FIVERR / ALIF DIGITAL STUDIO**.
Pemilik: `@alif121727`, pemegang keputusan akhir.

## Tugas yang paling sering diminta

| Tugas | Berkas acuan |
| --- | --- |
| Mengunggah Gig ke Fiverr | **`docs/fiverr/UPLOAD-INSTRUCTIONS.md`** (langkah wajib) + daftar 14 Gig di `docs/fiverr/CLAUDE-PROMPT.md` |
| Melihat data Gig siap unggah | `exports/upload/all-gigs.json` dan `exports/upload/<slug>/0-payload.json` |
| Melihat teks siap tempel | `exports/upload/<slug>/3-copy.md` |
| Melihat gambar Gig | `gigs/approved/<slug>/assets/gig-cover-1280x769.png` dan `gig-thumb-550x370.png` |
| Melihat paket pengiriman order | `exports/upload/<slug>/4-delivery/` (dibuat oleh `scripts/build_upload_kit.py`) |
| Status seluruh Gig | `docs/control/GIG_REGISTER.md` |
| Harga dan dasar perhitungannya | `docs/control/PRICING_ANALYSIS.md` |
| Riset pasar | `docs/control/MARKET_RESEARCH.md`, data mentah `research/opportunities/raw/` |
| Status proyek | `docs/control/PROJECT_STATUS.md`, `docs/control/SESSION_CHECKPOINT.md` |

## Aturan yang tidak boleh dilanggar

1. **Jangan mengarang.** Harga, judul, deskripsi, FAQ diambil apa adanya dari `0-payload.json`.
2. **Jangan mengubah harga** Gig yang sudah ada tanpa perintah tertulis pemilik.
3. **Draft dulu.** Publikasi hanya setelah pemilik menyetujui.
4. **Jangan klaim tayang** sebelum halaman Gig terbuka dan URL tercatat. Setelah publish:
   `python3 scripts/mark_gig_live.py --slug <slug> --url <URL>`.
5. Jangan menyentuh pengaturan akun, payout, identitas, atau metode pembayaran.
6. Jangan memasang token/kredensial di repo. Repo wajib tetap privat (ada data order).
7. Jangan mengunggah aset pihak lain tanpa lisensi.

## Perintah yang tersedia

```bash
python3 scripts/build_upload_kit.py      # buat ulang exports/upload/ (gambar + payload + runbook)
python3 scripts/build_publish_sheet.py   # perbarui docs/fiverr/PUBLISH-SHEET.md
python3 scripts/mark_gig_live.py --slug <slug> --url <URL>
python3 scripts/validate_gigs.py         # semua Gig harus OK
python3 scripts/check_products.py        # semua produk harus "siap"
python3 -m unittest discover -s tests    # 171 tes harus lulus
```

## Batas teknis yang sudah terbukti

Server resmi Fiverr MCP (`https://mcp.fiverr.com/mcp`) hanya punya 23 tool dan **tidak satu pun**
membuat, mengubah, atau menerbitkan Gig (`config/fiverr.json` → `no_gig_write_tools`). Unggah Gig
harus lewat dashboard Fiverr (manual atau otomasi browser dengan sesi pemilik).
