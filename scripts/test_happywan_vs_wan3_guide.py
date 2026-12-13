#!/usr/bin/env python3
"""The HappyWan vs Wan 3.0 guide shows the same-seller rates and the gaps it is built from.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_happywan_vs_wan3_guide.py
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import happywan_guide as hw
import happywan_vs_wan3_guide as guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "happywan-vs-wan-3-0", "index.html")
OLD_GUIDE = os.path.join(ROOT, "dist", "guides", "cheapest-happywan", "index.html")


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
    for p in (PAGE, OLD_GUIDE):
        if not os.path.isfile(p):
            raise SystemExit(f"{p} is missing; build the site first")
    raw = open(PAGE, encoding="utf-8").read()
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    db = json.load(open(os.path.join(ROOT, "data", "prices.json"), encoding="utf-8"))
    g = {"rows": db["rows"], "plans": db["plans"], "DEAL_BY_ID": {}, "dealmod": None, "TODAY": None}
    errors = []

    title = html.unescape(re.search(r"<title>(.*?)</title>", raw).group(1))
    desc = html.unescape(re.search(r'<meta name="description" content="(.*?)"', raw).group(1))
    if len(title) > 60:
        errors.append(f"title is {len(title)} characters: {title}")
    if "Wan 4.0" not in title or "Wan 3.0" not in title:
        errors.append(f"title does not name both models: {title}")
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

    # Every same-seller pair is on the page, standard and Prime, and the gaps are right.
    std = guide.pairs(g)
    prime = guide.pairs(g, prime=True)
    if len(std) < 9:
        errors.append(f"only {len(std)} standard same-seller rows")
    for p in std + prime:
        for v in (p["hw"], p["wan3"]):
            if rate_money(v) not in text:
                errors.append(f"{p['platform']} {p['res']} {rate_money(v)} missing")
    for p in std:
        if p["platform"] in ("fal", "Runway API") and abs(p["gap"]) > 1e-9:
            errors.append(f"{p['platform']} {p['res']} is no longer the same price; rewrite the lead")
        if p["platform"] == "Higgsfield API" and abs(p["gap"] - 1 / 3) > 1e-6:
            errors.append(f"Higgsfield API {p['res']} gap is {p['gap']:.3f}, not 33%; check the copy")

    # The typed Higgsfield API Wan 3.0 720p rate sits between the catalog's 480p and 1080p rows (half of 1080p).
    hf1080 = next(p for p in std if p["platform"] == "Higgsfield API" and p["res"] == "1080p")
    hf720 = next(p for p in std if p["platform"] == "Higgsfield API" and p["res"] == "720p")
    if abs(hf720["wan3"] * 2 - hf1080["wan3"]) > 1e-9:
        errors.append("Higgsfield API Wan 3.0 720p is not half the 1080p catalog rate; recheck the typed value")

    # The Wan 3.0 Higgsfield web-credit counts agree with the catalog's own Higgsfield plan rows.
    for r in db["rows"]:
        if r.get("model") == "wan-3-0" and r.get("platform") == "Higgsfield" and r.get("kind") == "plan":
            plan = db["plans"].get(r.get("plan"))
            if not plan:
                continue
            want = plan["usd_month"] / plan["credits_month"] * guide.WAN3_CREDITS_5S[r["resolution"]] / 5
            if abs(want - r["usd_per_second"]) > 1e-4:
                errors.append(f"Wan 3.0 credits per 5 s at {r['resolution']} disagree with catalog row {r['id']}")

    # Higgsfield plan rates for both models.
    for p in guide.hf_plan_pairs(g) + guide.hf_plan_pairs(g, prime=True):
        for v in (p["hw"], p["wan3"]):
            if rate_money(v) not in text:
                errors.append(f"Higgsfield {p['plan']} {p['res']} {rate_money(v)} missing")

    # Lead names the gap, both clip lengths, and no quality claim.
    lead = re.search(r'<p class="lead">(.*?)</p>', raw, re.S)
    lead = html.unescape(lead.group(1)) if lead else ""
    for bit in ("33% more", "45 seconds", "30", "not picture quality"):
        if bit not in lead:
            errors.append(f"lead is missing {bit!r}")

    # Clip-cost table: 45 s Wan 3.0 is two clips.
    for c in guide.clip_costs(g):
        if f"${c['hw']:,.2f}" not in text or f"${c['wan3']:,.2f}" not in text:
            errors.append(f"{c['secs']} s clip costs missing")
    if "2 clips stitched together" not in text:
        errors.append("45 s Wan 3.0 is not shown as two clips")
    for phrase in ("Jan 13, 2027, 7:00 PM ET (4:00 PM PT)", "ended in October", "None listed"):
        if phrase not in text:
            errors.append(f"missing: {phrase}")

    # The cheapest HappyWan guide now carries Wan 4.0 in its title and h1, and links here.
    old = open(OLD_GUIDE, encoding="utf-8").read()
    old_title = html.unescape(re.search(r"<title>(.*?)</title>", old).group(1))
    if "Wan 4.0" not in old_title or len(old_title) > 60:
        errors.append(f"cheapest HappyWan title: {old_title}")
    if f"<h1>{html.escape(hw.PHRASE)}</h1>" not in old and f"<h1>{hw.PHRASE}</h1>" not in old:
        errors.append("cheapest HappyWan h1 does not say Wan 4.0")
    if guide.PATH not in old:
        errors.append("cheapest HappyWan guide does not link the comparison")

    # The "current sale prices" line follows the Higgsfield sale deals, not typed text.
    import datetime
    import deals as dealmod
    today = datetime.date.today().isoformat()
    doc = dealmod.load()
    sale_live = any(dealmod.is_current(d, today) for d in doc["deals"]
                    if d["id"] in ("hf-draft-plus-annual", "hf-draft-ultra-annual", "hf-draft-ultra-monthly-first"))
    if ("current sale prices" in text) != sale_live:
        errors.append("Credit plans note says sale prices while no Higgsfield sale is live" if not sale_live
                      else "Credit plans note does not say sale prices while the Higgsfield sale is live")

    if errors:
        print("FAIL")
        for err in errors:
            print(" -", err)
        sys.exit(1)
    print(f"OK {guide.PATH}: {len(std)} standard and {len(prime)} Prime same-seller rows; {title}")


if __name__ == "__main__":
    main()
