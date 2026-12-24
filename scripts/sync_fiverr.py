"""Sinkronkan data Fiverr (inbox + order) lewat Fiverr MCP, lalu tulis laporan.

Output:
  data/inbox.json        daftar percakapan inbox (bila login tersedia)
  data/orders.json       daftar order sebagai pembeli (bila login tersedia)
  data/sync-status.json  status koneksi/login setiap kali skrip jalan
  reports/summary.md     ringkasan katalog + status koneksi + aksi berikutnya

    python3 scripts/sync_fiverr.py
    python3 scripts/sync_fiverr.py --offline      # hanya bangun ulang laporan
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from fiverr_mcp import AuthRequired, FiverrMCP, MCPError  # noqa: E402
from validate_gigs import format_table, load_config, validate_all  # noqa: E402

SIGNED_IN_TOOL_FILES = (("list_conversations", "inbox.json"), ("list_orders", "orders.json"))


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def parse_payload(text: str) -> dict:
    try:
        parsed = json.loads(text)
    except (TypeError, json.JSONDecodeError):
        return {"raw": text}
    if isinstance(parsed, dict):
        return parsed
    return {"items": parsed}


def fetch_snapshot(config: dict, timeout: float) -> dict:
    snapshot = {
        "checked_at": now_iso(),
        "server": config["mcp"]["url"],
        "connected": False,
        "authenticated": False,
        "tools": [],
        "signed_in_tools_available": [],
        "data": {},
        "notes": [],
    }
    client = FiverrMCP(url=config["mcp"]["url"], timeout=timeout)
    try:
        client.initialize()
        snapshot["connected"] = True
        snapshot["server_info"] = client.server_info
        snapshot["tools"] = sorted(tool.get("name", "") for tool in client.list_tools())
    except AuthRequired:
        snapshot["notes"].append("Server menolak koneksi tanpa login Fiverr.")
        return snapshot
    except MCPError as exc:
        snapshot["notes"].append(f"Koneksi MCP gagal: {exc}")
        return snapshot

    for tool_name, filename in SIGNED_IN_TOOL_FILES:
        try:
            result = client.call_tool_text(tool_name, {})
        except AuthRequired:
            snapshot["notes"].append(f"{tool_name}: butuh login Fiverr (OAuth).")
            continue
        except MCPError as exc:
            snapshot["notes"].append(f"{tool_name}: gagal ({exc}).")
            continue
        if result["is_error"]:
            snapshot["notes"].append(f"{tool_name}: server melaporkan error.")
            continue
        snapshot["authenticated"] = True
        snapshot["signed_in_tools_available"].append(tool_name)
        snapshot["data"][filename] = parse_payload(result["text"])

    return snapshot


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def count_items(payload: dict | None) -> int | None:
    if not payload:
        return None
    for key in ("conversations", "orders", "items", "results", "data"):
        value = payload.get(key)
        if isinstance(value, list):
            return len(value)
    return None


def build_summary(root: Path, snapshot: dict | None, validation: dict[str, dict]) -> str:
    status_path = root / "data" / "sync-status.json"
    stored = {}
    if status_path.exists():
        try:
            stored = json.loads(status_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            stored = {}
    status = snapshot or {"checked_at": stored.get("checked_at"), "connected": False, "authenticated": False, "notes": []}

    lines = ["# Ringkasan Data Penjualan Fiverr", ""]
    lines.append(f"Diperbarui: {status.get('checked_at') or '-'}")
    lines.append("")

    lines += ["## Koneksi Fiverr", ""]
    lines.append(f"- Server MCP: `{status.get('server') or '-'}`")
    lines.append(f"- Terhubung: {'ya' if status.get('connected') else 'tidak'}")
    lines.append(f"- Login aktif: {'ya' if status.get('authenticated') else 'belum'}")
    tool_count = len(status.get("tools") or [])
    lines.append(f"- Tool terdeteksi: {tool_count}")
    for note in status.get("notes") or []:
        lines.append(f"- Catatan: {note}")
    if not status.get("authenticated"):
        lines.append("- Tanpa login, inbox dan order tidak bisa ditarik. Login lewat OpenHands (Settings > MCP > Fiverr) di browser pemilik akun.")
    lines.append("")

    lines += ["## Katalog produk", ""]
    lines.append(format_table(validation))
    lines.append("")

    lines += ["## Inbox dan order", ""]
    for filename, label in (("inbox.json", "Percakapan inbox"), ("orders.json", "Order sebagai pembeli")):
        payload = None
        path = root / "data" / filename
        if path.exists():
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                payload = None
        total = count_items(payload)
        lines.append(f"- {label}: {total if total is not None else 'belum ada data'}")
    lines.append("")

    lines += ["## Aksi berikutnya", ""]
    ready = [slug for slug, entry in validation.items() if entry["gig"].get("status") == "ready"]
    drafts = [slug for slug, entry in validation.items() if entry["gig"].get("status") == "draft"]
    live = [slug for slug, entry in validation.items() if entry["gig"].get("status") == "live"]
    if ready:
        lines.append(f"- Publikasikan manual di dashboard Fiverr: {', '.join(sorted(ready))}")
    if drafts:
        lines.append(f"- Lengkapi draft: {', '.join(sorted(drafts))}")
    if live:
        lines.append(f"- Sudah tayang: {', '.join(sorted(live))}")
    if not validation:
        lines.append("- Belum ada produk. Tambah brief ke inbox/ lalu jalankan scripts/new_product.py.")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sinkronkan data Fiverr lewat MCP")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--timeout", type=float, default=60.0)
    parser.add_argument("--offline", action="store_true", help="Jangan hubungi jaringan, hanya bangun ulang laporan")
    args = parser.parse_args(argv)

    root = Path(args.root)
    config = load_config(root / "config" / "fiverr.json")

    snapshot = None
    if not args.offline:
        snapshot = fetch_snapshot(config, args.timeout)
        for filename, payload in (snapshot.get("data") or {}).items():
            write_json(root / "data" / filename, payload)
        write_json(root / "data" / "sync-status.json", {k: v for k, v in snapshot.items() if k != "data"})

    validation = validate_all(root, config)
    summary = build_summary(root, snapshot, validation)
    reports_dir = root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    (reports_dir / "summary.md").write_text(summary, encoding="utf-8")

    print(format_table(validation))
    if snapshot is not None:
        print()
        print(f"koneksi: {'ok' if snapshot['connected'] else 'gagal'} | login: {'ok' if snapshot['authenticated'] else 'belum'}")
        for note in snapshot.get("notes") or []:
            print(f"- {note}")
    print(f"laporan ditulis: {reports_dir / 'summary.md'}")
    return 0 if snapshot is None or snapshot["connected"] else 1


if __name__ == "__main__":
    sys.exit(main())
