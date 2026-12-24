"""laporan.py - ubah CSV penjualan menjadi rekap XLSX dan laporan HTML.

Tanpa dependensi pihak ketiga: XLSX ditulis langsung dengan zipfile + XML,
laporan HTML memakai SVG inline.

    python3 laporan.py --input contoh-penjualan.csv --xlsx rekap.xlsx --html laporan.html

Format CSV: kolom wajib `tanggal, produk, jumlah, harga`.
Pemisah koma atau titik koma dideteksi otomatis.
"""

from __future__ import annotations

import argparse
import csv
import html
import io
import sys
import zipfile
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from xml.sax.saxutils import escape

REQUIRED_COLUMNS = ("tanggal", "produk", "jumlah", "harga")
DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%m/%d/%Y")


@dataclass(frozen=True)
class Row:
    tanggal: date
    produk: str
    jumlah: int
    harga: float

    @property
    def omzet(self) -> float:
        return self.jumlah * self.harga


@dataclass
class ParseResult:
    rows: list[Row]
    errors: list[str]

    @property
    def ok(self) -> bool:
        return bool(self.rows) and not self.errors


def parse_date(value: str) -> date:
    text = (value or "").strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"tanggal '{value}' tidak dikenali (pakai YYYY-MM-DD)")


def parse_amount(value: str) -> float:
    text = (value or "").strip()
    cleaned = text.replace("Rp", "").replace(" ", "").replace(".", "").replace(",", ".")
    if not cleaned:
        raise ValueError("harga kosong")
    amount = float(cleaned)
    if amount < 0:
        raise ValueError(f"harga negatif: {text}")
    return amount


def read_sales(path: Path) -> ParseResult:
    text = Path(path).read_text(encoding="utf-8-sig")
    if not text.strip():
        return ParseResult([], ["file kosong"])
    delimiter = ";" if text.count(";") > text.count(",") else ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    header = [name.strip().lower() for name in reader.fieldnames or []]
    missing = [column for column in REQUIRED_COLUMNS if column not in header]
    if missing:
        return ParseResult([], [f"kolom wajib tidak ditemukan: {', '.join(missing)}"])

    rows: list[Row] = []
    errors: list[str] = []
    for number, raw in enumerate(reader, start=2):
        record = {(key or "").strip().lower(): (value or "").strip() for key, value in raw.items()}
        if not any(record.values()):
            continue
        try:
            jumlah = int(float(record.get("jumlah", "").replace(".", "").replace(",", ".") or "0"))
            if jumlah <= 0:
                raise ValueError("jumlah harus lebih dari 0")
            rows.append(
                Row(
                    tanggal=parse_date(record.get("tanggal", "")),
                    produk=record.get("produk", ""),
                    jumlah=jumlah,
                    harga=parse_amount(record.get("harga", "")),
                )
            )
        except (ValueError, TypeError) as exc:
            errors.append(f"baris {number}: {exc}")
    return ParseResult(rows, errors)


def monthly_summary(rows: list[Row]) -> list[dict]:
    buckets: dict[str, dict] = defaultdict(lambda: {"transaksi": 0, "unit": 0, "omzet": 0.0})
    for row in rows:
        bucket = buckets[row.tanggal.strftime("%Y-%m")]
        bucket["transaksi"] += 1
        bucket["unit"] += row.jumlah
        bucket["omzet"] += row.omzet
    return [{"bulan": key, **value} for key, value in sorted(buckets.items())]


def top_products(rows: list[Row], limit: int = 5) -> list[dict]:
    totals: dict[str, dict] = defaultdict(lambda: {"unit": 0, "omzet": 0.0})
    for row in rows:
        entry = totals[row.produk]
        entry["unit"] += row.jumlah
        entry["omzet"] += row.omzet
    ordered = sorted(totals.items(), key=lambda item: -item[1]["omzet"])[:limit]
    return [{"produk": name, **value} for name, value in ordered]


