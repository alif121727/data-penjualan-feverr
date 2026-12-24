# AGENTS.md

Panduan untuk agen yang menjalankan otomatisasi **Fiverr Product Factory** di repo ini.

## Konteks

- Repo privat `alif121727/data-penjualan-feverr`. Pemilik: `alif121727`.
- Bahasa materi produk: Indonesia. Mata uang listing: USD (Fiverr).
- Kanal penjualan: Fiverr (Gig). Server MCP: `https://mcp.fiverr.com/mcp`.
- Batas teknis: MCP Fiverr **tidak bisa membuat atau menerbitkan Gig**. Agen hanya
  menyiapkan materi; publikasi manual oleh pemilik di dashboard Fiverr.

## Urutan kerja setiap run

1. `python3 scripts/sync_fiverr.py` — tarik status koneksi, inbox, dan order.
   Jika `Authentication required`, catat di ringkasan dan lanjut; jangan berhenti.
2. `python3 scripts/validate_gigs.py` — lihat kondisi katalog saat ini.
3. Cari pekerjaan baru, urut prioritas:
   a. File brief di `inbox/*.md` yang belum punya folder produk → jalankan
      `scripts/new_product.py --slug ... --title ... --brief ...`.
   b. Produk berstatus `draft` → lengkapi `gig.json` dari `brief.md`.
   c. Produk berstatus `ready` tapi `listing.md`/`listing.json`/gambar belum ada atau
      sudah usang → bangun ulang.
4. Untuk setiap produk yang disentuh: `python3 scripts/validate_gigs.py --slug <slug>`
   harus `OK` sebelum status dinaikkan ke `ready`.
5. `python3 scripts/build_listing.py --slug <slug>` lalu, bila belum ada, render gambar:
   `python3 scripts/make_gig_image.py --slug <slug> --eyebrow '<kategori>' --title '<judul pendek>' --bullet '...' --price 'Mulai $<basic>'`
6. `python3 scripts/sync_fiverr.py` sekali lagi supaya `reports/summary.md` memuat
   katalog terbaru.
7. Commit dan push ke `main` hanya kalau ada perubahan nyata. Format pesan:
   `feat(products): <slug> (<harga basic> USD)` atau `chore(report): sync <tanggal>`.
   Sertakan `data/`, `reports/`, `products/`, `inbox/`, `.openhands/memory/` yang berubah.
8. Laporkan hasil di akhir: produk baru, produk yang jadi `ready`, dan hal yang
   menghalangi (mis. login Fiverr belum aktif).

## Aturan isi listing

- Judul ≤ 80 karakter, jelas menyebut hasil yang didapat pembeli.
- Deskripsi 120-1200 karakter: masalah pembeli, isi paket, cara kerja, apa yang bukan
  termasuk, jaminan revisi. Tanpa klaim berlebihan ("terbaik", "nomor 1", "pasti untung").
- Tag maksimal 5, tiap tag ≤ 20 karakter, huruf kecil, tanpa duplikat, istilah yang
  benar-benar dicari pembeli.
- Paket: `basic` wajib, maksimal 3 paket, harga 5-995 USD dan naik dari basic ke premium.
- Setiap paket menyebut cakupan konkret (jumlah file, batas data, format hasil).
- Requirements: pertanyaan yang wajib dijawab pembeli sebelum mulai kerja.
- FAQ: jawab keberatan umum (kompatibilitas, privasi data, revisi, format file).
- Jangan menulis nama klien, data pribadi, harga promo, tautan luar Fiverr, atau ajakan
  transaksi di luar Fiverr (melanggar aturan platform).

## Larangan

- Jangan mengubah atau menghapus entri `data/*.json` secara manual.
- Jangan menulis token, cookie, atau kredensial ke file, commit, atau output.
- Jangan mengirim pesan, menerima delivery, atau melakukan checkout di Fiverr tanpa
  instruksi eksplisit pemilik.
- Jangan menaikkan status ke `live`; status itu hanya diubah pemilik setelah Gig tayang.
- Jangan membuat repo menjadi publik atau menyalin data pembeli ke luar repo ini.
- Jangan menambah dependensi pihak ketiga; skrip hanya memakai stdlib Python dan Chromium
  yang sudah ada di image.

## Definisi selesai

Sebuah produk dianggap selesai disiapkan ketika:

- `products/<slug>/brief.md` lengkap (tidak ada penanda `<...>`),
- `gig.json` lolos `validate_gigs.py` dengan hasil `OK`,
- `listing.md` dan `listing.json` sudah dibangun ulang dari `gig.json` terbaru,
- cover `assets/gig-cover-1280x769.png` dan `assets/gig-thumb-550x370.png` ada,
- status `ready`, dan
- `reports/summary.md` mencantumkan produk tersebut di daftar "Publikasikan manual".
