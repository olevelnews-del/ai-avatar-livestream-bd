#!/usr/bin/env python3
"""Import many products from CSV into the product knowledge base.

The China-style system this is modelled on held ~13,000 product
descriptions; this importer is how you grow ours to thousands of rows
without hand-editing JSON. See docs/PRODUCT-KB.md for the schema.

Usage:
    python src/import_products.py config/products.sample.csv
    python src/import_products.py my-products.csv --out config/product-kb.json
    python src/import_products.py my-products.csv --merge-products

CSV columns (header row required):
    id,name,price,offer,sizes,delivery,cod,whatsapp,keywords,
    faq_use,faq_delivery_note,...   (any faq_* column becomes an FAQ entry)
- sizes and keywords are semicolon-separated:  ৮ ইঞ্চি;১০ ইঞ্চি
- cod: yes/no (also true/false, হ্যাঁ/না)
- faq_<topic> cell = spoken answer; keywords are derived from the topic
  plus the product keywords, refine later in the JSON if needed.
"""
import argparse
import csv
import io
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

_TRUE = {"yes", "true", "1", "y", "হ্যাঁ", "ha", "hyan"}


def _split(value):
    return [v.strip() for v in (value or "").split(";") if v.strip()]


def _slug(text, fallback):
    slug = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return slug or fallback


def rows_to_kb(rows):
    """CSV DictReader rows -> {"products": [...]} knowledge base."""
    products, seen = [], set()
    for i, row in enumerate(rows, start=1):
        name = (row.get("name") or "").strip()
        if not name:
            continue
        pid = (row.get("id") or "").strip() or _slug(name, f"product-{i}")
        base, n = pid, 2
        while pid in seen:            # keep ids unique, never drop a row
            pid = f"{base}-{n}"
            n += 1
        seen.add(pid)
        faq = []
        for col, value in row.items():
            if col and col.startswith("faq_") and (value or "").strip():
                topic = col[4:].strip() or "info"
                faq.append({"id": topic,
                            "keywords": [topic.replace("_", " ")],
                            "answer": value.strip()})
        products.append({
            "id": pid,
            "name": name,
            "example": "উদাহরণ" in name or "example" in name.lower(),
            "price": (row.get("price") or "").strip(),
            "offer": (row.get("offer") or "").strip(),
            "sizes": _split(row.get("sizes")),
            "delivery": (row.get("delivery") or "").strip(),
            "cod": (row.get("cod") or "").strip().lower() in _TRUE,
            "whatsapp": (row.get("whatsapp") or "").strip(),
            "keywords": _split(row.get("keywords")),
            "faq": faq,
        })
    return {"products": products}


def parse_csv_text(text):
    return rows_to_kb(csv.DictReader(io.StringIO(text)))


def merge_into_products(kb, products_path):
    """Add KB products missing from products.json as library-loop products."""
    data = json.loads(products_path.read_text(encoding="utf-8"))
    existing = {p.get("id") for p in data.get("products", [])}
    added = 0
    for p in kb["products"]:
        if p["id"] in existing:
            continue
        data["products"].append({
            "id": p["id"], "name": p["name"], "price": p["price"],
            "offer": p["offer"], "whatsapp": p["whatsapp"],
            "demo_media": "", "demo_caption": "Demo video এখানে চলবে",
            "prerendered_video": "", "use_script_library": True,
            "segments": [],
        })
        added += 1
    products_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return added


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv_file")
    ap.add_argument("--out", default=str(ROOT / "config" / "product-kb.json"))
    ap.add_argument("--merge-products", action="store_true",
                    help="also add missing products to config/products.json")
    args = ap.parse_args(argv)
    text = pathlib.Path(args.csv_file).read_text(encoding="utf-8-sig")
    kb = parse_csv_text(text)
    out = pathlib.Path(args.out)
    out.write_text(json.dumps(kb, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print(f"{len(kb['products'])} products -> {out}")
    if args.merge_products:
        added = merge_into_products(kb, ROOT / "config" / "products.json")
        print(f"{added} new products added to config/products.json "
              "(script-library loop; add demo/segments when ready)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
