# inbox/

Taruh brief produk baru di sini sebagai file `.md`, satu file per produk.
Isinya boleh mengikuti `templates/brief.md` atau ditulis bebas.

Setelah file ada, otomatisasi akan:

1. `scripts/new_product.py --slug <slug> --title "<judul>" --brief inbox/<file>.md`
2. Merapikan brief menjadi `products/<slug>/gig.json` (judul, deskripsi, tag, paket,
   requirements, FAQ), lalu validasi dan bangun `listing.md`.
3. Menghapus file di `inbox/` yang sudah dipindahkan ke produknya, supaya tidak
   diproses dua kali.

File di folder ini bukan listing final; jangan taruh data pribadi pembeli di sini.
