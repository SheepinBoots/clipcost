"""What a whole AI video project costs: shots x tries, at every seller of every model we track.

Shared by the use-case guides (music video first; short drama and film to follow). A project is a
finished length. We turn it into generations with a few stated assumptions, then price those
generations at every seller of every model, and report what a buyer actually pays: per-second
billing for pay-as-you-go sellers, and whole plan bills for subscription sellers.

Nothing here invents a price. Pay-as-you-go rates and plan credit costs come from:
  - data/prices.json rows (the catalog the daily check keeps current), and
  - the typed, quoted, dated seller lists of the models the catalog does not hold yet
    (kling4_guide, happywan_guide, magi2_guide, music_video_guide for Higgsfield's web-app
    credits). Each typed source carries the date its pages were read; test_project_cost.py fails
    once one is older than TYPED_MAX_AGE_DAYS, so someone re-reads it.
Plan prices come from data/prices.json "plans" and, for tiers the catalog does not list (Higgsfield
Ultra 6K and 9K, first-month prices), from live deal records in data/deals.json, so they end on
their own.

The model of a project (all of it shown on the page as assumptions, not findings):
  shots         = ceil(finished seconds x TRIM / CLIP_S)
  hard shots    = ceil(shots x hard share); the rest are easy shots
  generations   = hard shots x hard tries + easy shots x easy tries
  billed s/gen  = CLIP_S, raised to the seller's minimum or next allowed clip length when it states one
  pay as you go = generations x billed s/gen x $/s
  plan          = credits (generations x billed s/gen x credits/s) -> least you pay to get them
                  within the production window (whole months, a year at a time on annual billing,
                  no rollover), across every tier of that seller that sells the model.
"""
import datetime
import math
from decimal import Decimal

import plan_spend

# ------------------------------------------------------------------ assumptions
CLIP_S = 5          # seconds generated per shot
TRIM = Decimal("1.3")  # generated-to-used: you generate about 30% more footage than the edit keeps
# (key, label, hard-shot tries, easy-shot tries)
SCENARIOS = [
    ("best", "Best case", 3, 1),
    ("usual", "Usual case", 5, 2),
    ("expensive", "Expensive case", 8, 3),
]
SCENARIO_KEYS = [s[0] for s in SCENARIOS]
SCENARIO_LABEL = {s[0]: s[1] for s in SCENARIOS}
TYPED_MAX_AGE_DAYS = 45

HARD_SHOTS = "close-ups, singing or dialogue, hands, dance and fast action"
EASY_SHOTS = "wide shots, B-roll, landscapes and abstract visuals"

RES_NORMAL = {"480p": "480p", "480P": "480p", "720p": "720p", "768p": "768p", "1080p": "1080p",
              "2K": "2K", "4K": "4K"}
RES_ORDER = {"480p": 0, "720p": 1, "768p": 2, "1080p": 3, "2K": 4, "4K": 5, None: 9}


class Project:
    def __init__(self, key, label, seconds, hard_share, audio, window_months, unit, count=1):
        self.key, self.label, self.seconds = key, label, seconds
        self.count = count                  # how many of these (episodes) are made in the window
        self.hard_share = Decimal(str(hard_share))
        self.audio = audio                  # False: the project brings its own sound (prefer audio-off rates)
        self.window = window_months         # production window for plan credits
        self.unit = unit                    # "song", "episode", "film"
        self.promos = True                  # False: month after month, so first-month prices do not apply

    @property
    def per_shots(self):
        """Shots in one unit (one song, one episode)."""
        return math.ceil(Decimal(self.seconds) * TRIM / CLIP_S)

    @property
    def per_hard(self):
        return math.ceil(self.per_shots * self.hard_share)

    @property
    def shots(self):
        return self.per_shots * self.count

    @property
    def hard(self):
        return self.per_hard * self.count

    def times(self, count, window_months=None, promos=True):
        """The same project made count times within window_months."""
        p = Project(self.key, self.label, self.seconds, self.hard_share, self.audio,
                    window_months or self.window, self.unit, count)
        p.promos = promos
        return p

    @property
    def easy(self):
        return self.shots - self.hard

    def generations(self, scenario):
        _, _, ht, et = scenario_tuple(scenario)
        return self.hard * ht + self.easy * et

    def multiplier(self, scenario):
        """Generations per shot, on average."""
        return Decimal(self.generations(scenario)) / self.shots


