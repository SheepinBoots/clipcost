#!/usr/bin/env python3
"""Deal math and expiry. Run: python3 scripts/test_deals.py"""
import datetime, json, os, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deals

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = "2026-10-20"
OFFICIAL_HOSTS = (
    "higgsfield.ai", "x.com", "krea.ai", "dreamina.capcut.com", "wavespeed.ai", "magnific.com", "runwayml.com", "fal.ai", "linkedin.com",
)


def close(a, b, eps=1e-9):
    if abs(a - b) > eps:
        raise SystemExit(f"{a} != {b}")


def main():
    doc = deals.load()
    db = json.load(open(os.path.join(ROOT, "data", "prices.json")))
    rows = {r["id"]: r for r in db["rows"]}
    plans = db["plans"]
    live = [d for d in doc["deals"] if deals.is_current(d, TODAY)]
    ids = [d["id"] for d in live]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate deal ids")
    for deal in live:
        if deal["type"] not in deals.TYPES:
            raise SystemExit(f"bad type {deal['id']}")
        for key in ("vendor", "models", "plans", "conditions", "status", "source_url", "source_quote", "verified_date"):
            if key not in deal:
                raise SystemExit(f"{deal['id']} missing {key}")
        host = deals_host(deal["source_url"])
        if not any(host == h or host.endswith("." + h) for h in OFFICIAL_HOSTS):
            raise SystemExit(f"{deal['id']} source is not a vendor or official account: {host}")
        if deal["status"] != "live":
            raise SystemExit(deal["id"])
    # The Nov 1 API promo is archived. Current Prime rows are the stated standard rates.
    wan = rows["r002"]
    if wan["usd_per_second"] != 0.105 or wan.get("status") != "verified" or wan.get("deal_ids") or wan.get("list_usd_per_second") is not None:
        raise SystemExit("Wan Prime 720p should be the stated $0.105/s standard rate")
    if wan.get("promo_until") is not None:
        raise SystemExit("Wan Prime row should not keep an end date the page does not state")
    # The 35% catalog rows were removed when that promo ended. The math still uses a frozen row.
    mini35 = {
        "id": "r186", "model": "minimax-hailuo", "platform": "fal", "kind": "api",
        "variant": "MiniMax H3 Max Turbo", "resolution": "480p",
        "usd_per_second": 0.01625, "list_usd_per_second": 0.025,
        "deal_ids": ["fal-minimax-35"],
    }
    prior35 = next(d for d in doc["deals"] if d["id"] == "fal-minimax-35")
    prior35_live = dict(prior35, status="live")
    adj = deals.adjustment(prior35_live, mini35, plans)
    close(adj["usd"], 0.01625)
    close(adj["list_usd"], 0.025)
    # The 30% promo rows were removed when that promo ended on Nov 15. The math uses a frozen row.
    turbo30 = {
        "id": "r194", "model": "minimax-hailuo", "platform": "fal", "kind": "api",
        "variant": "MiniMax H3 Max Turbo", "resolution": "480p",
        "usd_per_second": 0.0175, "list_usd_per_second": 0.025,
        "deal_ids": ["fal-minimax-h3-30-nov"],
    }
    adj = deals.adjustment(next(d for d in doc["deals"] if d["id"] == "fal-minimax-h3-30-nov"), turbo30, plans)
    close(adj["usd"], 0.0175)
    close(adj["list_usd"], 0.025)
    # Banner percent is not applied to rows.
    # Archived 2026-11-11 when the page dropped it. Re-check the math as if it were live.
    banner = dict(by_id(doc["deals"], "hf-banner-30"), status="live")
    for row in db["rows"]:
        if deals.adjustment(banner, row, plans) is not None:
            raise SystemExit("banner percent leaked onto a row")
    kling25 = by_id(doc["deals"], "mag-kling25-unlimited")
    if kling25.get("status") != "ended" or kling25.get("end") != "2025-12-17":
        raise SystemExit("mag-kling25-unlimited should be archived on the tooltip date December 17, 2025")
    for row in db["rows"]:
        if deals.adjustment(dict(kling25, status="live"), row, plans) is not None:
            raise SystemExit(f"Kling 2.5 unlimited matched {row['id']}")
    # Annual checkout price / credits, not 20% off the row.
    # The Black Friday up to 69% phase (black_friday_69_phase_2) was due to end 2026-11-27T00:00:00Z but Higgsfield extended the sale again (phase black_friday_75, up to 75% off) to
    # 2026-11-28T00:00:00Z, then extended it again into phase big_saturday ("Up to 75% off premium plans") to 2026-11-29T00:00:00Z, then into phase mega_sunday ("Mega Sunday: up to 75% off") to 2026-11-30T00:00:00Z, then into phase cyber_monday ("Cyber Monday: Up to 75% off Premium plans") to 2026-12-01T00:00:00Z; the up to 70% phase ended 2026-11-26T00:00:00Z, the earlier 69% phase ended 2026-11-25T00:00:00Z and the 63% phase ended 2026-11-23T00:00:00Z.
    plus_deal = by_id(doc["deals"], "hf-plus-annual")
    plus = next(r for r in db["rows"] if r["id"] == "r080")
    if plus_deal.get("status") == "live":
        if plus_deal.get("price_after") != 30 or plus_deal.get("end") != "2026-11-30" or plus_deal.get("ends_at") != "2026-12-01T00:00:00Z":
            raise SystemExit("hf-plus-annual should be the Black Friday $30/mo price ending 2026-12-01T00:00:00Z")
        if deals.is_current(plus_deal, TODAY) or not deals.is_upcoming(plus_deal, TODAY):
            raise SystemExit("hf-plus-annual should be upcoming on the frozen Oct 20 test date")
        if (not deals.is_current(plus_deal, "2026-11-23")
                or not deals.is_current(plus_deal, "2026-11-30")
                or deals.is_current(plus_deal, "2026-12-01")):
            raise SystemExit("hf-plus-annual should be live through Nov 30 and archived after that date")
        adj = deals.adjustment(plus_deal, next(r for r in db["rows"] if r["id"] == "r080"), plans)
        close(adj["usd"], 30 / 1200 * 6.25 / 5)
        close(adj["usd"], 0.03125)
    if [p.get("ends_at") for p in plus_deal.get("phases") or []] != ["2026-11-23T00:00:00Z", "2026-11-25T00:00:00Z", "2026-11-26T00:00:00Z", "2026-11-27T00:00:00Z", "2026-11-28T00:00:00Z", "2026-11-29T00:00:00Z", "2026-11-30T00:00:00Z"]:
        raise SystemExit("hf-plus-annual should record the ended 63%, 69%, 70%, second 69%, first 75%, Big Saturday and Mega Sunday phases")
    for hid, price in (("hf-ultra-annual", 40), ("hf-ultra-6k-annual", 75), ("hf-ultra-9k-annual", 99)):
        hd = by_id(doc["deals"], hid)
        if hd.get("price_after") != price or hd.get("ends_at") != "2026-12-01T00:00:00Z" or hd.get("end") != "2026-11-30":
            raise SystemExit(f"{hid} should be ${price}/mo annual ending 2026-12-01T00:00:00Z")
    # ends_at is exact: a deal whose end date is today but whose ends_at has passed is over.
    import datetime as _dt
    probe = {"id": "probe", "status": "live", "end": "2026-11-24", "ends_at": "2026-11-25T00:00:00Z"}
    before = _dt.datetime(2026, 11, 24, 23, 59, tzinfo=_dt.timezone.utc)
    after = _dt.datetime(2026, 11, 25, 0, 0, 1, tzinfo=_dt.timezone.utc)
    if deals.ends_at_passed(probe, now=before) or not deals.ends_at_passed(probe, now=after):
        raise SystemExit("ends_at_passed should flip exactly at ends_at")
    # Krea's yearly coupon: billed sale prices against regular yearly prices. There are
    # no Krea catalog $/s rows, so the deal does not adjust a per-second rate.
    kdeal = by_id(live, "krea-yearly-40")
    if any(r.get("platform") == "Krea" for r in db["rows"]):
        raise SystemExit("Krea must not have catalog $/s rows")
    if any(deals.adjustment(kdeal, row, plans) for row in db["rows"]):
        raise SystemExit("the Krea yearly sale must not adjust a catalog $/s row")
    if (plans["krea-basic-yearly"]["usd_month"] != 5.25
            or plans["krea-pro-yearly"]["usd_month"] != 21
            or plans["krea-max-yearly"]["usd_month"] != 63):
        raise SystemExit("Krea yearly sale prices should be the billed $5.25, $21, and $63 monthly amounts")
    # Since Dec 3, 2026 the Cyber Monday coupon is gone and krea-yearly-40 is Krea's standing yearly
    # discount, 40% off the monthly price, with no end date. The plans carry no timed sale block.
    if any("sale" in plans[pid] for pid in ("krea-basic-yearly", "krea-pro-yearly", "krea-max-yearly")):
        raise SystemExit("Krea yearly plans should not carry a timed sale block after the Dec 3, 2026 coupon end")
    pairs = {p.get("deal_plan_id"): p for p in kdeal.get("price_pairs", []) if p.get("deal_plan_id")}
    for pid in ("krea-basic-yearly", "krea-pro-yearly", "krea-max-yearly"):
        pair = pairs.get(pid)
        if not pair or pair.get("price_after") != plans[pid]["usd_month"]: 
            raise SystemExit(f"{pid} price should match the krea-yearly-40 deal price")
        yearly = [c["expect"] for c in plans[pid].get("checks", []) if "yearly ${N}/year" in c.get("needle", "")]
        if len(yearly) != 1 or abs(yearly[0] / 12 - plans[pid]["usd_month"]) > 0.0051:
            raise SystemExit(f"{pid} monthly amount should be its billed yearly price divided by 12")
        if round(pair["price_before"] * (100 - kdeal["percent"]) / 100) != round(pair["price_after"]):
            raise SystemExit(f"{pid} yearly price should be about {kdeal['percent']}% off its monthly price")
    if (pairs.get("krea-pro-yearly", {}).get("price_before") != plans["krea-pro-monthly"]["usd_month"]
            or pairs.get("krea-basic-yearly", {}).get("price_before") != 9
            or pairs.get("krea-max-yearly", {}).get("price_before") != 105):
        raise SystemExit("Krea yearly discount should be measured against the monthly prices (Basic $9, Pro $35, Max 60k $105)")
    if (kdeal.get("conditions", {}).get("standing") is not True or kdeal.get("end") or kdeal.get("ends_at")
            or kdeal.get("percent") != 40 or not deals.is_current(kdeal, "2026-12-03")
            or not deals.is_current(kdeal, "2026-12-15")):
        raise SystemExit("krea-yearly-40 should be the standing 40% yearly discount with no end date")
    flux50 = by_id(doc["deals"], "fal-flux3-50")
    if flux50.get("status") != "ended" or flux50.get("percent") != 50 or flux50.get("end") != "2026-11-21":
        raise SystemExit("fal-flux3-50 should stay the ended 50% record through November 21")
    if flux50.get("math") != "none" or flux50.get("show_on_rows") is not False or flux50.get("ends_at"):
        raise SystemExit("fal-flux3-50 should stay off the catalog and keep its date-only end")
    if "$0.085" not in flux50.get("notes", "") or "720p" not in flux50.get("notes", ""):
        raise SystemExit("fal-flux3-50 should keep the historical $0.085 per second at 720p")
    if deals.is_current(flux50, "2026-11-08") or deals.is_current(flux50, "2026-11-21"):
        raise SystemExit("fal-flux3-50 is marked ended, so it is not live on its old check date")
    flux40 = by_id(doc["deals"], "fal-flux3-40")
    # fal-flux3-40 ended December 7, 2026; fal now lists the 35% rate through December 31 (fal-flux3-35).
    if flux40.get("status") != "ended" or flux40.get("type") != "percent_off" or flux40.get("percent") != 40:
        raise SystemExit("fal-flux3-40 should be the ended 40% record through December 7")
    if flux40.get("end") != "2026-12-07" or flux40.get("end_is_estimate") or flux40.get("ends_at") or flux40.get("start"):
        raise SystemExit("fal-flux3-40 end should be December 7 with no clock, zone, or invented start")
    if flux40.get("verified_date") not in ("2026-11-22", "2026-11-24") or flux40.get("source_url") != "https://fal.ai/flux-3-max":
        raise SystemExit("fal-flux3-40 source or verified date")
    if flux40.get("source_quote") != "FLUX 3 Max is 40% off until December 7":
        raise SystemExit("fal-flux3-40 quote should be the visible heading")
    if flux40.get("math") != "none" or flux40.get("show_on_rows") is not False or flux40.get("models") or flux40.get("plans"):
        raise SystemExit("fal-flux3-40 should not become a catalog $/s row")
    if flux40.get("conditions", {}).get("max_resolution") != "720p":
        raise SystemExit("fal-flux3-40 should be capped at 720p")
    if len(flux40.get("title") or "") > 60:
        raise SystemExit("fal-flux3-40 title is over 60 characters")
    if deals.is_current(flux40, "2026-11-22") or deals.is_current(flux40, "2026-12-07") or deals.is_current(flux40, "2026-12-08"):
        raise SystemExit("fal-flux3-40 is marked ended, so it is not live on its old dates or after December 7")
    flux35 = by_id(doc["deals"], "fal-flux3-35")
    if (flux35.get("status") != "live" or flux35.get("percent") != 35 or flux35.get("end") != "2026-12-31"
            or not deals.is_current(flux35, "2026-12-15") or deals.is_current(flux35, "2027-01-01")):
        raise SystemExit("fal-flux3-35 should be the live 35% record through December 31, archived January 1")
    if any(deals.adjustment(flux40, row, plans) for row in db["rows"]):
        raise SystemExit("fal-flux3-40 matched a catalog row")
    if any(deals.adjustment(flux50, row, plans) for row in db["rows"]):
        raise SystemExit("fal-flux3-50 matched a catalog row")
    notes = flux40.get("notes") or ""
    for needle in (
        "$0.102 per second",
        "$0.17 per second at 720p",
        "no plan tier",
        "no clock time",
        "audio generation is on by default",
        "pricingInfoOverride",
        "not the current deal",
    ):
        if needle not in notes:
            raise SystemExit(f"fal-flux3-40 notes missing {needle}")
    if "Caracas" in notes or "Sora" in notes or "sora" in notes:
        raise SystemExit("fal-flux3-40 notes name Caracas or Sora")
    changes = json.load(open(os.path.join(ROOT, "data", "changes.json"), encoding="utf-8"))
    ended_log = [item for item in changes if item.get("type") == "deal_ended" and item.get("deal") == "fal-flux3-50"]
    if not ended_log or ended_log[-1].get("date") != "2026-11-22" or "$0.085 per second at 720p" not in ended_log[-1].get("text", ""):
        raise SystemExit("changes log missing the ended fal-flux3-50 rate")
    notices = [item for item in changes if item.get("date") == "2026-11-22" and item.get("deal") == "fal-flux3-40"]
    if len(notices) != 1 or "$0.102 per second at 720p" not in notices[0].get("text", "") or "no clock time" not in notices[0].get("text", ""):
        raise SystemExit("changes log missing the fal-flux3-40 notice")
    if "UTC" in notices[0].get("text", "") or "Caracas" in notices[0].get("text", ""):
        raise SystemExit("the changes notice should not put a zone on December 7")
    deals_page = os.path.join(ROOT, "dist", "deals", "index.html")
    home_page = os.path.join(ROOT, "dist", "index.html")
    bf_page = os.path.join(ROOT, "dist", "deals", "black-friday", "index.html")
    changes_page = os.path.join(ROOT, "dist", "changes", "index.html")
    if not all(os.path.isfile(path) for path in (deals_page, home_page, bf_page, changes_page)):
        raise SystemExit("build the site before checking the flux deal pages")
    deals_html = open(deals_page, encoding="utf-8").read()
    live_html, _, archive_html = deals_html.partition('id="archive"')
    if 'id="fal-flux3-40"' in live_html or 'id="fal-flux3-40"' not in archive_html:
        raise SystemExit("fal-flux3-40 ended December 7, so it belongs in past deals, not the live list")
    if 'id="fal-flux3-35"' not in live_html or "FLUX 3 Max 35% off until December 31" not in live_html:
        raise SystemExit("live deals page is missing fal-flux3-35")
    if 'id="fal-flux3-50"' in live_html or 'id="fal-flux3-50"' not in archive_html:
        raise SystemExit("fal-flux3-50 should be in past deals, not the live list")
    if "$0.102 per second" not in archive_html:
        raise SystemExit("past fal-flux3-40 card is missing the 720p rate")
    if "$0.1105 per second" not in live_html or "capped at 720p" not in live_html:
        raise SystemExit("live fal-flux3-35 card is missing the 720p rate")
    if "pricingInfoOverride" not in archive_html and "pricingInfoOverride" not in live_html:
        raise SystemExit("deal notes should record the leftover pricingInfoOverride script")
    home_html = open(home_page, encoding="utf-8").read()
    start = home_html.find('id="ending"')
    end = home_html.find("</section>", start) if start >= 0 else -1
    if start < 0 or end < 0:
        raise SystemExit("homepage is missing the deals ending this week section")
    ending = home_html[start:end]
    if "fal-flux3-50" in ending or "50% off until November 21" in ending:
        raise SystemExit("homepage ending strip still shows the ended 50% FLUX deal")
    if "fal-flux3-40" in ending:
        raise SystemExit("December 7 is outside the 7-day homepage strip")
    bf_html = open(bf_page, encoding="utf-8").read()
    other = bf_html.split("Other live deals with an end date", 1)[-1].split("<h2>", 1)[0]
    if 'href="/deals/#fal-flux3-40"' in other:
        raise SystemExit("Black Friday live table still lists the ended fal-flux3-40")
    if 'href="/deals/#fal-flux3-35"' not in other or "2026-12-31" not in other:
        raise SystemExit("Black Friday table is missing fal-flux3-35")
    if "fal-flux3-50" in other:
        raise SystemExit("Black Friday live table still lists fal-flux3-50")
    changes_html = open(changes_page, encoding="utf-8").read()
    if "FLUX 3 Max 40% off until December 7" not in changes_html or "ended 2026-11-21" not in changes_html:
        raise SystemExit("changes page is missing the FLUX 3 Max update")
    # Blended 12-month price for a first-N-months code.
    close(deals.blended_price(50, 100, 3), 87.5)
    synthetic = {
        "id": "code-3mo", "vendor": "Higgsfield", "type": "promo_code", "math": "plan_price",
        "models": [], "plans": ["Plus"], "full_plan_id": "hf-plus-monthly", "deal_plan_id": None,
        "price_before": 59, "price_after": 29.5, "percent": 50, "status": "live", "end": None,
        "conditions": {"first_months": 3, "code": "EXAMPLE", "annual_only": False, "standing": False,
                       "new_users_only": True, "max_resolution": None, "web_only": False},
    }
    adj = deals.adjustment(synthetic, plus, plans)
    close(adj["usd"], 29.5 / 1200 * 6.25 / 5)
    blended = deals.blended_price(29.5, 59, 3)
    close(adj["blended_usd"], blended / 1200 * 6.25 / 5)
    # Bonus credits: price / (credits + bonus) * credits per second.
    bonus = {
        "id": "bonus", "vendor": "Higgsfield", "type": "bonus_credits", "math": "bonus",
        "models": ["wan-3-0-prime"], "plans": ["Plus"], "bonus_credits": 300, "status": "live",
        "show_on_rows": True, "conditions": {},
    }
    # Force a match via models + plan name.
    adj = deals.adjustment(bonus, plus, plans)
    close(adj["usd"], 59 / (1200 + 300) * 6.25 / 5)
    # Unlimited is break-even seconds, never $0. The Wan window is archived after the page check.
    starter = next(r for r in db["rows"] if r["id"] == "r078")
    wan_un = next(d for d in doc["deals"] if d["id"] == "hf-wan3-unlimited-7d")
    if wan_un["status"] != "ended" or deals.is_current(wan_un, "2026-10-21"):
        raise SystemExit("wan unlimited window should be archived")
    adj = deals.adjustment(dict(wan_un, status="live"), starter, plans)
    if adj["usd"] == 0 or adj["usd"] is not None:
        raise SystemExit(f"unlimited leaked a $/s: {adj['usd']}")
    close(adj["breakeven_seconds"], 19 / starter["usd_per_second"])
    # Expiry archives by end date and the next day hides the estimated window.
    window = dict(wan_un, status="live", end="2026-10-20")
    if not deals.is_current(window, "2026-10-20"):
        raise SystemExit("window should still be live on the estimated end date")
    if deals.is_current(window, "2026-10-21"):
        raise SystemExit("window should archive after the end date")
    unlimited = by_id(doc["deals"], "runway-kling4-unlimited-3d")
    # While live it has no end date; once archived, the archive date is marked as an estimate.
    bad_end = unlimited.get("end") is not None and not (unlimited.get("status") == "ended" and unlimited.get("end_is_estimate"))
    if unlimited.get("math") != "none" or unlimited.get("show_on_rows") is not False or bad_end:
        raise SystemExit("runway-kling4-unlimited-3d should not invent a rate or an end date")
    if any(deals.adjustment(unlimited, row, plans) for row in db["rows"]):
        raise SystemExit("runway-kling4-unlimited-3d matched a catalog row")
    runway25 = by_id(doc["deals"], "runway-kling4-25")
    if runway25.get("math") != "none" or runway25.get("show_on_rows") is not False:
        raise SystemExit("runway-kling4-25 should not invent a rate")
    if runway25.get("end") != "2026-11-30" or runway25.get("end_is_estimate"):
        raise SystemExit("runway-kling4-25 end date should be the pricing-page date 2026-11-30")
    if any(deals.adjustment(runway25, row, plans) for row in db["rows"]):
        raise SystemExit("runway-kling4-25 matched a catalog row")
    sample = json.loads(json.dumps(doc))
    sample["deals"] = [dict(prior35_live)]
    log = []
    moved = deals.expire_deals(sample, "2026-10-31", log)
    if moved or sample["deals"][0]["status"] != "live":
        raise SystemExit("deal should stay live on its end date")
    moved = deals.expire_deals(sample, "2026-11-01", log)
    if sample["deals"][0]["status"] != "ended" or not moved:
        raise SystemExit("deal should archive after the end date")
    # Snippet diff flags new sale text and does not publish it.
    with tempfile.TemporaryDirectory() as tmp:
        deals.SNAPSHOT_DIR = os.path.join(tmp, "snaps")
        deals.CANDIDATES_PATH = os.path.join(tmp, "cand.json")
        watch_doc = {"watch": [{"id": "ex", "vendor": "fal", "url": "https://example.test/pricing", "fetch": "static"}]}
        pages = {}

        def fetch(page):
            return pages[page["id"]]

        pages["ex"] = "Welcome. Nothing to see."
        first = deals.scan_pricing_pages(fetch, watch_doc, TODAY)
        if first["candidates"]:
            raise SystemExit("baseline should not publish candidates")
        pages["ex"] = "Welcome. Wan is 40% off this week only."
        second = deals.scan_pricing_pages(fetch, watch_doc, TODAY)
        if not any(c["status"] == "unconfirmed" and "40% off" in c["snippet"] for c in second["candidates"]):
            raise SystemExit(f"missed new sale text: {second['candidates']}")
        pages["ex"] = "Welcome. Nothing to see."
        third = deals.scan_pricing_pages(fetch, watch_doc, "2026-10-21")
        if not any(c["status"] == "possible_end" for c in third["candidates"]):
            raise SystemExit("removed sale text should be flagged, not deleted from deals")
    wan60 = next(d for d in doc["deals"] if d["id"] == "hf-api-wan-60")
    if wan60.get("status") != "ended" or wan60.get("end") != "2026-11-11" or not wan60.get("end_is_estimate"):
        raise SystemExit("hf-api-wan-60 should be archived on the 2026-11-11 check, with an estimated end")
    if deals.is_current(wan60, "2026-11-11"):
        raise SystemExit("hf-api-wan-60 should not stay live after the pages dropped the discount")
    if wan60.get("percent") is not None:
        raise SystemExit("hf-api-wan-60 should keep no single percent")
    reply = "https://higgsfield.ai/creator-hub/changelog"
    extra_urls = [s.get("url") for s in wan60.get("sources") or [] if isinstance(s, dict)]
    if reply not in extra_urls or reply == wan60.get("source_url"):
        raise SystemExit("hf-api-wan-60 missing the Oct 31 changelog as a second source")
    if "https://open.higgsfield.ai/pricing" not in extra_urls:
        raise SystemExit("hf-api-wan-60 missing the API pricing page")
    if "Oct 31" not in wan60.get("notes", "") or "Nov 1" not in wan60.get("notes", ""):
        raise SystemExit("hf-api-wan-60 missing the Oct 31 / Nov 1 note")
    if "40%" not in wan60.get("notes", "") or "50%" not in wan60.get("notes", ""):
        raise SystemExit("hf-api-wan-60 missing the Nov 1 Prime 40% and Wan 3.0 50% rates")
    kling4 = next(d for d in doc["deals"] if d["id"] == "hf-kling4-launch")
    if kling4.get("percent") is not None or kling4.get("type") != "percent_off" or kling4.get("status") != "ended":
        raise SystemExit("hf-kling4-launch should be an ended percent_off deal with no percent")
    if kling4.get("models") != ["kling-4-0"] or kling4.get("start") != "2026-10-21" or kling4.get("end") != "2026-10-29":
        raise SystemExit("hf-kling4-launch models, start, or end")
    if kling4.get("ends_at") != "2026-10-29T00:00:00Z" or kling4.get("source_kind") != "pricing_page":
        raise SystemExit("hf-kling4-launch ends_at or source_kind")
    if deals.is_current(kling4, "2026-11-17"):
        raise SystemExit("hf-kling4-launch should not stay live after the official window ended")
    nxt = next(d for d in doc["deals"] if d["id"] == "fal-minimax-h3-30-nov")
    if nxt.get("percent") != 30 or nxt.get("type") != "api_promo" or nxt.get("math") != "stated":
        raise SystemExit("fal-minimax-h3-30-nov percent, type, or math")
    if nxt.get("start") != "2026-11-01" or nxt.get("end") != "2026-11-15" or nxt.get("end_is_estimate"):
        raise SystemExit("fal-minimax-h3-30-nov dates")
    if nxt.get("models") != ["minimax-hailuo"] or nxt.get("vendor") != "fal":
        raise SystemExit("fal-minimax-h3-30-nov vendor or models")
    if nxt.get("status") != "ended":
        raise SystemExit("fal-minimax-h3-30-nov should be archived after Nov 15")
    nxt_live = dict(nxt, status="live")
    if deals.is_current(nxt_live, "2026-10-31") or not deals.is_upcoming(nxt_live, "2026-10-31"):
        raise SystemExit("30% MiniMax promo should be upcoming on Oct 31")
    if not deals.is_current(nxt_live, "2026-11-01") or deals.is_upcoming(nxt_live, "2026-11-01"):
        raise SystemExit("30% MiniMax promo should be live on Nov 1")
    if deals.is_current(nxt_live, "2026-11-16") or deals.is_current(nxt, "2026-11-10"):
        raise SystemExit("30% MiniMax promo should end after Nov 15")
    prior = next(d for d in doc["deals"] if d["id"] == "fal-minimax-35")
    if prior.get("end") != "2026-10-31" or prior.get("status") != "ended":
        raise SystemExit("fal-minimax-35 should be archived with end Oct 31")
    if not deals.is_current(dict(prior, status="live"), "2026-10-31"):
        raise SystemExit("fal-minimax-35 should still be live on its end date")
    if deals.is_current(prior, "2026-11-01") or deals.is_current(dict(prior, status="live"), "2026-11-01"):
        raise SystemExit("fal-minimax-35 should not stay live on Nov 1")
    if deals.adjustment(nxt_live, mini35, plans) is not None:
        raise SystemExit("30% promo reused the 35% row price")
    if deals.row_adjustments(turbo30, [nxt_live], plans, "2026-10-31"):
        raise SystemExit("30% promo badged a price row before Nov 1")
    if not deals.row_adjustments(turbo30, [nxt_live], plans, "2026-11-01"):
        raise SystemExit("30% promo should badge its row on Nov 1")
    if not deals.row_adjustments(mini35, [dict(prior, status="live")], plans, "2026-10-31"):
        raise SystemExit("35% promo should still badge its row on Oct 31")
    quote = "From November 1 through November 15, 2026, the promotional discount is 30%. Standard rates resume November 16, 2026."
    turbo_url = "https://fal.ai/models/minimax/h3-max-turbo/text-to-video"
    if nxt.get("source_quote") != quote or turbo_url not in [s.get("url") for s in nxt.get("sources") or []]:
        raise SystemExit("fal-minimax-h3-30-nov quote or turbo source")
    if any(d.get("conditions", {}).get("new_users_only") or d.get("conditions", {}).get("code") or d.get("conditions", {}).get("annual_only")
           for d in [nxt]):
        raise SystemExit("30% promo should have no code and no new-user or annual limit")
    if "klingai.com" in json.dumps(doc["deals"]):
        raise SystemExit("do not add an unverified klingai.com promo")
    # History stays out of the live list.
    if any(d.get("season") == "2025" and deals.is_current(d, TODAY) for d in doc["history"]):
        raise SystemExit("2025 history was treated as live")
    print(f"ok {len(live)} live deals")


def by_id(deals_list, deal_id):
    return next(d for d in deals_list if d["id"] == deal_id)


def deals_host(url):
    from urllib.parse import urlsplit
    return (urlsplit(url).hostname or "").lower()


if __name__ == "__main__":
    main()
