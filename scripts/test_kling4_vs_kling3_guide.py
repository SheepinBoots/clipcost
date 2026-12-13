#!/usr/bin/env python3
"""The Kling 4.0 vs Kling 3.0 guide shows the same-seller figures it was built from.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_kling4_vs_kling3_guide.py
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kling4_vs_kling3_guide as guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "kling-4-0-vs-kling-3-0", "index.html")


def rate_money(v):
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

    pairs = guide.pairs()
    if len(pairs) < 4:
        errors.append(f"only {len(pairs)} same-seller pairs")
    for platform, res, a, b in pairs:
        if rate_money(a) not in text or rate_money(b) not in text:
            errors.append(f"{platform} {res} rates missing")
    for k3 in guide.K3.values():
        if k3["quote"] not in text:
            errors.append("Kling 3.0 page text missing")
    for _, (_, _, q) in guide.HF_5S.items():
        if q not in text:
            errors.append("Higgsfield credit text missing")
    if "+40%" not in text or "same price" not in text:
        errors.append("expected differences (+40% official 1080p, same price on Krea 720p) missing")
    for word in ("better quality", "worse quality", "sharper", "best model"):
        if word in text.lower():
            errors.append(f"makes a quality claim: {word}")

    if errors:
        print("FAIL")
        for x in errors:
            print(" -", x)
        sys.exit(1)
    print("ok")


if __name__ == "__main__":
    main()