def scenario_tuple(key):
    for s in SCENARIOS:
        if s[0] == key:
            return s
    raise KeyError(key)


# ------------------------------------------------------------------ offers
# An offer is one seller's price for one model line at one resolution:
# {line, model, seller, kind: "payg"|"plan", res, audio, rate (payg $/s), cps (plan credits/s),
#  family (plan seller), plan_ids, url, quote, checked, approx, note, legacy, min_s, allowed, rank}
# rank=False keeps an offer in the detail tables but out of the cheapest picks.

def _line(r):
    """Model line for a catalog row: the name a buyer picks, so lite and fast editions are not mixed in."""
    m, v = r["model"], (r.get("variant") or "").lower()
    if m == "grok-imagine":
        return "Grok Imagine 1.5 Lite" if "lite" in v else "Grok Imagine 1.5"
    if m == "kling-3-0":
        return "Kling 3.0 Turbo" if "turbo" in v else "Kling 3.0"
    if m == "veo-3-1":
        return "Veo 3.1 Fast" if "fast" in v else "Veo 3.1"
    if m == "minimax-hailuo":
        if "2.3" in v:
            return "Hailuo 2.3"
        if "turbo" in v:
            return "MiniMax H3 Max Turbo"
        if "h3 fast" in v:
            return "MiniMax H3 Fast"
        if "max" in v:
            return "MiniMax H3 Max"
        return "Hailuo 3"
    if m == "runway-gen-4":
        return "Runway Gen-4 Turbo" if "turbo" in v else "Runway Gen-4.5"
    if m == "gemini-omni-flash":
        # Sellers that still offer the retired 1.1 model say so in the variant.
        # loopling, Google, and GenMagic sell Gemini Omni 1.2 Flash.
        return "Gemini Omni 1.1 Flash" if "1.1" in v else "Gemini Omni 1.2 Flash"
    if m == "seedance-2-5":
        return "Seedance 2.5"
    if m == "wan-3-0":
        return "Wan 3.0"
    if m == "wan-3-0-prime":
        return "Wan 3.0 Prime"
    return m


MODEL_LABEL = {
    "seedance-2-5": "Seedance 2.5", "kling-3-0": "Kling 3.0", "veo-3-1": "Veo 3.1", "wan-3-0": "Wan 3.0",
    "wan-3-0-prime": "Wan 3.0 Prime", "minimax-hailuo": "MiniMax Hailuo", "grok-imagine": "Grok Imagine",
    "gemini-omni-flash": "Gemini Omni Flash", "runway-gen-4": "Runway Gen-4",
}


def _res(raw):
    """Resolutions a row covers. '720p/1080p' covers both; tier names ('Pro', 'Standard', '—') state none."""
    if raw in ("720p/1080p",):
        return ["720p", "1080p"]
    n = RES_NORMAL.get(raw)
    return [n] if n else [None]


def _min_s(r):
    d = ((r.get("variation") or {}).get("duration") or {})
    v = d.get("min_seconds")
    return v if isinstance(v, (int, float)) else None


