# Integrasi Fiverr

Diperbarui: 2026-12-24. Tidak ada token atau kredensial di dokumen ini.

## Status koneksi
| Item | Nilai |
| --- | --- |
| Endpoint | `https://mcp.fiverr.com/mcp` (streamable HTTP) |
| Protokol | MCP 2025-06-18 |
| Server | `Fiverr-MCP 1.0.0` |
| Transport | HTTP POST JSON-RPC, balasan JSON atau SSE |
| Login (OAuth) | dikonfirmasi pemilik sudah terhubung di OpenHands; **token tidak terbaca oleh klien sandbox** |
| Tool terbaca | 23 (tanpa login) |

Cek cepat: `python3 scripts/fiverr_mcp.py doctor`

## Fitur yang tersedia (tanpa login)
- `find_freelancers` — cari seller dari brief bebas (dipakai riset pasar).
- `get_freelancer_overview` — rating, jumlah review, daftar Gig + harga awal.
- `get_seller_profile`, `list_seller_gigs`, `list_seller_reviews`, `get_seller_reviews_summary`.

## Status login per 2026-12-24 (setelah pemilik menghubungkan)
Pemilik menyatakan MCP sudah terhubung. Namun `scripts/fiverr_mcp.py` (klien HTTP langsung dari sandbox)
masih menerima **HTTP 401** untuk `list_conversations`: token OAuth disimpan di platform OpenHands,
bukan di lingkungan sandbox. Akibatnya:
- Pemanggilan lewat klien stdlib tetap hanya untuk tool publik.
- Automation/agent yang berjalan di platform (dengan MCP terdaftar) memakai sesi login pemilik.
- Bila data inbox/order harus ditarik dari skrip lokal, dibutuhkan token akses yang diberikan
  sebagai secret (mis. `FIVERR_ACCESS_TOKEN`) - belum tersedia.

## Fitur yang butuh login
`list_conversations`, `get_conversation`, `send_message`, `manage_conversation`,
`list_orders`, `get_order`, `list_deliveries`, `get_order_requirements`,
`submit_order_requirements`, `request_revision`, `accept_delivery`, `submit_feedback`,
`create_checkout`, `get_checkout_status`, `open_attachment_upload`,
`finalize_attachment_upload`, `get_attachment_upload_policy`.

Selama login belum aktif, tool ini menjawab `Authentication required` dan skrip
`sync_fiverr.py` mencatatnya di `reports/summary.md`.

## Fitur yang TIDAK tersedia (batas keras)
- Membuat Gig, mengubah Gig, menerbitkan Gig, mengubah harga.
- Analytics/impression/klik penjual.
- Pengaturan akun, payout, atau pembayaran.

Konsekuensi: publikasi Gig **manual** di dashboard Fiverr oleh pemilik.

## Prosedur pemakaian
```bash
python3 scripts/fiverr_mcp.py doctor                       # cek koneksi & jumlah tool
python3 scripts/fiverr_mcp.py call find_freelancers '{"brief":"automate excel report"}'
python3 scripts/sync_fiverr.py                             # inbox/order + laporan
python3 scripts/market_research.py --topic otomasi-excel-python
```
Token OAuth opsional lewat `--token` atau env `FIVERR_ACCESS_TOKEN` (tidak pernah ditulis ke repo).

## Cara mengaktifkan login (pemilik)
1. Buka OpenHands > Settings > MCP servers > **fiverr** > Connect.
2. Selesaikan OAuth di browser tempat akun Fiverr sudah login.
3. Jalankan `python3 scripts/sync_fiverr.py`; `data/inbox.json` dan `data/orders.json` akan terisi.

Catatan teknis: discovery OAuth (`auth.fiverr.com/.well-known/...`) balas 403 dari sandbox,
jadi alur login tidak bisa diselesaikan agen; harus dari browser pemilik.

## Prosedur pemutusan
Hapus server `fiverr` dari daftar MCP di Settings OpenHands, lalu hapus `data/inbox.json`
dan `data/orders.json` bila ingin membuang salinan data percakapan.