def _sheet_xml(header: list[str], body: list[list]) -> str:
    def cell(ref: str, value) -> str:
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return f'<c r="{ref}"><v>{value}</v></c>'
        return f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{escape(str(value))}</t></is></c>'

    def column_name(index: int) -> str:
        name = ""
        while index > 0:
            index, remainder = divmod(index - 1, 26)
            name = chr(65 + remainder) + name
        return name

    xml_rows = []
    for row_index, values in enumerate([header] + body, start=1):
        cells = "".join(cell(f"{column_name(col)}{row_index}", value) for col, value in enumerate(values, start=1))
        xml_rows.append(f'<row r="{row_index}">{cells}</row>')
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<sheetData>{"".join(xml_rows)}</sheetData></worksheet>'
    )


def write_xlsx(path: Path, sheets: list[tuple[str, list[str], list[list]]]) -> Path:
    content_types = [
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Override PartName="/xl/workbook.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
    ]
    workbook_sheets = []
    workbook_rels = []
    for index, (name, _, _) in enumerate(sheets, start=1):
        content_types.append(
            f'<Override PartName="/xl/worksheets/sheet{index}.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
        workbook_sheets.append(f'<sheet name="{escape(name)}" sheetId="{index}" r:id="rId{index}"/>')
        workbook_rels.append(
            f'<Relationship Id="rId{index}" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            f'Target="worksheets/sheet{index}.xml"/>'
        )

    files = {
        "[Content_Types].xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">{"".join(content_types)}</Types>'
        ),
        "_rels/.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
            'Target="xl/workbook.xml"/></Relationships>'
        ),
        "xl/workbook.xml": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f'<sheets>{"".join(workbook_sheets)}</sheets></workbook>'
        ),
        "xl/_rels/workbook.xml.rels": (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            f'{"".join(workbook_rels)}</Relationships>'
        ),
    }
    for index, (_, header, body) in enumerate(sheets, start=1):
        files[f"xl/worksheets/sheet{index}.xml"] = _sheet_xml(header, body)

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return path


def _rupiah(value: float) -> str:
    return "Rp" + f"{value:,.0f}".replace(",", ".")


def _bar_chart(summary: list[dict]) -> str:
    if not summary:
        return ""
    width, height, padding = 640, 220, 34
    peak = max(item["omzet"] for item in summary) or 1
    slot = (width - padding * 2) / len(summary)
    bars = []
    for index, item in enumerate(summary):
        bar_height = (item["omzet"] / peak) * (height - padding * 2)
        x = padding + index * slot + slot * 0.18
        y = height - padding - bar_height
        bars.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{slot * 0.64:.1f}" height="{bar_height:.1f}" '
            'rx="4" fill="#1dbf73"/>'
            f'<text x="{x + slot * 0.32:.1f}" y="{height - padding + 16:.1f}" text-anchor="middle" '
            f'font-size="11" fill="#5b6b7a">{escape(item["bulan"])}</text>'
        )
    return (
        f'<svg viewBox="0 0 {width} {height}" role="img" aria-label="Omzet per bulan" '
        f'style="width:100%;height:auto">{"".join(bars)}</svg>'
    )


def write_html(path: Path, rows: list[Row], summary: list[dict], products: list[dict]) -> Path:
    total_omzet = sum(row.omzet for row in rows)
    total_unit = sum(row.jumlah for row in rows)
    months = len(summary)
    month_rows = "".join(
        f"<tr><td>{escape(item['bulan'])}</td><td>{item['transaksi']}</td>"
        f"<td>{item['unit']}</td><td>{_rupiah(item['omzet'])}</td></tr>"
        for item in summary
    )
    product_rows = "".join(
        f"<tr><td>{escape(item['produk'])}</td><td>{item['unit']}</td><td>{_rupiah(item['omzet'])}</td></tr>"
        for item in products
    )
    document = f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Laporan Penjualan</title>
