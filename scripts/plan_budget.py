"""Rank a finished video across platforms and plans.

Every dollar amount is a current row in prices.json. Audio and input are
applied only when that row states them. A platform or plan with no stated
price for the combination stays in the list with a no-price sentence.
Tries per clip are the visitor's guess. This module does not invent a rate.

The page script (scripts/plan_budget.mjs) and the MCP worker
(mcp-server/src/plan-budget.ts) implement the same steps. scripts/test_plan_budget.py
checks that the three agree.
"""
import datetime
from decimal import Decimal

import deal_copy
import deals as dealmod

TIER_RESOLUTIONS = {"Pro tier", "Pro", "Standard"}
MISSING_RESOLUTIONS = {"", "—", "-", "–"}
USAGE_ASSUMPTION = "Subscription dollars per second assume every credit you pay for is used."

ERR_MINUTES = "Finished minutes must be a number, 0 or more. No cost is estimated."
ERR_TRIES = "Tries per clip must be a number, 0 or more. No cost is estimated."
ERR_MODEL = "That model is not in the VidFare catalog. No cost is estimated."
ERR_RESOLUTION = "Resolution is required. VidFare does not rank a project total without one."
ERR_AUDIO = "Audio must be with, without, on, or off. VidFare does not guess a price for any other value."
ERR_INPUT = "Input must be t2v or i2v. VidFare does not guess a price for any other value."
ERR_NONE = "No platform in the VidFare catalog publishes a price for this combination."

AUDIO_WORDS = {"with": "with", "without": "without", "on": "with", "off": "without"}
INPUT_WORDS = ("t2v", "i2v")
INPUT_LABELS = {"t2v": "text-to-video", "i2v": "image-to-video"}


def shown_resolution(row):
    res = str(row.get("resolution") or "").strip()
    if res in MISSING_RESOLUTIONS or res in TIER_RESOLUTIONS:
        return "not listed"
    return res


def shown_audio(row):
    stated = ((row.get("variation") or {}).get("audio"))
    if stated in ("with", "without", "not stated"):
        return stated
    if row.get("audio") is True:
        return "with"
    if row.get("audio") is False:
        return "without"
    return "not stated"


def shown_inputs(row):
    stated = (row.get("variation") or {}).get("input")
    if not isinstance(stated, list):
        return []
    return [item for item in stated if isinstance(item, str)]


def audio_label(audio):
    if audio == "with":
        return "with audio"
    if audio == "without":
        return "without audio"
    return "not stated"


def input_label(value):
    return INPUT_LABELS.get(value, value or "")


def missing_message(resolution, audio, input_type):
    """The sentence a row uses when this combination is not a published price."""
    head = resolution
    if audio == "with":
        head += " with audio"
    elif audio == "without":
        head += " without audio"
    if input_type in INPUT_LABELS:
        head += ", " + INPUT_LABELS[input_type]
    return "No published price for " + head


def tries_label(tries):
    return f"{_count(tries)} tries per clip (your guess)"


def _count(n):
    d = Decimal(str(n))
    if d == d.to_integral():
        return str(int(d))
    return format(d, "f").rstrip("0").rstrip(".")


