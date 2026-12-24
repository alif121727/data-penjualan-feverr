"""Riset pasar Fiverr memakai MCP resmi (data publik), bukan scraping.

Untuk tiap topik: cari seller yang cocok dengan brief, lalu tarik overview (rating,
jumlah review, daftar Gig, harga awal, kategori). Hasil disimpan sebagai bukti mentah
plus ringkasan statistik.

    python3 scripts/market_research.py                      # semua topik di config
    python3 scripts/market_research.py --topic website-umkm
    python3 scripts/market_research.py --brief "custom excel dashboard" --slug excel-dash

Output:
    research/opportunities/raw/YYYY-MM-DD-<slug>.json
    research/opportunities/YYYY-MM-DD-summary.md
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fiverr_mcp import AuthRequired, FiverrMCP, MCPError  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TOPICS_PATH = ROOT / "config" / "research-topics.json"
SELLER_LINE = re.compile(r"found\s+(\d+)\s+sellers?:\s*(.+)", re.IGNORECASE)


def parse_sellers(text: str) -> list[str]:
    match = SELLER_LINE.search(text or "")
    if not match:
        return []
    return [name.strip() for name in match.group(2).split(",") if name.strip()]


def resource_payload(result: dict) -> dict:
    """Ambil payload JSON dari blok resource (overview Fiverr memakai resource, bukan text)."""
    for item in result.get("content") or []:
        if isinstance(item, dict) and item.get("type") == "resource":
            text = ((item.get("resource") or {}).get("text")) or ""
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                continue
    return {}


def seller_record(client: FiverrMCP, username: str) -> dict:
    record: dict = {"username": username}
    try:
        overview = resource_payload(client.call_tool("get_freelancer_overview", {"username": username}))
    except (MCPError, AuthRequired) as exc:
        record["error"] = str(exc)
        return record
    summary = overview.get("reviewSummary") or {}
    record["reviews"] = {
        "average": summary.get("averageScore"),
        "total": summary.get("totalReviews"),
        "communication": summary.get("communicationScore"),
        "quality": summary.get("qualityOfDeliveryScore"),
        "value": summary.get("valueForMoneyScore"),
    }
    gigs = []
    for gig in overview.get("gigs") or []:
        price = (gig.get("startingPrice") or {}).get("amount")
        rating = gig.get("rating") or {}
        gigs.append(
            {
                "title": gig.get("title"),
                "slug": gig.get("slug"),
                "category": gig.get("categoryName"),
                "starting_price_usd": float(price) if price is not None else None,
                "rating": rating.get("score"),
                "rating_count": rating.get("count"),
            }
        )
    record["gigs"] = gigs
    return record


def topic_stats(sellers: list[dict]) -> dict:
    prices = [g["starting_price_usd"] for s in sellers for g in s.get("gigs") or [] if g.get("starting_price_usd")]
    reviews = [s["reviews"]["total"] for s in sellers if (s.get("reviews") or {}).get("total")]
    averages = [s["reviews"]["average"] for s in sellers if (s.get("reviews") or {}).get("average")]
    categories: dict[str, int] = {}
    for seller in sellers:
        for gig in seller.get("gigs") or []:
            name = gig.get("category") or "unknown"
            categories[name] = categories.get(name, 0) + 1
    return {
        "sellers": len(sellers),
        "gigs": sum(len(s.get("gigs") or []) for s in sellers),
        "price_min_usd": min(prices) if prices else None,
        "price_median_usd": statistics.median(prices) if prices else None,
        "price_max_usd": max(prices) if prices else None,
        "median_reviews": statistics.median(reviews) if reviews else None,
        "average_rating": round(statistics.mean(averages), 2) if averages else None,
        "categories": dict(sorted(categories.items(), key=lambda item: -item[1])),
    }


def research_topic(client: FiverrMCP, slug: str, brief: str, focus: str, max_sellers: int) -> dict:
    found = client.call_tool_text("find_freelancers", {"brief": brief, "client_id": "data-penjualan-feverr"})
    if found["is_error"]:
        raise MCPError(f"find_freelancers gagal untuk '{brief}'")
    usernames = parse_sellers(found["text"])[:max_sellers]
    sellers = [seller_record(client, name) for name in usernames]
    return {
        "topic": slug,
        "category_focus": focus,
        "brief": brief,
        "collected_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": "Fiverr MCP: find_freelancers + get_freelancer_overview (data publik)",
        "sellers": sellers,
        "stats": topic_stats(sellers),
    }


def write_summary(reports: list[dict], path: Path) -> None:
    lines = ["# Ringkasan Riset Pasar Fiverr", "", f"Tanggal: {datetime.now(timezone.utc).date().isoformat()}", ""]
    lines.append("Sumber: Fiverr MCP resmi (pencarian seller + overview publik). Harga adalah harga awal Gig dalam USD.")
    lines.append("")
    lines += [
        "| Topik | Seller | Gig | Harga min | Median | Harga max | Median review | Rating rata-rata |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for report in reports:
        s = report["stats"]
        lines.append(
            f"| {report['topic']} | {s['sellers']} | {s['gigs']} | ${s['price_min_usd'] or '-'} | "
            f"${s['price_median_usd'] or '-'} | ${s['price_max_usd'] or '-'} | {s['median_reviews'] or '-'} | "
            f"{s['average_rating'] or '-'} |"
        )
    lines.append("")
    for report in reports:
        lines += [f"## {report['topic']}", "", f"Brief: _{report['brief']}_", ""]
        for seller in report["sellers"]:
            reviews = seller.get("reviews") or {}
            head = f"- **{seller['username']}** — rating {reviews.get('average') or '-'}, {reviews.get('total') or 0} review"
            lines.append(head)
            for gig in (seller.get("gigs") or [])[:3]:
                lines.append(
                    f"  - ${gig['starting_price_usd'] or '-'} · {gig['category'] or '-'} · "
                    f"{gig['title'] or '-'} (rating {gig['rating'] or '-'} dari {gig['rating_count'] or 0})"
                )
        lines.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Riset pasar Fiverr lewat MCP")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--topic", default=None, help="Slug topik dari config/research-topics.json")
    parser.add_argument("--brief", default=None, help="Brief bebas untuk topik ad-hoc")
    parser.add_argument("--slug", default=None, help="Slug untuk topik ad-hoc")
    parser.add_argument("--max-sellers", type=int, default=5)
    args = parser.parse_args(argv)

    root = Path(args.root)
    if args.brief:
        if not args.slug:
            parser.error("--brief butuh --slug")
        topics = [{"slug": args.slug, "brief": args.brief, "category_focus": "ad-hoc"}]
    else:
        config = json.loads((root / "config" / "research-topics.json").read_text(encoding="utf-8"))
        topics = config["topics"]
        if args.topic:
            topics = [t for t in topics if t["slug"] == args.topic]
            if not topics:
                parser.error(f"topik '{args.topic}' tidak ada di config")

    client = FiverrMCP(timeout=90)
    client.initialize()
    day = datetime.now(timezone.utc).date().isoformat()
    reports = []
    for topic in topics:
        report = research_topic(client, topic["slug"], topic["brief"], topic.get("category_focus", ""), args.max_sellers)
        raw_path = root / "research" / "opportunities" / "raw" / f"{day}-{topic['slug']}.json"
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        raw_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        reports.append(report)
        s = report["stats"]
        print(f"{topic['slug']}: {s['sellers']} seller, {s['gigs']} gig, median ${s['price_median_usd'] or '-'} -> {raw_path.relative_to(root)}")

    summary_path = root / "research" / "opportunities" / f"{day}-summary.md"
    write_summary(reports, summary_path)
    print(f"ringkasan: {summary_path.relative_to(root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
