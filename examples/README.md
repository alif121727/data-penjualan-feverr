# Contoh paket produk

`generator-slip-gaji/` adalah contoh lengkap supaya format `gig.json` dan hasil
`listing.md` mudah ditiru. Produk ini fiktif dan tidak dijual.

Alur pemakaian:

1. Produk asli: `python3 scripts/new_product.py --slug <slug> --title "<judul>"`.
2. Isi `products/<slug>/brief.md`, lalu lengkapi `products/<slug>/gig.json`.
3. `python3 scripts/validate_gigs.py --slug <slug>` sampai validasinya `OK`.
4. `python3 scripts/build_listing.py --slug <slug>` untuk `listing.md` + `listing.json`.
5. `python3 scripts/make_gig_image.py --slug <slug> --title "<judul>" ...` untuk gambar Gig.

Folder ini hanya referensi; validator dan laporan otomatis membaca `products/`.
