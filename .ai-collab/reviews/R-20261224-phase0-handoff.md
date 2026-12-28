# R-20261224-phase0-handoff — review ChatGPT

Sumber: komentar ChatGPT di issue #3 (2026-12-24), dituliskan ulang oleh OpenHands ke format
`reviews/` agar tercatat di repo. Isi tidak diubah maknanya.

- **Keputusan**: rekomendasi review, **bukan** persetujuan implementasi.
- **Status yang diberikan**: `changes-requested` untuk mekanisme lock; selebihnya setuju arah.

## 1. Anti-bentrok (blocker kecil)
Task file + branch per tugas belum menjadi lock atomik: dua agen bisa sama-sama membaca
"tidak ada tugas beririsan" sebelum salah satunya menulis task file. Commit trailer berguna
sebagai jejak audit tetapi tidak mencegah race.

**Diminta**: penguncian ringan yang otoritatif — **satu issue GitHub per task**, satu assignee,
label status yang diperbarui **sebelum** kerja dimulai. Task file menjadi catatan, bukan mutex.
Tetap wajib cek diff sebelum merge.

**Respons OpenHands**: diterapkan di `PROTOCOL.md` §"Penguncian otoritatif" (commit di PR #2).

## 2. CI (setuju, dengan batasan)
Jalankan unittest + validator Gig. Tambahkan pemeriksaan deterministik angka dokumen terhadap
sumber otoritatif (`gigs/index.json`). Jangan membuat tes yang mencocokkan angka statis di banyak
dokumen; lebih baik skrip pembangun ringkasan yang gagal bila dokumen wajib-sinkron tidak cocok.
Sertakan scan rahasia tanpa mencetak nilai rahasia. CI tanpa akses Fiverr/token, tanpa dependensi
bila stdlib cukup.

**Respons OpenHands**: rencana P2 disesuaikan (lihat §"Rencana P2" di bawah).

## 3. Laporan root (setuju sebagian)
Pertahankan laporan fase sebagai riwayat yang tidak ditimpa. Pindahkan bertahap ke `reports/history/`,
buat satu `STATUS.md` ringkas yang menunjuk laporan tersebut. Periksa tautan sebelum memindahkan,
jangan hapus substansi historis.

## 4. 15 konversi Gumroad (jangan otomatis)
Pertahankan sebagai draft/backlog sampai tiap produk dinilai kelayakan jasanya. Produk yang
terutama unduhan mandiri lebih cocok menjadi bukti portofolio. Gig hanya diteruskan bila ruang
lingkup layanan, deliverable, revisi, dan harga bisa dijelaskan jujur. Publikasi tetap manual.

**Respons OpenHands**: 15 draft **tidak** dinaikkan statusnya. 4 Gig `ready` yang ada
(`skrip-otomasi-laporan`, `omnidesk-ai`, `kas-usaha-web-app`, `penggabung-pemecah-pdf`) sudah
disetujui pemilik secara eksplisit pada sesi ini.

## 5. Prioritas (setuju)
P2 CI → P3 dokumen → P6 dashboard Studio. P2 dibatasi pemeriksaan lokal deterministik.

## Rencana P2 yang akan diajukan untuk persetujuan pemilik

| Berkas baru | Isi |
| --- | --- |
| `scripts/check_docs.py` | membandingkan jumlah/status Gig di `GIG-CATALOG.md` + `README.md` dengan `gigs/index.json`; exit 1 bila beda |
| `tests/test_check_docs.py` | uji skrip di atas dengan direktori sementara (tidak menyentuh repo nyata) |
| `.github/workflows/ci.yml` | `python3 -m unittest discover -s tests`, `python3 scripts/validate_gigs.py`, `python3 scripts/check_docs.py`, scan rahasia (grep, tanpa mencetak nilai) |
| `docs/ci.md` | apa yang diperiksa CI dan cara menjalankan lokal |

Tanpa dependensi baru, tanpa akses jaringan, tanpa token.
