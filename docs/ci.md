# CI — pemeriksaan otomatis

Workflow: `.github/workflows/ci.yml`. Berjalan pada push ke `main` dan `ai/**`, pada pull request
ke `main`, dan bisa dijalankan manual (`workflow_dispatch`). Tanpa dependensi pihak ketiga, tanpa
jaringan, tanpa token.

## Empat pemeriksaan

| Langkah | Perintah | Gagal bila |
| --- | --- | --- |
| Tes unit | `python3 -m unittest discover -s tests` | ada tes gagal |
| Validasi katalog | `python3 scripts/validate_gigs.py` | ada Gig berstatus FAIL |
| Konsistensi dokumen | `python3 scripts/check_docs.py` | blok otomatis tidak sama dengan data Gig, atau ada tautan lokal mati |
| Pindai rahasia | `python3 scripts/check_secrets.py` | ada baris menyerupai kredensial |

## Blok dokumen otomatis

`GIG-CATALOG.md` memuat dua blok dan `README.md` satu blok yang **dihasilkan dari data**
(`gigs/{drafts,approved,published}/<slug>/gig.json`):

```markdown
<!-- BEGIN:GIG-SUMMARY (auto) -->
Total: **17 Gig** (4 ready, 13 draft).
<!-- END:GIG-SUMMARY -->

<!-- BEGIN:GIG-TABLE (auto) -->
| Gig | Status | Basic | Standard | Premium | Asal |
...
<!-- END:GIG-TABLE -->
```

Setiap blok wajib punya **tepat satu** pasangan penanda. Blok ganda, penanda kurang, atau urutan
terbalik menghasilkan status BROKEN (exit 2), bukan lolos diam-diam.

Jangan mengedit isi blok dengan tangan. Setelah menambah atau mempromosikan Gig:

```bash
python3 scripts/check_docs.py --fix
```

Skrip menulis ulang isi blok dari data, meninggalkan bagian lain berkas apa adanya. Bila penanda
hilang, skrip keluar dengan kode 2 agar kerusakan struktur ketahuan.

## Tautan lokal

`check_docs.py` juga memeriksa tautan relatif di semua berkas markdown: target harus ada. Tautan
eksternal (`http`, `mailto`) tidak diperiksa dan tidak diklaim valid, dan pemeriksaan berjalan
tanpa jaringan.

Bentuk yang didukung: `[teks](path)`, `![gambar](path)`, `[teks](<path dengan spasi.md>)`,
`[teks](path(1).md)`, `[teks](path "judul")`, `[teks](path#jangkar)`, dan referensi `[teks][ref]`
dengan definisi `[ref]: path`. Isi blok kode berpagar dan kode inline diabaikan. Referensi singkat
`[teks]` dan tautan HTML `<a href>` tidak diperiksa.

## Pindai rahasia

`scripts/check_secrets.py` membaca berkas yang terlacak git, mencocokkan pola kredensial — token
GitHub (`ghp_`, `gho_`, `github_pat_`), token Gumroad (`gAAAAA`), kunci gaya OpenAI (`sk-`),
AWS access key (`AKIA`/`ASIA`), token Slack (`xox[baprs]-`), JWT tiga bagian, private key PEM, dan
penugasan `api_key` / `access_token` / `password` bernilai panjang — lalu **hanya mencetak
`path:baris`**; nilai yang cocok tidak pernah ditulis ke log. Bila ada temuan, hapus nilainya dari berkas (pakai secret
lingkungan) lalu jalankan ulang.

## Status di repo ini (2026-12-24)

Workflow sudah terpasang, tetapi **job tidak pernah mulai**: setiap run selesai dalam ~6 detik
dengan `conclusion: failure` dan `steps: 0`, tanpa log (BlobNotFound). Uji pembanding dengan
workflow minimal (`echo ok`) di branch terpisah memberi hasil sama, jadi penyebabnya bukan isi
workflow, melainkan setelan Actions di tingkat repo/akun (Actions nonaktif atau batas menit/biaya
habis pada repo privat).

Yang perlu dilakukan pemilik agar CI benar-benar berjalan:

1. GitHub → repo → **Settings → Actions → General** → izinkan Actions ("Allow all actions").
2. **Settings → Billing** (akun) → pastikan menit Actions tersedia dan spending limit tidak nol.
3. Setelah itu buka PR terkait → tab **Checks** → jalankan ulang (`Re-run jobs`).

Sampai itu beres, gate dijalankan manual dengan satu perintah:

```bash
python3 scripts/check_docs.py && python3 scripts/check_secrets.py && python3 scripts/validate_gigs.py && python3 -m unittest discover -s tests
```

## Menjalankan lokal

```bash
python3 -m unittest discover -s tests
python3 scripts/validate_gigs.py
python3 scripts/check_docs.py
python3 scripts/check_secrets.py
```

## Yang sengaja tidak dilakukan CI

- Tidak menghubungi Fiverr atau Gumroad, tidak memakai token apa pun.
- Tidak memeriksa jumlah tes atau angka statis lain di dokumentasi, karena angkanya berubah setiap
  penambahan tes dan hanya menimbulkan kegagalan palsu.
- Tidak menerbitkan Gig. Publikasi tetap manual di dashboard Fiverr.
