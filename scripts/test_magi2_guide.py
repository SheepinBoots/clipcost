#!/usr/bin/env python3
"""The cheapest MAGI-2 guide shows the vendor-page figures it was built from.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_magi2_guide.py
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import magi2_guide as guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "cheapest-magi-2", "index.html")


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
    db = json.load(open(os.path.join(ROOT, "data", "prices.json"), encoding="utf-8"))
    errors = []

    title = html.unescape(re.search(r"<title>(.*?)</title>", raw).group(1))
    desc = html.unescape(re.search(r'<meta name="description" content="(.*?)"', raw).group(1))
    if len(title) > 60:
        errors.append(f"title is {len(title)} characters: {title}")
    if len(desc) > 160:
        errors.append(f"description is {len(desc)} characters: {desc}")
    if f'<link rel="canonical" href="https://vidfare.com{guide.PATH}">' not in raw:
        errors.append("canonical")
    if "sora" in raw.lower():
        errors.append("names Sora")
    if "noindex" in raw.lower() or "nosnippet" in raw.lower():
        errors.append("noindex or nosnippet on the page")
    if '"@type": "FAQPage"' not in raw and '"@type":"FAQPage"' not in raw:
        errors.append("no FAQPage JSON-LD")

    # Every per-second rate from the seller pages appears, with its quote.
    for r in guide.API_ROWS:
        if rate_money(r["usd"]) not in text:
            errors.append(f"{r['platform']} {rate_money(r['usd'])} missing")
        if r["quote"] not in text:
            errors.append(f"{r['platform']} quote missing")
    if "$0.0846560847" not in text:
        errors.append("Segmind's exact rate is not quoted")

    # The table is ordered cheapest first.
    rates = [float(x) for x in re.findall(r'<td class="num">\$(\d+\.\d+)(?:<div|</td>)', raw)
             if True][::2]
    if rates != sorted(rates):
        errors.append(f"table is not cheapest first: {rates}")

    # The lead names the batch rate and the real-time floor.
    lead = html.unescape(re.search(r'<p class="lead">(.*?)</p>', raw, re.S).group(1))
    for want in (rate_money(guide.cheapest_payg()["usd"]), rate_money(guide.cheapest_realtime()["usd"])):
        if want not in lead:
            errors.append(f"lead does not name {want}")

    # Higgsfield plan rates: plan price / credits x 2.5 credits per second.
    for pid, name in guide.HF_PLAN_IDS:
        p = db["plans"].get(pid)
        if not p:
            continue
        prices = {p["usd_month"]}
        if p.get("sale"):
            prices.add(p["sale"]["regular"]["usd_month"])
        if not any(rate_money(u / p["credits_month"] * guide.HF_CREDITS_PER_S) in text for u in prices):
            errors.append(f"Higgsfield {name} rate missing")

    # Creaa MAX: $69 / 15,000 credits x 20 credits per second.
    m, c = guide.CREAA_MAX
    if rate_money(m / c * guide.CREAA_CREDITS_PER_S) not in text:
        errors.append("Creaa MAX rate missing")

    for phrase in ("10 credits for 4 seconds, 25 for 10, 75 for 30", "$289/month tier (15 days per billing cycle)",
                   "$469/month tier (30 days)", "3 days of unlimited MAGI-2 on Pro ($23.99/mo billed annually)",
                   "Higgsfield does not list MAGI-2 as an unlimited model", "114B-parameter",
                   "Affiliate links never change this price order"):
        if phrase not in text:
            errors.append(f"missing: {phrase}")
    # Higgsfield must not be called the easiest or setup-free option.
    for banned in ("no setup", "no-setup", "easiest"):
        if banned in text.lower():
            errors.append(f"says {banned!r}")

    if errors:
        print("FAIL")
        for err in errors:
            print(" -", err)
        sys.exit(1)
    print(f"OK {guide.PATH}: {len(guide.API_ROWS)} per-second sellers, cheapest "
          f"{rate_money(guide.cheapest_payg()['usd'])}/s batch, {rate_money(guide.cheapest_realtime()['usd'])}/s real time")


if __name__ == "__main__":
    main()
