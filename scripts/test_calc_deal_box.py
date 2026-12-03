#!/usr/bin/env python3
"""Cheapest-current-deal box under the credit calculator.

The box is built from live rows in data/deals.json. Prices are the
price_after / price_before values already stored there. A deal past its
end or ends_at is not offered, and the page hides the box when none apply.
"""
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deals

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = "2026-12-01"
PAGE = os.path.join(ROOT, "dist", "calculator", "index.html")


def main():
    errors = []
    doc = deals.load()
    db = json.load(open(os.path.join(ROOT, "data", "prices.json"), encoding="utf-8"))
    plans = db["plans"]
    offers = deals.calculator_offers(doc["deals"], TODAY)
    ids = [o["id"] for o in offers]
    if len(ids) != len(set(ids)):
        errors.append("duplicate offer ids")
    stored_after = set()
    for deal in doc["deals"]:
        for pair in deals.pairs(deal):
            price = deals._price_num(pair.get("price_after"))
            if price is not None:
                stored_after.add(price)
        if deal.get("status") != "live" or (deal.get("end") and deal["end"] < TODAY):
            if deal["id"] in ids:
                errors.append(f"ended deal {deal['id']} is in the calculator offers")
    for offer in offers:
        if offer["id"] not in {d["id"] for d in doc["deals"] if deals.is_current(d, TODAY)}:
            errors.append(f"{offer['id']} is not a live deal on {TODAY}")
        for pair in offer["prices"]:
            if pair["price_after"] not in stored_after:
                errors.append(f"{offer['id']} price_after {pair['price_after']} is not in deals.json")
            if pair["price_before"] is not None and pair["price_before"] not in {
                deals._price_num(p.get("price_before")) for d in doc["deals"] for p in deals.pairs(d)
            }:
                errors.append(f"{offer['id']} price_before {pair['price_before']} is not in deals.json")
        if "ends_at" not in offer:
            errors.append(f"{offer['id']} is missing ends_at")

    pro = plans["krea-pro-yearly"]
    hit = deals.cheapest_calculator_deal(offers, "krea-pro-yearly", pro, now=_utc("2026-12-01T18:00:00Z"))
    if not hit or hit["id"] != "krea-yearly-40" or hit["price_after"] != 21 or hit["price_before"] != 35:
        errors.append(f"Krea Pro yearly should show the stored $21 deal, got {hit}")
    elif hit["ends_at"]:
        errors.append(f"Krea standing yearly deal should have no ends_at, got {hit['ends_at']}")
    basic = deals.cheapest_calculator_deal(offers, "krea-basic-yearly", plans["krea-basic-yearly"])
    if not basic or basic["price_after"] != 5.25:
        errors.append(f"Krea Basic yearly should show the stored $5.25, got {basic}")
    monthly = deals.cheapest_calculator_deal(offers, "krea-pro-monthly", plans["krea-pro-monthly"])
    if monthly is not None:
        errors.append(f"Krea Pro monthly has no priced live deal, got {monthly}")
    hf = deals.cheapest_calculator_deal(offers, "hf-starter", plans["hf-starter"])
    if hf is not None:
        errors.append(f"Higgsfield Starter has no priced live deal, got {hf}")
    other_model = deals.cheapest_calculator_deal(
        offers, "krea-pro-yearly", pro, model="wan-3-0", now=_utc("2026-12-01T18:00:00Z")
    )
    if not other_model or other_model["price_after"] != 21:
        errors.append(f"a plan sale with no model list should still apply, got {other_model}")
    past = deals.cheapest_calculator_deal(
        offers, "krea-pro-yearly", pro, now=_utc("2026-12-03T08:00:00Z")
    )
    if not past or past["id"] != "krea-yearly-40" or past["price_after"] != 21:
        errors.append(f"standing Krea yearly deal should stay visible after the Cyber Monday deadline, got {past}")
    just_before = deals.cheapest_calculator_deal(
        offers, "krea-pro-yearly", pro, now=_utc("2026-12-03T07:59:59Z")
    )
    if not just_before or just_before["price_after"] != 21:
        errors.append(f"deal should stay visible until ends_at, got {just_before}")

    # A priced deal beats an applicable deal that stores no dollar amount.
    sample = [
        {
            "id": "no-price",
            "title": "Percent only",
            "platforms": ["Krea"],
            "models": [],
            "plans": [],
            "plan_ids": [],
            "percent": 10,
            "ends_at": "",
            "end_label": "",
            "prices": [],
        },
        {
            "id": "priced",
            "title": "Stored price",
            "platforms": ["Krea"],
            "models": [],
            "plans": [],
            "plan_ids": ["krea-pro-yearly"],
            "percent": None,
            "ends_at": "",
            "end_label": "",
            "prices": [{"plan": "Pro", "plan_id": "krea-pro-yearly", "price_before": 28, "price_after": 9, "percent": None}],
        },
    ]
    picked = deals.cheapest_calculator_deal(sample, "krea-pro-yearly", pro)
    if not picked or picked["id"] != "priced" or picked["price_after"] != 9:
        errors.append(f"unpriced deal must not invent a price, got {picked}")

    if not os.path.isfile(PAGE):
        errors.append("calculator page was not built")
    else:
        html = open(PAGE, encoding="utf-8").read()
        if 'id="cheapestDeal"' not in html or "Cheapest current deal" not in html:
            errors.append("calculator page is missing the cheapest-deal box")
        if "cheapestDeal" in html.split("<footer>", 1)[-1]:
            errors.append("deal box was placed in the footer")
        main = html.split("<main", 1)[-1].split("</main>", 1)[0]
        table_at = main.find('id="ct"')
        box_at = main.find('id="cheapestDeal"')
        if table_at < 0 or box_at < 0 or not table_at < box_at:
            errors.append("deal box must sit under the calculator result table")
        match = re.search(r"const DEALOFFERS=(\[.*?\]);", html)
        if not match:
            errors.append("calculator page is missing DEALOFFERS")
        else:
            embedded = json.loads(match.group(1))
            live_ids = {o["id"] for o in offers}
            got_ids = {o["id"] for o in embedded}
            if got_ids != live_ids:
                errors.append(f"embedded offers {sorted(got_ids - live_ids)} extra, {sorted(live_ids - got_ids)} missing")
            by_id = {o["id"]: o for o in embedded}
            krea = by_id.get("krea-yearly-40")
            if not krea or krea.get("ends_at"):
                errors.append("embedded Krea standing offer should have no ends_at")
            if krea:
                afters = {p.get("price_after") for p in krea.get("prices") or []}
                if afters != {5.25, 21, 42, 63}:
                    errors.append(f"embedded Krea prices are not the deals.json prices: {afters}")
            if "hf-api-wan-60" in got_ids:
                errors.append("an ended deal was embedded")
        if re.search(r"\bsora\b", html, re.I):
            errors.append("calculator page names Sora")

    if errors:
        raise SystemExit("calculator deal box:\n- " + "\n- ".join(errors))
    print("ok calculator cheapest-deal box")


def _utc(text):
    return datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))


if __name__ == "__main__":
    main()
