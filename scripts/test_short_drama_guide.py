#!/usr/bin/env python3
"""The AI short drama cost guide prices a whole episode, retries included, at every seller.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_short_drama_guide.py
Figures are recomputed here from data/prices.json and the typed seller lists with plain
arithmetic, so a change in the project model or a broken table shows up as a missing figure.
"""
import html
import json
import os
import re
import sys
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kling4_guide
import music_video_guide as mv
import short_drama_guide as guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "ai-short-drama-generator-cost", "index.html")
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
                  'id="series-table"', 'id="studio-table"', 'id="drama-tools-table"'):
        if block not in raw:
            errors.append(f"{block} missing")

    # The project model: 60 s x 1.3 / 5 s = 16 shots, 10 hard (60%) and 6 easy; tries 3/1, 5/2, 8/3.
    p = guide.PROJECT
    if (p.shots, p.hard, p.easy) != (16, 10, 6):
        errors.append(f"shots changed: {(p.shots, p.hard, p.easy)}")
    gens = {"best": 10 * 3 + 6 * 1, "usual": 10 * 5 + 6 * 2, "expensive": 10 * 8 + 6 * 3}
    if {k: p.generations(k) for k in gens} != gens:
        errors.append("generations per scenario changed")
    for k, n in gens.items():
        if f"{n} generations, {n * 5:,} seconds billed" not in text:
            errors.append(f"{k} assumption '{n} generations' missing")
    usual_s = gens["usual"] * 5
    p10 = p.times(10)
    if (p10.shots, p10.hard, p10.generations("usual")) != (160, 100, 620):
        errors.append("ten episodes are not ten times one")

    # Pay-as-you-go cells, recomputed from the catalog and the typed lists.
    expected = {
        "Replicate Seedance 2.5 720p, usual": Decimal(str(row["r204"]["usd_per_second"])) * usual_s,
        "fal Veo 3.1 sound on, usual": Decimal(str(row["r021"]["usd_per_second"])) * usual_s,
        "Higgsfield API Kling 4.0 720p, usual": Decimal(str(next(r for r in kling4_guide.ROWS
                                                               if r["platform"] == "Higgsfield API")["r720"])) * usual_s,
    }
    for label, money in expected.items():
        if cost_money(money) not in text:
            errors.append(f"{label} {cost_money(money)} missing")
    # Sound is on: fal's Veo 3.1 sound-off price is not the one ranked.
    off = cost_money(Decimal(str(row["r020"]["usd_per_second"])) * usual_s)
    on = cost_money(Decimal(str(row["r021"]["usd_per_second"])) * usual_s)
    table720 = re.search(r'id="scenarios-720p".*?</table>', raw, re.S).group(0)
    if off != on and f"<td>Veo 3.1</td>" in table720 and off in re.search(r"<td>Veo 3.1</td>.*?</tr>", table720, re.S).group(0):
        errors.append("Veo 3.1 ranked at its sound-off price")

    # Short Drama Studio: clips at Higgsfield's Seedance 2.5 credits plus the setup steps.
    studio_credits = Decimal(str(mv.HF_CPS["sd25-720p"])) * usual_s + guide.SETUP_CREDITS
    if f"{int(studio_credits):,} credits" not in text:
        errors.append(f"Short Drama Studio usual 720p {int(studio_credits):,} credits missing")
    if guide.SETUP_CREDITS != 20 + 24 + 76:
        errors.append("setup credits changed")

    # The series table uses regular prices: a first-month offer applies once.
    series = re.search(r'id="series-table".*?</table>', raw, re.S).group(0)
    if "1st month on sale" in series:
        errors.append("series table uses a first-month price")
    if "Tries at 480p, one final pass at 720p" not in raw:
        errors.append("Studio draft row missing")
    if 'id="popular-models"' not in raw or 'id="hf-plan-table"' not in raw:
        errors.append("popular-models or Higgsfield plan table missing")
    draft_credits = (Decimal(str(mv.HF_CPS["sd25-480p"])) * usual_s
                     + Decimal(str(mv.HF_CPS["sd25-720p"])) * p.shots * 5 + guide.SETUP_CREDITS)
    if f"{int(draft_credits):,} credits" not in text:
        errors.append(f"Studio draft usual {int(draft_credits):,} credits missing")

    # Drama tools: Topview Ultra's monthly 500 credits cover the usual 720p episode, billed for the year.
    tv = guide.DRAMA_TOOLS[0]
    tv_credits = tv["cps"]["720p"] * usual_s
    if tv_credits <= 500 and cost_money(tv["tiers"][0][1]) not in text:
        errors.append("Topview yearly bill missing")

    # The lead gives what you pay and keeps the API caveat.
    lead = html.unescape(re.sub(r"<[^>]+>", " ", re.search(r'<p class="lead">(.*?)</p>', raw, re.S).group(1)))
    popular = re.search(r'id="popular-models".*?</table>', raw, re.S)
    for ln in guide.HEADLINE_LINES:
        if not popular or f"<td>{html.escape(ln)}</td>" not in popular.group(0):
            errors.append(f"popular-models table does not name {ln}")
    if "Batch" in lead:
        errors.append("lead names an offline batch route")
    if "cut it yourself" not in lead:
        errors.append("lead lost the API caveat")

    # Every model line in the data appears in the detail tables.
    rows_count = len(re.findall(r"<details class=\"more\">", raw))
    if rows_count < 15:
        errors.append(f"only {rows_count} model lines in the detail tables")
    for ln in ("Seedance 2.5", "Kling 4.0", "Kling 4.0 Flash", "Veo 3.1", "HappyWan (Wan 4.0)", "HappyWan Prime", "MAGI-2",
               "Wan 3.0", "Kling 3.0", "Grok Imagine 1.5", "MiniMax H3 Max"):
        if f"<summary>{html.escape(ln)}:" not in raw:
            errors.append(f"no detail table for {ln}")
    for seller in ("fal", "Replicate", "Runway API", "Atlas Cloud", "WaveSpeed", "Kie.ai", "Magnific", "Kling API"):
        if f">{seller}<" not in raw:
            errors.append(f"seller {seller} missing")

    # Quotes and sources.
    for quote in (guide.PELTON_QUOTE, guide.PELTON_720_QUOTE, guide.HF_LAUNCH_QUOTE, guide.DRAMA_TOOLS[1]["quote"]):
        if html.escape(quote, quote=False) not in raw and quote not in text:
            errors.append(f"quote missing: {quote[:50]}")
    for url in (guide.INVIDEO_FAQ, guide.PELTON, guide.TOPVIEW_PRICING, guide.OPENART_PRICING, guide.PICSART_DRAMA):
        if url not in raw:
            errors.append(f"source missing: {url}")

    # Every link to any Higgsfield domain carries the affiliate code.
    hf_links = re.findall(r'href="(https?://(?:[a-z0-9.-]*\.)?higgsfield\.[a-z]+[^"]*)"', raw)
    if not hf_links:
        errors.append("no Higgsfield links")
    for href in hf_links:
        if f"fpr={HF_FPR}" not in html.unescape(href):
            errors.append(f"Higgsfield link without affiliate code: {href}")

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
