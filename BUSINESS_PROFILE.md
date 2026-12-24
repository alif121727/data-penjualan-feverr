# Business Profile — ALIF DIGITAL STUDIO (Fiverr)

Status: v1, 2026-12-24. Semua angka di sini berasal dari riset atau pernyataan pemilik;
tidak ada statistik karangan.

## Identitas
- Nama dagang: **ALIF DIGITAL STUDIO**
- Tagline: `ALAT KERJA DIGITAL · INDONESIA`
- Kanal jual utama: Fiverr (Gig), kategori Programming & Tech serta Business.
- Pemilik akun Fiverr: `alif121727` (login/OAuth hanya dilakukan pemilik).
- Repo kerja: `alif121727/data-penjualan-feverr` (privat).

## Identitas visual
Palet resmi (dipakai juga oleh `scripts/make_gig_image.py`):

| Peran | Warna | Hex |
| --- | --- | --- |
| Primer | Forest Green | `#0F3D33` |
| Latar editorial | Warm Cream | `#F5F0E6` |
| Aksen | Amber Gold | `#F2C94C` |
| Teks di latar gelap | Warm White | `#FCFBF8` |
| Teks sekunder | Muted Green | `#82968D` |
| Gold lembut | Soft Gold | `#D9B75B` |
| Deep forest | Deep Forest | `#092C25` |

Aturan: minimalis, tanpa gradien berlebihan, tanpa efek kaca, aksen emas hanya untuk detail.

## Layanan yang dijual
Prioritas berdasarkan riset pasar (lihat `research/opportunities/2026-12-24-scoring.md`):

1. **Otomasi laporan Excel/CSV dengan Python** — skor 78.0 (layak dikembangkan, prioritas 1).
2. **Dashboard admin / panel data berbasis web** — skor 71.8.
3. **Website company profile UMKM** — skor 71.7.

Yang belum dijual: desain UI/UX (62.0, perlu riset tambahan) dan game Godot
(57.3, risiko tinggi, turunkan prioritas).

## Kapabilitas yang terbukti di repo ini
- Penulis XLSX tanpa dependensi (`portfolio/automation/laporan-excel/laporan.py`) dengan 15 tes.
- Laporan HTML + grafik SVG (tanpa pustaka JS).
- Render gambar Gig 1280x769 dan 550x370 lewat Chromium headless.
- Pipeline listing: brief → `gig.json` → validasi → `listing.md` → gambar → status.

## Batasan yang diakui
- Fiverr MCP resmi hanya bisa membaca (lihat `docs/integrations/fiverr.md`); publikasi Gig manual.
- Riset pasar memakai data publik Fiverr lewat MCP, bukan scraping `www.fiverr.com` (403 dari sandbox).
- Belum ada data penjualan/order karena login Fiverr belum aktif.

## Kanal dan kepatuhan
- Semua transaksi terjadi di dalam Fiverr. Tidak ada ajakan transaksi di luar platform.
- Larangan: klaim berlebihan, testimoni karangan, data pribadi pembeli, merek pihak ketiga.
