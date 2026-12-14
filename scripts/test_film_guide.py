#!/usr/bin/env python3
"""The AI film cost guide shows the figures it was built from.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_film_guide.py
Higgsfield plan prices are read from data/prices.json, so the expected dollars
follow the catalog when a sale ends.
"""
import json
import html
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_guide as guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "ai-movie-generator-cost", "index.html")
HF_FPR = "rosana-6fd80f"


def cost_money(v):
    """Same display as build_site.cost_money: two decimals, half up, no thousands separator ($1014.66)."""
    d = Decimal(str(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"${d:.2f}"


def on_plan(credits, p):
    return Decimal(str(credits)) * Decimal(str(p["usd_month"])) / Decimal(str(p["credits_month"]))


def main():
    if not os.path.isfile(PAGE):
        raise SystemExit(f"{PAGE} is missing; build the site first")
    raw = open(PAGE, encoding="utf-8").read()
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    data = json.load(open(os.path.join(ROOT, "data", "prices.json"), encoding="utf-8"))
    ultra = data["plans"]["hf-ultra-annual"]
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
    if "sora" in text.lower():
        errors.append("mentions Sora")
    if '"FAQPage"' not in raw:
        errors.append("FAQPage JSON-LD missing")
    if 'id="takeaways"' not in raw:
        errors.append("Key takeaways card missing")

    # Film-length runtimes, not the short drama's 60-second episode.
    if [s for _, _, s in guide.RUNTIMES] != [300, 1200, 5400]:
        errors.append("runtimes changed")
    if guide.hf_credits("k4-1080p", "feature") != 20250 or guide.hf_credits("sd25-720p", "feature") != 37800:
        errors.append("credits per 90-minute pass changed")
    expected = {
        "Ultra annual, Kling 4.0 1080p, 5-minute short": cost_money(on_plan(1125, ultra)),
        "Ultra annual, Kling 4.0 1080p, 20-minute short": cost_money(on_plan(4500, ultra)),
        "Ultra annual, Kling 4.0 1080p, feature": cost_money(on_plan(20250, ultra)),
        "Ultra annual, Seedance 2.5 720p, feature": cost_money(on_plan(37800, ultra)),
        "Ultra annual, Kling 4.0 1080p, feature x3": cost_money(on_plan(60750, ultra)),
        "Ultra annual, 3 drafts + 1080p, 20-minute short": cost_money(on_plan(30000, ultra)),
        "Higgsfield API Kling 4.0 1080p feature": cost_money(Decimal("0.1879") * 5400),
        "Higgsfield API Seedance 2.5 720p feature": cost_money(Decimal("0.2647") * 5400),
        "fal Kling 4.0 1080p feature": cost_money(Decimal("0.235") * 5400),
        "Replicate Seedance 2.5 720p feature": cost_money(Decimal("0.2312") * 5400),
        "Runway API Seedance 2.5 720p feature": cost_money(Decimal("0.30") * 5400),
        "Segmind Kling 4.0 1080p feature": cost_money(Decimal("0.2486772487") * 5400),
    }
    for label, money in expected.items():
        if money not in text:
            errors.append(f"{label} {money} missing")
    # What you actually pay: whole credit cycles (credits do not roll over); annual plans bill 12 at a time.
    cyc = -(-20250 // ultra["credits_month"])
    if f"{cyc} months of credits" not in text:
        errors.append(f"{cyc} months of credits for a feature missing")
    least = Decimal(str(ultra["usd_month"])) * (12 * -(-cyc // 12))
    if f"the least you pay is {cost_money(least)}" not in text:
        errors.append(f"least you pay for a feature pass {cost_money(least)} missing")
    if "fits in one month of credits; a 20-minute short needs" not in text:
        errors.append("20-minute short should need more than one month of Ultra credits")
    if guide.RECHECK_QUOTE not in text:
        errors.append("live estimator re-quote missing")
    for quote in (guide.HF_CPS_QUOTE, guide.mv.HF_API_SD25_QUOTE, guide.mv.HF_API_KLING4_QUOTE):
        if quote not in text:
            errors.append(f"quote missing: {quote[:50]}")
    for pid in guide.HF_PLAN_IDS:
        p = data["plans"][pid]
        if f"${p['usd_month']:,.2f}/mo" not in text:
            errors.append(f"{pid} catalog price ${p['usd_month']}/mo missing")
    for seller in ("fal", "Replicate", "Runway", "Atlas Cloud", "Magnific", "Krea", "WaveSpeed", "Kie.ai", "Segmind", "Runware", "Kling API"):
        if seller not in text:
            errors.append(f"seller missing: {seller}")
    if text.count("Higgsfield API $7.54") > 1:
        errors.append("Higgsfield API Kling 4.0 row shown twice")

    # Every Higgsfield link carries the affiliate code.
    hf_links = re.findall(r'href="(https://(?:[a-z.]*\.)?higgsfield\.ai[^"]*)"', raw)
    if not hf_links:
        errors.append("no Higgsfield links")
    for href in hf_links:
        if f"fpr={HF_FPR}" not in html.unescape(href):
            errors.append(f"Higgsfield link without affiliate code: {href}")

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
