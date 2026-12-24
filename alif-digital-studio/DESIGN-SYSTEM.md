# DESIGN-SYSTEM — ALIF DIGITAL STUDIO (OUTLINE, Phase 0)

Status: **Phase 1 selesai untuk fondasi** (2026-12-24). Token dan komponen dasar sudah
diimplementasikan:

| Berkas | Isi |
| --- | --- |
| `design-system/tokens.css` | semua token warna, tipografi, spasi, radius, bayangan, gerak |
| `design-system/base.css` | reset ringan, tipografi, fokus, tabel, formulir, utilitas |
| `components/ui.css` | tombol, badge, kartu, metric, tabel, keadaan kosong, shell dashboard, progres, tab |
| `design-system/preview.html` | halaman pratinjau semua komponen (tema terang + dashboard gelap) |

Bukti render: `reports/screenshots/preview-desktop.png` (1280px) dan `preview-mobile.png` (390px).

Prinsip: minimal, elegan, futuristik lewat tipografi dan komposisi — bukan lewat efek.

---

## 1. Token warna

```css
/* permukaan */
--surface-cream: #F5F0E6;   /* latar publik */
--surface-white: #FCFBF8;   /* kartu terang */
--surface-dark: #171C1B;    /* dashboard */
--surface-dark-2: #252C29;  /* panel di dashboard */
--surface-forest: #0F3D33;  /* blok merek / tombol utama */
--surface-forest-deep: #092C25;

/* garis */
--border-light: #E5E6DF;
--border-dark: rgba(252,251,248,.10);

/* teks */
--text-strong: #16212B;
--text-muted: #777F79;
--text-on-dark: #FCFBF8;
--text-on-dark-muted: #82968D;

/* aksen */
--accent-gold: #F2C94C;
--accent-gold-soft: #D9B75B;

/* semantik (status) */
--status-ok: #1F7A54;
--status-warn: #B4801F;
--status-danger: #A63B2A;
--status-info: #2F5D7C;
```

Setiap status wajib disertai label teks, bukan hanya warna.

## 2. Tipografi

| Token | Ukuran / line-height | Bobot | Pemakaian |
| --- | --- | --- | --- |
| `--text-display` | 56 / 60 | 700 | Hero publik (maks 2 baris) |
| `--text-h1` | 40 / 44 | 700 | Judul halaman |
| `--text-h2` | 28 / 34 | 600 | Judul bagian |
| `--text-h3` | 20 / 26 | 600 | Judul kartu |
| `--text-body` | 16 / 26 | 400 | Teks utama |
| `--text-caption` | 13 / 18 | 500 | Metadata, label huruf kapital |
| `--text-data` | 32 / 36 | 600 | Angka metrik (`tabular-nums`) |

Font: `Plus Jakarta Sans`, fallback `system-ui`. Maksimal 3 bobot per layar.

## 3. Spasi, radius, bayangan

- Spasi: 4, 8, 12, 16, 24, 32, 48, 64, 80, 96 px (`--space-1` … `--space-10`).
- Radius: 6 (kontrol kecil), 10 (tombol/input), 16 (kartu), 20 (kartu premium). Tanpa pill kecuali badge.
- Bayangan: `--shadow-1: 0 1px 2px rgba(16,36,54,.08)`, `--shadow-2: 0 8px 24px rgba(16,36,54,.10)`. Maksimal 2 tingkat.
- Lebar konten publik: 1120px. Sidebar dashboard: 248px. Topbar: 64px.

## 4. Layout

- Publik: grid 12 kolom, gutter 24px, margin halaman 24/32/64px bertingkat.
- Dashboard: sidebar 248px + konten cair; pada <1024px sidebar jadi drawer; pada <768px navigasi atas ringkas.
- Breakpoint uji: 360, 390, 430, 768, 1024, 1280, 1440, 1920 px.
- Aturan keras: tidak ada scroll horizontal pada lebar mana pun.

## 5. Komponen (daftar wajib Phase 1)

| Kelompok | Komponen | Varian/status |
| --- | --- | --- |
| Navigasi | Sidebar, Topbar, Breadcrumb, Tabs, Dropdown, Mobile nav | aktif, hover, collapsed |
| Data | Metric card, Table, Chart (bar/line), Progress, Status badge, Empty state | normal, loading, kosong, error |
| Input | Text input, Search, Select, Date, Checkbox, Form field | default, focus, invalid, disabled |
| Overlay | Modal, Drawer, Tooltip, Confirm dialog, Toast | open/close, focus trap |
| Konten | Product card, Service card, Portfolio card, Activity item, Doc card | hover, unggulan |

State wajib per komponen: default, hover, active, focus-visible, disabled, loading, error.

## 6. Gerak (motion)

- Durasi 150-250 ms, easing `cubic-bezier(.2,.8,.2,1)`.
- Yang dianimasikan: transisi hover, buka/tutup panel, reveal chart saat pertama tampil.
- Dilarang: elemen mengambang terus-menerus, parallax berat, partikel, animasi yang menunda navigasi.
- Wajib menghormati `prefers-reduced-motion: reduce` (matikan transisi non-esensial).

## 7. Aksesibilitas

- HTML semantik (`header/nav/main/section/footer`, heading berurutan).
- Fokus terlihat: outline 2px `--accent-gold` dengan offset 2px.
- Target sentuh ≥ 44x44 px.
- Label formulir eksplisit; pesan error menjelaskan cara memperbaiki.
- Kontras teks ≥ 4.5:1; teks besar ≥ 3:1.

## 8. Aturan data (anti dashboard palsu)

- Setiap angka wajib punya sumber; kalau tidak ada, tampilkan "Belum ada data" + alasan singkat.
- Data contoh wajib diberi label `DEMO` yang terlihat.
- Setiap metrik menampilkan sumber dan waktu pembaruan.

## 9. Yang belum diputuskan

- Apakah dashboard butuh mode terang dan gelap sekaligus (keputusan pemilik; rekomendasi: gelap saja dulu).
- Pilihan ikon set (rekomendasi: satu set garis, stroke 1.5px, tanpa campur).
- Apakah CSS ditulis tangan penuh atau memakai utility in-house (rekomendasi: CSS kustom + token, tanpa build step).
