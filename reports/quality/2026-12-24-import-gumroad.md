# Laporan QA — Impor 15 produk Gumroad menjadi draft Gig

Tanggal: 2026-12-24. STATUS: **PASS** untuk tahap draft; **belum siap tayang** tanpa review pemilik.

## Uji yang dijalankan

| Pemeriksaan | Perintah | Hasil |
| --- | --- | --- |
| Validasi seluruh katalog | `python3 scripts/validate_gigs.py` | 17 Gig, semua **OK**, 0 FAIL, 0 WARN |
| Urutan harga | validator | basic < standard < premium di semua Gig |
| Rentang harga | validator | semua dalam 5-995 USD |
| Tag | validator | <= 5 tag, tiap tag <= 20 karakter |
| Deskripsi | validator | 900-1100 karakter (batas 120-1200) |
| Requirements & FAQ | validator | terisi semua |
| Gambar | validator + cek manual satu sampel | cover 1280x769 + thumb 550x370 ada |
| Listing | `build_listing.py --all` | `listing.md` + `listing.json` untuk 17 Gig |
| Tes repo | `python3 -m unittest discover -s tests` | 55 tes OK (termasuk 5 tes impor) |
| Sumber data | perbandingan jumlah | 15 produk tayang diimpor, 2 produk belum tayang dilewati |

## Yang tidak diuji (butuh pemilik)
- Kesesuaian setiap butir manfaat di deskripsi dengan isi paket asli produk (sampel belum dibuka satu per satu).
- Tampilan akhir di editor Gig Fiverr (pratinjau, thumbnail kecil, pemotongan judul).
- Kebijakan Fiverr terhadap penjualan alat siap pakai: perlu dibaca ulang sebelum tayang agar tidak melanggar aturan layanan.

## Risiko yang dicatat
1. Butir manfaat otomatis bisa terlalu teknis atau terlalu umum untuk pembeli Fiverr.
2. 15 Gig sekaligus berisiko "katalog kosong berisi" — strategi membatasi 3 Gig aktif lebih dulu.
3. Harga basic $25 untuk alat yang di Gumroad Rp29.000 bisa terasa mahal bagi pembeli Indonesia; segmen Fiverr berbeda (global), jadi ini keputusan positioning, bukan kesalahan hitung.
