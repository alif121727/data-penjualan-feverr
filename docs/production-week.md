# Produksi 1 minggu — 25 s/d 31 Desember 2026

Jadwal kerja tujuh hari tanpa jeda dengan dua hasil wajib:

1. seluruh 13 Gig `draft` menjadi `ready`;
2. **7 produk yang benar-benar jalan** — kode + tes lulus + README + contoh data + ZIP siap kirim,
   sehingga pembeli bisa langsung memakainya.
Masa berlaku: **kerja 25-31 Des 2026**, lalu **penutupan 1-2 Jan 2027** (tenggat = 2 hari setelah
minggu kerja). Setelah 2027-01-02 skrip menolak jalan (`exit 3`) dan automation berhenti.
Sumber kebenaran jadwal: [`config/production-schedule.json`](../config/production-schedule.json)
(kunci `window.start`, `window.end`, `window.deadline`).
Laporan harian ditulis ke `reports/production/<tanggal>.md`.

## Jadwal

| Tanggal | Tema | Gig | Produk (alat yang dikirim) |
| --- | --- | --- | --- |
| 2026-12-25 | Data cleaning | `pembersih-data-csv`, `perapi-nama-file-massal` | `pembersih-csv`, `rapi-nama-file` |
| 2026-12-26 | Rapikan berkas | `pemeriksa-duplikat-file`, `pengarsip-otomatis-folder` | `pemeriksa-duplikat` |
| 2026-12-27 | Cadangan & tautan | `pembuat-backup-zip-terjadwal`, `pemeriksa-tautan-massal` | `pengarsip-folder` |
| 2026-12-28 | Gambar & dokumen | `pengoptimal-gambar-massal`, `generator-invoice-kwitansi-offline` | `backup-zip` |
| 2026-12-29 | Payroll & harga | `generator-slip-gaji`, `kalkulator-hpp-harga-jual` | `pemeriksa-tautan` |
| 2026-12-30 | Spreadsheet & kas | `audit-kesehatan-spreadsheet`, `pencatat-kas-usaha` | `kalkulator-hpp` |
| 2026-12-31 | Absensi + penutupan minggu | `rekap-absensi-jam-kerja` | cadangan (produk ke-8 bila waktu cukup) |

Semua tanggal berjalan 00:00 Asia/Jakarta. Hari terakhir hanya satu Gig karena sisa waktu dipakai
untuk ringkasan minggu, pemeriksaan katalog akhir, dan usulan Gig baru untuk minggu berikutnya.

## Syarat "siap" untuk setiap Gig

Gig baru dipromosikan `draft` → `ready` kalau **semua** ini terpenuhi:

1. `brief.md` ada, tanpa placeholder `<...>`, dan memuat pembeli, masalah, deliverable, harga, batas.
2. `requirements` dan `faq` bukan set generik hasil impor yang dipakai banyak Gig sekaligus.
3. Laporan QA `reports/quality/<tanggal>-qa-<slug>.md` menyatakan PASS.
4. `validate_gigs.py --slug <slug>` tidak menemukan FAIL.

Gig yang gagal salah satu syarat **tidak** dipindahkan; alasannya dicatat di laporan harian.

## Syarat produk "dapat dipakai pembeli"

`scripts/check_products.py` memeriksa setiap folder `products/<slug>/`:

- ada `README.md` yang memuat contoh perintah dan bagian **Batas**;
- ada berkas alat (`*.py`), contoh data di `samples/`, dan tes di `tests/`;
- minimal **8 tes** dan semuanya lulus.

Lalu `scripts/build_product_package.py --slug <slug>` membungkus ZIP berisi alat, README, samples,
tests, `LISENSI.txt`, dan `CARA-PAKAI.txt` ke `dist/<slug>-<versi>.zip` + `dist/SHA256SUMS`.
Produk yang tesnya gagal tidak dibungkus. Bukti akhir: ZIP diekstrak ke folder kosong, tesnya
dijalankan ulang, dan alatnya dipakai pada contoh data.

## Mode penutupan dan tenggat

