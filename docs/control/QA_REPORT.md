# 09 — QA Report (ringkasan)

Tanggal: 2026-12-27.

## Produk

| Produk | Tes | Gate `check_products.py` | ZIP | Catatan |
| --- | --- | --- | --- | --- |
| `pembersih-csv` | 16 lulus | siap | ada | diuji juga dari hasil ekstrak ZIP |
| `konverter-subtitle` | 29 lulus | siap | ada | diuji juga dari hasil ekstrak ZIP |
| `rapi-nama-file` | 12 lulus | siap | ada | idem |

## Gig

- `python3 scripts/validate_gigs.py` → semua Gig `OK`, tidak ada FAIL.
- Laporan QA per Gig: `reports/quality/*-qa-*.md` (10 Gig berstatus PASS, termasuk 4 Gig tema baru).

## Repo

- `python3 -m unittest discover -s tests` → 99 tes lulus.

## Kepatuhan (compliance QA)

| Butir | Status | Bukti / catatan |
| --- | --- | --- |
| Tidak ada klaim telah mengunggah Gig | PASS | semua Gig berstatus `ready`, bukan `PUBLISHED` |
| Tidak ada testimoni, logo pelanggan, atau angka penjualan palsu | PASS | cover dan deskripsi tidak memuatnya |
| Kategori Gig memakai nama resmi Fiverr | PASS sebagian | terverifikasi: Social Media Design, Video Editing, Audio Editing, Data Processing & Management. **Belum terverifikasi**: `Programming & Tech > Scripts & Utilities` pada 6 Gig lama |
| Tidak ada token atau data pribadi di repo | PASS | `scripts/check_no_secrets.py` |
| Kebijakan Fiverr (TOS) | UNVERIFIED | halaman TOS hanya terbaca bagian navigasi kategori; aturan rinci belum diperiksa baris per baris |
| Hak cipta aset | PASS | semua aset dibuat sendiri, lihat `LICENSE_REGISTER.md` |

## Yang belum diuji

- Pratinjau Gig di dashboard Fiverr (butuh akun pemilik).
- Tanggapan pembeli nyata dan alur revisi order.
- Video promosi Gig: belum ada.
