#!/usr/bin/env python3
"""The AI music video cost guide prices the whole project, retries included, at every seller.

Run after the site build, like test_short_drama_guide.py. Figures are recomputed here from
data/prices.json and the typed seller lists with plain arithmetic, so a change in the project
model or a broken table shows up as a missing figure.
"""
import html
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kling4_guide
import music_video_guide as guide
import project_cost as pc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "ai-music-video-generator-cost", "index.html")
HF_FPR = "rosana-6fd80f"


def cost_money(v):
    d = Decimal(str(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"${d:,.2f}"


def main():
    if not os.path.isfile(PAGE):
        raise SystemExit(f"{PAGE} is missing; build the site first")
    raw = open(PAGE, encoding="utf-8").read()
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    db = json.load(open(os.path.join(ROOT, "data", "prices.json"), encoding="utf-8"))
    row = {r["id"]: r for r in db["rows"]}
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
    for block in ('id="takeaways"', 'id="scenarios-1080p"', 'id="scenarios-720p"', 'id="assumptions"',
                  'id="music-video-tools-table"'):
        if block not in raw:
            errors.append(f"{block} missing")

    # The project model: 180 s x 1.3 / 5 s = 47 shots, 24 hard and 23 easy; tries 3/1, 5/2, 8/3.
    p = guide.PROJECT
    if (p.shots, p.hard, p.easy) != (47, 24, 23):
        errors.append(f"shots changed: {(p.shots, p.hard, p.easy)}")
    gens = {"best": 24 * 3 + 23 * 1, "usual": 24 * 5 + 23 * 2, "expensive": 24 * 8 + 23 * 3}
    if {k: p.generations(k) for k in gens} != gens:
        errors.append("generations per scenario changed")
    for k, n in gens.items():
        if f"{n} generations, {n * 5:,} seconds billed" not in text:
            errors.append(f"{k} assumption '{n} generations' missing")
    usual_s = gens["usual"] * 5

    # Pay-as-you-go cells, recomputed from the catalog and the typed lists.
    expected = {
        "Replicate Seedance 2.5 720p, usual": Decimal(str(row["r204"]["usd_per_second"])) * usual_s,
        "Higgsfield API Seedance 2.5 1080p, usual": Decimal(str(guide.HF_API["sd25-1080p"])) * usual_s,
        "fal Veo 3.1 sound off, usual": Decimal(str(row["r020"]["usd_per_second"])) * usual_s,
        "fal Veo 3.1 sound on, usual": Decimal(str(row["r021"]["usd_per_second"])) * usual_s,
        "Higgsfield API Kling 4.0 1080p, usual": Decimal(str(next(r for r in kling4_guide.ROWS
                                                                if r["platform"] == "Higgsfield API")["r1080"])) * usual_s,
    }
    for label, money in expected.items():
        if cost_money(money) not in text:
            errors.append(f"{label} {cost_money(money)} missing")

    # Least you pay on a plan: one month of credits, so Kling 4.0 720p on Higgsfield (2.5 credits/s) fits Ultra 3K.
    credits = Decimal("2.5") * usual_s
    if credits > 3000:
        errors.append("Kling 4.0 720p usual case no longer fits one month of Ultra 3K; update this check")

    # The lead and the description give what you pay, not credit value.
    lead = html.unescape(re.sub(r"<[^>]+>", " ", re.search(r'<p class="lead">(.*?)</p>', raw, re.S).group(1)))
    for ln in guide.HEADLINE_LINES:
        if ln not in lead:
            errors.append(f"lead does not name {ln}")
    if "Batch" in lead:
        errors.append("lead names an offline batch route")
    if "cut them to the song yourself" not in lead:
        errors.append("lead lost the API caveat")

    # Every model line in the data appears in the detail tables.
    rows_count = len(re.findall(r"<details class=\"more\">", raw))
    if rows_count < 15:
        errors.append(f"only {rows_count} model lines in the detail tables")
    for ln in ("Seedance 2.5", "Kling 4.0", "Kling 4.0 Flash", "Veo 3.1", "HappyWan (Wan 4.0)", "HappyWan Prime", "MAGI-2",
               "Wan 3.0", "Wan 3.0 Prime", "Kling 3.0", "Grok Imagine 1.5", "Gemini Omni 1.2 Flash", "MiniMax H3 Max"):
        if f"<summary>{html.escape(ln)}:" not in raw:
            errors.append(f"no detail table for {ln}")
    for seller in ("fal", "Replicate", "Runway API", "Atlas Cloud", "WaveSpeed", "Kie.ai", "Krea API", "Magnific",
                   "Sand.ai Batch API", "xAI API", "Google Gemini API", "Kling API"):
        if f">{seller}<" not in raw:
            errors.append(f"seller {seller} missing")

    # Quotes behind the typed inputs and the retry evidence.
    for quote in (guide.HF_API_SD25_QUOTE, guide.HF_CPS_QUOTE, guide.NF_QUOTE):
        if html.escape(quote, quote=False) not in raw and quote not in text:
            errors.append(f"quote missing: {quote[:50]}")
    if guide.INVIDEO_FAQ not in raw:
        errors.append("invideo retry source missing")

    # Every link to any Higgsfield domain carries the affiliate code; MV Director's app is not linked.
    hf_links = re.findall(r'href="(https?://(?:[a-z0-9.-]*\.)?higgsfield\.[a-z]+[^"]*)"', raw)
    if not hf_links:
        errors.append("no Higgsfield links")
    for href in hf_links:
        if f"fpr={HF_FPR}" not in html.unescape(href):
            errors.append(f"Higgsfield link without affiliate code: {href}")
    if "mv-director.higgsfield.app" in raw:
        errors.append("links mv-director.higgsfield.app, which the affiliate program does not cover")

    for word in ("better quality", "worse quality", "sharper", "best model", "retaining quality"):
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