| Tanggal | Perilaku `production_run.py` |
| --- | --- |
| sebelum 2026-12-25 | ditolak (`di luar masa berlaku`) |
| 25-31 Des 2026 | kerja penuh: Gig + produk hari itu |
| 1-2 Jan 2027 | penutupan: tanpa promosi Gig, tanpa produk baru, hanya verifikasi + laporan |
| setelah 2027-01-02 | ditolak dengan `exit 3`; automation dimatikan |

## Perintah

```bash
python3 scripts/production_run.py --list                    # cetak jadwal
python3 scripts/production_run.py --check-schedule           # periksa bentuk jadwal
python3 scripts/production_run.py --date 2026-12-26          # jalankan satu hari
python3 scripts/production_run.py --date 2026-12-26 --dry-run # lihat rencana tanpa mengubah

python3 scripts/check_products.py                              # gate semua produk
python3 scripts/build_product_package.py --all                 # ZIP semua produk
python3 scripts/build_product_package.py --slug pembersih-csv   # ZIP satu produk
```

Skrip idempoten: menjalankan ulang hari yang sama tidak mengubah apa pun dan menandai Gig yang sudah
`ready` sebagai `sudah`.

## Otomatisasi

`.github/workflows/production-daily.yml` berjalan `0 17 * * *` (= 00:00 Asia/Jakarta) selama jadwal
aktif, menjalankan target hari itu, gate katalog, lalu commit laporan.

**Batasan yang jujur:** di repo ini runner GitHub Actions belum pernah mulai (`steps: []`), jadi
jadwal belum berjalan otomatis. Sampai setelan Actions diperbaiki pemilik, jalankan perintah di atas
secara manual setiap hari — atau lewat cron di mesin sendiri:

```
0 0 * * * cd /path/data-penjualan-feverr && python3 scripts/production_run.py
```

## Batas kerja

- Publikasi ke Fiverr tetap manual oleh pemilik; agen tidak menekan tombol terbit.
- Harga Gig tidak diubah; penyesuaian harga hanya lewat usulan tertulis.
- Gig `live` tidak disentuh.
- Setiap hari berakhir dengan commit + push sehingga riwayat kerja bisa diperiksa.

## Hasil yang diharapkan setelah 7 hari

- 17 Gig berstatus `ready` (4 sudah ada + 13 baru), semuanya dengan brief, requirements/FAQ
  spesifik, QA PASS, listing dibangun ulang, cover + thumb.
- **7 produk jalan** di `products/`, masing-masing ≥8 tes lulus, plus 7 ZIP di `dist/` beserta
  `SHA256SUMS` yang bisa langsung dilampirkan saat mengirim order.
- 7 laporan harian + 1 ringkasan minggu.
- Daftar blocker nyata (kalau ada) beserta siapa yang harus bertindak.

## Progres

| Tanggal | Gig ready | Produk | Tes produk | ZIP |
| --- | --- | --- | --- | --- |
| 2026-12-25 | 2/2 | `pembersih-csv`, `rapi-nama-file` | 16 + 12 lulus | 2 ZIP + `SHA256SUMS` |
| 2026-12-30 | 2/2 | `kalkulator-hpp` | 28 lulus | 1 ZIP + `SHA256SUMS` |
| 2026-12-31 | 1/1 | — (tidak dijadwalkan) | — | — |

Slot 26–29 Desember tidak menghasilkan laporan produksi: cron berjalan tetapi di-skip karena kuota
sandbox harian. Rincian target vs hasil ada di
[`reports/production/ringkasan-minggu-20261225-20261231.md`](../reports/production/ringkasan-minggu-20261225-20261231.md).
Usulan Gig minggu berikutnya: [`docs/briefs/usulan-gig-2027-01-04.md`](briefs/usulan-gig-2027-01-04.md).

Produk hari 1 sudah diverifikasi dengan cara yang sama seperti pembeli akan memakainya: ZIP
diekstrak ke folder kosong, tes dijalankan ulang (`Ran 16 tests ... OK`, `Ran 12 tests ... OK`),
lalu alat dipakai pada contoh data.
