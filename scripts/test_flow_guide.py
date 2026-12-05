#!/usr/bin/env python3
"""Flow calculator: announced retiring_on does not drop models until confirmed."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flow_guide
import update_prices as up
import timefmt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, "dist", "guides", "google-flow-credits-calculator", "index.html")

errors = []


def check(ok, msg):
    if not ok:
        errors.append(msg)


announced = {"id": "flow-veo31-fast", "retiring_on": "2026-12-05"}
check(flow_guide.is_current(announced, "2026-12-04") is True, "is_current before announced date")
check(flow_guide.is_current(announced, "2026-12-05") is True, "is_current on announced date")
check(flow_guide.is_current(announced, "2026-12-06") is True, "is_current after announced date")
check(flow_guide.is_current({**announced, "retired_confirmed": True}, "2026-12-05") is False, "is_current when confirmed")
check(flow_guide.is_current({**announced, "retired_confirmed_on": "2026-12-06"}, "2026-12-06") is False, "is_current when confirmed_on")

# The daily check must keep re-reading these rows on the announced date.
check(up.retired(announced, "2026-12-05") is False, "update_prices still checks on announced date")
check(up.retired({**announced, "retired_confirmed": True}, "2026-12-05") is True, "update_prices skips when confirmed")

db = json.load(open(os.path.join(ROOT, "data", "prices.json")))
notice = next(n for n in db["flow"]["notices"] if n["id"] == "retirement")
check(notice.get("checked_at"), "retirement notice has checked_at")
check(not flow_guide.retirement_confirmed(notice), "retirement notice is not confirmed")
for rid in ("flow-veo31-fast", "flow-veo31-quality", "flow-omni11-720p", "flow-omni11-360p"):
    rec = next(c for c in db["flow"]["credit_costs"] if c["id"] == rid)
    check(flow_guide.is_current(rec, "2026-12-05"), f"{rid} stays current")
    check(up.retired(rec, "2026-12-05") is False, f"{rid} still re-checked")
    check(rec.get("source_url", "").startswith("https://"), f"{rid} source url")
    check(rec.get("checked") == "2026-12-05", f"{rid} checked date")

note = flow_guide.still_listed_note(notice)
check("retire on December 5, 2026" in note, f"note has long date: {note}")
check("Dec 5, 2026, 12:13 PM ET (9:13 AM PT)" in note, f"note has check time: {note}")
check("still lists them" in note and "standard rates until then" in note, "note lists until-then wording")
check("Caracas" not in note and "UTC" not in note, "note has no Caracas or UTC")

if os.path.exists(PAGE):
    html = open(PAGE, encoding="utf-8").read()
    check("Retired 2026-12-05" not in html, "built page has Retired 2026-12-05 banner")
    check("Before that date, Google Flow Help said" not in html, "built page treats quote as history")
    check("The calculator drops those models after that date." not in html, "FAQ still says calculator drops models")
    check(note in html, "still-listed note missing from page")
    # FAQ visible and JSON-LD share the note
    check(html.count(note) >= 2, "note should appear in banner and FAQ/JSON-LD")
    m = re.search(r"const FLOW=(\{.*?\});", html)
    check(m, "FLOW payload missing")
    if m:
        flow = json.loads(m.group(1))
        ids = {c["id"] for c in flow["costs"]}
        for rid in ("flow-veo31-fast", "flow-veo31-quality", "flow-omni11-720p", "flow-omni11-360p", "flow-veo31-lite", "flow-omni12-720p"):
            check(rid in ids, f"FLOW.costs missing {rid}")
        check("flow-veo31-lite-lower-priority" not in ids, "lower-priority mode should stay out of the calculator")
    for name in ("Veo 3.1 Fast", "Veo 3.1 Quality", "Omni Flash 1.1"):
        check(name in html, f"table/copy missing {name}")
    # FAQ question and JSON-LD
    check("What changes in Flow on 2026-12-05?" in html, "FAQ question missing")
    check("Caracas" not in html, "page mentions Caracas")
    # Do not invent a retirement clock time
    check("retire on December 5, 2026, but its help" in html, "consistent retire wording missing")

if errors:
    print("flow guide:")
    for e in errors:
        print("-", e)
    sys.exit(1)
print("flow guide ok")
