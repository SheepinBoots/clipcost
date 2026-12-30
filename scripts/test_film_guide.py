#!/usr/bin/env python3
"""The AI film cost guide prices whole films, retries included, at every seller.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_film_guide.py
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
import film_guide as guide
import kling4_guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "ai-movie-generator-cost", "index.html")
HF_FPR = "rosana-6fd80f"


def cost_money(v):
    """Same display as build_site.cost_money: two decimals, half up, no thousands separator ($1014.66)."""
    d = Decimal(str(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"${d:.2f}"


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
    blocks = ['id="takeaways"', 'id="assumptions"', 'id="popular-models"', 'id="hf-plan-table"']
    blocks += [f'id="scenarios-{k}-{res}"' for k in guide.PROJECTS for res in ("1080p", "720p")]
    for block in blocks:
        if block not in raw:
            errors.append(f"{block} missing")

    # The project model: runtime x 1.3 / 5 s shots, half hard; tries 3/1, 5/2, 8/3.
    if [s for _, _, s, _ in guide.RUNTIMES] != [300, 1200, 5400]:
        errors.append("runtimes changed")
    expect = {"short5": (78, 39), "short20": (312, 156), "feature": (1404, 702)}
    for k, (shots, hard) in expect.items():
        p = guide.PROJECTS[k]
        if (p.shots, p.hard) != (shots, hard):
            errors.append(f"{k} shots changed: {(p.shots, p.hard)}")
        usual = hard * 5 + (shots - hard) * 2
        if p.generations("usual") != usual or f"{usual:,} generations" not in text:
            errors.append(f"{k} usual case {usual:,} generations missing")
    usual_s = guide.PROJECTS["feature"].generations("usual") * 5
    s5_s = guide.PROJECTS["short5"].generations("usual") * 5

    # Pay-as-you-go cells, recomputed from the catalog and the typed lists.
    # Seedance 2.5 and Kling 4.0 cheapest pay-as-you-go sellers moved on Dec 28, 2026.
    seed_720 = min(
        (r for r in db["rows"] if r.get("model") == "seedance-2-5" and r.get("resolution") == "720p"
         and r.get("kind") == "api" and r.get("usd_per_second") is not None and r.get("status") != "discontinued"),
        key=lambda r: (r["usd_per_second"], r["id"]),
    )
    k4_1080 = min(
        (r for r in kling4_guide.ROWS if r.get("r1080") is not None),
        key=lambda r: (r["r1080"], r["platform"]),
    )
    veo_sound = min(
        (r for r in db["rows"] if r.get("model") == "veo-3-1" and r.get("kind") == "api"
         and r.get("usd_per_second") is not None and r.get("status") != "discontinued"
         and r.get("audio") is not False and "fast" not in (r.get("variant") or "").lower()),
        key=lambda r: (r["usd_per_second"], r["id"]),
    )
    expected = {
        f"{seed_720['platform']} Seedance 2.5 720p, feature": Decimal(str(seed_720["usd_per_second"])) * usual_s,
        f"{seed_720['platform']} Seedance 2.5 720p, 5-minute short": Decimal(str(seed_720["usd_per_second"])) * s5_s,
        f"{k4_1080['platform']} Kling 4.0 1080p, feature": Decimal(str(k4_1080["r1080"])) * usual_s,
        f"{veo_sound['platform']} Veo 3.1 sound on, feature": Decimal(str(veo_sound["usd_per_second"])) * usual_s,
    }
    for label, money in expected.items():
        if cost_money(money) not in text:
            errors.append(f"{label} {cost_money(money)} missing")

    lead = html.unescape(re.sub(r"<[^>]+>", " ", re.search(r'<p class="lead">(.*?)</p>', raw, re.S).group(1)))
    if "Editing, voice and music are not priced" not in lead:
        errors.append("lead lost the editing caveat")
    if "at regular prices" not in lead or "per finished minute" not in lead:
        errors.append("lead must give regular prices and a per-minute figure")
    m = re.search(r"Of the (\d+) models priced at 1080p, (\d+) are sold only pay as you go here; of the other (\d+), (\d+) cost less", lead)
    if not m or int(m.group(1)) != int(m.group(2)) + int(m.group(3)) or int(m.group(4)) > int(m.group(3)):
        errors.append("plan-or-pay-as-you-go counts in the lead do not add up")
    popular = re.search(r'id="popular-models".*?</table>', raw, re.S).group(0)
    low = re.search(r"For the feature that runs from (.+?) on ", lead)
    if not low or f"<td>{html.escape(low.group(1))}, 1080p</td>" not in popular:
        errors.append("popular-models table does not show the lead's cheapest model")
    plan_table = re.search(r'id="hf-plan-table".*?</table>', raw, re.S).group(0)
    if re.search(r'<td class="num">[^<]*/mo', plan_table):
        errors.append("plan price cells use the nowrap num class (they overflow on phones)")
    if "(affiliate link)" in text:
        errors.append("“(affiliate link)” on text that is not a link")
    if not re.search(r"\(monthly\)[^;<]*?, \d+ months", text):
        errors.append("multi-month plan cells do not say how many months")
    estimated = [r for r in db["rows"] if r.get("status") == "estimate" and "higgsfield" in (r.get("platform") or "").lower()]
    if estimated and "(estimated credit rate)" not in text:
        errors.append("plan cells built on an estimated credit rate are not marked")
    for ln in guide.HEADLINE_LINES:
        if f"<td>{html.escape(ln)}, 1080p</td>" not in popular:
            errors.append(f"popular-models table does not name {ln}")

    if guide.RECHECK_QUOTE not in text or guide.HF_CPS_QUOTE not in text:
        errors.append("Higgsfield estimator quotes missing")
    if guide.INVIDEO_FAQ not in raw:
        errors.append("invideo retry source missing")
    if len(re.findall(r"<details class=\"more\"><summary>[^<]*: \d+ price", raw)) < 15:
        errors.append("fewer than 15 model lines in the detail tables")
    for seller in ("fal", "Replicate", "Runway API", "Atlas Cloud", "WaveSpeed", "Kie.ai", "Magnific", "Kling API"):
        if f">{seller}<" not in raw:
            errors.append(f"seller {seller} missing")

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
