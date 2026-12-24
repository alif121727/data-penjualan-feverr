# Produksi 1 minggu — 25 s/d 31 Desember 2026

Jadwal kerja tujuh hari tanpa jeda untuk menutup seluruh 13 Gig `draft` menjadi `ready`.
Sumber kebenaran jadwal: [`config/production-schedule.json`](../config/production-schedule.json).
Laporan harian ditulis ke `reports/production/<tanggal>.md`.

## Jadwal

| Tanggal | Tema | Gig |
| --- | --- | --- |
| 2026-12-25 | Data cleaning | `pembersih-data-csv`, `perapi-nama-file-massal` |
| 2026-12-26 | Rapikan berkas | `pemeriksa-duplikat-file`, `pengarsip-otomatis-folder` |
| 2026-12-27 | Cadangan & tautan | `pembuat-backup-zip-terjadwal`, `pemeriksa-tautan-massal` |
| 2026-12-28 | Gambar & dokumen | `pengoptimal-gambar-massal`, `generator-invoice-kwitansi-offline` |
| 2026-12-29 | Payroll & harga | `generator-slip-gaji`, `kalkulator-hpp-harga-jual` |
| 2026-12-30 | Spreadsheet & kas | `audit-kesehatan-spreadsheet`, `pencatat-kas-usaha` |
| 2026-12-31 | Absensi + penutupan minggu | `rekap-absensi-jam-kerja` |

Semua tanggal berjalan 00:00 Asia/Jakarta. Hari terakhir hanya satu Gig karena sisa waktu dipakai
untuk ringkasan minggu, pemeriksaan katalog akhir, dan usulan Gig baru untuk minggu berikutnya.

## Syarat "siap" untuk setiap Gig

Gig baru dipromosikan `draft` → `ready` kalau **semua** ini terpenuhi:

1. `brief.md` ada, tanpa placeholder `<...>`, dan memuat pembeli, masalah, deliverable, harga, batas.
2. `requirements` dan `faq` bukan set generik hasil impor yang dipakai banyak Gig sekaligus.
3. Laporan QA `reports/quality/<tanggal>-qa-<slug>.md` menyatakan PASS.
4. `validate_gigs.py --slug <slug>` tidak menemukan FAIL.

Gig yang gagal salah satu syarat **tidak** dipindahkan; alasannya dicatat di laporan harian.

## Perintah

```bash
python3 scripts/production_run.py --list                    # cetak jadwal
python3 scripts/production_run.py --check-schedule           # periksa bentuk jadwal
python3 scripts/production_run.py --date 2026-12-26          # jalankan satu hari
python3 scripts/production_run.py --date 2026-12-26 --dry-run # lihat rencana tanpa mengubah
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
- 7 laporan harian + 1 ringkasan minggu.
- Daftar blocker nyata (kalau ada) beserta siapa yang harus bertindak.
