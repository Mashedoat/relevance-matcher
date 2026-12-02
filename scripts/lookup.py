"""Deterministic lookups for the strategic-relevance-matcher skill.

Everything here is a join or a count over the user's own lists. Nothing is inferred.
Standard library only.

    python scripts/lookup.py --lists <dir> check
    python scripts/lookup.py --lists <dir> pages AP01 AP05 ...
    python scripts/lookup.py --lists <dir> clusters --line BL1 T01 T03 ...

The lists directory holds five CSV files; see lists-example/ and SKILL.md.
"""
import argparse
import csv
import sys
from pathlib import Path

FILES = {
    "lines": ("business_lines.csv", ["id", "name", "sells"]),
    "pages": ("application_pages.csv", ["id", "title", "business_line", "products"]),
    "products": ("products.csv", ["id", "name", "business_line", "cluster"]),
    "clusters": ("clusters.csv", ["id", "name", "business_line", "tags"]),
    "tags": ("attribute_tags.csv", ["id", "name", "scarcity"]),
}


def load(folder):
    data = {"_ids": []}
    for key, (name, columns) in FILES.items():
        path = Path(folder) / name
        if not path.exists():
            data[key] = None
            continue
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        missing = [c for c in columns if rows and c not in rows[0]]
        if missing:
            sys.exit(f"{name}: missing column(s) {', '.join(missing)}")
        # a repeated id would silently overwrite the earlier row below, so remember it for check
        seen = set()
        for n, r in enumerate(rows, start=2):
            rid = r["id"].strip()
            if not rid:
                data["_ids"].append(f"{name} line {n} has an empty id")
            elif rid in seen:
                data["_ids"].append(f"{name} line {n} repeats id {rid}")
            seen.add(rid)
        data[key] = {r["id"].strip(): r for r in rows if r["id"].strip()}
    return data


def split(cell):
    return [x.strip() for x in (cell or "").split(";") if x.strip()]


def need(data, *keys):
    absent = [FILES[k][0] for k in keys if data[k] is None]
    if absent:
        sys.exit("cannot run this step: missing " + ", ".join(absent))


def cmd_check(data):
    for key, (name, _) in FILES.items():
        print(f"{name}: {'missing' if data[key] is None else str(len(data[key])) + ' rows'}")
    problems = list(data["_ids"])
    lines = data["lines"] or {}
    if data["pages"] and data["products"]:
        for p in data["pages"].values():
            for pid in split(p["products"]):
                if pid not in data["products"]:
                    problems.append(f"page {p['id']} names unknown product {pid}")
                elif data["products"][pid]["business_line"].strip() != p["business_line"].strip():
                    problems.append(f"page {p['id']} is in {p['business_line'].strip()} but its product {pid} "
                                    f"is in {data['products'][pid]['business_line'].strip()}")
    for key in ("pages", "products", "clusters"):
        for r in (data[key] or {}).values():
            if lines and r["business_line"].strip() not in lines:
                problems.append(f"{FILES[key][0]} {r['id']} names unknown business line {r['business_line']}")
    if data["products"] and data["clusters"]:
        for r in data["products"].values():
            cluster = data["clusters"].get(r["cluster"].strip())
            if r["cluster"].strip() and cluster is None:
                problems.append(f"product {r['id']} names unknown cluster {r['cluster']}")
            elif cluster and cluster["business_line"].strip() != r["business_line"].strip():
                problems.append(f"product {r['id']} is in {r['business_line'].strip()} but its cluster "
                                f"{cluster['id']} is in {cluster['business_line'].strip()}")
    if data["clusters"] and data["tags"]:
        for c in data["clusters"].values():
            for t in split(c["tags"]):
                if t not in data["tags"]:
                    problems.append(f"cluster {c['id']} names unknown tag {t}")
    for r in (data["tags"] or {}).values():
        if r["scarcity"].strip() not in ("differentiated", "commodity", "unknown"):
            problems.append(f"tag {r['id']} has scarcity '{r['scarcity']}' (use differentiated, commodity or unknown)")
    print("problems:", len(problems))
    for p in problems:
        print("  -", p)
    print("broad view possible:", bool(data["lines"] and data["pages"] and data["products"]))
    print("deep view possible:", bool(data["clusters"] and data["tags"] and data["products"]))


def cmd_pages(data, ids):
    need(data, "lines", "pages", "products")
    by_line = {}
    for pid in ids:
        page = data["pages"].get(pid)
        if page is None:
            print(f"{pid}: NOT IN THE LISTS")
            continue
        line = page["business_line"].strip()
        names = [f"{x} {data['products'][x]['name']}" if x in data["products"] else f"{x} (not in products.csv)"
                 for x in split(page["products"])]
        print(f"{pid} {page['title']} -> {line} {data['lines'][line]['name']}: " + "; ".join(names))
        by_line.setdefault(line, []).append(pid)
    print("lines backed by these pages:")
    for line, pages in sorted(by_line.items()):
        print(f"  {line} {data['lines'][line]['name']}: {', '.join(pages)}")
    untouched = sorted(set(data["lines"]) - set(by_line))
    print("lines with no page picked:", ", ".join(untouched) if untouched else "none")


def cmd_clusters(data, line, tags):
    need(data, "clusters", "tags", "products")
    unknown = [t for t in tags if t not in data["tags"]]
    for t in unknown:
        print(f"{t}: NOT IN THE LISTS")
    tags = [t for t in tags if t in data["tags"]]
    in_line = [c for c in data["clusters"].values() if c["business_line"].strip() == line]
    if not in_line:
        sys.exit(f"no clusters listed for business line {line}")
    hit = 0
    for c in in_line:
        matched = [t for t in split(c["tags"]) if t in tags]
        if not matched:
            print(f"{c['id']} {c['name']}: no tag matched")
            continue
        hit += 1
        products = [p["id"] for p in data["products"].values() if p["cluster"].strip() == c["id"]]
        labelled = [f"{t} {data['tags'][t]['name']} ({data['tags'][t]['scarcity'].strip()})" for t in matched]
        print(f"{c['id']} {c['name']}: " + "; ".join(labelled) + " | products: " + ", ".join(products))
    print(f"clusters hit in {line}: {hit} of {len(in_line)}")
    if len(in_line) < 3:
        print("note: fewer than 3 clusters in this line, so the share hit says nothing about breadth")
    used = {t for c in in_line for t in split(c["tags"])}
    unserved = [t for t in tags if t not in used]
    print("tags asked for that no cluster in this line carries:", ", ".join(unserved) if unserved else "none")
    for kind in ("differentiated", "commodity", "unknown"):
        names = [t for t in tags if t in used and data["tags"][t]["scarcity"].strip() == kind]
        print(f"matched tags marked {kind}: {', '.join(names) if names else 'none'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lists", default="lists", help="folder holding the five CSV files")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="validate the lists and say which views they support")
    p = sub.add_parser("pages", help="application pages -> products -> business lines")
    p.add_argument("ids", nargs="+")
    c = sub.add_parser("clusters", help="property tags -> capability clusters within one business line")
    c.add_argument("--line", required=True)
    c.add_argument("tags", nargs="+")
    args = ap.parse_args()
    data = load(args.lists)
    if args.cmd == "check":
        cmd_check(data)
    elif args.cmd == "pages":
        cmd_pages(data, args.ids)
    else:
        cmd_clusters(data, args.line, args.tags)


if __name__ == "__main__":
    main()