<style>
  :root {{ color-scheme: light; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 32px; font-family: "Segoe UI", system-ui, sans-serif; background: #f4f7f9; color: #16212b; }}
  .wrap {{ max-width: 900px; margin: 0 auto; }}
  header {{ margin-bottom: 24px; }}
  h1 {{ margin: 0 0 6px; font-size: 26px; }}
  p.meta {{ margin: 0; color: #5b6b7a; font-size: 14px; }}
  .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin: 24px 0; }}
  .card {{ background: #fff; border-radius: 12px; padding: 16px 18px; box-shadow: 0 1px 2px rgba(16,36,54,.08); }}
  .card span {{ display: block; font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: #5b6b7a; }}
  .card strong {{ font-size: 22px; }}
  section {{ background: #fff; border-radius: 12px; padding: 20px; margin-bottom: 20px; box-shadow: 0 1px 2px rgba(16,36,54,.08); }}
  h2 {{ margin: 0 0 12px; font-size: 16px; letter-spacing: .04em; text-transform: uppercase; color: #35485a; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  th, td {{ text-align: left; padding: 8px 6px; border-bottom: 1px solid #e5ecf1; }}
  th {{ color: #5b6b7a; font-weight: 600; font-size: 12px; text-transform: uppercase; letter-spacing: .06em; }}
  td:not(:first-child), th:not(:first-child) {{ text-align: right; }}
  footer {{ color: #5b6b7a; font-size: 12px; text-align: center; margin-top: 12px; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Laporan Penjualan</h1>
    <p class="meta">Dibuat otomatis oleh laporan.py pada {datetime.now().strftime('%d %B %Y %H:%M')}</p>
  </header>
  <div class="cards">
    <div class="card"><span>Omzet</span><strong>{_rupiah(total_omzet)}</strong></div>
    <div class="card"><span>Unit terjual</span><strong>{total_unit}</strong></div>
    <div class="card"><span>Transaksi</span><strong>{len(rows)}</strong></div>
    <div class="card"><span>Rata-rata / bulan</span><strong>{_rupiah(total_omzet / months if months else 0)}</strong></div>
  </div>
  <section>
    <h2>Omzet per bulan</h2>
    {_bar_chart(summary)}
    <table><thead><tr><th>Bulan</th><th>Transaksi</th><th>Unit</th><th>Omzet</th></tr></thead>
    <tbody>{month_rows}</tbody></table>
  </section>
  <section>
    <h2>Produk teratas</h2>
    <table><thead><tr><th>Produk</th><th>Unit</th><th>Omzet</th></tr></thead><tbody>{product_rows}</tbody></table>
  </section>
  <footer>Dibuat dengan laporan.py - tanpa dependensi pihak ketiga.</footer>
</div>
</body>
</html>
"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(document, encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rekap penjualan CSV -> XLSX + HTML")
    parser.add_argument("--input", required=True, help="File CSV penjualan")
    parser.add_argument("--xlsx", default="rekap-penjualan.xlsx")
    parser.add_argument("--html", default="laporan-penjualan.html")
    parser.add_argument("--top", type=int, default=5)
    args = parser.parse_args(argv)

    result = read_sales(Path(args.input))
    if result.errors:
        print("Data bermasalah, laporan tidak dibuat:", file=sys.stderr)
        for error in result.errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    summary = monthly_summary(result.rows)
    products = top_products(result.rows, args.top)

    write_xlsx(
        Path(args.xlsx),
        [
            (
                "Data",
                ["Tanggal", "Produk", "Jumlah", "Harga", "Omzet"],
                [[row.tanggal.isoformat(), row.produk, row.jumlah, row.harga, row.omzet] for row in result.rows],
            ),
            (
                "Rekap Bulanan",
                ["Bulan", "Transaksi", "Unit", "Omzet"],
                [[item["bulan"], item["transaksi"], item["unit"], item["omzet"]] for item in summary],
            ),
        ],
    )
    write_html(Path(args.html), result.rows, summary, products)

    total = sum(row.omzet for row in result.rows)
    print(f"{len(result.rows)} baris diproses, {len(summary)} bulan, omzet {_rupiah(total)}")
    print(f"xlsx: {args.xlsx}")
    print(f"html: {args.html}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
