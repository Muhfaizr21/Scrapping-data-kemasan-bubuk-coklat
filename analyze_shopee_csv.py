#!/usr/bin/env python3
"""Aggregate user-exported Shopee CSV/JSON for chocolate powder vs RTD analysis.

Usage:
  python3 analyze_shopee_csv.py data/sample_format_simulasi.csv --out data/summary.json
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

MAX_FILE_BYTES = 10 * 1024 * 1024  # 10 MB guard
MAX_ROWS = 50_000

INSTANT_KEYWORDS = (
    "instan",
    "instant",
    "3in1",
    "3 in 1",
    "hot cocoa",
    "hot chocolate",
    "drinking chocolate",
    "chocolatos",
    "beng-beng",
    "beng beng",
    "sachet",
    "renceng",
    "siap seduh",
    "premix",
    "bubuk minuman",
    "minuman rasa",
)
PURE_COCOA_KEYWORDS = (
    "cocoa powder",
    "pure cocoa",
    "unsweetened",
    "coklat bubuk",
    "cokelat bubuk",
    "kakao",
    "bensdorp",
    "windmolen",
    "tulip",
    "bordeaux",
    "burgundy",
    "df760",
    "df720",
    "murni",
    "baking",
)
KNOWN_SHOP_TYPES = {
    "shopee mall": "Shopee Mall",
    "mall": "Shopee Mall",
    "star+": "Star+",
    "star plus": "Star+",
    "star": "Star",
    "reguler": "Reguler",
    "regular": "Reguler",
}


def parse_idr_number(raw: Any) -> float | None:
    """Parse Indonesian price strings such as 'Rp24.500', '24500', or '24,500'."""
    if raw is None or isinstance(raw, bool):
        return None
    if isinstance(raw, (int, float)):
        return float(raw) if math.isfinite(raw) and raw >= 0 else None

    text = str(raw).strip().lower()
    if not text:
        return None
    text = text.replace("rp", "").replace("idr", "").replace(" ", "")
    # Treat '.' as thousands separator when pattern matches e.g. 12.500 or 1.250.000
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", text):
        text = text.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", text):
        text = text.replace(",", "")
    else:
        text = text.replace(",", ".")

    match = re.search(r"\d+(\.\d+)?", text)
    if not match:
        return None
    val = float(match.group(0))
    return val if math.isfinite(val) and val >= 0 else None


def parse_sold_count(raw: Any) -> int | None:
    """Parse Shopee sold labels: '10RB+ terjual', '8,4rb', '1.2k', '250 terjual'."""
    if raw is None or isinstance(raw, bool):
        return None
    if isinstance(raw, (int, float)):
        return int(round(raw)) if math.isfinite(raw) and raw >= 0 else None

    text = str(raw).strip().lower()
    if not text:
        return None
    text = text.replace("terjual", "").replace("sold", "").replace("+", "").strip()

    multiplier = 1
    if "jt" in text or "juta" in text or text.endswith("m"):
        multiplier = 1_000_000
        text = re.sub(r"(juta|jt|m)", "", text).strip()
    elif "rb" in text or "ribu" in text or text.endswith("k"):
        multiplier = 1_000
        text = re.sub(r"(ribu|rb|k)", "", text).strip()

    num = parse_idr_number(text)
    if num is None:
        return None
    total = int(round(num * multiplier))
    return total if total >= 0 else None


def classify_category(raw_cat: Any, title: str) -> str:
    cat = str(raw_cat or "").strip().lower()
    if cat in {"instan", "instant", "minuman", "3in1", "coklat instan", "cokelat instan"}:
        return "instan"
    if cat in {"bubuk", "cocoa", "cocoa powder", "coklat bubuk", "cokelat bubuk", "murni", "pure"}:
        return "bubuk"

    lower_title = title.lower()
    inst_score = sum(1 for kw in INSTANT_KEYWORDS if kw in lower_title)
    pure_score = sum(1 for kw in PURE_COCOA_KEYWORDS if kw in lower_title)
    if pure_score > inst_score:
        return "bubuk"
    if inst_score > pure_score:
        return "instan"
    return "lainnya"


def normalize_shop_type(raw: Any) -> str:
    key = str(raw or "").strip().lower()
    return KNOWN_SHOP_TYPES.get(key, "Reguler")


def sanitize_text(raw: Any, max_len: int = 160) -> str:
    text = str(raw or "").strip()
    text = re.sub(r"[\x00-\x1f\x7f]+", " ", text)
    # Neutralize CSV/spreadsheet formula prefixes if re-exported downstream
    if text[:1] in {"=", "+", "-", "@", "\t", "\r"}:
        text = "'" + text
    return text[:max_len]


def load_rows(path: Path) -> list[dict[str, Any]]:
    size = path.stat().st_size
    if size > MAX_FILE_BYTES:
        raise ValueError(f"File terlalu besar ({size} bytes). Batas aman: {MAX_FILE_BYTES} bytes.")

    suffix = path.suffix.lower()
    if suffix == ".json":
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
        if isinstance(payload, dict) and isinstance(payload.get("items"), list):
            rows = payload["items"]
        elif isinstance(payload, list):
            rows = payload
        else:
            raise ValueError("JSON harus berupa list object atau object dengan key 'items'.")
        return [r for r in rows[:MAX_ROWS] if isinstance(r, dict)]

    if suffix == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = []
            for idx, row in enumerate(reader):
                if idx >= MAX_ROWS:
                    break
                rows.append({(k or "").strip().lower(): v for k, v in row.items()})
            return rows

    raise ValueError(f"Format tidak didukung: {suffix}. Gunakan .csv atau .json.")


def aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    valid_items: list[dict[str, Any]] = []
    skipped = 0

    for row in rows:
        title = sanitize_text(row.get("title") or row.get("name") or row.get("produk") or "")
        price = parse_idr_number(row.get("price") or row.get("harga"))
        sold = parse_sold_count(row.get("sold") or row.get("terjual"))
        if not title or price is None or sold is None:
            skipped += 1
            continue

        category = classify_category(row.get("category") or row.get("kategori"), title)
        brand = sanitize_text(row.get("brand") or row.get("merek") or title.split()[0], 60)
        rating_raw = parse_idr_number(row.get("rating"))
        rating = round(min(max(rating_raw, 0.0), 5.0), 2) if rating_raw is not None else None
        shop_type = normalize_shop_type(row.get("shop_type") or row.get("toko"))

        valid_items.append(
            {
                "title": title,
                "category": category,
                "brand": brand,
                "price": round(price, 2),
                "sold": sold,
                "gmv_estimate": round(price * sold, 2),
                "rating": rating,
                "shop_type": shop_type,
                "scraped_at": sanitize_text(row.get("scraped_at") or "", 32),
            }
        )

    by_category: dict[str, dict[str, Any]] = {}
    for cat in ("instan", "bubuk", "lainnya"):
        subset = [x for x in valid_items if x["category"] == cat]
        if not subset and cat == "lainnya":
            continue
        prices = [x["price"] for x in subset]
        sold_sum = sum(x["sold"] for x in subset)
        gmv_sum = sum(x["gmv_estimate"] for x in subset)
        by_category[cat] = {
            "sku_count": len(subset),
            "total_sold": sold_sum,
            "total_gmv_estimate": round(gmv_sum, 2),
            "avg_price": round(sum(prices) / len(prices), 2) if prices else 0.0,
            "min_price": min(prices) if prices else 0.0,
            "max_price": max(prices) if prices else 0.0,
        }

    brand_totals: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"brand": "", "category": "", "total_sold": 0, "total_gmv_estimate": 0.0, "sku_count": 0}
    )
    shop_totals: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"shop_type": "", "sku_count": 0, "total_sold": 0}
    )
    for item in valid_items:
        key = f"{item['category']}::{item['brand'].lower()}"
        b = brand_totals[key]
        b["brand"] = item["brand"]
        b["category"] = item["category"]
        b["total_sold"] += item["sold"]
        b["total_gmv_estimate"] = round(b["total_gmv_estimate"] + item["gmv_estimate"], 2)
        b["sku_count"] += 1

        s = shop_totals[item["shop_type"]]
        s["shop_type"] = item["shop_type"]
        s["sku_count"] += 1
        s["total_sold"] += item["sold"]

    top_brands = sorted(brand_totals.values(), key=lambda x: x["total_sold"], reverse=True)[:10]
    top_skus = sorted(valid_items, key=lambda x: x["sold"], reverse=True)[:10]

    return {
        "valid_rows": len(valid_items),
        "skipped_rows": skipped,
        "by_category": by_category,
        "shop_distribution": sorted(shop_totals.values(), key=lambda x: x["total_sold"], reverse=True),
        "top_brands": top_brands,
        "top_skus": top_skus,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Agregator CSV/JSON data Shopee coklat bubuk vs RTD.")
    parser.add_argument("input", type=Path, help="Path file .csv atau .json hasil export/scrape")
    parser.add_argument("--out", type=Path, default=None, help="Opsional: path output JSON ringkasan")
    args = parser.parse_args()

    if not args.input.is_file():
        print(f"Error: file tidak ditemukan: {args.input}", file=sys.stderr)
        return 1

    rows = load_rows(args.input)
    summary = aggregate(rows)

    print(f"Input: {args.input} | Valid: {summary['valid_rows']} baris | Dilewati: {summary['skipped_rows']} baris")
    for cat in ("instan", "bubuk", "lainnya"):
        if cat not in summary["by_category"]:
            continue
        info = summary["by_category"][cat]
        label = {"instan": "Coklat Instan", "bubuk": "Coklat Bubuk", "lainnya": "Lainnya"}[cat]
        print(
            f"- {label:12s} | SKU: {info['sku_count']:2d} | Terjual: {info['total_sold']:>8,d} "
            f"| Est. GMV: Rp{info['total_gmv_estimate']:>14,.0f} | Rata2 Harga: Rp{info['avg_price']:>9,.0f}"
        )

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Ringkasan JSON disimpan ke: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
