# GIG-CATALOG

Diperbarui: 2026-12-24. Sumber kebenaran tetap `gigs/index.json` dan `gig.json` per Gig;
validator (`scripts/validate_gigs.py`) yang menentukan kelayakan.

Status: `draft` (disusun) → `ready` (lolos validasi, menunggu pemilik mempublikasikan) → `live` (tayang di Fiverr).

## Ringkasan

| Gig | Status | Basic | Standard | Premium | Bukti portofolio | Validasi |
| --- | --- | --- | --- | --- | --- | --- |
| `skrip-otomasi-laporan` | draft → siap `ready` | $25 | $45 | $85 | `portfolio/automation/laporan-excel` | OK |
| `generator-slip-gaji` | draft (contoh format, fiktif) | $19 | $39 | $69 | - | WARN (status/folder) |

## 1. skrip-otomasi-laporan

- **Judul:** Skrip Python Otomasi Laporan Excel dan CSV Anda (52/80 karakter).
- **Kategori:** Programming & Tech > Software Development > Scripts & Utilities.
- **Masalah pembeli:** rekap bulanan manual, lambat, rawan salah ketik.
- **Dasar harga:** riset `otomasi-excel-python` — 43 Gig, median $40, rentang $5-$200.
- **Pembeda:** keluaran XLSX + laporan HTML sekaligus, dokumentasi Bahasa Indonesia, jalan lokal tanpa dependensi.
- **Deliverable:** lihat `gigs/drafts/skrip-otomasi-laporan/listing.md`.
- **Gambar:** `assets/gig-cover-1280x769.png`, `assets/gig-thumb-550x370.png`.
- **QA:** `reports/quality/2026-12-24-qa-gig-skrip-otomasi-laporan.md`.
- **Menunggu:** persetujuan pemilik → publikasi manual di Fiverr → ubah status ke `live`.

## 2. generator-slip-gaji (referensi format saja)

Dipakai sebagai contoh struktur `gig.json` yang lengkap. Produk fiktif, tidak untuk dijual.
Kalau tidak diperlukan lagi, hapus folder `gigs/drafts/generator-slip-gaji`.

## Antrean berikutnya (belum dibuat)
| Urutan | Gig | Dasar | Syarat mulai |
| --- | --- | --- | --- |
| 1 | Dashboard data single-file (HTML) | skor 71.8, median $90 | portofolio demo + tes |
| 2 | Website company profile UMKM | skor 71.7, median $82.5 | template + 1 demo |

Aturan: Gig baru dibuat hanya setelah portofolio pendukungnya ada dan lolos tes.
