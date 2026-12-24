# Business Strategy — 4 Minggu Pertama

Fondasi: hasil riset `research/opportunities/` (data publik Fiverr, 24 Des 2026).

## Posisi pasar yang diambil
Fiverr menengah ke bawah untuk otomasi laporan: harga awal Gig di kategori ini
$5-$200 dengan median $40 dan median 154 review per seller. Artinya permintaan besar
tetapi harga rata-rata rendah. Strategi: menang di **kejelasan hasil dan dokumentasi
Bahasa Indonesia**, bukan di harga termurah.

Konsekuensi harga: paket masuk **$25**, bukan $5-$10. Basic sengaja di atas median
bawah agar tidak masuk perang harga; pembeda ada di paket Standard ($45) dan Premium ($85).

## Sasaran 4 minggu

| Minggu | Fokus | Keluaran | Ukuran berhasil |
| --- | --- | --- | --- |
| 1 | Fondasi + riset + 1 portofolio | Workspace, `BUSINESS_PROFILE`, riset 6 topik, `portfolio/automation/laporan-excel` | 1 Gig `ready` dengan gambar + `listing.md` |
| 2 | Portofolio ke-2 + Gig ke-2 | Proyek demo dashboard data (single-file HTML) + Gig draft | 2 portofolio teruji, 2 Gig `ready` |
| 3 | Gig ke-3 + persiapan publikasi | Gig website UMKM template; materi gambar + FAQ | 3 Gig `ready`, 0 FAIL di validator |
| 4 | Evaluasi + siklus berikutnya | Laporan kualitas, revisi listing, rencana bulan ke-2 | Laporan QA + keputusan lanjut/hentikan per Gig |

Batas: maksimal **3 Gig aktif** dulu. Lebih baik 3 Gig kuat daripada 10 Gig kosong.

## Aturan produksi
1. Setiap Gig harus punya proyek portofolio yang benar-benar jalan dan teruji.
2. Harga ditentukan setelah cek median kategori, bukan tebakan.
3. Tidak ada Gig tanpa `requirements` dan `FAQ`.
4. Status `ready` hanya setelah `validate_gigs.py` = OK dan gambar ada.
5. Publikasi dan semua komunikasi ke pembeli: **manual oleh pemilik**.

## Risiko dan mitigasi
| Risiko | Mitigasi |
| --- | --- |
| Seller lama punya ratusan review | Fokus niche sempit (laporan keuangan/penjualan Indonesia) + portofolio nyata |
| Revisi membengkak | Batas revisi tegas di paket, definisi deliverable di deskripsi |
| Permintaan order di luar kapasitas | Maksimal 3 Gig aktif, delivery 3-6 hari |
| Data pembeli sensitif | Skrip berjalan lokal, tidak ada upload; data contoh untuk demo |
| Login Fiverr belum aktif | Operasi tetap jalan untuk produksi; hanya inbox/order yang menunggu |

## Keputusan yang menunggu pemilik
- Aktifkan login Fiverr di OpenHands (Settings > MCP > Fiverr) agar inbox/order bisa ditarik.
- Setujui publikasi Gig pertama (`skrip-otomasi-laporan`) setelah review `listing.md`.
- Konfirmasi harga: Basic $25 / Standard $45 / Premium $85.
