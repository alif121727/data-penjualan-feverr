# STATUS — kondisi repo per 2026-12-24

Satu halaman untuk menjawab "kondisi repo sekarang". Bagian bertanda **(auto)** dihasilkan dari
data Gig oleh `python3 scripts/check_docs.py --fix`; sisanya ditulis manusia dan wajib diperbarui
tanggalnya.

**Terakhir diperbarui:** 2026-12-24 (OpenHands)

## Katalog Gig

<!-- BEGIN:GIG-SUMMARY (auto) -->
Total: **21 Gig** (14 ready, 7 draft).
<!-- END:GIG-SUMMARY -->

Rincian per Gig: [`GIG-CATALOG.md`](GIG-CATALOG.md).

## Blocker aktif

| Blocker | Dampak | Butuh siapa |
| --- | --- | --- |
| GitHub Actions tidak pernah memberi runner (job gagal 6-10 detik, `steps: []`) | CI tidak bisa jadi penjaga; gate dijalankan manual | pemilik: aktifkan Actions + menit/billing |
| Token Fiverr (`FIVERR_ACCESS_TOKEN`) belum ada di lingkungan skrip | tool login Fiverr MCP menolak; sinkronisasi inbox/order belum bisa diuji | pemilik: secret |
| Fiverr MCP tidak punya tool tulis Gig | publikasi Gig tetap manual di dashboard | tidak ada — batasan platform |
| 7 Gig masih `draft` (belum lolos verifikasi produk), belum ada listing yang tayang | belum ada pendapatan dari Fiverr | OpenHands + persetujuan pemilik per Gig |

## Prioritas berikutnya

1. Tinjau dan merge PR berurutan: #2 (protokol) → #5 (CI) → #8 (jembatan ChatGPT) → PR P3.
2. Naikkan Gig `ready` jadi tayang setelah pemilik menyetujui `listing.md`.
3. Koneksi Fiverr yang butuh token: `scripts/sync_fiverr.py`, `scripts/fiverr_mcp.py`.
4. Pemeriksaan cakupan path per task (mencegah tulis-silang antaragen).

## Catatan

- Riwayat pekerjaan per fase ada di [`reports/history/`](reports/history/README.md) dan tidak
  diubah isinya.
- Kolaborasi ChatGPT × OpenHands: [`PROTOCOL.md`](.ai-collab/PROTOCOL.md), antrean di
  [`TASK_QUEUE.md`](.ai-collab/queue/TASK_QUEUE.md), pertanyaan/jawaban di `.ai-collab/inbox/`
  dan `.ai-collab/outbox/`.
- Pemeriksaan lokal: `python3 -m unittest discover -s tests`, `python3 scripts/validate_gigs.py`,
  `python3 scripts/check_docs.py`, `python3 scripts/check_secrets.py`. CI: [`docs/ci.md`](docs/ci.md).

## Berkas penunjuk

| Butuh apa | Buka |
| --- | --- |
| Identitas, layanan, batasan | [`BUSINESS_PROFILE.md`](BUSINESS_PROFILE.md) |
| Sasaran 4 minggu | [`BUSINESS_STRATEGY.md`](BUSINESS_STRATEGY.md) |
| Status per Gig | [`GIG-CATALOG.md`](GIG-CATALOG.md) |
| Checklist kualitas sebelum tayang | [`docs/quality-checklist.md`](docs/quality-checklist.md) |
| Kebiasaan kerja agen | [`AGENTS.md`](AGENTS.md) |
| Riwayat fase 0-7 | [`reports/history/`](reports/history/README.md) |
