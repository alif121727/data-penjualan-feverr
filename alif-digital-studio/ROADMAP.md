# ROADMAP — ALIF DIGITAL STUDIO

Basis: [`../reports/history/AUDIT-REPORT.md`](../reports/history/AUDIT-REPORT.md) (2026-12-24). Urutan tidak boleh dilompati: setiap fase hanya
dimulai setelah fase sebelumnya berstatus COMPLETE atau pemilik menerima status PARTIAL
dengan blocker yang jelas.

---

## Phase 0 — Audit · **COMPLETE**
Bukti: `../reports/history/AUDIT-REPORT.md`, `DESIGN-SYSTEM.md` (outline), `BRAND-GUIDELINES.md`, dokumen ini.

## Phase 1 — Design foundation · berikutnya
Keluaran:
- `design-system/tokens.css` (token dari DESIGN-SYSTEM.md §1-3)
- `design-system/base.css` (reset ringan, tipografi, fokus, tabel, formulir)
- `components/` — navigasi, data, input, overlay, konten (state lengkap)
- Halaman contoh `design-system/preview.html` yang menampilkan semua komponen

Kriteria selesai: preview komponen tampil benar di 360/768/1280px, kontras dan fokus teruji manual, tanpa dependensi eksternal.

## Phase 2 — Dashboard foundation
Keluaran:
- `dashboard/index.html` + `dashboard/app.js` + `dashboard/data.json`
- Sidebar, topbar, breadcrumb, metric card, tabel, chart (SVG), state kosong
- Sumber data: `products/` (snapshot katalog), `market-research/`, `portfolio/`, `services/`

Kriteria selesai: navigasi antar halaman berfungsi, semua angka punya sumber atau label "Belum ada data", tidak ada overflow horizontal, tanpa error konsol.

## Phase 3 — Modul manajemen inti
- Product management (status IDEA → ARCHIVED, riwayat, QA)
- Product factory (pipeline, blocker, bukti)
- Research center (peluang, bukti, skor)
- Client projects (status, milestone, deliverable)
- Service catalog (paket, harga rekomendasi, status Gig)
- Documentation center (kategori, versi, pencarian)

Kriteria selesai: masing-masing modul bisa membuat/mengubah catatan lokal (JSON) dan menampilkan hasilnya setelah reload.

## Phase 4 — Website publik
- Home, Katalog, Detail produk, Layanan, Portofolio, Tentang, Kontak
- Data katalog **dari sumber resmi** (lihat blocker §7 audit)

Blocker: daftar 13 produk + detail + harga belum tersedia di workspace ini.
Kriteria selesai: setiap halaman lolos uji responsif dan tidak memuat angka tanpa sumber.

## Phase 5 — Integrasi
- Katalog publik memakai snapshot yang dihasilkan pipeline (bukan salinan manual).
- Dashboard menampilkan status Gig dari repo Fiverr (baca `gigs/index.json` lewat ekspor JSON).
- Tidak boleh mensimulasikan integrasi yang belum ada; kalau belum ada, tampilkan "belum terhubung".

## Phase 6 — QA
- Uji fungsional tiap halaman, uji responsif 8 lebar, uji keyboard, cek kontras, cek konsol, cek performa (target < 200 KB per halaman tanpa gambar).
- Laporan: `reports/qa-<tanggal>.md` dengan tabel PASS/FAIL/BLOCKED/NOT TESTED.

## Phase 7 — Release preparation
- Release candidate di `releases/vX.Y.Z/`, tangkapan layar, dokumentasi, rollback plan.
- Publikasi/deploy **hanya setelah persetujuan pemilik**.

---

## Blocker aktif (butuh keputusan pemilik)
| # | Blocker | Menghambat |
| --- | --- | --- |
| 1 | Akses data katalog 13 produk (repo Gumroad atau ekspor JSON) | Phase 4, katalog publik |
| 2 | Repo GitHub tujuan untuk ALIF-DIGITAL-STUDIO | Phase 6-7 (rilis) |
| 3 | Konfirmasi stack: HTML/CSS/JS vanilla tanpa build (rekomendasi audit) | Phase 1 |
| 4 | Login Fiverr (OAuth) untuk data order | modul Client projects (data nyata) |

## Yang tidak dilakukan tanpa izin
Publikasi, deploy, push ke branch produksi, mengganti berkas produk live, mengubah
harga/akun, mengirim pesan eksternal, operasi pembayaran.
