#!/usr/bin/env python3
"""The cheapest Muse Video 2 guide shows the vendor-page figures it was built from.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_muse_video2_guide.py
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import muse_video2_guide as guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "cheapest-muse-video-2", "index.html")
SITEMAP = os.path.join(ROOT, "dist", "sitemap.xml")
GUIDES = os.path.join(ROOT, "dist", "guides", "index.html")


def rate_money(v):
    # Same half-up rounding as build_site.rate_money (4 places under $0.10, else 3).
    from decimal import Decimal, ROUND_HALF_UP
    d = Decimal(str(v))
    places = 3 if abs(d) >= Decimal("0.1") else 4
    text = f"{abs(d.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)):.{places}f}"
    whole, frac = text.split(".")
    frac = frac.rstrip("0").ljust(2, "0")
    return f"{'-' if d < 0 else ''}${whole}.{frac}"


def main():
    if not os.path.isfile(PAGE):
        raise SystemExit(f"{PAGE} is missing; build the site first")
    raw = open(PAGE, encoding="utf-8").read()
    # Visible text only: JSON-LD repeats the FAQ answers, so it must not satisfy body checks.
    body = re.sub(r"<script\b.*?</script>", " ", raw, flags=re.S)
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body)))
    errors = []

    title = html.unescape(re.search(r"<title>(.*?)</title>", raw).group(1))
    desc = html.unescape(re.search(r'<meta name="description" content="(.*?)"', raw).group(1))
    if len(title) > 60:
        errors.append(f"title is {len(title)} characters: {title}")
    if len(desc) > 160:
        errors.append(f"description is {len(desc)} characters: {desc}")
    if f'<link rel="canonical" href="https://vidfare.com{guide.PATH}">' not in raw:
        errors.append("canonical")
    if "noindex" in raw.lower() or "nosnippet" in raw.lower():
        errors.append("noindex or nosnippet on the page")
    if '"@type": "FAQPage"' not in raw and '"@type":"FAQPage"' not in raw:
        errors.append("no FAQPage JSON-LD")
    if "sora" in text.lower():
        errors.append("mentions Sora")

    # Every rate and its page text appear.
    for r in guide.ROWS:
        if rate_money(r["usd"]) not in text:
            errors.append(f"{r['platform']} {rate_money(r['usd'])} missing")
        if r["quote"] not in text:
            errors.append(f"{r['platform']} page text missing")
    for name, _url, _why in guide.NOT_LISTED:
        if name not in text:
            errors.append(f"no-price-yet {name} missing")
    for needle in (guide.HF_CREDIT_QUOTE, guide.HF_FREE_QUOTE, guide.HF_FREE_WHERE, guide.MUSE_FREE_QUOTE, guide.FAL_EDIT_QUOTE):
        if needle not in text:
            errors.append(f"page text missing: {needle[:40]}")

    # The main table is ordered cheapest first and marks plan rows.
    table = raw.split("Every Muse Video 2 price, cheapest first", 1)[1].split("</table>", 1)[0]
    rows_html = table.split("<tr>")[2:]
    firsts = [re.search(r'<td class="num">(\$[0-9.]+)', tr).group(1) for tr in rows_html]
    if [float(x[1:]) for x in firsts] != sorted(float(x[1:]) for x in firsts):
        errors.append(f"table is not cheapest first: {firsts}")
    if "every credit used" not in table:
        errors.append("Higgsfield plan rows are missing or not marked as every-credit-used")

    # Each seller row carries its own rate, clip costs and edit cost.
    for r in guide.ROWS:
        tr = next((x for x in rows_html if html.escape(r["quote"], quote=True)[:30] in x), None)
        if tr is None:
            errors.append(f"{r['platform']} row missing from the table")
            continue
        edit = guide.edit_cost(r)
        want = [rate_money(r["usd"]), f"${r['usd'] * guide.MAX_S:.2f}",
                "not stated" if edit is None else f"${edit:.2f}"]
        for w in want:
            if w not in tr:
                errors.append(f"{r['platform']} row lacks {w}")

    # An edit bills input and output seconds.
    if "$1.60" not in text:
        errors.append("10-second edit cost ($1.60) missing")

    if os.path.isfile(SITEMAP) and f"https://vidfare.com{guide.PATH}" not in open(SITEMAP, encoding="utf-8").read():
        errors.append("missing from sitemap.xml")
    if os.path.isfile(GUIDES) and guide.PATH not in open(GUIDES, encoding="utf-8").read():
        errors.append("missing from /guides/")

    if "unlimited muse" in text.lower():
        errors.append("says 'unlimited Muse'")

    if errors:
        print("FAIL")
        for x in errors:
            print(" -", x)
        sys.exit(1)
    print("ok")


if __name__ == "__main__":
    main()
