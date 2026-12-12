"""Model pages carry a Product node whose AggregateOffer matches the visible price table.

Unit part: product_ld() and inject_ld() on a stub page.
Dist part: every /models/<slug>/ page in dist has one Product with a brand, a
lowPrice and highPrice shown in the table, and an offerCount equal to the
ItemList of offers on the same page.
"""
import html as _html
import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import schema_ld  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
errors = []


def ld_script(obj):
    raw = json.dumps(obj, ensure_ascii=False).replace("<", "\\u003c")
    return f'<script type="application/ld+json">{raw}</script>'


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


# ---- unit ----
with tempfile.TemporaryDirectory() as tmp:
    g = {
        "SITE_URL": "https://vidfare.com",
        "OG_IMAGE": "https://vidfare.com/og.png",
        "DIST": tmp,
        "ld_script": ld_script,
        "money": lambda v: f"${v:.3f}",
    }
    rows = [
        {"id": "a", "model": "m", "platform": "P1", "usd_per_second": 0.05},
        {"id": "b", "model": "m", "platform": "P2", "usd_per_second": 0.30},
        {"id": "a", "model": "m", "platform": "P1", "usd_per_second": 0.05},
        {"id": "c", "model": "m", "platform": "P3", "usd_per_second": None},
    ]
    node = schema_ld.product_ld(g, "/models/m/", {"name": "Model M", "maker": "Maker"}, rows, "desc")
    off = node["offers"]
    if node["@type"] != "Product" or node["name"] != "Model M" or node["brand"] != {"@type": "Brand", "name": "Maker"}:
        errors.append(f"unit: bad product node {node}")
    if (off["lowPrice"], off["highPrice"], off["offerCount"]) != ("0.050", "0.300", 2):
        errors.append(f"unit: bad AggregateOffer {off}")
    if off["priceSpecification"]["unitText"] != "second of video":
        errors.append("unit: missing per-second unit")
    if schema_ld.product_ld(g, "/models/m/", {"name": "M"}, [], "d") is not None:
        errors.append("unit: empty rows should give no Product")
    page = Path(tmp) / "models" / "m"
    page.mkdir(parents=True)
    (page / "index.html").write_text("<html><head><title>t</title></head><body></body></html>", encoding="utf-8")
    schema_ld.inject_ld(g, "/models/m/", node)
    out = (page / "index.html").read_text(encoding="utf-8")
    if out.count("application/ld+json") != 1 or out.index("ld+json") > out.index("</head>"):
        errors.append("unit: inject_ld did not add one block in <head>")

# ---- dist ----
prices = json.loads((ROOT / "data" / "prices.json").read_text(encoding="utf-8"))
model_pages = sorted((ROOT / "dist" / "models").glob("*/index.html"))
if not model_pages:
    errors.append("dist: no model pages found")
for fp in model_pages:
    slug = fp.parent.name
    src = fp.read_text(encoding="utf-8")
    blocks = []
    for m in LD.finditer(src):
        try:
            blocks.append(json.loads(m.group(1)))
        except json.JSONDecodeError as exc:
            errors.append(f"{slug}: JSON-LD does not parse ({exc})")
    nodes = [n for b in blocks for n in walk(b)]
    products = [n for n in nodes if n.get("@type") == "Product"]
    if len(products) != 1:
        errors.append(f"{slug}: {len(products)} Product nodes, want 1")
        continue
    p = products[0]
    want_maker = (prices["models"].get(slug) or {}).get("maker")
    if want_maker and (p.get("brand") or {}).get("name") != want_maker:
        errors.append(f"{slug}: brand {p.get('brand')} != {want_maker}")
    for key in ("name", "description", "url", "image", "offers"):
        if not p.get(key):
            errors.append(f"{slug}: Product.{key} missing")
    off = p.get("offers") or {}
    lists = [n for n in nodes if n.get("@type") == "ItemList" and "prices per second" in (n.get("name") or "")]
    if lists and off.get("offerCount") != lists[0].get("numberOfItems"):
        errors.append(f"{slug}: offerCount {off.get('offerCount')} != ItemList {lists[0].get('numberOfItems')}")
    body = _html.unescape(re.sub(r"<script.*?</script>", "", src, flags=re.S))
    for key in ("lowPrice", "highPrice"):
        if f"${off.get(key)}" not in body:
            errors.append(f"{slug}: {key} ${off.get(key)} not shown on the page")
    h1 = re.search(r"<h1>(.*?)</h1>", src, re.S)
    if h1 and not _html.unescape(h1.group(1)).startswith(p.get("name", "")):
        errors.append(f"{slug}: Product.name {p.get('name')!r} not in h1")

if errors:
    print("\n".join(errors))
    raise SystemExit(1)
print(f"ok Product schema on {len(model_pages)} model pages")
