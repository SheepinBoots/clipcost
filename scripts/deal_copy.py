"""Deal-driven guide copy.

Guides must not hardcode sale wording. They ask this module whether a deal is
live (from data/deals.json, using deals.is_current, which also honors an exact
ends_at) and get the end label in the site's ET-first format. When a deal has
ended, the same helpers give "ended" wording so stale sale text never ships.
"""
import deals as dealmod
from timefmt import et_pt

HF_BF_IDS = (
    "hf-plus-annual",
    "hf-ultra-annual",
    "hf-plus-monthly-first",
    "hf-ultra-monthly-first",
    "hf-ultra-6k-annual",
    "hf-ultra-9k-annual",
    "hf-ultra-6k-monthly-first",
    "hf-ultra-9k-monthly-first",
)


def _deals_by_id(g):
    """Deal records from the build globals, or straight from data/deals.json."""
    if "DEAL_BY_ID" not in g:
        import json
        import os
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "deals.json")
        doc = json.load(open(path, encoding="utf-8"))
        records = doc["deals"] if isinstance(doc, dict) else doc
        g["DEAL_BY_ID"] = {d["id"]: d for d in records}
    return g["DEAL_BY_ID"]


def _today(g):
    if not g.get("TODAY"):
        from timefmt import us_today
        g["TODAY"] = us_today().isoformat()
    return g["TODAY"]


# Higgsfield runs one sale after another and records each as its own deal set.
# Guides ask for the logical Black Friday ids; each set stores the same tiers
# under its own id prefix. Newest set first: (prefix, name, short name).
# The plain Black Friday ids have no prefix.
HF_SALE_SETS = (
    ("hf-global-", "Special Global Sale", "Special Global"),
    ("hf-draft-", "Seedance 2.5 Draft sale", "Seedance 2.5 Draft"),
    ("hf-dec-", "December sale", "December"),
    ("", "Black Friday sale", "Black Friday"),
)
HF_GLOBAL_PREFIX = "hf-global-"
HF_DRAFT_PREFIX = "hf-draft-"
HF_DEC_PREFIX = "hf-dec-"
HF_SALE_PREFIXES = tuple(p for p, _, _ in HF_SALE_SETS if p)


def set_id(prefix, deal_id):
    """The id of logical tier deal_id (e.g. hf-plus-annual) inside the set with this prefix."""
    return prefix + deal_id[3:] if prefix else deal_id


def _set_records(g, prefix):
    by_id = _deals_by_id(g)
    return [by_id[set_id(prefix, i)] for i in HF_BF_IDS if set_id(prefix, i) in by_id]


def hf_sale_set(g):
    """(prefix, name, short) of the sale set guides use: the newest set that is live now,
    else the set that ended last (ties go to the newer set)."""
    today = _today(g)
    ended = []
    for s in HF_SALE_SETS:
        recs = _set_records(g, s[0])
        if not recs:
            continue
        if any(dealmod.is_current(d, today) for d in recs):
            return s
        ended.append((s, max(str(d.get("end") or "") for d in recs)))
    if not ended:
        return HF_SALE_SETS[-1]
    return max(ended, key=lambda x: x[1])[0]


def _resolve(g, deal_id):
    by_id = _deals_by_id(g)
    if deal_id not in HF_BF_IDS:
        return by_id.get(deal_id)
    chosen = hf_sale_set(g)
    d = by_id.get(set_id(chosen[0], deal_id))
    if d is not None:
        return d
    if any(dealmod.is_current(x, _today(g)) for x in _set_records(g, chosen[0])):
        return None  # the live set has no record for this tier
    # No sale is live: fall back to the latest older record for this tier.
    older = [by_id[set_id(p, deal_id)] for p, _, _ in HF_SALE_SETS if set_id(p, deal_id) in by_id]
    return max(older, key=lambda x: str(x.get("end") or ""), default=None)


def hf_earlier_sales(g):
    """Ended Higgsfield sale sets other than the one guides use now, newest end first.
    Each item: {"name", "end", "verified"} from the set's Plus annual record (or any tier)."""
    chosen = hf_sale_set(g)
    out = []
    for s in HF_SALE_SETS:
        if s == chosen:
            continue
        recs = _set_records(g, s[0])
        if not recs or any(dealmod.is_current(d, _today(g)) for d in recs):
            continue
        anchor = next((d for d in recs if d["id"] == set_id(s[0], "hf-plus-annual")), recs[0])
        out.append({"name": s[1], "short": s[2], "end": end_label(anchor), "end_date": anchor.get("end"),
                    "ends_at": anchor.get("ends_at"), "verified": anchor.get("verified_date")})
    return sorted(out, key=lambda x: str(x.get("end_date") or ""), reverse=True)


def deal(g, deal_id):
    return _resolve(g, deal_id)


def is_live(g, deal_id):
    d = deal(g, deal_id)
    return bool(d) and dealmod.is_current(d, _today(g))


def end_label(d, long_month=False):
    """ET-first end label, e.g. 'Nov 24, 2026, 7:00 PM ET (4:00 PM PT)'. None if unknown."""
    if not d:
        return None
    if d.get("ends_at"):
        return et_pt(str(d["ends_at"]), long_month=long_month)
    if d.get("end"):
        return str(d["end"]) + (" (estimated)" if d.get("end_is_estimate") else "")
    return None


