#!/usr/bin/env python3
"""The cheapest Kling 4.0 guide shows the vendor-page figures it was built from.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_kling4_guide.py
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kling4_guide as guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "cheapest-kling-4-0", "index.html")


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
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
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

    # Every rate and its page text appear.
    for r in guide.ROWS:
        for key in ("r720", "r1080", "r4k"):
            if r[key] is not None and rate_money(r[key]) not in text:
                errors.append(f"{r['platform']} {key} {rate_money(r[key])} missing")
        if r["quote"] not in text:
            errors.append(f"{r['platform']} page text missing")
    for r in guide.FLASH_ROWS:
        if r["quote"] not in text:
            errors.append(f"Flash {r['platform']} page text missing")

    # The main table is ordered cheapest 720p first.
    table = raw.split("Every Kling 4.0 price, cheapest first", 1)[1].split("</table>", 1)[0]
    firsts = [re.search(r'<td class="num">(\$[0-9.]+)', tr).group(1) for tr in table.split("<tr>")[2:]]
    if [float(x[1:]) for x in firsts] != sorted(float(x[1:]) for x in firsts):
        errors.append(f"table is not cheapest first: {firsts}")
    if rate_money(guide.cheapest()["r720"]) not in firsts:
        errors.append("cheapest pay-as-you-go rate is not in the table")
    if "every credit used" not in table:
        errors.append("Higgsfield plan rows are missing or not marked as every-credit-used")
    if guide.HF_CREDIT_QUOTE not in text:
        errors.append("Higgsfield pricing-page credit text missing")

    # Input-video math: 10 s at 720p with a 5 s reference bills 20 s at $0.094.
    if "$1.88" not in text:
        errors.append("input-video example ($1.88) missing")
    flash = raw.split("Kling 4.0 Flash: the cheaper 720p version", 1)[1].split("</table>", 1)[0]
    fcells = [re.search(r'<td class="num">(\$[0-9.]+)', tr).group(1) for tr in flash.split("<tr>")[2:]]
    if [float(x[1:]) for x in fcells] != sorted(float(x[1:]) for x in fcells):
        errors.append(f"Flash table is not cheapest first: {fcells}")
    for word in ("easiest", "no setup"):
        if word in text.lower():
            errors.append(f"says '{word}'")

    if errors:
        print("FAIL")
        for x in errors:
            print(" -", x)
        sys.exit(1)
    print("ok")


if __name__ == "__main__":
    main()
