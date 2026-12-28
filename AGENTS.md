# AGENTS.md

Panduan agen untuk repo ini: bisnis jasa digital **ALIF DIGITAL STUDIO** di Fiverr.

## Konteks
- Repo privat `alif121727/data-penjualan-feverr`, branch `main`.
- Pemilik akun Fiverr: `alif121727`. Login/OAuth hanya boleh dilakukan pemilik.
- Bahasa materi: Indonesia. Harga listing: USD.
- Fiverr MCP (`https://mcp.fiverr.com/mcp`) hanya membaca. **Tidak ada tool untuk
  membuat/mengubah/menerbitkan Gig.** Publikasi dan semua komunikasi pembeli: manual.

## Urutan kerja setiap run
1. `python3 scripts/sync_fiverr.py` — tarik status koneksi + inbox/order. Kalau
   `Authentication required`, catat dan lanjut.
2. `python3 scripts/validate_gigs.py` — lihat kondisi katalog.
3. Pilih pekerjaan berurutan prioritas:
   a. brief baru di `inbox/*.md` → `scripts/new_product.py --slug ... --title ... --brief inbox/<file>.md`, lalu hapus brief setelah dipindahkan;
   b. Gig `draft` → lengkapi `gigs/drafts/<slug>/gig.json` dari `brief.md`;
   c. Gig yang `listing.md`/gambar belum ada atau usang → bangun ulang;
   d. riset pasar kedaluwarsa (>7 hari) → `scripts/market_research.py`;
   e. produk Gumroad baru tayang → `scripts/import_gumroad.py --source ../data-penjualan-gumroad/products` (hanya draft, jangan promosi tanpa persetujuan).
4. Untuk setiap Gig yang disentuh: `build_listing.py` → `make_gig_image.py` →
   `validate_gigs.py --slug <slug>` harus OK → `promote_gig.py --to ready`.
5. `python3 scripts/sync_fiverr.py` sekali lagi agar `reports/summary.md` mutakhir.
6. Commit + push hanya jika ada perubahan nyata:
   `git add -A && git -c user.name=openhands -c user.email=openhands@all-hands.dev commit -m "feat(gigs): <slug> (<harga basic> USD)" && git push origin main`
7. Ringkas hasil run: Gig baru, Gig jadi `ready`, kendala, keputusan yang menunggu pemilik.

## Aturan isi listing
- Judul ≤ 80 karakter. Deskripsi 120-1200 karakter (masalah, deliverable, cara kerja,
  batas cakupan, revisi). Maksimal 5 tag, tiap tag ≤ 20 karakter.
- Paket: `basic` wajib, maksimal 3, harga 5-995 USD dan naik basic → standard → premium.
- Wajib ada `requirements` dan `faq`. Sebut cakupan konkret (jumlah file/data, format hasil).
- Dilarang: klaim berlebihan, testimoni karangan, nama klien, data pribadi, tautan keluar
  Fiverr, ajakan transaksi di luar platform.

## Struktur & konvensi
- Gig tinggal di `gigs/{drafts,approved,published}/<slug>/`; status di `gig.json` harus
  cocok dengan foldernya (`draft`/`ready`/`live`).
- Portofolio tinggal di `portfolio/{websites,dashboards,ui-ux,automation,games}/`;
  setiap portofolio wajib punya README, cara menjalankan, dan tes.
- Hasil riset: `research/opportunities/raw/YYYY-MM-DD-<topik>.json` + ringkasan + skor.
- Laporan QA: `reports/quality/YYYY-MM-DD-qa-<slug>.md`.
- `services/<slug>.json` = catatan penawaran (harga Gumroad asli + paket Fiverr); jangan mengubah harga Gumroad.
- Data hasil sync tidak boleh diedit manual.

## Larangan
- Jangan menerbitkan Gig, mengirim pesan, menerima delivery, request revision, atau
  checkout di Fiverr tanpa instruksi eksplisit pemilik.
- Jangan menulis token/kredensial ke file, commit, atau output.
- Jangan membuat repo publik atau menyalin data pembeli ke luar repo.
- Jangan menambah dependensi pihak ketiga pada skrip repo (stdlib + Chromium saja).
- Jangan mengubah Gig `live` atau produk di kanal lain (Gumroad, dll.) dari repo ini.

## Definisi selesai untuk satu Gig
`brief.md` lengkap → `gig.json` lolos validator (OK) → `listing.md`/`listing.json`
dibangun ulang → cover + thumb ada → status `ready` → tercatat di `GIG-CATALOG.md`
dan `reports/summary.md`.

## Mengunggah Gig (agen pengunggah)

Fiverr MCP tidak punya tool tulis Gig. Langkah unggah ada di `docs/fiverr/UPLOAD-INSTRUCTIONS.md`,
data siap pakai di `exports/upload/` (dibuat ulang dengan `python3 scripts/build_upload_kit.py`).
Setelah publish, wajib `python3 scripts/mark_gig_live.py --slug <slug> --url <URL>`.
