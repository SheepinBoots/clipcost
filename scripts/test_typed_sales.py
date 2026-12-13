#!/usr/bin/env python3
"""Typed-in sale prices (data/typed_sales.json) fall back to list prices once their end passes.

No build needed: python3 scripts/test_typed_sales.py
"""
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import typed_sales

UTC = datetime.timezone.utc


def main():
    errors = []
    doc = typed_sales.load()
    ids = set()
    for s in doc["sales"]:
        sid = s["id"]
        if sid in ids:
            errors.append(f"{sid}: duplicate id")
        ids.add(sid)
        for k in ("vendor", "what", "label", "sale", "list", "checked", "checked_when", "source_url", "quote", "used_in"):
            if k not in s:
                errors.append(f"{sid}: missing {k}")
        if set(s["sale"]) != set(s["list"]):
            errors.append(f"{sid}: sale and list figures name different keys")
        datetime.date.fromisoformat(s["checked"])

    # A sale with an end: sale figures before it, list figures after it.
    fake = {"recheck_days": 7, "sales": [
        {"id": "x", "label": "10% off", "sale": {"720p": 0.09}, "list": {"720p": 0.10},
         "ends_at": "2026-12-14T00:00:00Z", "checked": "2026-12-13", "used_in": []},
        {"id": "y", "label": "5% off", "sale": {"720p": 0.095}, "list": {"720p": 0.10},
         "ends_at": None, "checked": "2026-12-01", "used_in": []},
    ]}
    before = datetime.datetime(2026, 12, 13, 23, 59, tzinfo=UTC)
    after = datetime.datetime(2026, 12, 14, 0, 0, 1, tzinfo=UTC)
    if typed_sales.figures("x", now=before, doc=fake) != {"720p": 0.09}:
        errors.append("sale figures not used before the end")
    if typed_sales.figures("x", now=after, doc=fake) != {"720p": 0.10}:
        errors.append("list figures not used after the end")
    if "ended" not in typed_sales.status("x", now=after, doc=fake):
        errors.append("status does not say the sale ended")
    if typed_sales.figures("y", now=after, doc=fake) != {"720p": 0.095}:
        errors.append("a sale with no stated end should stay active")

    # Daily-check findings: ended sales and stale no-end sales are flagged.
    found = {(f["id"], f["status"]) for f in typed_sales.findings("2026-12-14", doc=fake, now=after)}
    if ("x", "typed_sale_ended") not in found:
        errors.append("ended sale not flagged")
    if ("y", "typed_sale_recheck_due") not in found:
        errors.append("stale no-end sale not flagged for a re-read")
    if typed_sales.findings("2026-12-05", doc=fake, now=before):
        errors.append("fresh sales flagged")

    if errors:
        print("typed sales:")
        for x in errors:
            print(" -", x)
        sys.exit(1)
    print("typed sales: ok")


if __name__ == "__main__":
    main()
