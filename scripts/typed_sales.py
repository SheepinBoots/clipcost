"""Typed-in sale prices that are not catalog rows or deal records (data/typed_sales.json).

Guides call figures(sale_id) instead of typing a sale price: it returns the sale figures while
the sale is active and the list figures once its stated end (ends_at, UTC) has passed. The daily
check calls findings(today) to flag ended sales and sales with no stated end that are due a re-read.
"""
import datetime
import json
import os

import deals as dealmod

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "typed_sales.json")
_DOC = None


def load(path=None):
    global _DOC
    if path:
        return json.load(open(path, encoding="utf-8"))
    if _DOC is None:
        _DOC = json.load(open(PATH, encoding="utf-8"))
    return _DOC


def get(sale_id, doc=None):
    for s in (doc or load())["sales"]:
        if s["id"] == sale_id:
            return s
    raise KeyError(sale_id)


def active(sale_id, now=None, doc=None):
    """True until the sale's stated end has passed. A sale with no stated end stays active."""
    s = get(sale_id, doc)
    if not s.get("ends_at"):
        return True
    return not dealmod.ends_at_passed({"ends_at": s["ends_at"]}, now=now)


def figures(sale_id, now=None, doc=None):
    """The sale figures while the sale is active, else the list figures."""
    s = get(sale_id, doc)
    return dict(s["sale"] if active(sale_id, now, doc) else s["list"])


def status(sale_id, now=None, doc=None):
    """Short status text for a table cell."""
    s = get(sale_id, doc)
    if active(sale_id, now, doc):
        end = "no end date stated" if not s.get("ends_at") else f"until {dealmod.format_end_display({'ends_at': s['ends_at']}, short=True)}"
        return f"{s['label']}, {end}"
    return f"list price ({s['label']} ended {s['ends_at'][:10]})"


def findings(today, doc=None, now=None):
    """Daily-check findings: typed_sale_ended (past its end) and typed_sale_recheck_due (no end, stale check)."""
    doc = doc or load()
    max_age = int(doc.get("recheck_days") or 7)
    day = datetime.date.fromisoformat(today)
    out = []
    for s in doc["sales"]:
        if s.get("ends_at"):
            if not active(s["id"], now, doc):
                out.append({"kind": "typed_sale", "id": s["id"], "status": "typed_sale_ended", "ends_at": s["ends_at"],
                            "used_in": s.get("used_in", []), "note": "guides now show the list figures; remove the entry once the pages are re-read"})
            continue
        age = (day - datetime.date.fromisoformat(s["checked"])).days
        if age > max_age:
            out.append({"kind": "typed_sale", "id": s["id"], "status": "typed_sale_recheck_due", "checked": s["checked"],
                        "url": s.get("source_url"), "used_in": s.get("used_in", [])})
    return out
