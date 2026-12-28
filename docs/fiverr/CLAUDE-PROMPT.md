# Perintah untuk Claude — unggah 14 Gig ke Fiverr

Salin blok di bawah ini apa adanya ke Claude. Semua data sudah ada di repo; Claude tidak perlu
mengarang apa pun.

---

## PROMPT (salin mulai baris berikut)

Kamu bekerja di repo GitHub privat `alif121727/data-penjualan-feverr`, branch `main`. Tugasmu:
mengunggah Gig ke Fiverr memakai data yang sudah disiapkan di repo. Pemilik: `@alif121727`.

### Langkah 0 — siapkan
```bash
git clone https://github.com/alif121727/data-penjualan-feverr.git
cd data-penjualan-feverr
python3 scripts/build_upload_kit.py
```

Baca berurutan:
1. `CLAUDE.md`
2. `docs/fiverr/UPLOAD-INSTRUCTIONS.md`
3. `exports/upload/RUNBOOK.md`
4. `docs/control/PRICING_ANALYSIS.md`

### Langkah 1 — pastikan data layak
```bash
python3 scripts/validate_gigs.py
python3 -c "import json;d=json.load(open('exports/upload/all-gigs.json'));print(d['gig'], all(i['limits_check']['ok'] for i in d['items']))"
```
Harus `14 True`. Kalau ada `False`, jangan unggah Gig tersebut, laporkan `limits_check.issues`.

### Langkah 2 — unggah satu per satu, urut ini
| # | Slug | Paket (Basic/Standard/Premium) |
| --- | --- | --- |
| 1 | `pembersih-data-csv` | 25 / 45 / 80 |
| 2 | `perapi-nama-file-massal` | 25 / 40 / 70 |
| 3 | `video-reels-subtitle` | 35 / 75 / 140 |
| 4 | `skrip-otomasi-laporan` | 25 / 45 / 85 |
| 5 | `penggabung-pemecah-pdf` | 25 / 45 / 80 |
| 6 | `desain-brand-kit-sosmed` | 45 / 95 / 180 |
| 7 | `bisnis-laporan-penjualan-bulanan` | 45 / 90 / 170 |
| 8 | `audio-podcast-rapi` | 40 / 85 / 160 |
| 9 | `kas-usaha-web-app` | 55 / 90 / 160 |
| 10 | `omnidesk-ai` | 55 / 90 / 160 |
| 11 | `generator-invoice-kwitansi-offline` | 25 / 45 / 80 |
| 12 | `kalkulator-hpp-harga-jual` | 35 / 55 / 100 |
| 13 | `rekap-absensi-jam-kerja` | 35 / 55 / 100 |
| 14 | `pemeriksa-tautan-massal` | 25 / 45 / 80 |

Untuk setiap Gig:
```bash
cat exports/upload/<slug>/3-copy.md        # teks siap tempel
cat exports/upload/<slug>/0-payload.json   # data mesin + limits_check
ls exports/upload/<slug>/                  # 1-cover.png, 2-thumb.png, 4-delivery/
```
Lalu di dashboard Fiverr: Selling → Gigs → Create a new Gig → isi judul, kategori, tag, deskripsi,
tiga paket, requirements, FAQ, unggah `1-cover.png` → **simpan sebagai draft**.

### Langkah 3 — minta persetujuan, lalu publish
Kirim ke pemilik: slug, judul, harga tiga paket, tautan draft. Tunggu persetujuan tertulis.
Setelah disetujui: tekan Publish → buka halaman Gig → salin URL.

### Langkah 4 — catat ke repo (wajib, per Gig yang tayang)
```bash
python3 scripts/mark_gig_live.py --slug <slug> --url <URL Gig>
python3 scripts/build_publish_sheet.py
python3 scripts/build_upload_kit.py
git add -A && git commit -m "feat(gig): <slug> tayang <URL>" && git push
```

### Aturan keras
- Jangan mengubah harga, judul, deskripsi, atau isi paket dari `0-payload.json`.
- Jangan publish sebelum pemilik setuju.
- Jangan menulis "sudah tayang" sebelum URL tercatat lewat `mark_gig_live.py`.
- Jangan menyentuh pengaturan akun, payout, identitas, atau metode pembayaran.
- Jangan memakai akun Fiverr selain milik pemilik; jangan kirim pesan ke pembeli.
- Jangan menaruh token atau kata sandi di repo.

### Laporan akhir yang harus kamu kirim
Tabel: slug · status (draft/live) · URL · harga tiga paket · kendala. Sebutkan jumlah Gig yang
tayang dan yang masih menunggu persetujuan. Jangan menyebut angka penjualan atau ulasan: belum ada
datanya.

## SELESAI PROMPT

---

## Kenapa instruksi ini aman

| Risiko | Penangkal di repo |
| --- | --- |
| Claude mengarang isi Gig | semua teks diambil dari `0-payload.json` yang dihasilkan dari `gig.json` tervalidasi |
| Gig ditolak karena melebihi batas Fiverr | `limits_check` memeriksa judul, deskripsi, tag, paket, FAQ, requirements sebelum unggah |
| Klaim tayang tanpa bukti | `mark_gig_live.py` menolak URL selain `fiverr.com` dan satu-satunya jalur ke status `live` |
| Harga berubah diam-diam | harga ada di payload dan `PRICING_ANALYSIS.md`; aturan melarang perubahan |
| Repo bocor | repo privat, tanpa token, sapuan kredensial sudah dijalankan |
