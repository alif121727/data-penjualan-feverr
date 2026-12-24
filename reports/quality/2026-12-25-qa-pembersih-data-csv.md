# Laporan QA — Gig `pembersih-data-csv`

Tanggal: 2026-12-25. STATUS: **PASS** (siap direview pemilik, belum dipublikasikan).

## Yang diuji dan hasilnya

| Pemeriksaan | Perintah | Hasil |
| --- | --- | --- |
| Validasi listing | `python3 scripts/validate_gigs.py --slug pembersih-data-csv` | PASS — 0 FAIL |
| Panjang judul | validator | PASS — di dalam batas 10-80 karakter |
| Panjang deskripsi | validator | PASS — di dalam 120-1200 karakter |
| Tag | validator | PASS — 5 tag, semua ≤ 20 karakter |
| Harga paket | validator | PASS — 25 < 45 < 80 USD |
| Waktu pengiriman & revisi | validator | PASS — 3/4/6 hari, 1/2/4 revisi |
| Requirements | `brief.md` + `gig.json` | PASS — 4 pertanyaan spesifik produk (OS/Python, contoh CSV, kolom, format keluaran) |
| FAQ | `gig.json` | PASS — 4 pasangan tanya-jawab spesifik produk |
| Brief | `brief.md` | PASS — tanpa placeholder, memuat pembeli, masalah, deliverable, batas, risiko |
| `listing.md` dibangun ulang | `python3 scripts/build_listing.py --slug pembersih-data-csv` | PASS — 3.593 karakter, validasi OK |
| Cover & thumbnail | pemeriksaan berkas | PASS — `assets/gig-cover-1280x769.png`, `assets/gig-thumb-550x370.png` |
| Tes repo | `python3 -m unittest discover -s tests` | PASS |

## Perubahan pada hari ini

- `brief.md` baru: pembeli sasaran, masalah, isi paket, keunggulan, harga, requirements, batas, risiko.
- `requirements` diganti dari set generik hasil impor (3 pertanyaan yang sama untuk 15 Gig) menjadi
  4 pertanyaan khusus pembersih CSV.
- `faq` diganti dari set generik menjadi 4 pertanyaan khusus (file tertimpa, unggahan server, XLSX).

## Belum diuji (butuh akun Fiverr)
- Pratinjau tampilan Gig di dashboard Fiverr — manual oleh pemilik.
- Penerimaan order dan pengiriman hasil — butuh login dan keputusan pemilik.

## Catatan risiko
- Klaim "tidak menimpa masukan" bergantung pada perilaku bawaan alat; panduan menegaskan pratinjau
  wajib dijalankan dulu.
- Fokus paket ini CSV; permintaan XLSX dicatat sebagai penyesuaian agar tidak jadi janji yang tidak
  ditepati di paket Basic.
