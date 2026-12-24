"""Hitung skor kelayakan peluang jasa (bobot tetap) dari penilaian per faktor.

    python3 scripts/score_opportunities.py --input research/opportunities/2026-12-24-scores.json

Format input:
{
  "opportunities": [
    {"slug": "otomasi-excel-python", "name": "Otomasi laporan Excel",
     "scores": {"demand": 85, "competition": 60, "capability": 90,
                "margin": 55, "speed": 85, "differentiation": 75, "risk": 70},
     "evidence": "median review seller 154", "notes": "harga median $40"}
  ]
}
Skor 0-100 untuk setiap faktor; faktor `risk` berarti skor risiko (100 = risiko sangat rendah).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

WEIGHTS = {
    "demand": 25,
    "competition": 15,
    "capability": 20,
    "margin": 15,
    "speed": 10,
    "differentiation": 10,
    "risk": 5,
}
BANDS = ((80, "prioritas tinggi"), (65, "layak dikembangkan"), (50, "perlu riset tambahan"))
RISK_FLAG = 40


def score_opportunity(item: dict) -> dict:
    scores = item.get("scores") or {}
    missing = [factor for factor in WEIGHTS if factor not in scores]
    if missing:
        raise ValueError(f"{item.get('slug')}: faktor belum diisi -> {', '.join(missing)}")
    total = 0.0
    for factor, weight in WEIGHTS.items():
        value = scores[factor]
        if not isinstance(value, (int, float)) or not 0 <= value <= 100:
            raise ValueError(f"{item.get('slug')}: skor {factor} harus angka 0-100")
        total += value * weight / 100

    total = round(total, 1)
    label = next((text for limit, text in BANDS if total >= limit), "jangan diprioritaskan")
    flags = []
    if scores["risk"] < RISK_FLAG:
        flags.append("risiko tinggi, turunkan prioritas")
    return {
        "slug": item.get("slug"),
        "name": item.get("name"),
        "scores": scores,
        "total": total,
        "recommendation": label,
        "flags": flags,
        "evidence": item.get("evidence", ""),
        "notes": item.get("notes", ""),
    }


def rank(payload: dict) -> list[dict]:
    ranked = [score_opportunity(item) for item in payload.get("opportunities") or []]
    return sorted(ranked, key=lambda entry: -entry["total"])


def to_markdown(rows: list[dict]) -> str:
    lines = ["# Skor Peluang Jasa", ""]
    lines.append("Bobot: " + ", ".join(f"{factor} {weight}" for factor, weight in WEIGHTS.items()))
    lines.append("")
    lines.append("| Peringkat | Peluang | Skor | Rekomendasi | Catatan |")
    lines.append("| --- | --- | --- | --- | --- |")
    for position, row in enumerate(rows, start=1):
        note = row["flags"][0] if row["flags"] else row["notes"]
        lines.append(f"| {position} | {row['name']} (`{row['slug']}`) | {row['total']} | {row['recommendation']} | {note} |")
    lines.append("")
    for row in rows:
        lines.append(f"## {row['name']}")
        lines.append("")
        lines.append("- Faktor: " + ", ".join(f"{factor}={value}" for factor, value in row["scores"].items()))
        if row["evidence"]:
            lines.append(f"- Bukti: {row['evidence']}")
        if row["notes"]:
            lines.append(f"- Catatan: {row['notes']}")
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Skor kelayakan peluang jasa Fiverr")
    parser.add_argument("--input", required=True)
    parser.add_argument("--out", default=None, help="Tulis tabel markdown ke file")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    rows = rank(payload)

    if args.out:
        Path(args.out).write_text(to_markdown(rows), encoding="utf-8")
        print(f"ditulis: {args.out}")
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        for row in rows:
            flag = f" ({row['flags'][0]})" if row["flags"] else ""
            print(f"{row['total']:>5}  {row['slug']:<24} {row['recommendation']}{flag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
