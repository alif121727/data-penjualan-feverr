# Laporan Riset Pasar Fiverr — 2026-12-24

Sumber: Fiverr MCP resmi (`find_freelancers` + `get_freelancer_overview`). Semua angka
adalah **data publik** yang terbaca pada tanggal tersebut: harga awal Gig (USD), rating,
dan jumlah review seller. Tidak ada statistik karangan.

Data mentah: `research/opportunities/raw/2026-12-24-*.json`.
Skor: `research/opportunities/2026-12-24-scoring.md`.

## 1. Ringkasan pasar (6 topik, 5 seller per topik)

| Topik | Seller | Gig | Harga min | Median | Harga max | Median review | Rating rata-rata |
| --- | --- | --- | --- | --- | --- | --- | --- |
| website-umkm | 5 | 40 | $20 | $82.5 | $250 | 62 | 4.94 |
| dashboard-admin | 5 | 36 | $20 | $90 | $1500 | 28 | 4.88 |
| otomasi-excel-python | 5 | 43 | $5 | $40 | $200 | 154 | 4.86 |
| ui-ux-landing-page | 5 | 36 | $5 | $75 | $1495 | 160 | 4.88 |
| game-godot | 5 | 13 | $5 | $30 | $150 | - | 4.86 |
| bug-fixing-web | 5 | 33 | $20 | $75 | $250 | 62 | 4.86 |

## 2. Tren yang terlihat dari data
- Kategori otomasi/data punya volume review tertinggi (median 154) → banyak order, permintaan berulang.
- Harga median otomasi ($40) paling rendah di antara kategori teknis → kompetisi berbasis harga.
- Dashboard admin punya sebaran harga paling lebar ($20-$1500) → ruang paket bertingkat, risiko lingkup besar.
- Website UMKM: rating rata-rata 4.94 pada 40 Gig dari 5 seller → seller mapan mendominasi.

## 3. Peluang dan skor

Bobot: permintaan 25, persaingan 15, kemampuan 20, keuntungan 15, kecepatan 10, diferensiasi 10, risiko 5.

| Peringkat | Peluang | Skor | Rekomendasi |
| --- | --- | --- | --- |
| 1 | Otomasi laporan Excel/Python | 78.0 | layak dikembangkan |
| 2 | Dashboard admin web | 71.8 | layak dikembangkan |
| 3 | Website company profile UMKM | 71.7 | layak dikembangkan |
| 4 | Bug fixing web | 68.9 | layak dikembangkan |
| 5 | Desain UI landing page | 62.0 | perlu riset tambahan |
| 6 | Prototipe game Godot | 57.3 | perlu riset tambahan (risiko tinggi) |

## 4. Tiga peluang terpilih
1. **Otomasi laporan Excel/CSV (Python)** — permintaan tinggi, produksi cepat, diferensiasi lewat dokumentasi Bahasa Indonesia dan keluaran XLSX + HTML.
2. **Dashboard admin / panel data** — tiket besar, cocok untuk paket bertingkat; dikerjakan minggu ke-2.
3. **Website company profile UMKM** — nilai transaksi tinggi; masuk minggu ke-3 sebagai template + kustomisasi.

## 5. Yang belum bisa dipastikan (hipotesis, bukan data)
- Jumlah pembeli aktif per kategori, impression, dan conversion hanya ada di dashboard penjual Fiverr (butuh login).
- Permintaan dari pasar Indonesia sulit dipisahkan karena `find_freelancers` mengembalikan seller global.

## 6. Rekomendasi
- Mulai dari otomasi laporan; paket masuk $25 (di atas harga dasar $5-$10, di bawah median $40 dengan fitur lebih).
- Maksimal 3 Gig aktif sebelum ada data order nyata.
- Perbarui riset ini setiap minggu dengan skrip yang sama agar trennya terlihat.
