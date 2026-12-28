# Checklist unggah — Perapi Nama File Massal — rename aman, ada undo

Slug: `perapi-nama-file-massal`

Centang satu per satu di dashboard Fiverr (Creating a new Gig):

- [ ] Buka Fiverr → Selling → Gigs → Create a new Gig.
- [ ] Judul: salin dari `3-copy.md` bagian 1 (47 karakter).
- [ ] Kategori: `Programming & Tech > Software Development`.
- [ ] Tag: salin bagian 3, tepat 5 tag.
- [ ] Deskripsi: salin bagian 4.
- [ ] Paket: isi Basic, Standard, Premium sesuai bagian 5 (harga, hari, revisi, fitur).
- [ ] Requirements: salin bagian 6.
- [ ] FAQ: salin bagian 7.
- [ ] Unggah `1-cover.png` sebagai gambar utama dan `2-thumb.png` bila diminta thumbnail.
- [ ] Pratinjau di layar ponsel: pastikan judul dan cover terbaca.
- [ ] Simpan sebagai draft, lalu minta persetujuan pemilik sebelum publish.
- [ ] Setelah publish: salin URL Gig dan jalankan
      `python3 scripts/mark_gig_live.py --slug perapi-nama-file-massal --url <URL Gig>`.

## Paket pengiriman order

Berkas di `4-delivery/` siap dilampirkan saat mengirim hasil order:

- `rapi-nama-file-1.0.0.zip`
- `SHA256SUMS.txt`
