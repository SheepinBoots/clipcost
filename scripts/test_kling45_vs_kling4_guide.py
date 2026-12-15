#!/usr/bin/env python3
"""The Kling 4.5 vs Kling 4.0 guide compares same-seller prices from the two guides' sources.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_kling45_vs_kling4_guide.py
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kling4_guide as k4
import kling45_guide as k45
import kling45_vs_kling4_guide as guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "kling-4-5-vs-kling-4-0", "index.html")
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
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    errors = []

    title = html.unescape(re.search(r"<title>(.*?)</title>", raw).group(1))
    desc = html.unescape(re.search(r'<meta name="description" content="(.*?)"', raw).group(1))
    if len(title) > 60:
        errors.append(f"title is {len(title)} characters: {title}")
    if not 120 <= len(desc) <= 160:
        errors.append(f"description is {len(desc)} characters: {desc}")
    if f'<link rel="canonical" href="https://vidfare.com{guide.PATH}">' not in raw:
        errors.append("canonical")
    if "noindex" in raw.lower() or "nosnippet" in raw.lower():
        errors.append("noindex or nosnippet on the page")
    if '"@type": "FAQPage"' not in raw and '"@type":"FAQPage"' not in raw:
        errors.append("no FAQPage JSON-LD")
    if "sora" in text.lower():
        errors.append("mentions Sora")

    # Same-seller pairs: both 1080p rates and both page quotes appear, from the two guides' rows.
    ps = guide.pairs()
    if {p for p, *_ in ps} != {"fal", "Higgsfield API"}:
        errors.append(f"unexpected seller pairs: {[p for p, *_ in ps]}")
    for platform, a, b, r, o in ps:
        for v in (a, b):
            if rate_money(v) not in text:
                errors.append(f"{platform} rate {rate_money(v)} missing")
        if r["quote"] not in text or o["quote"] not in text:
            errors.append(f"{platform} page text missing")
    # fal: 0.197 vs 0.235 is 16% less; Higgsfield API: 0.197 vs 0.1879 is 5% more.
    for needle in ("-16%", "+5%", "about 2.1×", k4.HF_CREDIT_QUOTE, k45.HF_CREDIT_QUOTE):
        if needle not in text:
            errors.append(f"missing: {needle}")
    if "only resolution both list" not in text:
        errors.append("does not say 1080p is the only shared resolution")

    if os.path.isfile(SITEMAP) and f"https://vidfare.com{guide.PATH}" not in open(SITEMAP, encoding="utf-8").read():
        errors.append("missing from sitemap.xml")
    if os.path.isfile(GUIDES) and guide.PATH not in open(GUIDES, encoding="utf-8").read():
        errors.append("missing from /guides/")
    for word in ("better quality", "higher quality", "looks better"):
        if word in text.lower():
            errors.append(f"makes a quality claim: '{word}'")

    if errors:
        print("FAIL")
        for x in errors:
            print(" -", x)
        sys.exit(1)
    print("ok")


if __name__ == "__main__":
    main()
