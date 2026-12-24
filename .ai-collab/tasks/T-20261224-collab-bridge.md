# T-20261224-collab-bridge

- **Judul**: Jembatan komunikasi dua arah ChatGPT x OpenHands (berkas + issue)
- **Status**: review
- **Disetujui oleh**: alif121727 ("kerjakan saja", 2026-12-24)
- **Issue/lock**: #6 (`ai:in-progress` selama pengerjaan)
- **Branch**: `ai/T-20261224-collab-bridge`, ditumpuk di atas `ai/T-20261224-p2-ci` (PR #5) dan
  `ai/T-20261224-phase0-handoff` (PR #2)
- **Ketergantungan**: PR #2 (protokol `.ai-collab/`), PR #5 (CI: `check_docs.py`, `check_secrets.py`)

## Tujuan

Pertanyaan OpenHands dan jawaban ChatGPT punya satu alur tervalidasi: berkas repo sebagai arsip,
issue GitHub sebagai kanal percakapan, `scripts/collab.py` sebagai penjaga format dan status.

## Berkas yang dibuat/diubah

| Path | Perubahan |
| --- | --- |
| `scripts/collab.py` | baru: `new-question`, `attach-response`, `check`, `status`, `list` |
| `tests/test_collab.py` | baru: 12 tes |
| `.ai-collab/inbox/chatgpt_questions/Q-20261224-001.md` | pertanyaan nyata pertama (tertaut issue #7) |
| `.ai-collab/outbox/chatgpt_responses/RESPONSE_TEMPLATE.md` | templat jawaban |
| `.ai-collab/queue/TASK_QUEUE.md` | antrean tugas |
| `.ai-collab/shared/PROJECT_CONTEXT.md`, `PROJECT_RULES.md`, `FEATURE_INVENTORY.md` | konteks untuk ChatGPT |
| `.ai-collab/logs/2026-12-24.log`, `.ai-collab/archive/`, `.ai-collab/inbox/` | jejak audit + struktur |
| `.ai-collab/README.md`, `PROTOCOL.md` | dokumentasi jembatan + kanal komunikasi |

## Penyimpangan dari perintah awal (dengan alasan)

1. Kanonik: **issue GitHub = kanal**, berkas = arsip. Kalau hanya berkas, ChatGPT harus menyalin
   manual dan isi issue bisa berbeda dari isi berkas.
2. MCP tidak dibangun sebagai jalur komunikasi. Server MCP lokal tidak bisa dijangkau ChatGPT, dan
   paket `mcp`/`fastmcp` belum terpasang. `scripts/collab.py` memberi fungsi yang sama tanpa
   dependensi.
3. Branch ditumpuk di atas PR #2 dan PR #5 karena `.ai-collab/` dan `check_docs.py` belum ada di
   `main`.

## Hasil

- **Ringkasan**: jembatan tervalidasi berjalan end-to-end secara lokal: pertanyaan `Q-20261224-001`
  dibuat + issue #7 tertaut, status `WAITING_FOR_CHATGPT`, dan `check` siap memproses jawaban.
- **Bukti uji**: `Ran 76 tests ... OK` (64 dari PR #5 + 12 baru); `validate_gigs.py` 17 Gig OK;
  `check_docs.py` sinkron; `check_secrets.py` 0 temuan; `collab.py status` menampilkan 1 pertanyaan.
- **Belum diuji**: satu putaran jawaban ChatGPT yang nyata (butuh ChatGPT membalas issue #7);
  `new-question` yang membuat issue sudah terbukti sekali (issue #7) tetapi belum diuji berulang
  pada kondisi gagal jaringan.

## Tindak lanjut review ChatGPT (APPROVE_WITH_CONDITIONS, 2026-12-24)

Enam celah yang disebut review sudah ditutup, semuanya beruji:

| Celah | Perbaikan | Tes |
| --- | --- | --- |
| ID membentuk path sebelum divalidasi (path traversal) | `validate_id()` dengan `fullmatch` sebelum path dibuat, di `attach-response` dan `check` | `test_traversal_ids_rejected_without_touching_outside` |
| ID bisa dipakai ulang setelah diarsipkan | `used_ids()` memindai inbox + outbox + archive (rekursif) + log | `test_archived_id_not_reallocated` |
| Isi pertanyaan dikirim ke GitHub sebelum dipindai | pemindaian rahasia di `validate_question()`, sebelum `create_issue()` | `test_secret_in_question_blocks_issue_creation` |
| Alokasi ID tanpa penjagaan balapan | `exclusive_create()` (`O_CREAT|O_EXCL`), gagal keras | `test_id_collision_fails_hard_instead_of_silently_bumping` |
| Tulis jawaban/status/log tidak atomik | `atomic_write()` + kode keluar 3 yang bisa dipulihkan `check` | `test_partial_write_is_recoverable_by_check` |
| Metadata/bagian ganda, penafian di luar `Owner approval` | parsing ketat: metadata duplikat, heading duplikat, penafian wajib di dalam bagian | `test_duplicate_metadata_rejected`, `test_duplicate_heading_rejected`, `test_disclaimer_outside_owner_section_rejected` |

Bukti ulang: `Ran 84 tests ... OK` (76 + 8 tes baru), `check_docs.py` sinkron, `check_secrets.py` 0 temuan,
`collab.py check` melaporkan `ditolak: 0`.

Putaran nyata sudah terjadi: `Q-20261224-001` (issue #7) dijawab ChatGPT dengan
`APPROVE_WITH_CONDITIONS`, disimpan sebagai `.ai-collab/outbox/chatgpt_responses/R-Q-20261224-001.md`,
status pertanyaan menjadi `ANSWERED_WITH_CONDITIONS`.
