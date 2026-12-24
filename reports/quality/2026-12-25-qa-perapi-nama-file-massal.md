# Laporan QA — Gig `perapi-nama-file-massal`

Tanggal: 2026-12-25. STATUS: **PASS** (siap direview pemilik, belum dipublikasikan).

## Yang diuji dan hasilnya

| Pemeriksaan | Perintah | Hasil |
| --- | --- | --- |
| Validasi listing | `python3 scripts/validate_gigs.py --slug perapi-nama-file-massal` | PASS — 0 FAIL |
| Panjang judul | validator | PASS — di dalam batas 10-80 karakter |
| Panjang deskripsi | validator | PASS — di dalam 120-1200 karakter |
| Tag | validator | PASS — 5 tag, semua ≤ 20 karakter |
| Harga paket | validator | PASS — 25 < 40 < 70 USD |
| Waktu pengiriman & revisi | validator | PASS — 3/4/6 hari, 1/2/4 revisi |
| Requirements | `brief.md` + `gig.json` | PASS — 4 pertanyaan spesifik (OS/Python, contoh nama, aturan penomoran, cadangan) |
| FAQ | `gig.json` | PASS — 4 pasangan tanya-jawab spesifik produk |
| Brief | `brief.md` | PASS — tanpa placeholder, memuat batas "hanya nama file, bukan isi" |
| `listing.md` dibangun ulang | `python3 scripts/build_listing.py --slug perapi-nama-file-massal` | PASS — 3.482 karakter, validasi OK |
| Cover & thumbnail | pemeriksaan berkas | PASS — `assets/gig-cover-1280x769.png`, `assets/gig-thumb-550x370.png` |
| Tes repo | `python3 -m unittest discover -s tests` | PASS |

## Perubahan pada hari ini

- `brief.md` baru: pembeli sasaran (administrasi, arsip, fotografer), masalah rename manual,
  isi paket, harga, requirements, batas cakupan, risiko.
- `requirements` diganti dari set generik (termasuk pertanyaan "versi Excel" yang tidak relevan
  untuk alat rename) menjadi 4 pertanyaan khusus.
- `faq` diganti dari set generik menjadi 4 pertanyaan khusus (risiko nama rusak, subfolder,
  isi file, daftar nama dari Excel).

## Belum diuji (butuh akun Fiverr)
- Pratinjau tampilan Gig di dashboard Fiverr — manual oleh pemilik.
- Penerimaan order dan pengiriman hasil — butuh login dan keputusan pemilik.

## Catatan risiko
- Perubahan nama file sulit dibalik: brief dan FAQ mewajibkan pratinjau dan menawarkan cadangan
  nama lama sebelum eksekusi.
- Paket Premium menjanjikan pemetaan dari Excel; ini harus dikerjakan manual per order, bukan
  fitur otomatis penuh.