def catalog_offers(g):
    """Offers from data/prices.json rows (current rows only: g["rows"] already drops expired and discontinued rows)."""
    out = []
    plan_groups = {}
    for r in g["rows"]:
        if r.get("resolution") == "lowest mode" or "lowest mode" in (r.get("variant") or "").lower():
            continue  # a "from" price; the same seller's per-resolution rates are listed separately
        variant = (r.get("variant") or "")
        if "video_in" in variant.lower() and "non_video_in" not in variant.lower():
            continue  # needs an input video; our projects price text or image to video
        line = _line(r)
        for res in _res(r.get("resolution")):
            base = {"line": line, "model": MODEL_LABEL.get(r["model"], r["model"]), "res": res,
                    "res_label": res or r.get("resolution") or "not stated",
                    "audio": r.get("audio"), "url": r.get("source_url") or "", "quote": r.get("note") or "",
                    "checked": r.get("checked") or "", "approx": r.get("status") == "estimate",
                    "legacy": bool(r.get("legacy_version")), "min_s": _min_s(r), "allowed": None,
                    "variant": variant, "row_ids": [r["id"]], "rank": res is not None and not r.get("legacy_version"),
                    "note": ""}
            if r.get("plan"):
                if not (r.get("credits_per_clip") and r.get("clip_seconds")):
                    continue
                cps = Decimal(str(r["credits_per_clip"])) / Decimal(str(r["clip_seconds"]))
                key = (line, r["platform"], res, r.get("audio"), str(cps))
                grp = plan_groups.get(key)
                if grp is None:
                    grp = dict(base, seller=r["platform"], kind="plan", family=r["platform"], cps=cps, plan_ids=[],
                               rate=None)
                    plan_groups[key] = grp
                    out.append(grp)
                if r["plan"] not in grp["plan_ids"]:
                    grp["plan_ids"].append(r["plan"])
                grp["row_ids"] = sorted(set(grp["row_ids"] + [r["id"]]))
                grp["checked"] = max(grp["checked"], r.get("checked") or "")
                grp["approx"] = grp["approx"] or r.get("status") == "estimate"
            else:
                if r.get("usd_per_second") is None:
                    continue
                out.append(dict(base, seller=r["platform"], kind="payg", family=None, cps=None, plan_ids=[],
                                rate=Decimal(str(r["usd_per_second"]))))
    return out


