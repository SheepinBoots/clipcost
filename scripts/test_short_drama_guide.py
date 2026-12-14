#!/usr/bin/env python3
"""The AI short drama cost guide shows the figures it was built from.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_short_drama_guide.py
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
import short_drama_guide as guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "ai-short-drama-generator-cost", "index.html")
HF_FPR = "rosana-6fd80f"


def cost_money(v):
    d = Decimal(str(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"${d:,.2f}"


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

    # Exact arithmetic the page is built on.
    if guide.hf_credits("720p") != 420 or guide.hf_credits("1080p") != 960 or guide.hf_credits("480p") != 180:
        errors.append("credits per 60 s pass changed")
    expected = {
        "Higgsfield Ultra annual 720p pass": cost_money(on_plan(420, ultra)),
        "Higgsfield Ultra annual 1080p pass": cost_money(on_plan(960, ultra)),
        "Higgsfield Ultra annual, 5 passes at 720p": cost_money(on_plan(2100, ultra)),
        "Higgsfield Ultra annual, 3 drafts + 1080p": cost_money(on_plan(1500, ultra)),
        "Higgsfield Ultra annual, Kling 4.0 1080p pass": cost_money(on_plan(225, ultra)),
        "Higgsfield API 720p pass": cost_money(Decimal("0.2647") * 60),
        "Higgsfield API 1080p pass": cost_money(Decimal("0.6518") * 60),
        "Topview Ultra 720p pass": cost_money(Decimal("599.90") / 6000 * 72),
        "Atlas Cloud 720p pass": cost_money(Decimal("0.2816775") * 60),
        "Replicate 720p pass": cost_money(Decimal("0.2312") * 60),
        "Runway API 1080p pass": cost_money(Decimal("0.68") * 60),
        "Kling API Kling 4.0 1080p pass": cost_money(Decimal("0.235") * 60),
        "Segmind Kling 4.0 1080p pass": cost_money(Decimal("0.2486772487") * 60),
    }
    for label, money in expected.items():
        if money not in text:
            errors.append(f"{label} {money} missing")
    # What a buyer actually pays: whole credit cycles (credits do not roll over), annual plans a year at a time.
    def least(credits, p):
        months = -(-credits // p["credits_month"])
        if p["billing"] == "annual":
            months = -(-months // 12) * 12
        return Decimal(str(p["usd_month"])) * months
    hf = [data["plans"][pid] for pid in guide.HF_PLAN_IDS]
    one, five = min(least(420, p) for p in hf), min(least(2100, p) for p in hf)
    lead = html.unescape(re.sub(r"<[^>]+>", " ", re.search(r'<p class="lead">(.*?)</p>', raw, re.S).group(1)))
    if cost_money(one) not in lead or "least you pay" not in lead:
        errors.append(f"lead does not give the least you pay for one 720p pass ({cost_money(one)})")
    if lead.find(cost_money(one)) > lead.find(cost_money(on_plan(420, ultra))):
        errors.append("lead gives the credit value before what you pay")
    for label, money in {"Ultra annual, least you pay": cost_money(least(420, ultra)),
                         "least you pay, 5 passes": cost_money(five),
                         "Topview Ultra, billed a year": cost_money(Decimal("599.90"))}.items():
        if money not in text:
            errors.append(f"{label} {money} missing")
    if cost_money(one) not in desc:
        errors.append("meta description does not give the least you pay")
    for quote in (guide.HF_API_QUOTE, guide.HF_CPS_QUOTE, guide.HF_LAUNCH_QUOTE, guide.PELTON_QUOTE):
        if quote not in text:
            errors.append(f"quote missing: {quote[:50]}")
    for c in guide.COMPETITORS:
        if c["quote"] not in text:
            errors.append(f"{c['seller']} page text missing")
    for pid in guide.HF_PLAN_IDS:
        p = data["plans"][pid]
        if f"${p['usd_month']:,.2f}/mo" not in text:
            errors.append(f"{pid} catalog price ${p['usd_month']}/mo missing")
    for seller in ("fal", "Replicate", "Runway", "Atlas Cloud", "Magnific", "Krea", "WaveSpeed", "Kie.ai", "Segmind", "Kling API"):
        if seller not in text:
            errors.append(f"seller missing: {seller}")
    for stale in ("Ultra 6,000", "Ultra 9,000"):
        if stale in text:
            errors.append(f"typed-in plan still on the page: {stale}")
    if "not published per episode (not verified)" not in text:
        errors.append("Picsart not-verified line missing")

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
