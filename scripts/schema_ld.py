"""Shared JSON-LD builders: price offers per shown row, and page dates.

Every offer comes from a row that is shown on the same page, so the price in the
markup is the same string the reader sees (rate_money without the dollar sign).
"""
import json
import os

import page_dates as page_dates_mod


def page_dates(root):
    """First-published dates from data/page_dates.json (written by gen_page_dates.py)."""
    return {path: rec.get("published") for path, rec in page_dates_mod.load(root).items()}


def date_published(g, path):
    return page_dates_mod.published(g["ROOT"], path, g["TODAY"])


def date_modified(g, path):
    """Prefer the stored content-hash lastmod; fall back to a first-pass sitemap date."""
    stored = page_dates_mod.modified(g["ROOT"], path)
    if stored:
        return stored
    return g["SITEMAP_LASTMOD"].get(path) or g["LAST"]


def row_offer(g, r, fmt="rate_money"):
    name = g["models"].get(r["model"], {}).get("name", r["model"])
    res = g["shown_resolution"](r)
    tier = g["shown_tier"](r)
    price = g[fmt](r["usd_per_second"]).lstrip("$")
    desc = (f"Plan or tier: {tier}. Resolution: {res}. Audio: {g['audio_phrase'](r)}. "
            f"Variant: {r.get('variant') or 'not stated'}. Checked {r.get('checked')}.")
    legacy_text = g["legacy_label"](r) if "legacy_label" in g else ""
    if legacy_text:
        desc += f" {legacy_text}."
    offer = {
        "@type": "Offer",
        "name": (f"{name} (legacy {r['legacy_version']}) on {r['platform']}" if legacy_text
                 else f"{name} on {r['platform']}"),
        "itemOffered": {"@type": "Service", "name": (
            f"{name} (legacy {r['legacy_version']}) ({res}) video generation" if legacy_text
            else f"{name} ({res}) video generation")},
        "seller": {"@type": "Organization", "name": r["platform"]},
        "price": price,
        "priceCurrency": "USD",
        "priceSpecification": {
            "@type": "UnitPriceSpecification",
            "price": price,
            "priceCurrency": "USD",
            "unitText": "second of video",
        },
        "description": desc,
    }
    if r.get("source_url"):
        offer["url"] = r["source_url"]
    return offer


def unique_rows(rows):
    """Priced rows in order, with duplicate rows dropped (same rule as offer_list)."""
    seen, out = set(), []
    for r in rows:
        if not r or r.get("usd_per_second") is None:
            continue
        key = r.get("id") or (r["model"], r["platform"], r.get("variant"), r.get("resolution"), r.get("plan"))
        if key in seen:
            continue
        seen.add(key)
        out.append(r)
    return out


def offer_list(g, path, name, rows, fmt="rate_money"):
    """ItemList of Offers, one per shown row, in the page's order. Duplicate rows are dropped."""
    items = [row_offer(g, r, fmt) for r in unique_rows(rows)]
    if not items:
        return None
    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": name,
        "url": g["SITE_URL"] + path,
        "numberOfItems": len(items),
        "itemListElement": [
            {"@type": "ListItem", "position": i, "item": o} for i, o in enumerate(items, 1)
        ],
    }


def _walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from _walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from _walk(v)


def stamp_dates(g, path, html, title, desc):
    """Add datePublished/dateModified to the page's WebPage node, or add a WebPage node."""
    import re
    pub, mod = date_published(g, path), date_modified(g, path)
    pat = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
    done = False

    def fix(m):
        nonlocal done
        obj = json.loads(m.group(1))
        changed = False
        for o in _walk(obj):
            t = o.get("@type")
            if t == "WebPage" or (isinstance(t, list) and "WebPage" in t):
                o.setdefault("datePublished", pub)
                o.setdefault("dateModified", mod)
                done = changed = True
        if not changed:
            return m.group(0)
        return g["ld_script"](obj)

    html = pat.sub(fix, html)
    if not done:
        node = {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "name": title,
            "description": desc,
            "url": g["SITE_URL"] + path,
            "datePublished": pub,
            "dateModified": mod,
            "author": g["EDITOR_LD"],
            "publisher": {"@type": "Organization", "@id": g["ORG_ID"], "name": g["BRAND"], "url": g["SITE_URL"] + "/"},
        }
        tag = g["ld_script"](node)
        html = html.replace("</head>", tag + "</head>", 1) if "</head>" in html else tag + html
    return html


def product_ld(g, path, model, rows, desc, fmt="money"):
    """Product node for a model page: the model as sold per second, with an AggregateOffer.

    lowPrice and highPrice are the cheapest and dearest rows in the page's price
    table, written the way the table writes them (fmt without the dollar sign).
    offerCount is the number of offers in the page's ItemList.
    """
    priced = unique_rows(rows)
    if not priced:
        return None
    lo = min(priced, key=lambda r: r["usd_per_second"])
    hi = max(priced, key=lambda r: r["usd_per_second"])
    low, high = g[fmt](lo["usd_per_second"]).lstrip("$"), g[fmt](hi["usd_per_second"]).lstrip("$")
    url = g["SITE_URL"] + path
    node = {
        "@context": "https://schema.org",
        "@type": "Product",
        "@id": url + "#product",
        "name": model["name"],
        "description": desc,
        "url": url,
        "image": g["OG_IMAGE"],
        "category": "AI video generation model",
        "offers": {
            "@type": "AggregateOffer",
            "priceCurrency": "USD",
            "lowPrice": low,
            "highPrice": high,
            "offerCount": len(priced),
            "url": url,
            "priceSpecification": {
                "@type": "UnitPriceSpecification",
                "priceCurrency": "USD",
                "minPrice": low,
                "maxPrice": high,
                "unitText": "second of video",
            },
        },
    }
    if model.get("maker"):
        node["brand"] = {"@type": "Brand", "name": model["maker"]}
    return node


def inject_ld(g, path, *objs):
    """Add JSON-LD blocks to a built page, before </head>.

    build_site.py calls this after page_dates.apply(). page_dates hashes the page
    before these blocks exist, so adding markup that only restates what the page
    already shows does not move dateModified, the sitemap lastmod, or the visible
    Last updated line.
    """
    objs = [o for o in objs if o]
    fp = os.path.join(g["DIST"], path.lstrip("/"), "index.html")
    if not objs or not os.path.isfile(fp):
        return False
    with open(fp, encoding="utf-8") as f:
        html = f.read()
    tags = "".join(g["ld_script"](o) for o in objs)
    html = html.replace("</head>", tags + "</head>", 1) if "</head>" in html else tags + html
    with open(fp, "w", encoding="utf-8") as f:
        f.write(html)
    return True