def hf_bf(g):
    """State of the current Higgsfield sale from deals.json (keyed by the logical tier ids)."""
    by_logical = {i: deal(g, i) for i in HF_BF_IDS}
    by_logical = {i: d for i, d in by_logical.items() if d}
    live_ids = [i for i, d in by_logical.items() if dealmod.is_current(d, _today(g))]
    anchor = by_logical.get("hf-plus-annual") or next(iter(by_logical.values()), None)
    prefix, name, short = hf_sale_set(g)
    return {
        "name": name,
        "short": short,
        "prefix": prefix,
        "live": bool(live_ids),
        "deals": by_logical,
        "live_ids": live_ids,
        "end": end_label(anchor),
        "end_long": end_label(anchor, long_month=True),
        "ends_at": (anchor or {}).get("ends_at"),
        "source_url": (anchor or {}).get("source_url") or "https://higgsfield.ai/pricing",
        "verified": (anchor or {}).get("verified_date"),
    }


def price_after(state, deal_id):
    d = state["deals"].get(deal_id) or {}
    v = d.get("price_after")
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def price_before(state, deal_id):
    d = state["deals"].get(deal_id) or {}
    v = d.get("price_before")
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def plan_month(g, plan_id):
    """Current catalog plan price ($/mo) from prices.json, or None."""
    p = (g.get("plans") or {}).get(plan_id) or {}
    v = p.get("usd_month")
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def money(v):
    return "unknown" if v is None else f"${v:g}"


def hf_phases_text(state):
    """Past Black Friday phases recorded on the anchor deal (deals.json "phases")."""
    anchor = state["deals"].get("hf-plus-annual") or {}
    bits = []
    for ph in anchor.get("phases") or []:
        if ph.get("ends_at"):
            bits.append(f"{ph.get('label')} ended {et_pt(ph['ends_at'])}")
    return bits


def hf_sale_sentence(state):
    """One plain-text sentence about the Higgsfield Black Friday sale, from deals.json."""
    if state["live"]:
        pa, ua = price_after(state, "hf-plus-annual"), price_after(state, "hf-ultra-annual")
        return (f"Higgsfield's {state.get('name', 'Black Friday sale')} is live on its pricing page until {state['end']}: "
                f"Plus annual {money(pa)}/mo and Ultra 3K annual {money(ua)}/mo, billed yearly.")
    phases = hf_phases_text(state)
    tail = (" Earlier phase: " + "; ".join(phases) + ".") if phases else ""
    return (f"Higgsfield's {state.get('name', 'Black Friday sale')} has ended. The last sale phase ended {state['end']}, "
            f"per the sale record on Higgsfield's pricing page, rechecked {state['verified']}.{tail}")


def hf_current_prices(g):
    """Current Higgsfield individual plan prices from prices.json plan records (source and date kept)."""
    out = []
    for pid, label in (("hf-starter", "Starter"), ("hf-plus-monthly", "Plus, monthly billing"),
                       ("hf-plus-annual", "Plus, annual billing"), ("hf-ultra-monthly", "Ultra 3K, monthly billing"),
                       ("hf-ultra-annual", "Ultra 3K, annual billing")):
        p = (g.get("plans") or {}).get(pid) or {}
        out.append({"id": pid, "label": label, "usd_month": plan_month(g, pid),
                    "credits": p.get("credits_month"), "checked": p.get("checked"),
                    "source_url": p.get("source_url") or "https://higgsfield.ai/pricing"})
    return out


def hf_prices_sentence(g):
    bits = []
    for p in hf_current_prices(g):
        cr = f", {p['credits']:,} credits/month" if isinstance(p.get("credits"), int) else ""
        bits.append(f"{p['label']} {money(p['usd_month'])}/mo{cr}")
    checked = max((p["checked"] for p in hf_current_prices(g) if p.get("checked")), default="unknown")
    return "Current plan prices on Higgsfield's pricing page (checked " + checked + "): " + "; ".join(bits) + "."


HF_DRAFT_UNLIMITED_ENDED = "Dec 13, 2026, 7:00 PM ET (4:00 PM PT)"


def hf_draft_unlimited_live(g):
    """True while the Seedance 2.5 Draft sale (and its unlimited Seedance 2.5 Draft offer on annual plans) is current."""
    d = _deals_by_id(g).get(HF_DRAFT_PREFIX + "plus-annual")
    return bool(d) and dealmod.is_current(d, _today(g))


def hf_draft_unlimited_ended_sentence(where):
    """Plain sentence for guides once the unlimited Seedance 2.5 Draft offer is gone. `where` names the tool or generator."""
    return ("No longer. Plus (annual) came with 60 days, and Ultra (annual) 365 days, of unlimited Seedance 2.5 Draft at 480p only "
            "during Higgsfield's Seedance 2.5 Draft sale, which ended about " + HF_DRAFT_UNLIMITED_ENDED + " (estimated from the "
            "page countdown). The pricing page that replaced it lists no unlimited Seedance 2.5 on individual plans, so 480p tries "
            "in " + where + " cost credits like any other pass.")