def typed_offers(g):
    """Offers typed in other guides, with the quote and the date their pages were read."""
    import happywan_guide as hw
    import kling4_guide as k4
    import magi2_guide as m2
    import music_video_guide as mv
    out = []

    def add(**kw):
        d = {"model": kw.get("line"), "audio": None, "approx": False, "legacy": False, "min_s": None, "allowed": None,
             "variant": "", "row_ids": [], "rank": True, "note": "", "family": None, "cps": None, "plan_ids": [],
             "rate": None}
        d.update(kw)
        d.setdefault("res_label", d.get("res") or "not stated")
        out.append(d)

    hf_web = ["hf-plus-annual", "hf-plus-monthly", "hf-ultra-annual", "hf-ultra-monthly"]  # Starter lists no Seedance 2.5 / Kling 4.0
    # Seedance 2.5: Higgsfield web-app credits (cost estimator) and Higgsfield API rates.
    for res in ("480p", "720p", "1080p"):
        add(line="Seedance 2.5", seller="Higgsfield", kind="plan", family="Higgsfield", res=res,
            cps=Decimal(str(mv.HF_CPS[f"sd25-{res}"])), plan_ids=list(hf_web), url=mv.HF_PRICING,
            quote=mv.HF_CPS_QUOTE, checked=mv.CHECKED, audio=None,
            note="Same credits with audio on or off.")
        add(line="Seedance 2.5", seller="Higgsfield API", kind="payg", res=res, rate=Decimal(str(mv.HF_API[f"sd25-{res}"])),
            url=mv.HF_API_SD25, quote=mv.HF_API_SD25_QUOTE, checked=mv.CHECKED)
    # Seedance 2.5 on Krea's app: compute units per 5 s at 720p (its pricing FAQ), on Krea's paid plans.
    add(line="Seedance 2.5", seller="Krea", kind="plan", family="Krea", res="720p", approx=True,
        cps=Decimal(mv.KREA_UNITS_5S_720P) / 5,
        plan_ids=["krea-basic-yearly", "krea-pro-monthly", "krea-pro-yearly", "krea-max-yearly"],
        url=mv.KREA_PRICING, quote=mv.KREA_QUOTE, checked=mv.CHECKED, note="About 856 units per 5 s, as Krea states it.")
    # Kling 4.0 and Kling 4.0 Flash.
    for row in k4.ROWS:
        for res, key in (("720p", "r720"), ("1080p", "r1080")):
            if row.get(key) is not None:
                add(line="Kling 4.0", seller=row["platform"], kind="payg", res=res, rate=Decimal(str(row[key])),
                    url=row["url"], quote=row["quote"], checked=k4.CHECKED, variant=row.get("variant", ""),
                    note=row.get("status", ""),
                    audio=True if row["platform"] == "loopling" else None)
    for row in k4.FLASH_ROWS:
        allowed = [3, 10, 20] if row["platform"] == "Higgsfield API" else None
        add(line="Kling 4.0 Flash", seller=row["platform"], kind="payg", res="720p", rate=Decimal(str(row["r720"])),
            url=row["url"], quote=row["quote"], checked=k4.CHECKED, allowed=allowed)
    for res, key in (("720p", "r720"), ("1080p", "r1080")):
        add(line="Kling 4.0", seller="Higgsfield", kind="plan", family="Higgsfield", res=res,
            cps=Decimal(str(k4.HF_CREDITS[key])), plan_ids=list(hf_web), url=k4.HF_PLANS, quote=k4.HF_CREDIT_QUOTE,
            checked=k4.CHECKED)
    add(line="Kling 4.0 Flash", seller="Higgsfield", kind="plan", family="Higgsfield", res="720p",
        cps=Decimal(str(k4.HF_CREDITS["flash"])), plan_ids=list(hf_web), url=k4.HF_PLANS, quote=k4.HF_CREDIT_QUOTE,
        checked=k4.CHECKED)
    # HappyWan (Wan 4.0) and HappyWan Prime.
    hw_plans = [pid for pid, _ in hw.HF_PLAN_IDS]
    for line, rows in (("HappyWan (Wan 4.0)", hw.API_ROWS), ("HappyWan Prime", hw.PRIME_ROWS)):
        for row in rows:
            for res, rate in (row.get("rates") or {}).items():
                if rate is None:
                    continue
                snd = row.get("audio")
                add(line=line, seller=row["platform"], kind="payg", res=res, rate=Decimal(str(rate)), url=row["url"],
                    quote=row["quote"], checked=hw.CHECKED, variant=row.get("variant", ""),
                    note=(row.get("status", "") or row.get("input", ""))
                    + (f"; sound: {snd}" if snd and snd != "not stated" else ""),
                    audio=True if row["platform"] == "loopling" else None)
    for line, credits_5s in (("HappyWan (Wan 4.0)", hw.HF_CREDITS_5S), ("HappyWan Prime", hw.HF_PRIME_CREDITS_5S)):
        for res, c in credits_5s.items():
            add(line=line, seller="Higgsfield", kind="plan", family="Higgsfield", res=res,
                cps=Decimal(str(c)) / 5, plan_ids=list(hw_plans), url=hw.HF_PLANS,
                quote=f"{line} {res} {c} credits/5s", checked=hw.CHECKED)
    mag_ids = [pid for pid, _ in hw.MAG_PLAN_IDS]
    for line, res, (c, s) in (("HappyWan (Wan 4.0)", "720p", hw.MAG_HAPPYWAN_720), ("HappyWan Prime", "1080p", hw.MAG_PRIME_1080)):
        add(line=line, seller="Magnific", kind="plan", family="Magnific", res=res, cps=Decimal(c) / s,
            plan_ids=list(mag_ids), url=hw.MAG, quote=f"{line} {res} {c} credits/{s}s", checked=hw.CHECKED)
    # MAGI-2 (1080p only).
    for row in m2.API_ROWS:
        member = row.get("kind") == "member"
        batch = "batch" in row["platform"].lower()
        enterprise = "enterprise" in (row.get("status") or "").lower()
        why = ("needs a paid membership, left out of the cheapest picks" if member else
               "offline batch with no completion time, left out of the cheapest picks" if batch else
               "Higgsfield's MAGI-2 help page says its API access is on the Enterprise plan, left out of the cheapest picks" if enterprise else
               row.get("status", ""))
        add(line="MAGI-2", seller=row["platform"], kind="payg", res="1080p", rate=Decimal(str(row["usd"])),
            url=row["url"], quote=row["quote"], checked=m2.CHECKED, variant=row.get("variant", ""),
            note=why + (f"; sound: {row['audio']}" if row.get("audio") and row["audio"] != "not stated" else ""),
            rank=not (member or batch or enterprise),
            audio=True if row.get("audio") in ("audio included", "included", "same price on or off") else None)
    add(line="MAGI-2", seller="Higgsfield", kind="plan", family="Higgsfield", res="1080p",
        cps=Decimal(str(m2.HF_CREDITS_PER_S)), plan_ids=[pid for pid, _ in m2.HF_PLAN_IDS], url=m2.HF_PLANS,
        quote="MAGI-2: 2.5 credits per second (4 s = 10, 10 s = 25, 30 s = 75 credits)", checked=m2.CHECKED)
    add(line="MAGI-2", seller="Creaa", kind="plan", family="Creaa", res="1080p",
        cps=Decimal(m2.CREAA_CREDITS_PER_S), plan_ids=["creaa-max-monthly"], url=m2.CREAA,
        quote=f"MAX ${m2.CREAA_MAX[0]}/month, {m2.CREAA_MAX[1]:,} credits; MAGI-2 1080P {m2.CREAA_CREDITS_PER_S} credits/s",
        checked=m2.CHECKED)
    for o in out:
        o.setdefault("model", o["line"])
    return out


