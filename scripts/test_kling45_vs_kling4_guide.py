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
    # Visible text only: JSON-LD repeats the FAQ answers, so it must not satisfy body checks.
    body = re.sub(r"<script\b.*?</script>", " ", raw, flags=re.S)
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body)))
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

    # Same-seller pairs: every seller that lists both models at 1080p, with both rates, the difference and both quotes.
    ps = guide.pairs()
    if len(ps) < 2:
        errors.append(f"only {len(ps)} same-seller pairs")
    k4_1080 = {r["platform"] for r in k4.ROWS if r.get("r1080") is not None}
    want = {r["platform"] for r in k45.ROWS if r.get("r1080") is not None and r["platform"] in k4_1080}
    if {p for p, *_ in ps} != want:
        errors.append(f"pairs {sorted(p for p, *_ in ps)} != sellers listing both {sorted(want)}")
    table = raw.split("Same seller, both models", 1)[1].split("</table>", 1)[0]
    for platform, a, b, r, o in ps:
        tr = next((x for x in table.split("<tr>")[2:] if html.escape(r["quote"], quote=True)[:30] in x), None)
        if tr is None:
            errors.append(f"{platform} row missing")
            continue
        for v in (a, b):
            if rate_money(v) not in tr:
                errors.append(f"{platform} rate {rate_money(v)} missing from its row")
        if guide.diff_text(a, b) not in tr:
            errors.append(f"{platform} difference {guide.diff_text(a, b)} missing")
        if html.escape(o["quote"], quote=True) not in tr:
            errors.append(f"{platform} Kling 4.0 page text missing")
    for needle in (f"about {guide.hf_ratio():.1f}×", k4.HF_CREDIT_QUOTE, k45.HF_CREDIT_QUOTE,
                   "the only resolution both list"):
        if needle not in text:
            errors.append(f"missing from visible text: {needle}")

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
