#!/usr/bin/env python3
"""The cheapest Seedance 2.6 guide shows the vendor-page figures it was built from, and its
promotion text drops off once each promotion may have ended.

Run after the build: python3 scripts/build_site.py && python3 scripts/test_seedance26_guide.py
The date checks render the guide directly with a small stand-in for the build helpers.
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deals as dealmod
import seedance26_guide as guide

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "cheapest-seedance-2-6", "index.html")
SITEMAP = os.path.join(ROOT, "dist", "sitemap.xml")
GUIDES = os.path.join(ROOT, "dist", "guides", "index.html")


def _money(v, places):
    # Same half-up rounding as build_site (rate_money: 4 places under $0.10, else 3; cost_money: 2).
    from decimal import Decimal, ROUND_HALF_UP
    d = Decimal(str(v))
    text = f"{abs(d.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)):.{places}f}"
    whole, frac = text.split(".")
    if places > 2:
        frac = frac.rstrip("0").ljust(2, "0")
    return f"{'-' if d < 0 else ''}${whole}.{frac}"


def rate_money(v):
    from decimal import Decimal
    return _money(v, 3 if abs(Decimal(str(v))) >= Decimal("0.1") else 4)


def cost_money(v):
    return _money(v, 2)


def visible(raw):
    body = re.sub(r"<script\b.*?</script>", " ", raw, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body)))


def cells(tr):
    return [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
            for c in re.findall(r"<td\b[^>]*>(.*?)</td>", tr, flags=re.S)]


def render_at(today, ended=()):
    """Render the guide body for `today` with stand-in helpers and the real data files."""
    prices = json.load(open(os.path.join(ROOT, "data", "prices.json"), encoding="utf-8"))
    dl = json.load(open(os.path.join(ROOT, "data", "deals.json"), encoding="utf-8"))
    dl = dl if isinstance(dl, list) else dl.get("deals", dl)
    out = {}

    def guide_page(path, title, desc, body, faqs):
        out.update(title=title, desc=desc, body=body, faqs=faqs)

    g = dict(e=lambda s: html.escape(str(s)), root=lambda p: p, rate_money=rate_money, cost_money=cost_money,
             plat_link=lambda p, u: f'<a href="{html.escape(u)}">{html.escape(p)}</a>', outbound=lambda u: (u, "nofollow"),
             SITEMAP_LASTMOD={}, checked_line=lambda: "", how_block=lambda t: f"<p>{html.escape(t)}</p>",
             page_title=lambda p: p, guide_page=guide_page, plans=prices["plans"],
             DEAL_BY_ID={d["id"]: (dict(d, status="ended") if d["id"] in ended else d) for d in dl}, dealmod=dealmod, TODAY=today)
    guide.render(g)
    out["text"] = visible(out["body"]) + " " + " ".join(a for _q, a in out["faqs"])
    return out


def date_checks(errors):
    t = render_at("2026-12-18")["text"]
    for needle in (guide.DREAMINA_CPS_QUOTE, "Buy until Dec 20", "10% off now", "launch credit rate"):
        if needle not in t:
            errors.append(f"2026-12-18: expected promotion text missing: {needle[:40]}")
    for today in ("2026-12-20", "2026-12-21"):
        t = render_at(today)["text"]
        for gone in ("Buy until Dec 20", "if you buy by"):
            if gone in t:
                errors.append(f"{today}: Higgsfield's Seedance 2.6 unlimited window still shown ({gone})")
    # When Dreamina's launch rate record ends, its rows use the regular 37 and 14 credits per second.
    t = render_at("2026-12-18", ended={guide.DREAMINA_RATE_DEAL, guide.WAVE_DEAL})["text"]
    if "launch credit rate" in t or "10% off now" in t:
        errors.append("ended launch rate or WaveSpeed discount still shown")
    want = rate_money(1300 / 12 / 59000 * 37)
    if want not in t:
        errors.append(f"regular Dreamina rate {want} not shown after the launch rate ends")


TABLES = {"720p": "Every Seedance 2.6 price at 720p, cheapest first", "1080p": "1080p prices",
          "4K": "4K prices (Seedance 2.6 only)"}


def page_checks(errors):
    raw = open(PAGE, encoding="utf-8").read()
    text = visible(raw)
    title = html.unescape(re.search(r"<title>(.*?)</title>", raw).group(1))
    desc = html.unescape(re.search(r'<meta name="description" content="(.*?)"', raw).group(1))
    if len(title) > 60:
        errors.append(f"title is {len(title)} characters: {title}")
    if not 120 <= len(desc) <= 160:
        errors.append(f"description is {len(desc)} characters: {desc}")
    if len(re.findall(r"<h1\b", raw)) != 1:
        errors.append("page does not have exactly one <h1>")
    if f'<link rel="canonical" href="https://vidfare.com{guide.PATH}">' not in raw:
        errors.append("canonical")
    if "noindex" in raw.lower() or "nosnippet" in raw.lower():
        errors.append("noindex or nosnippet on the page")
    if '"@type": "FAQPage"' not in raw and '"@type":"FAQPage"' not in raw:
        errors.append("no FAQPage JSON-LD")
    if "sora" in text.lower():
        errors.append("mentions Sora")
    for r in guide.ROWS:
        if r["quote"] not in text:
            errors.append(f"{r['platform']} {r['model']} {r['res']} page text missing")
    for name, _url, _why in guide.NOT_LISTED:
        if name not in text:
            errors.append(f"no-price-yet {name} missing")
    for res, marker in TABLES.items():
        table = raw.split(marker, 1)[1].split("</table>", 1)[0]
        rows_html = table.split("<tr>")[2:]
        rates = [float(re.search(r"\$([0-9.]+)", cells(tr)[2]).group(1)) for tr in rows_html]
        if rates != sorted(rates):
            errors.append(f"{res} table is not cheapest first: {rates}")
        n = sum(1 for r in guide.ROWS if r["res"] == res) + (2 * len(guide.DREAMINA_PLANS) if res == "720p" else 0)
        if len(rows_html) != n:
            errors.append(f"{res} table has {len(rows_html)} rows, want {n}")
    for a in re.findall(r'<a\b[^>]*href="[^"]*higgsfield\.ai[^"]*"[^>]*>', raw):
        if "fpr=rosana-6fd80f" not in a or "sponsored" not in a:
            errors.append(f"Higgsfield link without affiliate tag or rel=sponsored: {a[:120]}")
    if os.path.isfile(SITEMAP) and f"https://vidfare.com{guide.PATH}" not in open(SITEMAP, encoding="utf-8").read():
        errors.append("missing from sitemap.xml")
    if os.path.isfile(GUIDES) and guide.PATH not in open(GUIDES, encoding="utf-8").read():
        errors.append("missing from /guides/")


def main():
    errors = []
    date_checks(errors)
    if not os.path.isfile(PAGE):
        raise SystemExit(f"{PAGE} is missing; build the site first")
    page_checks(errors)
    if errors:
        print("FAIL")
        for x in errors:
            print(" -", x)
        sys.exit(1)
    print("ok")


if __name__ == "__main__":
    main()
