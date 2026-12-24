# FEATURE_INVENTORY — fitur yang ada dan buktinya

| Fitur | Berkas | Bukti |
| --- | --- | --- |
| Scaffold Gig dari brief | `scripts/new_product.py`, `templates/` | 17 Gig terbentuk |
| Validasi katalog Gig | `scripts/validate_gigs.py`, `config/fiverr.json` | 17 Gig OK, 0 FAIL |
| Penyusun listing | `scripts/build_listing.py` | `listing.md` + `listing.json` per Gig |
| Gambar Gig | `scripts/make_gig_image.py` | 21 pasang cover 1280x769 + thumb 550x370 |
| Promosi status Gig | `scripts/promote_gig.py`, `scripts/gig_paths.py` | 4 Gig `ready` |
| Konversi Gumroad → Gig | `scripts/import_gumroad.py`, `config/gumroad-import.json` | 15 draft Gig |
| Riset pasar Fiverr | `scripts/market_research.py`, `scripts/score_opportunities.py` | `research/opportunities/` |
| Klien Fiverr MCP | `scripts/fiverr_mcp.py` | Fiverr-MCP 1.0.0, 23 tool |
| Sinkronisasi Fiverr | `scripts/sync_fiverr.py` | `data/sync-status.json` (belum berisi data nyata) |
| Konsistensi dokumen | `scripts/check_docs.py` | blok otomatis `GIG-SUMMARY`/`GIG-TABLE` |
| Pindai rahasia | `scripts/check_secrets.py` | 0 temuan |
| Jembatan ChatGPT | `scripts/collab.py` | `Q-*` → `R-*` dengan validasi |
| Portofolio | `portfolio/automation/laporan-excel/` | 13 tes lulus |
| Design system studio | `alif-digital-studio/design-system/`, `components/ui.css` | 2 halaman pratinjau + 4 screenshot |