def typed_sources():
    """(name, checked date) for every typed source, for the max-age test."""
    import happywan_guide as hw
    import kling4_guide as k4
    import magi2_guide as m2
    import music_video_guide as mv
    return [("music_video_guide (Higgsfield credits, Higgsfield API, Krea)", mv.CHECKED),
            ("kling4_guide", k4.CHECKED), ("happywan_guide", hw.CHECKED), ("magi2_guide", m2.CHECKED)]


def typed_plans():
    """Plans that typed offers need and the catalog does not list."""
    import magi2_guide as m2
    return {"creaa-max-monthly": {"platform": "Creaa", "plan": "MAX (monthly)", "usd_month": m2.CREAA_MAX[0],
                                  "credits_month": m2.CREAA_MAX[1], "billing": "monthly", "source_url": m2.CREAA}}


def all_offers(g):
    return catalog_offers(g) + typed_offers(g)


# ------------------------------------------------------------------ plans and least you pay

def _plans(g):
    p = dict(typed_plans())
    p.update(g["plans"])
    return p


def _live_hf_deals(g):
    return [d for d in g.get("LIVE_DEALS") or [] if d.get("vendor") == "Higgsfield" and d.get("type") == "plan_sale"
            and d.get("price_after") is not None]


def _sale_ended(g, p):
    """True when a catalog plan's sale price no longer applies (its deal is not current), so the regular price does."""
    sale = p.get("sale")
    if not sale:
        return False
    d = (g.get("DEAL_BY_ID") or {}).get(sale.get("deal_id"))
    dm, today = g.get("dealmod"), g.get("TODAY")
    if d is not None and dm is not None and today:
        return not dm.is_current(d, today)
    end = sale.get("ends_at")
    return bool(end and end < datetime.datetime.now(datetime.timezone.utc).isoformat())


def effective_plan(g, p):
    """A catalog plan at the price that applies now: an ended sale falls back to its regular price."""
    if _sale_ended(g, p):
        reg = ((p.get("sale") or {}).get("regular") or {}).get("usd_month")
        if reg is not None:
            q = dict(p)
            q["usd_month"] = reg
            q.pop("sale", None)
            return q
    return p


def _hf_tier_deals(g):
    """Higgsfield deal records for tiers the catalog does not list (Ultra 6K, 9K), newest first, live or not."""
    out = [d for d in (g.get("DEAL_BY_ID") or {}).values()
           if d.get("vendor") == "Higgsfield" and d.get("type") == "plan_sale" and d.get("credits_month")
           and not d.get("full_plan_id") and d.get("price_before") is not None]
    return sorted(out, key=lambda d: (d.get("verified_date") or "", d["id"]), reverse=True)


