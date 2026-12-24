# data-penjualan-feverr

Repo privat untuk menyiapkan dan memantau produk digital yang dijual di **Fiverr**.
Isinya: brief produk, paket listing siap tempel, gambar Gig, data inbox/order,
dan laporan.

## Status koneksi Fiverr

Server MCP resmi Fiverr: `https://mcp.fiverr.com/mcp` (transport HTTP).

- Koneksi anonim **sudah aktif**: 23-25 tool terbaca (cari freelancer, lihat profil,
  daftar Gig dan review seller).
- Tool yang butuh login (`list_conversations`, `list_orders`, `send_message`, dst.)
  menjawab `Authentication required` selama belum ada login Fiverr (OAuth).
- Login dilakukan pemilik akun lewat OpenHands: **Settings > MCP servers / Integrations >
  Fiverr > Connect**, di browser yang sudah login Fiverr. Setelah itu jalankan
  `python3 scripts/sync_fiverr.py`; inbox dan order akan ikut tersimpan.
- Server Fiverr MCP **tidak punya tool untuk membuat, mengubah, atau menerbitkan Gig**.
  Publikasi Gig tetap manual di dashboard Fiverr; repo ini yang menyiapkan semua
  materi (judul, deskripsi, tag, harga paket, requirements, FAQ, gambar).

## Struktur

```
config/fiverr.json          batas karakter/harga, daftar tool, status produk
templates/brief.md          formulir brief produk (diisi pemilik)
templates/gig.json          kerangka listing
products/index.json         daftar produk di repo
products/<slug>/brief.md    detail produk dari pemilik
products/<slug>/gig.json    listing final (sumber kebenaran)
products/<slug>/listing.md  teks siap tempel ke editor Gig (hasil build)
products/<slug>/listing.json ringkasan mesin: harga, jumlah karakter, hasil validasi
products/<slug>/assets/     cover 1280x769 + thumbnail 550x370
inbox/                      tempat menaruh brief baru sebelum diproses
data/inbox.json             percakapan Fiverr (perlu login)
data/orders.json            order sebagai pembeli (perlu login)
data/sync-status.json       status koneksi tiap kali sync
reports/summary.md          ringkasan katalog + koneksi + aksi berikutnya
examples/                   satu contoh lengkap sebagai referensi format
tests/                      tes unit (35 tes, tanpa jaringan keluar)
```

## Alur menambah produk

```bash
python3 scripts/new_product.py --slug generator-slip-gaji --title "Generator Slip Gaji Otomatis"
# isi products/generator-slip-gaji/brief.md, lalu lengkapi gig.json
python3 scripts/validate_gigs.py --slug generator-slip-gaji
python3 scripts/build_listing.py --slug generator-slip-gaji
python3 scripts/make_gig_image.py --slug generator-slip-gaji \
  --eyebrow 'ALAT EXCEL' --title 'Generator Slip Gaji Otomatis' \
  --bullet 'Hitung gaji dan potongan otomatis' --price 'Mulai $19'
python3 scripts/sync_fiverr.py
```

Brief bisa juga ditaruh dulu di `inbox/<nama>.md`, lalu
`python3 scripts/new_product.py --slug <slug> --title "<judul>" --brief inbox/<nama>.md`.

## Skrip

| Skrip | Fungsi |
| --- | --- |
| `scripts/fiverr_mcp.py` | Klien MCP stdlib: `doctor`, `tools`, `call <tool> '<json>'` |
| `scripts/sync_fiverr.py` | Tarik inbox/order lewat MCP, tulis `data/` + `reports/summary.md` |
| `scripts/new_product.py` | Buat kerangka `products/<slug>/` dan daftarkan di `index.json` |
| `scripts/validate_gigs.py` | Cek judul, deskripsi, tag, paket, harga, FAQ, requirements, gambar |
| `scripts/build_listing.py` | Hasilkan `listing.md` + `listing.json` |
| `scripts/make_gig_image.py` | Render cover 1280x769 dan thumbnail 550x370 via Chromium |

Contoh cepat memanggil Fiverr MCP:

```bash
python3 scripts/fiverr_mcp.py doctor
python3 scripts/fiverr_mcp.py call find_freelancers '{"query":"excel macro"}'
```

Token OAuth opsional: `--token` atau env `FIVERR_ACCESS_TOKEN`. Token tidak pernah
ditulis ke file atau laporan.

## Tes

```bash
python3 -m unittest discover -s tests -v
```

## Aturan data

- Repo ini privat karena `data/inbox.json` dan `data/orders.json` bisa memuat nama,
  username, dan isi percakapan pembeli. Jangan pernah membuat repo ini publik atau
  menyalin isinya ke tempat publik.
- `data/` dihasilkan skrip; jangan diedit manual.
- Jangan menyimpan token, cookie, atau kredensial di repo.
