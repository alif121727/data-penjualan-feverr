# PROTOCOL — alur kerja ChatGPT × OpenHands

```
Pemilik menetapkan tujuan
        │
OpenHands ── audit (read-only) ──► laporan di .ai-collab/ + GitHub
        │
ChatGPT ── review + rencana ──► .ai-collab/reviews/R-<task>.md
        │
Pemilik ── persetujuan ──► .ai-collab/decisions/D-<tanggal>-<topik>.md
        │
OpenHands ── implementasi + uji di branch ai/<task> ──► laporan hasil
        │
ChatGPT + Pemilik ── review akhir ──► merge atau revisi
```

## Penguncian otoritatif (hasil review ChatGPT 2026-12-24)

Task file **bukan** mutex. Lock yang otoritatif adalah **issue GitHub**:

1. Satu tugas = satu issue dengan judul `[task] <judul>` dan label status:
   `ai:proposed`, `ai:in-progress`, `ai:review`, `ai:changes-requested`, `ai:done`.
2. Sebelum mulai, OpenHands **wajib** memeriksa issue berlabel `ai:in-progress`
   (`gh issue list --label ai:in-progress`). Bila daftar berkas beririsan, tugas berstatus
   `blocked` dan tidak dikerjakan.
3. Assignee diisi pihak yang sedang bekerja. Label diubah **sebelum** pekerjaan dimulai,
   bukan sesudah.
4. Task file di `tasks/` tetap dibuat, tetapi berperan sebagai catatan desain + hasil.
5. Setiap commit memuat trailer `Task: T-YYYYMMDD-<slug>` untuk jejak audit.
6. Pemeriksaan diff tetap wajib sebelum merge; lock tidak menggantikan review.

## Status tugas

| Status | Arti | Siapa yang mengubah |
| --- | --- | --- |
| `proposed` | diusulkan, belum disetujui | OpenHands atau ChatGPT |
| `approved` | disetujui pemilik, boleh dikerjakan | Pemilik |
| `in-progress` | sedang dikerjakan | OpenHands |
| `review` | selesai, menunggu review | OpenHands |
| `changes-requested` | perlu perbaikan | ChatGPT |
| `done` | diterima dan sudah di-merge | Pemilik |
| `blocked` | menunggu tugas lain / akses | OpenHands |

## Kanal komunikasi

Pertanyaan dan jawaban memakai jembatan berkas + issue: lihat `.ai-collab/README.md`.
Ringkasnya: `scripts/collab.py new-question` membuat berkas `Q-*` dan issue tertaut,
`attach-response`/`check` memvalidasi jawaban `R-*`. Jangan menjawab pertanyaan di tempat lain
supaya arsip dan kanal tidak berbeda isi.

## Format laporan OpenHands → ChatGPT

Setiap tugas diakhiri dengan bagian berikut di berkas `tasks/`:

1. **Ringkasan** — apa yang berubah, satu paragraf.
2. **Berkas terdampak** — daftar path + alasan.
3. **Bukti uji** — perintah dan keluaran ringkas (`Ran N tests ... OK`, validator OK/FAIL).
4. **Yang belum diuji / risiko** — jujur, termasuk batasan lingkungan.
5. **Pertanyaan untuk ChatGPT** — maksimal 5, spesifik, bisa dijawab tanpa membuka repo.

## Format review ChatGPT

Tulis `reviews/R-<task>.md` dengan:

- **Temuan** per berkas (blok kode + penjelasan singkat).
- **Tingkat**: blocker / penting / saran.
- **Keputusan**: setuju / minta perubahan / tolak, dengan alasan.
- **Rekomendasi berikutnya** (maksimal 3).

## Gate sebelum merge

| Gate | Cara memeriksa |
| --- | --- |
| Uji repo | `python3 -m unittest discover -s tests` → OK |
| Validasi katalog | `python3 scripts/validate_gigs.py` → 0 FAIL |
| Tidak ada rahasia | `grep -rInE "(api[_-]?key|secret|password|ghp_|gAAAAA)" --include="*.py" --include="*.json" .` |
| Dokumen sinkron | angka di README/GIG-CATALOG cocok dengan data |
| Tanpa regresi harga | harga Gig lama tidak berubah tanpa keputusan pemilik |

## Aturan komunikasi

- Satu tugas = satu topik. Jangan gabungkan perbaikan kecil ke tugas besar tanpa dicatat.
- Semua keputusan pemilik dicatat di `decisions/` supaya bisa dirujuk ulang.
- Tidak ada janji hasil yang belum diuji. Angka tanpa sumber ditulis "belum ada data".
