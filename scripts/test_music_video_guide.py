#!/usr/bin/env python3
"""The AI music video cost guide shows the figures it was built from.

Run after the site build, like test_short_drama_guide.py.
Higgsfield plan prices are read from data/prices.json, so the expected dollars
follow the catalog when a sale ends.
"""
import html
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music_video_guide as guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "ai-music-video-generator-cost", "index.html")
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
    plans = json.load(open(os.path.join(ROOT, "data", "prices.json"), encoding="utf-8"))["plans"]
    ultra = plans["hf-ultra-annual"]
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
    if (guide.hf_credits("sd25-720p"), guide.hf_credits("sd25-1080p"), guide.hf_credits("k4-1080p")) != (1260, 2880, 675):
        errors.append("credits per 180 s pass changed")
    expected = {
        "Ultra annual, Seedance 2.5 720p pass": cost_money(on_plan(1260, ultra)),
        "Ultra annual, Seedance 2.5 1080p pass": cost_money(on_plan(2880, ultra)),
        "Ultra annual, Kling 4.0 1080p pass": cost_money(on_plan(675, ultra)),
        "Ultra annual, 3 passes at 720p": cost_money(on_plan(3780, ultra)),
        "Ultra annual, lip sync 180 s": cost_money(on_plan(180, ultra)),
        "API Seedance 2.5 720p pass": cost_money(Decimal("0.2647") * 180),
        "API Seedance 2.5 1080p pass": cost_money(Decimal("0.6518") * 180),
        "API Kling 4.0 1080p pass": cost_money(Decimal("0.1879") * 180),
        "Neural Frames Ninja, Seedance 2.5": cost_money(Decimal(6372) * 792 / (7200 * 12)),
        "Neural Frames Ninja, Kling 4.0": cost_money(Decimal(3492) * 792 / (7200 * 12)),
        "Freebeat Ultimate, lip sync 180 s": cost_money(Decimal(8 * 180) * Decimal("39.99") / 19000),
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
    hf = [plans[pid] for pid in guide.HF_PLAN_IDS]
    one = min(least(1260, p) for p in hf)
    three = min(least(3780, p) for p in hf)
    lead = html.unescape(re.sub(r"<[^>]+>", " ", re.search(r'<p class="lead">(.*?)</p>', raw, re.S).group(1)))
    if cost_money(one) not in lead or "least you pay" not in lead:
        errors.append(f"lead does not give the least you pay for one 720p pass ({cost_money(one)})")
    if lead.find(cost_money(one)) > lead.find(cost_money(on_plan(1260, ultra))):
        errors.append("lead gives the credit value before what you pay")
    for label, money in {"Ultra annual, least you pay": cost_money(least(1260, ultra)),
                         "least you pay, 3 passes": cost_money(three),
                         "Neural Ninja, billed a year": cost_money(Decimal(792))}.items():
        if money not in text:
            errors.append(f"{label} {money} missing")
    if cost_money(one) not in desc:
        errors.append("meta description does not give the least you pay")
    if "Least you pay" not in text:
        errors.append("no Least you pay column")
    for quote in (guide.HF_API_SD25_QUOTE, guide.HF_API_KLING4_QUOTE, guide.HF_CPS_QUOTE, guide.HF_LIPSYNC_QUOTE,
                  guide.NF_QUOTE, guide.FREEBEAT_QUOTE):
        if quote not in text:
            errors.append(f"quote missing: {quote[:50]}")
    # Every other seller of the same models is listed, fal included.
    for table_id in ("seedance-sellers-table", "kling4-sellers-table"):
        m = re.search(rf'<table id="{table_id}">(.*?)</table>', raw, re.S)
        if not m:
            errors.append(f"{table_id} missing")
        elif ">fal" not in m.group(1) and "fal (pay as you go)" not in m.group(1):
            errors.append(f"{table_id} has no fal row")
    fal_k4 = cost_money(Decimal("0.235") * 180)
    if fal_k4 not in text:
        errors.append(f"fal Kling 4.0 1080p pass {fal_k4} missing")
    if "not in its public credit table (not verified)" not in text:
        errors.append("Freebeat not-verified line missing")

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
