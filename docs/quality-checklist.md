# Checklist kualitas Gig

## Pemeriksaan otomatis
- [ ] `python3 scripts/check_docs.py` → dokumen sinkron (setelah ubah status Gig: `--fix`)
- [ ] `python3 scripts/check_secrets.py` → tidak ada pola rahasia
- [ ] CI hijau pada branch (lihat `docs/ci.md`)

## Sebelum status `ready`
- [ ] `python3 scripts/validate_gigs.py --slug <slug>` → OK (tanpa FAIL)
- [ ] Judul ≤ 80 karakter, menyebut hasil untuk pembeli
- [ ] Deskripsi memuat masalah, deliverable, cara kerja, batas cakupan, revisi
- [ ] 5 tag atau kurang, tiap tag ≤ 20 karakter
- [ ] Paket basic ada; harga naik basic → standard → premium; 5-995 USD
- [ ] Requirements dan FAQ terisi
- [ ] `listing.md` dan `listing.json` dibangun ulang
- [ ] Cover 1280x769 dan thumb 550x370 ada dan memakai palet brand
- [ ] Portofolio pendukung ada dan tesnya lulus
- [ ] Tidak ada token, data pribadi, klaim berlebihan, tautan keluar Fiverr

## Sebelum `live`
- [ ] Pemilik menyetujui isi `listing.md`
- [ ] Gig dipublikasikan manual di dashboard Fiverr
- [ ] Harga di dashboard sama dengan `gig.json`
- [ ] Status diubah ke `live` + commit

## Setelah order masuk
- [ ] Konfirmasi lingkup dikirim (template `templates/proposals/`)
- [ ] Hasil diuji pada data asli pembeli
- [ ] `DELIVERY-REPORT.md` dibuat
- [ ] Pengiriman dan penandaan selesai dilakukan pemilik
