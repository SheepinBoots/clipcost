#!/usr/bin/env python3
"""The cheapest HappyWan guide shows the vendor-page figures it was built from.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_happywan_guide.py
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import happywan_guide as guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "cheapest-happywan", "index.html")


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

    # Every pay-as-you-go rate on the vendor pages appears on the page.
    for r in guide.API_ROWS + guide.PRIME_ROWS:
        for res, usd in r["rates"].items():
            if rate_money(usd) not in text:
                errors.append(f"{r['platform']} {res} {rate_money(usd)} missing")

    # The cheapest rate leads the page: a credit plan when it is lower, otherwise pay as you go.
    best = guide.cheapest_api()
    lead = re.search(r'<p class="lead">(.*?)</p>', raw, re.S)
    lead_text = html.unescape(lead.group(1)) if lead else ""
    if rate_money(best["usd"]) not in lead_text:
        errors.append(f"lead does not name the cheapest pay-as-you-go rate {rate_money(best['usd'])}")
    if "cheapest HappyWan rate" in lead_text and "if every credit is used" not in lead_text:
        errors.append("lead names a plan pick without saying every credit must be used")

    # Higgsfield plan rates are plan price / credits x HappyWan credits per second.
    for pid, name in guide.HF_PLAN_IDS:
        p = db["plans"].get(pid)
        if not p:
            continue
        for res, credits in guide.HF_CREDITS_5S.items():
            want = rate_money(p["usd_month"] / p["credits_month"] * credits / 5)
            if want not in text:
                errors.append(f"Higgsfield {name} {res} {want} missing")

    # Magnific plan rates: yearly price / yearly credits x credits per second.
    c, secs = guide.MAG_HAPPYWAN_720
    for name, month, credits in guide.mag_plans(db):
        want = rate_money(month * 12 / credits * c / secs)
        if want not in text:
            errors.append(f"Magnific {name} 720p {want} missing")

    # Typed sales (data/typed_sales.json): the table shows what the sale file says applies now.
    import typed_sales
    for sid, platform in (("atlas-happywan-10", "Atlas Cloud"), ("wavespeed-happywan-5", "WaveSpeed")):
        for res, usd in typed_sales.figures(sid).items():
            if rate_money(usd) not in text:
                errors.append(f"{platform} {res} {rate_money(usd)} (typed sale {sid}) missing")

    # Free offers and the unlimited answer.
    for phrase in ("2 free HappyWan videos at 480p", "Starter 5, Standard 15, Pro 100, Max 250",
                   "4 on annual plans and 2 on monthly plans", "No seller we checked offers unlimited HappyWan"):
        if phrase not in text:
            errors.append(f"missing: {phrase}")
    # Times are US Eastern first with Pacific in brackets.
    if "Jan 13, 2027, 7:00 PM ET (4:00 PM PT)" not in text:
        errors.append("fal offer end is not shown in ET (PT)")

    if errors:
        print("FAIL")
        for err in errors:
            print(" -", err)
        sys.exit(1)
    print(f"OK {guide.PATH}: {len(guide.API_ROWS)} API sellers, {len(guide.PRIME_ROWS)} Prime sellers, "
          f"cheapest {rate_money(best['usd'])}/s on {best['platform']}")


if __name__ == "__main__":
    main()
