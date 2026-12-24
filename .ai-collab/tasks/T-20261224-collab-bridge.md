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