def _num(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def current_row(row, today):
    if row.get("status") == "discontinued":
        return False
    end = row.get("discontinued_on")
    if end and end < today:
        return False
    promo = row.get("promo_until")
    if promo and promo < today:
        return False
    return True


def _rank_resolution(text):
    import re
    match = re.match(r"^(\d+(?:\.\d+)?)(p|k)$", text or "", re.I)
    if not match:
        return None
    number = float(match.group(1))
    if match.group(2).lower() == "k":
        number *= 1000
    return number


def sort_resolutions(values):
    def key(text):
        rank = _rank_resolution(text)
        if rank is None:
            return (1, 0, text)
        return (0, rank, text)
    return sorted(values, key=key)


def assumption_text(row):
    if row.get("kind") == "plan":
        kind = "Estimated from credit plan. " if row.get("status") == "estimate" else "From credit plan. "
        return kind + "Assumes every credit you pay for is used."
    if row.get("status") == "estimate":
        note = (row.get("note") or "").strip()
        if note:
            return "Estimated rate. " + note
        return "Estimated rate. The vendor marks this rate as approximate."
    return ""


def shown_tier(row, plans):
    name = (row.get("plan_name") or "").strip()
    if name:
        return name
    pid = row.get("plan") or ""
    if pid and pid in plans:
        label = (plans[pid].get("plan") or pid).strip()
        if label:
            return label
    if "resolution_raw" in row:
        res = str(row.get("resolution_raw") or "").strip()
    else:
        res = str(row.get("resolution") or "").strip()
    if res in TIER_RESOLUTIONS:
        return res
    return "not listed"


def normalize_row(row):
    usd = row.get("usd_per_second")
    return {
        "id": row.get("id") or "",
        "model": row.get("model") or "",
        "platform": row.get("platform") or "",
        "plan": row.get("plan") or "",
        "plan_name": (row.get("plan_name") or "").strip(),
        "kind": row.get("kind") or "",
        "status": row.get("status") or "",
        "resolution": shown_resolution(row),
        "resolution_raw": str(row.get("resolution") or "").strip(),
        "audio": shown_audio(row),
        "input": shown_inputs(row),
        "usd_per_second": usd if _num(usd) else None,
        "source_url": row.get("source_url") or "",
        "checked": row.get("checked") or "",
        "note": (row.get("note") or "").strip(),
        "variant": row.get("variant") or "",
        "deal_ids": list(row.get("deal_ids") or []),
    }


def deal_view(deal):
    """Fields the page script and the worker need. plan_ids match deals.pair_ids."""
    show = deal.get("show_on_rows")
    return {
        "id": deal.get("id") or "",
        "vendor": deal.get("vendor") or "",
        "type": deal.get("type") or "",
        "title": deal.get("title") or deal.get("id") or "",
        "models": list(deal.get("models") or []),
        "plans": list(deal.get("plans") or []),
        "variants": list(deal.get("variants") or []),
        "plan_ids": sorted(dealmod.pair_ids(deal)),
        "conditions": dealmod.conditions(deal),
        "start": deal.get("start") or "",
        "end": deal.get("end") or "",
        "ends_at": deal.get("ends_at") or "",
        "status": deal.get("status") or "unconfirmed",
        "show_on_rows": False if show is False else True,
        "link_url": deal.get("link_url") or deal.get("source_url") or "",
    }


def parse_now(now):
    if now is None or now == "":
        return None
    if isinstance(now, datetime.datetime):
        if now.tzinfo is None:
            return now.replace(tzinfo=datetime.timezone.utc)
        return now
    return datetime.datetime.fromisoformat(str(now).replace("Z", "+00:00"))


def deal_is_live(deal, today, now=None):
    """deals.is_current and deal_copy.is_live, with an optional explicit clock.

    An explicit `now` is for tests and for the page script, so a deal past
    ends_at drops out even when the date-only end is still today.
    """
    if now is None:
        if not dealmod.is_current(deal, today):
            return False
        deal_id = deal.get("id")
        if not deal_id:
            return False
        g = {"DEAL_BY_ID": {deal_id: deal}, "TODAY": today}
        return bool(deal_copy.is_live(g, deal_id))
    status = deal.get("status") or "unconfirmed"
    if status != "live":
        return False
    end = deal.get("end")
    start = deal.get("start")
    if end and str(end) < str(today):
        return False
    if dealmod.ends_at_passed(deal, today, now=parse_now(now)):
        return False
    if start and str(start) > str(today):
        return False
    return True


def _row_matches(deal, row):
    """Same rules as deals.row_matches, on a normalized row."""
    if deal.get("show_on_rows") is False:
        return False
    if deal.get("id") and deal["id"] in (row.get("deal_ids") or []):
        return True
    platforms = dealmod.vendor_platforms(deal.get("vendor"))
    if row.get("platform") not in platforms:
        return False
    models = deal.get("models") or []
    variants = deal.get("variants") or []
    if deal.get("type") == "unlimited_window" and not models and not variants:
        return False
    if models and row.get("model") not in models:
        return False
    if variants and row.get("variant") not in variants:
        return False
    cond = deal.get("conditions") or {}
    cap = cond.get("max_resolution")
    if cap and str(row.get("resolution_raw") or "").lower() != str(cap).lower():
        return False
    wanted = deal.get("plans") or []
    plan_ids = deal.get("plan_ids") or []
    constrained = bool(models or wanted or plan_ids or variants or cap)
    if not constrained:
        return False
    if wanted or plan_ids:
        if row.get("plan") in plan_ids:
            return True
        if wanted and dealmod.plan_name_matches(row.get("plan_name"), wanted):
            return True
        return False
    return True


def _live_deals(row, deals, today, now):
    found = []
    for deal in deals:
        if not deal_is_live(deal, today, now):
            continue
        if not _row_matches(deal, row):
            continue
        found.append(deal)
    found.sort(key=lambda deal: deal.get("id") or "")
    return found


def _read_number(value, default, error):
    if value is None or value == "":
        return default, None
    if isinstance(value, bool) or not _num(value) and not isinstance(value, str):
        return None, error
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None, error
    if number != number or number < 0:  # NaN or negative
        return None, error
    return number, None


def _read_audio(value):
    if value is None or value == "":
        return None, None
    key = str(value).strip().lower()
    if key not in AUDIO_WORDS:
        return None, ERR_AUDIO
    return AUDIO_WORDS[key], None


def _read_input(value):
    if value is None or value == "":
        return None, None
    key = str(value).strip().lower()
    if key not in INPUT_WORDS:
        return None, ERR_INPUT
    return key, None


def controls_for(rows, model, today):
    """Audio and input choices that at least one current row actually states."""
    audio = set()
    inputs = set()
    resolutions = []
    seen = set()
    for row in rows:
        if row.get("model") != model or not current_row(row, today):
            continue
        if not _num(row.get("usd_per_second")):
            continue
        heard = shown_audio(row)
        if heard in ("with", "without"):
            audio.add(heard)
        for item in shown_inputs(row):
            if item in INPUT_WORDS:
                inputs.add(item)
        res = shown_resolution(row)
        if res not in seen:
            seen.add(res)
            resolutions.append(res)
    return {
        "audio": [item for item in ("with", "without") if item in audio],
        "input": [item for item in INPUT_WORDS if item in inputs],
        "resolution": sort_resolutions(resolutions),
    }


def best_combo(rows, plans, deals, models, today, model, now=None, fixed=None):
    """Resolution, audio, and input with the most priced platform rows.

    `fixed` locks any of resolution, audio, and input. An omitted dimension is
    searched. Audio and input are only the values a row states; a model with
    no stated audio is left unfiltered. Ties keep the earlier resolution, then
    with-audio before without, then text-to-video before image-to-video.
    """
    fixed = fixed or {}
    options = controls_for(rows, model, today)
    if "resolution" in fixed:
        resolutions = [fixed["resolution"]]
    else:
        resolutions = options["resolution"]
    if "audio" in fixed:
        audios = [fixed["audio"]]
    else:
        audios = options["audio"] or [None]
    if "input" in fixed:
        inputs = [fixed["input"]]
    else:
        inputs = options["input"] or [None]
    best = None
    best_rank = None
    for ri, resolution in enumerate(resolutions):
        for ai, audio in enumerate(audios):
            for ii, input_type in enumerate(inputs):
                result = plan(rows, plans, deals or [], models, today, {
                    "model": model,
                    "resolution": resolution,
                    "audio": audio,
                    "input": input_type,
                    "finished_minutes": 0,
                    "tries": 0,
                }, now=now)
                if not result.get("ok"):
                    continue
                rank = (-result["priced_count"], ri, ai, ii)
                if best_rank is None or rank < best_rank:
                    best_rank = rank
                    best = {
                        "resolution": resolution,
                        "audio": audio,
                        "input": input_type,
                        "priced_count": result["priced_count"],
                    }
    return best


def resolution_is_1080(text):
    """True only for a single stated 1080p. 720p, 4K, and combined labels stay out."""
    return _rank_resolution(text) == 1080


def _combo_rank(item):
    audio_order = {None: 0, "without": 1, "with": 2}
    input_order = {None: 0, "i2v": 1, "t2v": 2}
    return (
        -item["priced_count"],
        item["cheapest_total"],
        item["model"],
        _rank_resolution(item["resolution"]) or 0,
        audio_order.get(item["audio"], 9),
        input_order.get(item["input"], 9),
    )


def budget_candidates(rows, plans, deals, models, today, now=None, model=None, audio=None, input_type=None, lock_audio=False, lock_input=False):
    """Every priced 1080p combo.

    Rank is priced platform rows descending, then the cheapest 3 min × 3 tries
    total ascending. Audio and input include on, off, and unstated (no filter).
    A row counts only when prices.json states its rate. 720p and lower are not candidates.
    """
    slugs = [model] if model else list(models)
    found = []
    for slug in slugs:
        if slug not in models:
            continue
        options = controls_for(rows, slug, today)
        resolutions = [item for item in options["resolution"] if resolution_is_1080(item)]
        audios = [audio] if lock_audio else [None] + options["audio"]
        inputs = [input_type] if lock_input else [None] + options["input"]
        for resolution in resolutions:
            for heard in audios:
                for mode in inputs:
                    result = plan(rows, plans, deals or [], models, today, {
                        "model": slug,
                        "resolution": resolution,
                        "audio": heard,
                        "input": mode,
                        "finished_minutes": 3,
                        "tries": 3,
                    }, now=now)
                    if not result.get("ok"):
                        continue
                    priced = [row for row in result["rows"] if row["priced"]]
                    if not priced:
                        continue
                    cheapest = min(priced, key=lambda row: (row["total_usd"], row["row_id"] or ""))
                    found.append({
                        "model": slug,
                        "model_name": (models.get(slug) or {}).get("name") or slug,
                        "resolution": resolution,
                        "audio": heard,
                        "input": mode,
                        "priced_count": len(priced),
                        "cheapest_total": cheapest["total_usd"],
                        "cheapest_platform": cheapest["platform"],
                        "cheapest_row_id": cheapest["row_id"],
                    })
    found.sort(key=_combo_rank)
    return found


def default_model_query(rows, plans, deals, models, today, now=None):
    """Page and no-model MCP default: the top 1080p combo."""
    ranked = budget_candidates(rows, plans, deals, models, today, now=now)
    if not ranked:
        return None
    top = ranked[0]
    return {
        "finished_minutes": 3,
        "tries": 3,
        "model": top["model"],
        "resolution": top["resolution"],
        "audio": top["audio"],
        "input": top["input"],
        "priced_count": top["priced_count"],
        "cheapest_total": top["cheapest_total"],
    }


def default_query(rows, picked, today):
    """Kept for callers that already chose a model. Prefer default_model_query."""
    combo = best_combo(rows, {}, [], {picked["model"]: {"name": picked["model"]}}, today, picked["model"])
    if not combo:
        return {
            "finished_minutes": 3,
            "tries": 3,
            "model": picked["model"],
            "resolution": shown_resolution(picked),
            "audio": None,
            "input": None,
        }
    return {
        "finished_minutes": 3,
        "tries": 3,
        "model": picked["model"],
        "resolution": combo["resolution"],
        "audio": combo["audio"],
        "input": combo["input"],
        "priced_count": combo["priced_count"],
    }


def _fail(message):
    return {"ok": False, "message": message, "rows": []}


def plan(rows, plans, deals, models, today, query, now=None):
    """Ranked platform/plan rows for one finished video.

    `deals` may be raw deals.json records or deal_view records. Raw records
    are viewed first so plan_ids and conditions match the page script.
    `now` is an ISO instant. None uses deals.is_current / deal_copy.is_live.
    """
    query = query or {}
    minutes, minutes_err = _read_number(query.get("finished_minutes", query.get("minutes")), 3, ERR_MINUTES)
    if minutes_err:
        return _fail(minutes_err)
    tries, tries_err = _read_number(query.get("tries", query.get("retries")), 3, ERR_TRIES)
    if tries_err:
        return _fail(tries_err)
    model_raw = query.get("model")
    model = str(model_raw).strip() if model_raw is not None else ""
    if not model or model not in models:
        return _fail(ERR_MODEL)
    resolution = query.get("resolution")
    if resolution is None or str(resolution).strip() == "":
        return _fail(ERR_RESOLUTION)
    resolution = str(resolution).strip()
    audio, audio_err = _read_audio(query.get("audio"))
    if audio_err:
        return _fail(audio_err)
    input_type, input_err = _read_input(query.get("input"))
    if input_err:
        return _fail(input_err)

    viewed = []
    for deal in deals or []:
        if "plan_ids" in deal and "conditions" in deal and "show_on_rows" in deal:
            viewed.append(deal)
        else:
            viewed.append(deal_view(deal))

    groups = {}
    order = []
    normalized = []
    for row in rows:
        if row.get("model") != model or not current_row(row, today):
            continue
        if not _num(row.get("usd_per_second")):
            continue
        item = normalize_row(row)
        normalized.append(item)
        key = (item["platform"], item["plan"])
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(item)

    billed = minutes * 60 * tries
    message = missing_message(resolution, audio, input_type)
    priced = []
    missing = []
    for key in order:
        group = groups[key]
        hits = [
            item for item in group
            if item["resolution"] == resolution
            and (audio is None or item["audio"] == audio)
            and (input_type is None or input_type in item["input"])
        ]
        sample = min(group, key=lambda item: item["id"])
        platform, plan_id = key
        if hits:
            best = min(hits, key=lambda item: (item["usd_per_second"], item["id"]))
            original = best
            deals_hit = _live_deals(original, viewed, today, now)
            priced.append({
                "priced": True,
                "platform": platform,
                "plan": plan_id,
                "tier": shown_tier(best, plans),
                "resolution": best["resolution"],
                "audio": best["audio"],
                "audio_label": audio_label(best["audio"]),
                "input": list(best["input"]),
                "variant": best["variant"],
                "usd_per_second": best["usd_per_second"],
                "total_usd": best["usd_per_second"] * billed,
                "row_id": best["id"],
                "source_url": best["source_url"],
                "checked": best["checked"],
                "assumption": assumption_text(best),
                "kind": best["kind"],
                "message": "",
                "deals": [_deal_public(deal) for deal in deals_hit],
            })
        else:
            tier = "not listed"
            if plan_id and plan_id in plans and (plans[plan_id].get("plan") or "").strip():
                tier = plans[plan_id]["plan"].strip()
            elif sample.get("plan_name"):
                tier = sample["plan_name"]
            missing.append({
                "priced": False,
                "platform": platform,
                "plan": plan_id,
                "tier": tier,
                "resolution": resolution,
                "audio": audio or "not stated",
                "audio_label": audio_label(audio),
                "input": [input_type] if input_type else [],
                "variant": "",
                "usd_per_second": None,
                "total_usd": None,
                "row_id": None,
                "source_url": sample["source_url"],
                "checked": "",
                "assumption": "",
                "kind": sample["kind"],
                "message": message,
                "deals": [],
            })
    priced.sort(key=lambda item: (item["total_usd"], item["platform"].lower(), item["plan"], item["row_id"]))
    missing.sort(key=lambda item: (item["platform"].lower(), item["plan"]))
    rows_out = priced + missing
    return {
        "ok": True,
        "model": model,
        "model_name": (models.get(model) or {}).get("name") or model,
        "finished_minutes": minutes,
        "tries": tries,
        "tries_label": tries_label(tries),
        "billed_seconds": billed,
        "resolution": resolution,
        "audio": audio,
        "input": input_type,
        "usage_assumption": USAGE_ASSUMPTION,
        "rows": rows_out,
        "priced_count": len(priced),
        "message": "" if priced else ERR_NONE,
    }


def _deal_public(deal):
    return {
        "id": deal.get("id") or "",
        "title": deal.get("title") or deal.get("id") or "",
        "url": deal.get("link_url") or "",
        "ends_at": deal.get("ends_at") or "",
        "end": deal.get("end") or "",
    }


def result_html(result, esc, platform_link, outbound, cost_money):
    """One ordered list. Cheapest published total first, then rows with no price."""
    items = []
    for row in result["rows"]:
        source = row.get("source_url") or ""
        where = platform_link(row["platform"], source) if source else esc(row["platform"])
        bits = [
            where,
            esc(row["tier"]),
            esc(row["resolution"]),
            esc(row["audio_label"]),
        ]
        meta = " · ".join(bits)
        if row.get("variant"):
            meta += f'<div class="small">{esc(row["variant"])}</div>'
        if row["priced"]:
            total = f'<div class="plan-total">{esc(cost_money(row["total_usd"]))}</div>'
            href, rel = outbound(source) if source else ("", "")
            checked = ""
            if row.get("checked"):
                source_html = f'<a href="{esc(href)}" rel="{esc(rel)}" target="_blank">source</a>' if href else "source"
                checked = f'<div class="small">Checked {esc(row["checked"])}. {source_html}.</div>'
            assume = f'<div class="assume">{esc(row["assumption"])}</div>' if row.get("assumption") else ""
            body = total + assume + checked
        else:
            body = f'<div class="plan-miss">{esc(row["message"])}</div>'
        deals = []
        for deal in row.get("deals") or []:
            href, rel = outbound(deal.get("url") or "")
            if not href:
                continue
            deals.append(
                f'<a class="plan-deal" href="{esc(href)}" rel="{esc(rel)}" target="_blank" '
                f'data-ends-at="{esc(deal.get("ends_at") or "")}" data-deal-end="{esc(deal.get("end") or "")}">'
                f'{esc(deal.get("title") or deal.get("id") or "Deal")}</a>'
            )
        deal_html = (" " + " ".join(deals)) if deals else ""
        items.append(f"<li><div>{meta}</div>{body}{deal_html}</li>")
    if not items:
        items.append("<li>VidFare has no current price for this model.</li>")
    return '<ol id="planResult" class="plan-list">' + "".join(items) + "</ol>"


def comparable(result):
    """Stable fields for the page script and the MCP worker to match."""
    if not result.get("ok"):
        return {"ok": False, "message": result.get("message") or "", "rows": []}
    rows = []
    for item in result["rows"]:
        rows.append({
            "priced": bool(item["priced"]),
            "platform": item["platform"],
            "plan": item["plan"],
            "tier": item["tier"],
            "resolution": item["resolution"],
            "audio": item["audio"],
            "audio_label": item["audio_label"],
            "message": item["message"],
            "row_id": item["row_id"],
            "usd_per_second": item["usd_per_second"],
            "total_usd": item["total_usd"],
            "assumption": item["assumption"],
            "deals": [
                {"id": deal["id"], "ends_at": deal["ends_at"], "end": deal["end"], "url": deal["url"]}
                for deal in item["deals"]
            ],
        })
    return {
        "ok": True,
        "model": result["model"],
        "finished_minutes": result["finished_minutes"],
        "tries": result["tries"],
        "tries_label": result["tries_label"],
        "billed_seconds": result["billed_seconds"],
        "resolution": result["resolution"],
        "audio": result["audio"],
        "input": result["input"],
        "usage_assumption": result["usage_assumption"],
        "message": result["message"],
        "rows": rows,
    }
