# `.ai-collab/` — Kolaborasi ChatGPT × OpenHands (Mode A)

Repo: `alif121727/data-penjualan-feverr` · Pemilik: alif121727

Folder ini **bukan kode**. Isinya rekaman kerja sama tiga pihak supaya tidak ada yang menimpa
pekerjaan pihak lain:

| Pihak | Peran | Menulis di |
| --- | --- | --- |
| ChatGPT | analisis arsitektur, rencana, review kode, evaluasi keamanan & UI/UX, pemeriksaan kualitas | `reviews/` saja |
| OpenHands | audit, implementasi, debugging, pengujian, dokumentasi perubahan | kode + `tasks/` + `reports/` |
| Pemilik | persetujuan akhir semua perubahan | `decisions/` + GitHub |

## Aturan keras

1. ChatGPT tidak mengubah kode, konfigurasi, atau aset. Hanya `reviews/`.
2. OpenHands tidak melakukan merge ke `main` tanpa persetujuan tertulis pemilik.
3. Satu tugas = satu berkas di `tasks/` = satu branch `ai/<task-id>`.
4. Dua tugas tidak boleh menyentuh berkas yang sama pada waktu bersamaan (lihat `OWNERSHIP.md`).
5. Setiap perubahan wajib lulus `python3 scripts/validate_gigs.py` dan
   `python3 -m unittest discover -s tests` sebelum diminta review.
6. Tidak ada kredensial di repo. Token hanya lewat secret lingkungan.
7. Tidak ada data pelanggan nyata di repo sampai pemilik mengizinkan.

## Berkas

- `PHASE-0-AUDIT.md` — audit read-only 2026-12-24 (laporan untuk ChatGPT).
- `OWNERSHIP.md` — matriks kepemilikan berkas + mekanisme anti-bentrok.
- `PROTOCOL.md` — alur handoff, status tugas, gate review, format laporan.
- `tasks/TEMPLATE.md` — templat tugas.
- `reviews/` — catatan review ChatGPT (`R-<task-id>.md`).
- `decisions/` — keputusan pemilik (`D-YYYY-MM-DD-<topik>.md`).
