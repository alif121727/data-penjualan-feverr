# Langkah mengunggah Gig ke Fiverr

Dokumen kerja untuk agen (Claude) atau siapa pun yang menjalankan unggah Gig. Ikuti berurutan.
Repo ini adalah satu-satunya sumber data; jangan menambah isi dari luar.

## 0. Baca dulu

1. `docs/control/GIG_REGISTER.md` — daftar Gig dan statusnya.
2. `docs/control/PRICING_ANALYSIS.md` — harga dan alasannya.
3. `exports/upload/RUNBOOK.md` — urutan publikasi.
4. `exports/upload/HANDOFF.md` — isi folder dan aturan pengiriman data.

Kalau `exports/upload/` belum ada (gambar/ZIP tidak disimpan di git), jalankan:

```bash
python3 scripts/build_upload_kit.py
```

Hasil yang diharapkan: `10 Gig` dengan `payload=OK` dan `cover=ada` untuk semuanya.

## 1. Cek kelayakan sebelum menyentuh Fiverr

```bash
python3 scripts/validate_gigs.py            # semua harus OK
python3 -c "import json;d=json.load(open('exports/upload/all-gigs.json'));print(d['gig'], all(i['limits_check']['ok'] for i in d['items']))"
```

Harus keluar `10 True`. Kalau ada `False`, jangan unggah Gig itu; laporkan `limits_check.issues`
ke pemilik.

## 2. Ambil data satu Gig

Untuk setiap Gig (mulai dari urutan di `RUNBOOK.md`):

```bash
cat exports/upload/<slug>/3-copy.md     # teks siap tempel, berurutan
cat exports/upload/<slug>/0-payload.json # data mesin: judul, kategori, tag, paket, FAQ
```

Peta kolom formulir Fiverr:

| Kolom di Fiverr | Ambil dari `0-payload.json` |
| --- | --- |
| Gig title | `fiverr.title` |
| Category / Subcategory | `fiverr.category` (pisahkan dengan `>`) |
| Search tags (maks 5) | `fiverr.tags` |
| Description | `fiverr.description` |
| Basic / Standard / Premium | `fiverr.packages.<tier>` → `name`, `description`, `price_usd`, `delivery_days`, `revisions`, `features` |
| Buyer requirements | `fiverr.requirements` (satu baris per pertanyaan) |
| FAQ | `fiverr.faq` → `question`, `answer` |
| Gig gallery | `1-cover.png` (1280x769) sebagai gambar utama; `2-thumb.png` bila diminta thumbnail |

## 3. Unggah di dashboard Fiverr

1. Masuk ke akun Fiverr milik pemilik (sesi pemilik, bukan akun lain).
2. Fiverr → **Selling → Gigs → Create a new Gig**.
3. Isi berurutan: judul → kategori → tag → deskripsi → tiga paket (harga, hari, revisi, fitur) →
   requirements → FAQ → unggah gambar.
4. Periksa pratinjau di tampilan ponsel: judul dan cover harus terbaca.
5. **Simpan sebagai draft.** Jangan publish.

## 4. Minta persetujuan, lalu publish

1. Kirim ringkasan draft ke pemilik (judul, harga, tautan draft bila ada).
2. Setelah pemilik menyetujui secara tertulis, tekan **Publish**.
3. Buka halaman Gig yang tayang, salin URL-nya.

## 5. Catat hasil ke repo (wajib)

```bash
python3 scripts/mark_gig_live.py --slug <slug> --url <URL Gig>
python3 scripts/build_publish_sheet.py
python3 scripts/build_upload_kit.py
git add -A && git commit -m "feat(gig): <slug> tayang <URL>" && git push
```

Tanpa langkah ini status Gig tetap `ready`, dan repo akan tetap melaporkan "0 Gig tayang" — itu
memang aturannya: klaim tayang hanya boleh ada setelah URL tercatat.

## 6. Yang tidak boleh dilakukan

- Mengubah harga, judul, atau isi paket tanpa perintah pemilik.
- Menulis "sudah tayang" atau "sudah diunggah" sebelum URL ada.
- Mengunggah ulang produk atau gambar dari internet.
- Memakai akun Fiverr selain milik pemilik.
- Menyimpan token, kata sandi, atau data pembayaran di repo.
- Mengirim pesan ke pembeli atau menerima order atas nama pemilik tanpa izin.

## 7. Kalau ada hambatan

| Hambatan | Tindakan |
| --- | --- |
| Kategori tidak ada di dropdown | pilih kategori terdekat yang tersedia, catat perbedaannya, laporkan ke pemilik |
| Gambar ditolak | periksa ukuran: cover 1280x769, thumb 550x370; jangan regangkan gambar |
| Tag ditolak | tag maksimal 20 karakter dan 5 tag; ambil dari `fiverr.tags` tanpa menambah |
| Batas jumlah Gig tercapai | berhenti, laporkan; jangan menghapus Gig lama |
| Tidak punya akses akun | berhenti dan minta pemilik yang mengunggah manual |

## 8. Definisi selesai

- Setiap Gig punya salah satu status: **draft** (menunggu persetujuan) atau **live** dengan URL
  tercatat di `gig.json` dan `gigs/index.json`.
- `docs/control/GIG_REGISTER.md` sudah diperbarui lewat `mark_gig_live.py`.
- Tidak ada klaim yang tidak punya bukti URL.
