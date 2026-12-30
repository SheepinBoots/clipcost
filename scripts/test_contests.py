#!/usr/bin/env python3
"""Tests for data/contests.json and /ai-video-contests/. Needs no built site.

    python3 scripts/test_contests.py
"""
import copy
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import contests_page as cp
import timefmt

UTC = datetime.timezone.utc
fails = []


def check(ok, text):
    if not ok:
        fails.append(text)


raw = json.load(open(cp.DATA, encoding="utf-8"))["contests"]
ids = [c.get("id") for c in raw]
check(len(ids) == len(set(ids)), "duplicate contest ids")
for c in raw:
    for p in cp.problems(c):
        check(False, f"{c.get('id')}: {p}")
check(len(cp.load()) == len(raw), "load() skipped a record")

BASE = {"id": "x-one", "name": "X", "group": "festival", "closes": "2027-01-15", "requirements": "A film", "source": "organizer",
        "url": "https://example.com/", "checked": "2026-12-30", "lock": "any", "eligibility": "worldwide",
        "prize_type": "cash", "cash_usd": 100, "fee_type": "free", "prize": "$100"}


def rec(**k):
    c = copy.deepcopy(BASE)
    c.update(k)
    return c


def t(text):
    return cp.parse(text)


# Closing: an exact instant, to the second; a date with no hour lasts until it ends everywhere.
exact = rec(closes_at="2027-01-15T22:00:00Z")
check(cp.status(exact, t("2027-01-15T21:59:59Z")) == "open", "closed one second early")
check(cp.status(exact, t("2027-01-15T22:00:00Z")) == "closed", "still open at the closing instant")
check(cp.status(rec(), t("2027-01-16T11:59:59Z")) == "open", "date-only contest closed before the day ended at UTC-12")
check(cp.status(rec(), t("2027-01-16T12:00:00Z")) == "closed", "date-only contest never closed")
check(cp.status(rec(opens="2027-01-10"), t("2027-01-09T20:00:00Z")) == "upcoming", "a future start is not upcoming")
check(cp.status(rec(opens="2027-01-10"), t("2027-01-10T20:00:00Z")) == "open", "a started contest is not open")
check("hour not stated" in cp.closes_text(rec()), "a date with no hour must say so")
check("ET" in cp.closes_text(exact) and "PT" in cp.closes_text(exact), "an exact close shows ET and PT")
check("UTC" not in cp.closes_text(exact), "visible UTC")

# Bad records are caught by problems() and skipped by load(), never fatal.
for bad in (rec(url="http://example.com/"), rec(lock="platform"), rec(lock="model"), rec(prize_type="gold"),
            rec(opens="2027-02-01"), rec(closes="soon"), rec(closes_at="2027-02-20T00:00:00Z"), rec(id="Bad Id"),
            rec(closes_at="2027-01-15T22:00:00"), rec(opens_at="2027-01-01T00:00:00Z"), rec(cash_usd="100"), rec(min_seconds=0), "text"):
    check(cp.problems(bad), f"bad record accepted: {bad}")
check(not cp.problems(BASE), "good record rejected")


def stub():
    """The build globals the page needs, with real prices and plain links."""
    import html
    import deals as dealmod
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db = json.load(open(os.path.join(root_dir, "data", "prices.json"), encoding="utf-8"))
    today = timefmt.us_today().isoformat()
    doc = dealmod.load()
    fpr = "?fpr=rosana-6fd80f"
    g = {
        "rows": [r for r in db["rows"] if r.get("status") != "discontinued" and not (r.get("promo_until") and r["promo_until"] < today)],
        "models": db["models"], "plans": db["plans"], "TODAY": today, "LAST": db["last_full_check"], "MONTH": "Sep 2027",
        "LIVE_DEALS": [d for d in doc["deals"] if dealmod.is_current(d, today)],
        "DEAL_BY_ID": {d["id"]: d for d in doc["deals"]}, "dealmod": dealmod, "e": html.escape, "root": lambda p: p,
        "cost_money": lambda v: f"${float(v):.2f}", "SITE_URL": "https://vidfare.com", "BRAND": "VidFare",
        "outbound": lambda u: (u + fpr, "sponsored nofollow noopener") if "higgsfield.ai" in u else (u, "nofollow noopener"),
        "byline_html": lambda: "", "news_box": lambda h, b: '<section class="news" id="newsletter"></section>',
        "ld_script": lambda o: '<script type="application/ld+json">' + json.dumps(o) + "</script>",
        "breadcrumb_ld": lambda c: {"@type": "BreadcrumbList"},
        "guide_faq_ld": lambda p, f: {"@type": "FAQPage", "mainEntity": [{"name": q, "text": a} for q, a in f]},
        "guide_faq_html": lambda f: "".join(f"<h2>{html.escape(q)}</h2><p>{html.escape(a)}</p>" for q, a in f),
    }
    g["ld_join"] = lambda *o: "".join(g["ld_script"](x) for x in o)
    return g


