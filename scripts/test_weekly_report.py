#!/usr/bin/env python3
"""Week assignment, the price log, and report HTML."""
import datetime
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import weekly_report as wr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def price(date, row, old, new, model="Wan 3.0"):
    return {
        "v": 1,
        "kind": "price",
        "id": f"price:{date}:{row}:{old}:{new}",
        "date": date,
        "model": "wan-3-0",
        "model_name": model,
        "platform": "fal",
        "plan_tier": "not listed",
        "resolution": "720p",
        "audio": "off",
        "variant": "Text to video",
        "old_usd_per_second": old,
        "new_usd_per_second": new,
        "source_url": "https://example.com/pricing",
        "row_id": row,
    }


def main():
    assert wr.format_usd(0.0272) == "$0.0272"
    assert wr.format_usd(0.08) == "$0.08"
    assert wr.format_usd(0.1) == "$0.10"
    assert wr.format_usd(1) == "$1.00"
    assert wr.format_pct(0.05, 0.08) == "+60%"
    assert wr.format_pct(0.10, 0.08) == "-20%"
    assert wr.format_pct(0, 0.08) is None
    assert wr.long_date("2026-10-26") == "Oct 26, 2026"

    one = [price("2026-10-27", "r1", 0.10, 0.08)]
    early = wr.assign(one, "2026-10-29")
    assert early["reports"] == []
    assert len(early["pending"]) == 1
    closed = wr.assign(one, "2026-10-30")
    assert closed["reports"] == []
    assert len(closed["pending"]) == 1

    two = one + [price("2026-10-28", "r2", 0.20, 0.10)]
    before_friday = wr.assign(two, "2026-10-29")
    assert before_friday["reports"] == []
    assert len(before_friday["pending"]) == 2
    friday = wr.assign(two, "2026-10-30")
    assert [report["id"] for report in friday["reports"]] == ["2026-w44"]
    assert friday["reports"][0]["week_start"] == "2026-10-26"
    assert friday["reports"][0]["through"] == "2026-10-30"
    assert friday["reports"][0]["rolled_from"] == []
    assert len(friday["reports"][0]["changes"]) == 2
    assert friday["pending"] == []

    rolled = [price("2026-10-22", "r1", 0.10, 0.08), price("2026-10-27", "r2", 0.20, 0.10)]
    week43 = wr.assign(rolled, "2026-10-23")
    assert week43["reports"] == []
    assert len(week43["pending"]) == 1
    week44 = wr.assign(rolled, "2026-10-30")
    assert [report["id"] for report in week44["reports"]] == ["2026-w44"]
    assert len(week44["reports"][0]["changes"]) == 2
    assert week44["reports"][0]["rolled_from"] == [{
        "iso_year": 2026, "iso_week": 43, "week_start": "2026-10-19", "count": 1,
    }]

    weekend = two + [price("2026-10-31", "r3", 0.05, 0.04)]
    friday_only = wr.assign(weekend, "2026-10-30")
    assert [event["row_id"] for event in friday_only["reports"][0]["changes"]] == ["r1", "r2"]
    assert friday_only["pending"] == []
    next_friday = wr.assign(weekend, "2026-11-06")
    assert [report["id"] for report in next_friday["reports"]] == ["2026-w44"]
    assert [event["row_id"] for event in next_friday["pending"]] == ["r3"]

    log = wr.load()
    week45_price_ids = {
        "price:2026-11-01:r001:0.0272:0.0408",
        "price:2026-11-01:r002:0.056:0.084",
        "price:2026-11-01:r003:0.112:0.168",
        "price:2026-11-01:r005:0.02:0.025",
        "price:2026-11-01:r006:0.08:0.1",
        "price:2026-11-05:r025:0.05:0.035",
        "price:2026-11-05:r026:0.1:0.07",
        "price:2026-11-05:r027:0.2:0.14",
    }
    price_ids = week45_price_ids | {
        "price:2026-11-11:r001:0.0408:0.051",
        "price:2026-11-11:r002:0.084:0.105",
        "price:2026-11-11:r003:0.168:0.21",
        "price:2026-11-11:r004:0.068:0.051",
        "price:2026-11-11:r005:0.025:0.0375",
        "price:2026-11-11:r006:0.1:0.15",
        "price:2026-11-11:r007:0.084:0.071",
        "price:2026-11-11:r008:0.206:0.118",
        "price:2026-11-11:r079:0.05875:0.04375",
        "price:2026-11-11:r081:0.0495:0.0325",
        "price:2026-11-11:r084:0.1175:0.0875",
        "price:2026-11-11:r086:0.099:0.065",
        "price:2026-11-11:r089:0.235:0.175",
        "price:2026-11-11:r091:0.198:0.13",
        "price:2026-11-11:r094:0.03917:0.02917",
        "price:2026-11-11:r096:0.033:0.02167",
        "price:2026-11-11:r099:0.06854:0.05104",
        "price:2026-11-11:r101:0.05775:0.03792",
        "price:2026-11-11:r104:0.13708:0.10208",
        "price:2026-11-11:r106:0.1155:0.07583",
        "price:2026-11-11:r109:0.05875:0.04375",
        "price:2026-11-11:r111:0.0495:0.0325",
        "price:2026-11-11:r113:0.06854:0.05104",
        "price:2026-11-11:r115:0.05775:0.03792",
        "price:2026-11-11:r117:0.235:0.175",
        "price:2026-11-11:r119:0.198:0.13",
        "price:2026-11-11:r121:0.39167:0.29167",
        "price:2026-11-11:r123:0.33:0.21667",
        "price:2026-11-11:r125:0.15667:0.11667",
        "price:2026-11-11:r127:0.132:0.08667",
        "price:2026-11-11:r130:0.03917:0.02917",
        "price:2026-11-11:r132:0.033:0.02167",
        "price:2026-11-13:r164:0.7975:0.57275",
        "price:2026-11-13:r165:0.7425:0.53325",
        "price:2026-11-13:r166:0.726:0.5214",
        "price:2026-11-20:r152:0.02597:0.02778",
        "price:2026-11-20:r153:0.04545:0.04861",
        "price:2026-11-20:r154:0.02727:0.02917",
        "price:2026-11-23:r075:0.5914:0.74367",
        "price:2026-11-24:r079:0.03436:0.03125",
        "price:2026-11-24:r081:0.02084:0.01875",
        "price:2026-11-24:r084:0.07562:0.06875",
        "price:2026-11-24:r086:0.04584:0.04125",
        "price:2026-11-24:r089:0.15124:0.1375",
        "price:2026-11-24:r091:0.09166:0.0825",
        "price:2026-11-24:r094:0.02062:0.01875",
        "price:2026-11-24:r096:0.0125:0.01125",
        "price:2026-11-24:r099:0.04124:0.0375",
        "price:2026-11-24:r101:0.025:0.0225",
        "price:2026-11-24:r104:0.0825:0.075",
        "price:2026-11-24:r106:0.05:0.045",
        "price:2026-11-24:r109:0.04124:0.0375",
        "price:2026-11-24:r111:0.025:0.0225",
        "price:2026-11-24:r113:0.04812:0.04375",
        "price:2026-11-24:r115:0.02916:0.02625",
        "price:2026-11-24:r117:0.165:0.15",
        "price:2026-11-24:r119:0.1:0.09",
        "price:2026-11-24:r121:0.275:0.25",
        "price:2026-11-24:r123:0.16667:0.15",
        "price:2026-11-24:r125:0.11:0.1",
        "price:2026-11-24:r127:0.06667:0.06",
        "price:2026-11-24:r130:0.0275:0.025",
        "price:2026-11-24:r132:0.01667:0.015",
        "price:2026-11-26:r081:0.01875:0.01667",
        "price:2026-11-26:r086:0.04125:0.03667",
        "price:2026-11-26:r091:0.0825:0.07333",
        "price:2026-11-26:r096:0.01125:0.01",
        "price:2026-11-26:r101:0.0225:0.02",
        "price:2026-11-26:r106:0.045:0.04",
        "price:2026-11-26:r111:0.0225:0.02",
        "price:2026-11-26:r115:0.02625:0.02333",
        "price:2026-11-26:r119:0.09:0.08",
        "price:2026-11-26:r123:0.15:0.13333",
        "price:2026-11-26:r127:0.06:0.05333",
        "price:2026-11-26:r132:0.015:0.01333",
    }
    logged_price_ids = {event["id"] for event in log if event["kind"] == "price"}
    # Every price change known when this list was written is still logged, and nothing is logged twice.
    assert price_ids <= logged_price_ids
    assert len([event["id"] for event in log]) == len({event["id"] for event in log})
    # Later price changes are checked against the log itself: each id restates its own fields, and for
    # every row still in the catalog the latest logged price is the price in prices.json.
    for event in log:
        if event["kind"] == "price":
            assert event["id"] == (
                f"price:{event['date']}:{event['row_id']}:"
                f"{event['old_usd_per_second']}:{event['new_usd_per_second']}"
            ), event["id"]
            assert event["source_url"].startswith("https://"), event["id"]
    catalog = {row["id"]: row for row in json.load(open(os.path.join(ROOT, "data", "prices.json"), encoding="utf-8"))["rows"]}
    latest_logged = {}
    for event in log:
        if event["kind"] == "price":
            latest_logged[event["row_id"]] = event
    for row_id, event in latest_logged.items():
        if row_id in catalog and catalog[row_id].get("status") != "discontinued":
            assert abs(float(catalog[row_id]["usd_per_second"]) - float(event["new_usd_per_second"])) < 1e-9, (
                row_id, catalog[row_id]["usd_per_second"], event["new_usd_per_second"], event["id"]
            )
    assert any(event["kind"] == "note" and "a4f84a1" in event["text"] for event in log)
    future_start = "promo_started:deal:fal-minimax-h3-30-nov:2026-11-01"
    nov1_ends = {
        "promo_ended:row:r181:2026-10-31",
        "promo_ended:row:r182:2026-10-31",
        "promo_ended:row:r183:2026-10-31",
        "promo_ended:row:r186:2026-10-31",
        "promo_ended:row:r187:2026-10-31",
        "promo_ended:row:r188:2026-10-31",
        "promo_ended:deal:hf-genjutsu-api-50:2026-10-31",
        "promo_ended:deal:runway-enterprise-2mo:2026-10-31",
        "promo_ended:deal:fal-minimax-35:2026-10-31",
        "promo_ended:deal:hf-kling3-unlimited-7d:2026-10-30",
    }
    hailuo_end = "promo_ended:deal:mag-hailuo-fast-unlimited:2026-11-06"
    flux_end = "promo_ended:deal:fal-flux3-75:2026-11-07"
    krea_end = "promo_ended:deal:krea3-openrouter-50:2026-11-10"
    wan_api_end = "promo_ended:deal:hf-api-wan-60:2026-11-11"
    nov15_ends = {f"promo_ended:row:r{n}:2026-11-15" for n in range(191, 197)} | {
        "promo_ended:deal:hf-plus-monthly-first:2026-11-15",
        "promo_ended:deal:hf-ultra-monthly-first:2026-11-15",
        "promo_ended:deal:hf-ultra-6k-monthly-first:2026-11-15",
        "promo_ended:deal:hf-ultra-9k-monthly-first:2026-11-15",
        "promo_ended:deal:hf-seedance-unlimited-1111:2026-11-15",
        "promo_ended:deal:fal-minimax-h3-30-nov:2026-11-15",
    }
    promo_ids = {event["id"] for event in log if event["kind"] in ("promo_started", "promo_ended")}
    week_ids = {
        "promo_ended:deal:hf-wan3-unlimited-7d:2026-10-20",
        "promo_started:deal:runway-kling4-unlimited-3d:2026-10-21",
        "promo_started:deal:runway-kling4-25:2026-10-21",
        "promo_started:deal:mag-premium-annual-50:2026-10-23",
        "promo_started:deal:runway-api-kling4-20:2026-10-25",
        "promo_ended:deal:mag-premium-annual-50:2026-10-26",
        "promo_started:deal:hf-seedance-unlimited-7d:2026-10-30",
        "promo_started:deal:hf-kling4-launch:2026-10-21",
    }
    flux50_end = "promo_ended:deal:fal-flux3-50:2026-11-21"
    # The 63% phase of Higgsfield's Black Friday sale ended 2026-11-23T00:00:00Z (logged by the Nov 22 run).
    hf_bf63_ends = {f"promo_ended:deal:{i}:2026-11-22" for i in (
        "hf-plus-annual", "hf-ultra-annual", "hf-plus-monthly-first", "hf-ultra-monthly-first",
        "hf-ultra-6k-annual", "hf-ultra-9k-annual", "hf-ultra-6k-monthly-first", "hf-ultra-9k-monthly-first")}
    known_promo_ids = week_ids | {future_start} | nov1_ends | {hailuo_end, flux_end, krea_end, wan_api_end} | nov15_ends | {"promo_ended:deal:krea-bf-seedance-75:2026-11-19", flux50_end} | hf_bf63_ends
    # Every promo event known when this list was written is still logged.
    assert known_promo_ids <= promo_ids
    # Later promo events restate their own kind, subject and end or start date, and name an https source.
    for event in log:
        if event["kind"] in ("promo_started", "promo_ended") and event["id"] not in known_promo_ids:
            parts = event["id"].split(":")
            assert len(parts) == 4 and parts[0] == event["kind"], event["id"]
            when = event.get("ended") if event["kind"] == "promo_ended" else event.get("started")
            assert when is None or parts[3] == when, (event["id"], when)
            subject = event.get("deal_id") or event.get("row_id")
            assert subject is None or parts[2] == subject, (event["id"], subject)
            assert (event.get("source_url") or "https://").startswith("https://"), event["id"]
    flux50 = next(event for event in log if event["id"] == flux50_end)
    assert flux50["date"] == "2026-11-22" and flux50["ended"] == "2026-11-21"
    assert flux50["end_is_estimate"] is False and flux50["checked"] == "2026-11-22"
    assert flux50["deal_id"] == "fal-flux3-50" and flux50["vendor"] == "fal"
    flux = next(event for event in log if event["id"] == flux_end)
    assert flux["date"] == "2026-11-08" and flux["ended"] == "2026-11-07"
    assert flux["end_is_estimate"] is False and flux["checked"] == "2026-11-08"
    later = next(event for event in log if event["id"] == future_start)
    assert later["date"] == "2026-11-01" and later["started"] == "2026-11-01"
    assert later["checked"] == "2026-10-31" and later["vendor"] == "fal"
    higgs = next(event for event in log if event["id"].startswith("promo_ended:deal:hf-wan3"))
    assert higgs["end_is_estimate"] is True
    assert higgs["source_url"].startswith("https://")

    report = friday["reports"][0]
    body = wr.render_report_body(report, [])
    assert body.count("<h1>") == 1
    assert "AI video price changes, week of Oct 26, 2026" in body
    assert "$0.10" in body and "$0.08" in body and "-20%" in body
    assert "Plan tier" in body and "Resolution" in body and "Audio" in body
    assert "audio" not in body.lower() or "off" in body
    assert ">off<" in body
    assert "newsletter" not in body.lower()
    assert "Sponsor" not in body
    assert "<table>" in body
    desc = wr.report_description(report)
    assert "2 per-second price changes" in desc
    assert "Oct 20 to Oct 30, 2026" in desc
    ld = wr.report_jsonld(report, "https://vidfare.com/reports/2026-w44/")
    assert ld["headline"] == wr.report_h1(report)
    assert ld["description"] == desc
    assert ld["@type"] == "Article"

    held = [price("2026-10-21", "a", 0.10, 0.08), price("2026-10-22", "b", 0.20, 0.10)]
    assert wr.assign(held, "2026-10-23")["reports"] == []
    first_prices = wr.assign(held, "2026-10-30")
    assert [item["id"] for item in first_prices["reports"]] == ["2026-w44"]
    assert first_prices["reports"][0]["covered_from"] == "2026-10-20"

    one_promo = [{
        "v": 1, "kind": "promo_started", "id": "promo_started:deal:only:2026-10-27",
        "date": "2026-10-27", "checked": "2026-10-27", "started": "2026-10-27",
        "title": "Only promo", "vendor": "fal", "source_url": "https://example.com/only", "deal_id": "only",
    }]
    assert wr.assign(one_promo, "2026-10-30")["reports"] == []
    added = [{
        "v": 1, "kind": "added", "id": "added:1", "date": "2026-10-27", "checked": "2026-10-27",
        "model": "wan-3-0", "model_name": "Wan 3.0", "platform": "fal", "what": "model",
        "source_url": "https://example.com/new",
    }, {
        "v": 1, "kind": "added", "id": "added:2", "date": "2026-10-28", "checked": "2026-10-28",
        "model": "kling-3-0", "model_name": "Kling 3.0", "platform": "fal", "what": "model",
        "source_url": "https://example.com/new2",
    }]
    assert wr.assign(added, "2026-10-30")["reports"] == []

    launch = wr.assign(log, "2026-10-30")
    assert [item["id"] for item in launch["reports"]] == ["2026-w44"]
    edition = launch["reports"][0]
    assert edition["covered_from"] == "2026-10-20"
    assert edition["covered_through"] == "2026-10-30"
    assert edition["first"] is True
    assert launch["pending"] == []
    assert {event["id"] for event in edition["changes"]} == week_ids
    held_start = wr.assign(log, "2026-11-06")
    assert [item["id"] for item in held_start["reports"]] == ["2026-w44", "2026-w45"]
    assert held_start["pending"] == []
    week45 = held_start["reports"][1]
    assert week45["week_start"] == "2026-11-02" and week45["through"] == "2026-11-06"
    assert {event["id"] for event in week45["changes"]} == week45_price_ids | nov1_ends | {future_start, hailuo_end}
    assert not any(event["id"] == "price:2026-11-05:r072:0.1:0.07" for event in log)
    omni_launch = next(event for event in log if event["id"] == "added:2026-11-05:gemini-omni-1.2-flash")
    assert omni_launch["kind"] == "added" and omni_launch["variant"] == "gemini-omni-1.2-flash"
    assert omni_launch["date"] == "2026-11-05" and omni_launch["checked"] == "2026-11-09"
    assert "$0.07/s" in omni_launch["what"] and "$0.10/s" in omni_launch["what"]
    week45_body = wr.render_report_body(week45, log)
    assert "$0.112/s to $0.168/s" in week45_body
    assert "+50%" in week45_body
    assert "-30%" in week45_body
    assert "https://replicate.com/alibaba/wan-3" in week45_body
    assert "<h2>What changed</h2>" in week45_body
    assert "<h2>Biggest price moves</h2>" in week45_body
    assert "<h2>Takeaways</h2>" in week45_body
    takeaways = week45_body.split("<h2>Takeaways</h2>", 1)[1].split("<h2>", 1)[0]
    assert 2 <= takeaways.count("<li>") <= 4
    assert "sora" not in week45_body.lower()
    assert wr.report_content_date(week45, log, "2026-10-30") == "2026-11-09"
    assert len(wr.report_meta(week45)) <= 160
    assert len(wr.INDEX_DESCRIPTION) <= 160
    assert wr.index_content_date(wr.assign(log, "2026-11-11"), log, "2026-11-11") == "2026-11-11"
    price_table, _, added_section = week45_body.partition("<h2>New models and platforms</h2>")
    assert "gemini-omni-1.1-flash" not in price_table
    assert "gemini-omni-1.2-flash" in added_section
    assert "$0.07/s" in added_section
    hailuo = next(event for event in log if event["id"] == hailuo_end)
    assert hailuo["end_is_estimate"] is True and hailuo["ended"] == "2026-11-06" and hailuo["date"] == "2026-11-06"
    assert wr.change_counts(edition) == {"price": 0, "promo_started": 6, "promo_ended": 2}
    assert sum(wr.change_counts(edition).values()) == 8
    launch_body = wr.render_report_body(edition, log)
    assert launch_body.count("<h1>") == 1
    assert "AI video price changes, week of Oct 26, 2026" in launch_body
    assert "Oct 20 to Oct 30, 2026" in launch_body
    assert wr.NO_PRICE_NOTE in launch_body
    assert "<h2>Promos started</h2>" in launch_body
    assert "<h2>Promos ended</h2>" in launch_body
    assert "estimated" in launch_body
    assert "https://www.magnific.com/pricing" in launch_body
    assert "https://www.linkedin.com/posts/higgsfield_wan-30-is-now-unlimited-on-higgsfield-for-activity-7515878808928063489-grCC" in launch_body
    assert "https://x.com/runwayml/status/2112925874144030784" in launch_body
    assert "https://x.com/RunwayMLDevs/status/2113711678399668463" in launch_body
    assert "https://x.com/higgsfield/status/2115929160447393797" in launch_body
    assert "7 days of unlimited Seedance 2.5 (zero credit cost) for new users" in launch_body
    assert "https://higgsfield.ai/creator-hub/changelog#kling-4" in launch_body
    assert "Kling 4.0 limited-time launch discount (amount shown at checkout)" in launch_body
    assert "New models and platforms" not in launch_body
    assert "newsletter" not in launch_body.lower()
    launch_desc = wr.report_description(edition)
    assert launch_desc == wr.report_jsonld(edition, "https://example.com")["description"]

    three = [{"id": f"2026-w{n}", "week_start": day} for n, day in
             ((44, "2026-10-26"), (45, "2026-11-02"), (46, "2026-11-09"))]
    first, middle, last = (wr.render_report_nav(three, i) for i in range(3))
    assert "Previous" not in first and 'Next report: <a href="/reports/2026-w45/">week of Nov 2, 2026</a>' in first
    assert "/reports/2026-w44/" in middle and "/reports/2026-w46/" in middle
    assert "/reports/2026-w45/" in last and "Next" not in last
    assert wr.render_report_nav(three[:1], 0) == ""

    index = wr.render_index_body(launch, log)
    assert "AI video price change reports" in index
    assert wr.INDEX_LEAD in index
    assert wr.INDEX_DESCRIPTION not in index
    assert "week of Oct 26, 2026" in index
    assert "/reports/2026-w44/" in index
    assert "count toward the two-change minimum" in index
    assert "newsletter" not in index.lower()
    index_ld = wr.index_jsonld("https://vidfare.com/reports/")
    assert index_ld["name"] == wr.INDEX_H1
    assert index_ld["description"] == wr.INDEX_DESCRIPTION

    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "price_changes.jsonl")
        record = wr.price_record(
            {"models": {"wan-3-0": {"name": "Wan 3.0"}}},
            {"id": "r9", "model": "wan-3-0", "platform": "fal", "variant": "Text to video",
             "resolution": "720p", "audio": False, "source_url": "https://example.com/p", "plan_name": "Pro"},
            0.2, 0.1, "2026-10-30",
        )
        assert record["plan_tier"] == "Pro"
        assert record["audio"] == "off"
        assert record["old_usd_per_second"] == 0.2
        assert wr.append_event(record, path) is True
        assert wr.append_event(record, path) is False
        assert len(wr.load(path)) == 1
        ended = wr.promo_ended_deal(
            {"id": "x", "end": "2026-11-01", "title": "Example", "vendor": "fal",
             "source_url": "https://example.com/d", "end_is_estimate": False},
            "2026-11-02",
        )
        assert wr.append_event(ended, path) is True

    preview = tempfile.mkdtemp(prefix="vidfare-preview-")
    subprocess.check_call(
        [sys.executable, os.path.join(ROOT, "scripts", "preview_report.py"),
         "--as-of", "2026-10-30", "--out", preview],
        cwd=ROOT,
    )
    page = os.path.join(preview, "reports", "index.html")
    html = open(page, encoding="utf-8").read()
    assert html.count("<h1>") == 1
    assert "<h1>AI video price change reports</h1>" in html
    assert wr.INDEX_LEAD in html
    assert f'<meta name="description" content="{wr.INDEX_DESCRIPTION}">' in html
    assert len(wr.INDEX_DESCRIPTION) <= 160
    assert 'rel="canonical" href="https://vidfare.com/reports/"' in html
    assert 'name="robots" content="index,follow"' in html
    assert "vidfare.goatcounter.com" in html
    assert "week of Oct 26, 2026" in html
    assert "/reports/2026-w44/" in html
    assert html.count('<section class="news" id="newsletter">') == 1  # one signup on the reports index (Emmanuel 2026-11-24)
    assert '"@type": "CollectionPage"' in html
    assert wr.INDEX_DESCRIPTION in html.split('application/ld+json">', 1)[1]
    week = os.path.join(preview, "reports", "2026-w44", "index.html")
    week_html = open(week, encoding="utf-8").read()
    assert week_html.count("<h1>") == 1
    assert "<h1>AI video price changes, week of Oct 26, 2026</h1>" in week_html
    assert "Oct 20 to Oct 30, 2026" in week_html
    assert wr.NO_PRICE_NOTE in week_html
    assert "<h2>Promos started</h2>" in week_html
    assert "<h2>Promos ended</h2>" in week_html
    assert "https://www.magnific.com/pricing" in week_html
    assert 'rel="canonical" href="https://vidfare.com/reports/2026-w44/"' in week_html
    assert 'name="robots" content="index,follow"' in week_html
    assert "vidfare.goatcounter.com" in week_html
    assert week_html.count('<section class="news" id="newsletter">') == 1  # one signup per weekly report
    assert '"@type": "Article"' in week_html
    assert wr.report_description(wr.assign(wr.load(), "2026-10-30")["reports"][0]) in week_html
    assert "https://x.com/higgsfield/status/2115929160447393797" in week_html
    assert "6 promos started" in week_html
    assert "2 promos ended" in week_html
    dist_week = os.path.join(ROOT, "dist", "reports", "2026-w44", "index.html")
    dist_html = open(dist_week, encoding="utf-8").read()
    assert dist_html.count("<h1>") == 1
    assert "<h1>AI video price changes, week of Oct 26, 2026</h1>" in dist_html
    assert "7 days of unlimited Seedance 2.5 (zero credit cost) for new users" in dist_html
    assert "Kling 4.0 limited-time launch discount (amount shown at checkout)" in dist_html
    assert "6 promos started" in dist_html
    assert "2 promos ended" in dist_html
    assert dist_html.count('<section class="news" id="newsletter">') == 1
    assert "vidfare.goatcounter.com" in dist_html
    print("ok", week)


if __name__ == "__main__":
    main()