def plan_choices(g, offer, promos=True):
    """Every way to buy credits for an offer: [{"id", "plan", "first", "deal"}].

    Catalog tiers that sell the model (an ended sale at its regular price), plus Higgsfield tiers the
    catalog does not list, from deal records: Ultra 6K and 9K. On monthly billing they are sold at
    the deal's first-month price while the deal is live, and at its stated regular monthly price
    ("then $250/mo") after; on annual billing only while a deal states the annual price.
    First-month prices on catalog monthly plans come from live deals too.
    """
    plans = _plans(g)
    no_sales = promos == "none"  # regular prices only: no first-month, sale or deal-only tiers
    first_ok = promos is True
    live = {d["id"] for d in _live_hf_deals(g)}
    out = []
    for pid in offer["plan_ids"]:
        p = plans.get(pid)
        if not p or not p.get("usd_month") or not p.get("credits_month"):
            continue
        p = effective_plan(g, p)
        if no_sales and p.get("sale"):
            reg = ((p.get("sale") or {}).get("regular") or {}).get("usd_month")
            if reg is None:
                continue
            p = dict(p, usd_month=reg)
            p.pop("sale", None)
        first = None
        if offer["family"] == "Higgsfield" and not plan_spend.is_annual(p):
            for d in _live_hf_deals(g):
                c = d.get("conditions") or {}
                if d.get("full_plan_id") == pid and c.get("first_months") == 1 and not d.get("credits_month"):
                    first = Decimal(str(d["price_after"])) if first_ok else None
        out.append({"id": pid, "plan": p, "first": first, "deal": None})
    if offer["family"] == "Higgsfield" and ("hf-ultra-annual" in offer["plan_ids"] or "hf-ultra-monthly" in offer["plan_ids"]):
        seen = set()
        for d in _hf_tier_deals(g):
            c = d.get("conditions") or {}
            k = int(d["credits_month"]) // 1000
            monthly = c.get("first_months") == 1
            key = (k, monthly)
            if key in seen:
                continue
            if monthly:
                seen.add(key)
                p = {"platform": "Higgsfield", "plan": f"Ultra {k}K (monthly)", "usd_month": d["price_before"],
                     "credits_month": d["credits_month"], "billing": "monthly", "source_url": d.get("source_url")}
                first = Decimal(str(d["price_after"])) if d["id"] in live and first_ok else None
                out.append({"id": d["id"], "plan": p, "first": first, "deal": d if first is not None else None})
            elif c.get("annual_only") and d["id"] in live and not no_sales:
                seen.add(key)
                p = {"platform": "Higgsfield", "plan": f"Ultra {k}K (annual)", "usd_month": d["price_after"],
                     "credits_month": d["credits_month"], "billing": "annual", "source_url": d.get("source_url")}
                out.append({"id": d["id"], "plan": p, "first": None, "deal": d})
    return out


def plan_cost(choice, family, credits, window):
    """Least you pay one plan for credits within the window, or None if it cannot supply them in time."""
    p = choice["plan"]
    usd = Decimal(str(p["usd_month"]))
    cm = Decimal(str(p["credits_month"]))
    annual = plan_spend.is_annual(p)
    if family == "Magnific":
        # Annual credits arrive as one yearly pool: "Credits valid for 1 year, no monthly resets".
        return (usd * 12, 12) if credits <= cm * 12 else None
    cycles = max(1, math.ceil(Decimal(str(credits)) / cm))
    if cycles > window:
        return None
    if annual:
        return usd * 12, 12
    first = choice["first"] if choice["first"] is not None else usd
    return first + usd * (cycles - 1), cycles


def billed_seconds(offer):
    s = CLIP_S
    if offer.get("min_s"):
        s = max(s, offer["min_s"])
    if offer.get("allowed"):
        s = min(a for a in offer["allowed"] if a >= s)
    return s


