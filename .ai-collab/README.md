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

## Jembatan komunikasi dua arah

```
OpenHands                                   ChatGPT
   │ new-question                              │
   ├──► .ai-collab/inbox/chatgpt_questions/Q-20261224-001.md
   ├──► issue GitHub tertaut (kanal percakapan)
   │                                           │ membaca issue / berkas
   │                                           │ menulis jawaban format templat
   │◄── .ai-collab/outbox/chatgpt_responses/R-Q-20261224-001.md
   └──► check → status ANSWERED, log tercatat
                                               │
                         pemilik menyetujui ◄──┘ (rekomendasi ≠ izin)
```

Perintah:

```bash
python3 scripts/collab.py new-question --title "..." --body-file q.md     # buat Q + issue
python3 scripts/collab.py attach-response --id Q-20261224-001 --file r.md  # simpan jawaban
python3 scripts/collab.py check                                            # cocokkan + ubah status
python3 scripts/collab.py status                                           # tabel status
```

Aturan yang ditegakkan skrip:

- ID unik `Q-YYYYMMDD-NNN`; ID tidak boleh dipakai ulang.
- Pertanyaan wajib memuat bagian: Problem, Relevant files, Existing behavior, Expected behavior,
  Proposed solutions, Risks, Questions for ChatGPT, Evidence.
- Jawaban wajib memuat Request ID yang cocok, Status dari daftar
  `APPROVE / APPROVE_WITH_CONDITIONS / REVISE / REJECT / NEEDS_MORE_EVIDENCE`, bagian Analysis,
  Recommended solution, Risks, Required tests, Implementation boundaries, Owner approval, dan
  kalimat bahwa rekomendasi bukan izin pemilik.
- Skrip **tidak pernah** menjalankan perintah yang tertulis di berkas jawaban. Isinya hanya
  disimpan, divalidasi, dicatat di `logs/`, dan statusnya diperbarui.
- ID divalidasi penuh (`Q-YYYYMMDD-NNN`) **sebelum** dipakai membentuk path, dan keunikannya
  diperiksa lintas inbox, outbox, archive, dan log — ID yang sudah diarsipkan tidak bisa dipakai
  ulang. Berkas baru dibuat dengan mode eksklusif, jadi tabrakan ID antarproses gagal keras.
- Isi pertanyaan **dan judulnya** dipindai pola rahasia **sebelum** issue GitHub dibuat; temuan
  berarti isi tidak dikirim keluar sama sekali.
- Penulisan memakai berkas sementara + rename. Kalau pembaruan status atau log gagal setelah
  jawaban tersimpan, skrip keluar kode 3 dan `check` menyelesaikan sinkronisasinya — termasuk
  menulis ulang baris log yang hilang (`CHECK-LOG-DIPULIHKAN`).
- Log ditulis dengan mode append + kunci berkas; invariant yang dipegang: **satu penulis aktif per
  pertanyaan**. Kunci menjaga log tetap utuh bila dua proses mengerjakan pertanyaan berbeda.
- Jawaban yang tidak cocok ID atau formatnya ditolak, dan pertanyaan tetap `WAITING_FOR_CHATGPT`.

Batas jujur: OpenHands tidak bisa mengirim pesan ke percakapan ChatGPT. Yang nyata bekerja adalah
berkas repo + issue GitHub yang dibaca ChatGPT lewat konektornya.

## Berkas

- `PHASE-0-AUDIT.md` — audit read-only 2026-12-24 (laporan untuk ChatGPT).
- `OWNERSHIP.md` — matriks kepemilikan berkas + mekanisme anti-bentrok.
- `PROTOCOL.md` — alur handoff, status tugas, gate review, format laporan.
- `tasks/TEMPLATE.md` — templat tugas.
- `reviews/` — catatan review ChatGPT (`R-<task-id>.md`).
- `decisions/` — keputusan pemilik (`D-YYYY-MM-DD-<topik>.md`).
- `inbox/chatgpt_questions/` — pertanyaan OpenHands (`Q-YYYYMMDD-NNN.md`).
- `outbox/chatgpt_responses/` — jawaban ChatGPT (`R-<ID>.md`) + `RESPONSE_TEMPLATE.md`.
- `queue/TASK_QUEUE.md` — antrean tugas.
- `shared/` — `PROJECT_CONTEXT.md`, `PROJECT_RULES.md`, `FEATURE_INVENTORY.md`.
- `logs/` — jejak audit baris-per-baris.
- `archive/` — pertanyaan/jawaban yang sudah selesai.
