# OWNERSHIP — siapa menulis apa

## Matriks kepemilikan

| Path | Pemilik tulisan | ChatGPT | OpenHands | Pemilik |
| --- | --- | --- | --- | --- |
| `scripts/`, `tests/`, `config/` | OpenHands | baca | tulis | setujui |
| `gigs/**` | OpenHands | baca | tulis | setujui |
| `services/**`, `data/**` | OpenHands | baca | tulis | setujui |
| `portfolio/**` | OpenHands | baca | tulis | setujui |
| `alif-digital-studio/**` | OpenHands | baca | tulis | setujui |
| `docs/`, `templates/`, `reports/` | OpenHands | baca | tulis | setujui |
| `AGENTS.md`, `README.md`, `*-REPORT.md` | OpenHands | baca | tulis | setujui |
| `.ai-collab/tasks/`, `PROTOCOL.md`, `OWNERSHIP.md` | OpenHands | usul via review | tulis | setujui |
| `.ai-collab/reviews/` | **ChatGPT** | tulis | baca | baca |
| `.ai-collab/decisions/` | **Pemilik** | baca | baca | tulis |

Aturan: berkas yang berada dalam satu baris tabel hanya boleh diubah oleh pemilik tulisan yang
tercantum. Pihak lain memberikan usulan lewat review.

## Mekanisme anti-bentrok (tanpa tool tambahan)

1. **Deklarasi lebih dulu.** Sebelum menyentuh kode, OpenHands membuat `tasks/T-<tanggal>-<slug>.md`
   berisi: tujuan, daftar berkas yang akan disentuh, perintah uji, dan `status: in-progress`.
2. **Cek tabrakan.** Bila ada tugas lain berstatus `in-progress` dengan irisan berkas, tugas baru
   berstatus `blocked` sampai tugas pertama `done`.
3. **Branch per tugas.** Pekerjaan dilakukan di `ai/<task-id>`; commit ke `main` hanya lewat merge
   yang disetujui pemilik.
4. **Antrian review.** Hasil kerja ditandai `status: review` dan diringkas di `tasks/` — ChatGPT membaca
   berkas itu + diff, lalu menulis `reviews/R-<task-id>.md`.
5. **Satu penulis per berkas pada satu waktu.** Tidak ada penulisan paralel ke `gigs/index.json`,
   `README.md`, atau `GIG-CATALOG.md`: berkas tersebut selalu diperbarui oleh OpenHands di akhir tugas.
6. **Tidak ada force-push** ke `main` atau branch pihak lain. Riwayat dipertahankan.

## Pengecualian yang diizinkan

- Pemilik boleh mengubah apa pun secara langsung.
- ChatGPT boleh menambah berkas baru di `reviews/` kapan saja; itu tidak pernah bertabrakan.
- OpenHands boleh memperbarui `reports/summary.md` dan `GIG-CATALOG.md` secara otomatis dari data,
  karena keduanya hasil generate.
