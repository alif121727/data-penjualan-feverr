# MARKET-RESEARCH-REPORT — PHASE 2 (ringkas)

Tanggal: 2026-12-24. STATUS: **COMPLETE**.

Laporan panjang: `reports/market-research/2026-12-24-market-research.md`.
Data mentah: `research/opportunities/raw/2026-12-24-*.json` (6 topik, 5 seller/topik).
Skor: `research/opportunities/2026-12-24-scoring.md` (input: `2026-12-24-scores.json`).

## Angka kunci
| Topik | Median harga awal | Median review | Rating rata-rata |
| --- | --- | --- | --- |
| otomasi-excel-python | $40 | 154 | 4.86 |
| website-umkm | $82.5 | 62 | 4.94 |
| dashboard-admin | $90 | 28 | 4.88 |
| bug-fixing-web | $75 | 62 | 4.86 |
| ui-ux-landing-page | $75 | 160 | 4.88 |
| game-godot | $30 | - | 4.86 |

## Tiga bidang terpilih
1. Otomasi laporan Excel/CSV (skor 78.0).
2. Dashboard admin / panel data (71.8).
3. Website company profile UMKM (71.7).

## Metode dan kejujuran data
- Sumber: Fiverr MCP resmi (pencarian seller + overview publik). Tanpa scraping.
- Yang tersedia sebagai fakta: harga awal Gig, kategori, rating, jumlah review.
- Yang **tidak** tersedia (jangan dikarang): impression, klik, conversion, penjualan.
- Batas sampel: 5 seller per topik, dipilih oleh algoritma pencarian Fiverr untuk brief yang saya tulis.

## Tindak lanjut
- Ulangi riset tiap minggu dengan `python3 scripts/market_research.py`.
- Tambah topik baru (mis. "excel dashboard automation") setelah ada data order nyata.
