# RELEASE NOTES

## v0.2.0 — 2026-12-24 · Design foundation (Phase 1)

Ditambahkan:
- `design-system/tokens.css` — token warna, tipografi, spasi, radius, bayangan, gerak.
- `design-system/base.css` — reset ringan, tipografi, fokus, tabel, formulir, utilitas tata letak.
- `components/ui.css` — tombol, badge status, kartu, kartu metrik, tabel, keadaan kosong,
  kerangka dashboard (sidebar + topbar), bilah progres, tab, perilaku responsif.
- `design-system/preview.html` — pratinjau komponen pada tema terang.
- `design-system/preview-dashboard.html` — pratinjau kerangka dashboard gelap.
- Tangkapan layar bukti: `reports/screenshots/{preview,dashboard}-{desktop,mobile}.png`.

Catatan:
- Tanpa dependensi eksternal, tanpa build step.
- Font memakai `Plus Jakarta Sans` bila tersedia di sistem, jika tidak jatuh ke `system-ui`.
- Angka pada pratinjau dashboard diambil dari keadaan repo yang sebenarnya; metrik yang
  belum punya sumber ditampilkan sebagai "Belum ada data".

## v0.1.0 — 2026-12-24 · Phase 0
- Audit lingkungan & katalog, brand guidelines, outline design system, roadmap.