G = stub()
NOW = t("2026-12-31T06:00:00Z")
title, desc, body, head = cp.build(G, NOW)
check(len(title) <= 60, f"title is {len(title)} characters")
check(120 <= len(desc) <= 160, f"description is {len(desc)} characters")
check(body.count("<h1>") == 1, "one h1")
all_ids = re.findall(r'\bid="([^"]+)"', body)
check(len(all_ids) == len(set(all_ids)), "duplicate ids: " + ", ".join(sorted({i for i in all_ids if all_ids.count(i) > 1})))
for a in re.findall(r'href="#([^"]+)"', body):
    check(a in all_ids, f"link to missing #{a}")
live = [c for c in cp.load() if cp.status(c, NOW) != "closed"]
check(body.count("data-contest ") == len(live), "a listed contest has no card")
for c in live:
    check(f'id="{c["id"]}"' in body, f"{c['id']} is not on the page")
opened = [c for c in live if cp.status(c, NOW) == "open"]
ld = json.loads(re.findall(r'<script type="application/ld\+json">(.*?)</script>', head)[1])
check(ld["numberOfItems"] == len(opened) == len(ld["itemListElement"]), "ItemList does not match the open contests")
check(f"<b>{len(opened)} open contests</b>" in body, "the lead count is not the open count")
check("UTC" not in re.sub(r"<script>.*?</script>", "", body, flags=re.S), "visible UTC on the page")
check(not re.search(r"\bso" + "ra\\b", body, re.I), "the page names a model this site does not cover")
for href, rel in re.findall(r'<a href="(https://[^"]*higgsfield\.ai[^"]*)" rel="([^"]*)"', body):
    check("fpr=rosana-6fd80f" in href and "sponsored" in rel and "nofollow" in rel, f"Higgsfield link is not tagged: {href}")
faq = json.loads(re.findall(r'<script type="application/ld\+json">(.*?)</script>', head)[2])["mainEntity"]
for item in faq:
    for word in ("subscribe", "newsletter", "buttondown"):
        check(word not in (item["name"] + item["text"]).lower(), f"FAQ says {word}")

# A contest that must be made on a platform we do not price never gets a price for that platform.
costs = cp.Costs(G)
locked = cp.cost_box(G, costs, rec(lock="platform", platform="OpenArt", model="kling-4-5", min_seconds=45), NOW)
check("has to be made on OpenArt" in locked and "entry</b>" not in locked, "a platform-locked contest shows an entry price")
# A contest that has not opened is never the biggest prize open now.
up = rec(id="big-later", name="Big Later", cash_usd=9000000, opens="2027-01-10")
now2 = t("2027-01-05T00:00:00Z")
_t, _d, b2, _h = cp.build(G, now2, [rec(), up])
check("<b>1 open contests</b>" in b2 or "<b>1 open contest</b>" in b2, "an upcoming contest was counted as open")
check("with time left to enter:</b> <a href=\"#x-one\">" in b2, "an upcoming contest is shown as the biggest open prize")
# A cash total that came from a listing is never presented as confirmed by the organizer.
b5 = cp.build(G, now2, [rec(), rec(id="listed-one", cash_usd=8000000, source="listing", listing_url="https://example.com/l"), rec(id="listed-two", cash_usd=7000000, cash_source="listing")])[2]
check("with time left to enter:</b> <a href=\"#x-one\">" in b5, "a listing's cash total is shown as confirmed")
# Only the clock moving, with nothing closing, must not change the page (it would move the page date every day).
b3 = cp.build(G, t("2027-01-03T10:00:00Z"), [rec(closes="2027-03-01")])[2]
b4 = cp.build(G, t("2027-01-04T10:00:00Z"), [rec(closes="2027-03-01")])[2]
check(b3 == b4, "the page changes when only the clock moves")
# Nothing open: the page still builds.
check("No contest we track is open" in cp.build(G, t("2030-01-01T00:00:00Z"))[2], "empty state")

if fails:
    print(f"{len(fails)} contest check(s) failed:")
    print("\n".join("  - " + f for f in fails))
    raise SystemExit(1)
print(f"contests ok: {len(raw)} records, {len(opened)} open")
