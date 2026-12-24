# ALIF DIGITAL STUDIO — Workspace

`ALAT KERJA DIGITAL · INDONESIA`

Workspace untuk membangun ekosistem digital ALIF DIGITAL STUDIO: dashboard operasional
internal, website publik, katalog produk, layanan, portofolio, dan dokumentasi — dengan
satu identitas visual (Neo-Minimal Luxury × Futuristic SaaS).

## Status saat ini — Phase 0 selesai

| Dokumen | Isi |
| --- | --- |
| `../reports/history/AUDIT-REPORT.md` | Audit lingkungan, katalog, aset, dan batasan teknis |
| `BRAND-GUIDELINES.md` | Nama, palet, tipografi, nada tulisan, larangan visual |
| `DESIGN-SYSTEM.md` | Outline design system + nilai token yang sudah ditetapkan |
| `ROADMAP.md` | Phase 0-7, kriteria selesai, dan blocker aktif |

## Isi folder

```
public-website/     halaman publik (belum dibuat)
dashboard/          dashboard internal (belum dibuat)
components/         komponen UI (belum dibuat)
design-system/      token & CSS dasar (belum dibuat)
products/           snapshot katalog produk
services/           katalog layanan & paket
product-factory/    pipeline produksi produk
market-research/    peluang, kompetitor, bukti, skor
client-projects/    proyek klien
portfolio/          bukti kerja nyata
documentation/      dokumentasi & SOP
analytics/          metrik (hanya data yang tersedia)
tests/              uji fungsional & responsif
reports/            laporan QA & rilis
assets/             gambar, ikon, font
releases/           kandidat rilis
```

Folder dibuat kosong pada Phase 0 karena audit melarang penulisan kode sebelum
fondasi desain disetujui.

## Aturan keras

1. Tidak ada dashboard palsu: angka tanpa sumber ditampilkan sebagai "Belum ada data".
2. Data contoh wajib berlabel `DEMO`.
3. Tidak ada scroll horizontal di lebar 360-1920px.
4. Tanpa dependensi eksternal kecuali disetujui (audit merekomendasikan HTML/CSS/JS vanilla).
5. Produk live, harga, akun, dan pengaturan kanal penjualan tidak diubah dari sini.
6. Publikasi/deploy menunggu persetujuan pemilik.

## Langkah berikutnya
Phase 1 — design foundation (`design-system/`, `components/`, `preview.html`).
Lihat `ROADMAP.md` untuk kriteria selesai dan [`../reports/history/AUDIT-REPORT.md`](../reports/history/AUDIT-REPORT.md) §7 untuk blocker data.
