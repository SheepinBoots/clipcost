#!/usr/bin/env python3
"""The cheapest Kling 4.5 guide shows the vendor-page figures it was built from.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_kling45_guide.py
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kling45_guide as guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "cheapest-kling-4-5", "index.html")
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
        for key in ("draft", "r1080"):
            if r[key] is not None and rate_money(r[key]) not in text:
                errors.append(f"{r['platform']} {key} {rate_money(r[key])} missing")
        if r["quote"] not in text:
            errors.append(f"{r['platform']} page text missing")
    for name, _url, _why in guide.NOT_LISTED:
        if name not in text:
            errors.append(f"no-price-yet {name} missing")
    for needle in (guide.HF_CREDIT_QUOTE, guide.HF_PROMO_QUOTE, guide.FREE_WHERE):
        if needle not in text:
            errors.append(f"Higgsfield page text missing: {needle[:40]}")
    for _name, _n, free in guide.FREE_GENS:
        if free.rstrip(".") not in text:
            errors.append(f"free generations text missing: {free[:40]}")

    # The main table is ordered cheapest 1080p first.
    table = raw.split("Every Kling 4.5 Preview price, cheapest first", 1)[1].split("</table>", 1)[0]
    firsts = [re.search(r'<td class="num">(\$[0-9.]+)', tr).group(1) for tr in table.split("<tr>")[2:]]
    if [float(x[1:]) for x in firsts] != sorted(float(x[1:]) for x in firsts):
        errors.append(f"table is not cheapest first: {firsts}")
    if rate_money(guide.cheapest("r1080")["r1080"]) not in firsts:
        errors.append("cheapest pay-as-you-go rate is not in the table")
    if "every credit used" not in table:
        errors.append("Higgsfield plan rows are missing or not marked as every-credit-used")

    # Each ranked row's table cells sit in its own <tr>, next to its quote.
    rows_html = table.split("<tr>")[2:]
    for r in guide.ROWS:
        tr = next((x for x in rows_html if html.escape(r["quote"], quote=True)[:30] in x), None)
        if tr is None:
            errors.append(f"{r['platform']} row missing from the table")
            continue
        for key in ("r1080", "draft"):
            want = rate_money(r[key]) if r[key] is not None else "not listed"
            if want not in tr:
                errors.append(f"{r['platform']} {key} cell is not {want}")

    # Draft math on the cheapest drafting seller: drafting pays off above final / (1080p - draft) takes.
    m = guide.draft_seller()
    be = guide.break_even(m["draft"], m["final"], m["r1080"])
    if f"{be:.2f} takes" not in text:
        errors.append(f"draft break-even {be:.2f} missing")
    if f"If a clip usually takes {guide.min_takes(m['draft'], m['final'], m['r1080'])} or more tries" not in text:
        errors.append("minimum takes sentence missing")
    drafts = re.split(r"<h2\b[^>]*>When does a 480p draft save money\?</h2>", raw, maxsplit=1)[-1].split("</table>", 1)[0]
    verdicts = re.findall(r"<td>(draft first|go straight to 1080p|same)</td>", drafts)
    if verdicts[:1] != ["go straight to 1080p"] or any(v != "draft first" for v in verdicts[1:]):
        errors.append(f"draft table verdicts are wrong: {verdicts}")

    # Listed in the sitemap and the guides index.
    if os.path.isfile(SITEMAP) and f"https://vidfare.com{guide.PATH}" not in open(SITEMAP, encoding="utf-8").read():
        errors.append("missing from sitemap.xml")
    if os.path.isfile(GUIDES) and guide.PATH not in open(GUIDES, encoding="utf-8").read():
        errors.append("missing from /guides/")

    for word in ("easiest", "no setup", "unlimited kling 4.5"):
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