def price(g, project, offer, scenario):
    """{"usd", "seconds", "credits", "plan_label", "billing", "months"} or None when it cannot be bought in the window."""
    seconds = project.generations(scenario) * billed_seconds(offer)
    if offer["kind"] == "payg":
        return {"usd": offer["rate"] * seconds, "seconds": seconds, "credits": None, "plan_label": None,
                "months": None, "annual": False}
    best = plan_price(g, offer, offer["cps"] * seconds, project.window, getattr(project, "promos", True))
    if best:
        best["seconds"] = seconds
    return best


def plan_price(g, offer, credits, window, promos=True):
    """Least you pay across a plan seller's tiers for credits within window months, or None.

    promos=False leaves out first-month prices: for work that runs month after month.
    promos="none" also leaves out sale prices and sale-only tiers: regular prices only.
    """
    best = None
    for ch in plan_choices(g, offer, promos):
        c = plan_cost(ch, offer["family"], credits, window)
        if c is None:
            continue
        usd, months = c
        if best is None or usd < best["usd"]:
            best = {"usd": usd, "seconds": None, "credits": credits, "plan_label": ch["plan"]["plan"],
                    "months": months, "annual": plan_spend.is_annual(ch["plan"]) or offer["family"] == "Magnific",
                    "first": ch["first"], "deal": ch["deal"], "regular": Decimal(str(ch["plan"]["usd_month"])),
                    "sale": bool(ch["plan"].get("sale")) or ch["deal"] is not None or ch["first"] is not None}
    return best


def pick_audio(offers, project):
    """For one seller's line and resolution, keep the audio setting the project uses when the seller prices both."""
    groups = {}
    for o in offers:
        groups.setdefault((o["line"], o["seller"], o["kind"], o["res_label"]), []).append(o)
    out = []
    want = project.audio
    for grp in groups.values():
        stated = [o for o in grp if o.get("audio") is not None]
        if len({o["audio"] for o in stated}) > 1:
            pick = [o for o in grp if o.get("audio") == want] or grp
            cheapest = min(pick, key=lambda o: (o["rate"] if o["rate"] is not None else o["cps"]))
            out.append(cheapest)
            for o in grp:
                if o is not cheapest:
                    out.append(dict(o, rank=False, note=(o.get("note") or "") + " Not used: this project " +
                                    ("brings its own sound." if not want else "needs sound.")))
        else:
            for o in grp:
                if want and o.get("audio") is False and o["rank"]:
                    o = dict(o, rank=False, note=(o.get("note") or "") + " Not used: this project needs sound.")
                out.append(o)
    return out


def table(g, project, offers=None):
    """Every offer priced for every scenario: [{"offer", "best", "usual", "expensive"}], audio chosen for the project."""
    offers = pick_audio(offers if offers is not None else all_offers(g), project)
    return [dict({k: price(g, project, o, k) for k in SCENARIO_KEYS}, offer=o) for o in offers]


def cheapest(rows, scenario, res=None, line=None, kind=None):
    """The cheapest ranked priced row for a scenario, optionally at one resolution / line / kind."""
    cands = [r for r in rows if r["offer"]["rank"] and r[scenario] is not None
             and (res is None or r["offer"]["res"] in (res if isinstance(res, (list, tuple)) else [res]))
             and (line is None or r["offer"]["line"] == line) and (kind is None or r["offer"]["kind"] == kind)]
    if not cands:
        return None
    return min(cands, key=lambda r: (r[scenario]["usd"], r["offer"]["seller"]))


def lines(rows):
    """Model lines in the table, in a stable order (by name)."""
    return sorted({r["offer"]["line"] for r in rows})


def typed_age_findings(today=None, max_age=TYPED_MAX_AGE_DAYS):
    today = today or datetime.date.today()
    out = []
    for name, checked in typed_sources():
        d = datetime.date.fromisoformat(checked)
        if (today - d).days > max_age:
            out.append(f"{name} was read {checked}, more than {max_age} days ago")
    return out
