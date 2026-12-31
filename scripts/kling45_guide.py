"""Guide: The cheapest way to use Kling 4.5 Preview.

Imported by scripts/build_site.py. Built on the layout of the cheapest Kling 4.0 guide.
Kling 4.5 Preview launched on December 14, 2026 and is not in the VidFare catalog, so every
figure below is a vendor-page fact typed in from the page named next to it, with the date it
was read. Kling 4.5 makes 1080p clips of 3 to 45 seconds, with an optional 480p "draft" that
can be finalized to 1080p later. A draft and its finalization are billed separately, so the
guide prices both and shows when drafting first saves money. Sale and offer prices are typed
sales (data/typed_sales.json), so each row falls back to its list price once a stated end passes.
"""
import datetime
import math

import contests_page
import timefmt
import typed_sales
import magi2_guide

PATH = "/guides/cheapest-kling-4-5/"
LABEL = "Cheapest Kling 4.5 Preview"
PHRASE = "The cheapest way to use Kling 4.5 Preview"
QUESTION = "What is the cheapest way to use Kling 4.5 Preview?"

CHECKED = "2026-12-15"
CHECKED_AT = "Dec 15, 2026, 3:45 PM ET (12:45 PM PT)"
LAUNCHED = "December 14, 2026"
MAX_S = 45

FAL = "https://fal.ai/models/kling/v4.5-preview/text-to-video"
FAL_DRAFT = "https://fal.ai/models/kling/v4.5-preview/draft-to-video"
FAL_HUB = "https://fal.ai/kling-4.5"
HF_API = "https://open.higgsfield.ai/models/kling-video/v4.5-preview/text-to-video/playground"
HF_PLANS = "https://higgsfield.ai/pricing"
HF_MODEL = "https://higgsfield.ai/kling/4-5"
HF_BLOG = "https://higgsfield.ai/blog/best-ways-to-use-kling-4-5"
RUNWARE = "https://runware.ai/docs/models/klingai-video-4-5-preview"
KREA = "https://www.krea.ai/app/api/pricing"
KREA_MODEL = "https://www.krea.ai/app/api/models/video/kling/kling-4-5-preview"
ATLAS = "https://www.atlascloud.ai/models/kwaivgi/kling-v4.5-preview/text-to-video"
WAVE = "https://wavespeed.ai/models/kwaivgi/kling-v4.5-preview/text-to-video"
KLING_API = "https://kling.ai/document-api/pricing/base/video.md"
KLING_RELEASE = "https://kling.ai/dev/model-release/kling-4-5-preview"
# Kling's release note, read Dec 17, 2026: the model is named "Kling 4.5 Preview", it is
# "a first look at Kling 4.5", and Kling is "continuing to refine the full version".
PREVIEW_NOTE = ("Kling 4.5 Preview is not the full release of Kling 4.5. Kling calls it a first look and says "
                "it is still refining the full version, with no date given.")
PICSART = "https://picsart.com/ai-models/kling-4-5-preview/"

RUNWARE_SALE = "runware-kling45-20"
KLING_OFFER = "kling-api-kling45-offer"
ATLAS_SALE = "atlas-kling45-30"
WAVE_SALE = "wavespeed-kling45-5"
HF_PROMO = "hf-kling45-68"


def _runware_status():
    # The page gives a day but no hour, so the status names the day only.
    if typed_sales.active(RUNWARE_SALE):
        return "20% off until December 21, 2026 (no hour stated; list $0.066 / $0.246)"
    return "list price (its 20% off was due to end December 21, 2026)"


def _offer_status(sale_id, list_text):
    if typed_sales.active(sale_id):
        return f"{typed_sales.get(sale_id)['label']}, no end date stated (list {list_text})"
    return "list price"


# Dollars per second of output, as each page states it.
# draft = a 480p draft; r1080 = 1080p made directly; final = turning a draft into 1080p
# (billed on the draft's duration). None = the page lists no price for it.
ROWS = [
    {"platform": "Krea API", "checked": "2026-12-30", "url": KREA, "draft": 0.0528, "r1080": 0.1968, "final": 0.1968,
     "variant": "Text or image to video", "status": "list price",
     "quote": "Kling 4.5 Preview 480p $0.0528 / s · Kling 4.5 Preview 1080p $0.1968 / s. "
              "Draft to 1080p: “Billed at the 1080p rate for the draft's duration.”"},
    {"platform": "fal", "url": FAL, "draft": 0.066, "r1080": 0.246, "final": 0.246,
     "variant": "Text or image to video", "status": "list price",
     "quote": "Video generation costs $0.066 per second of output at 480p (Draft Mode) and $0.246 per second at 1080p. "
              "Converting a 480p draft to 1080p costs $0.246 per second of output video."},
    {"platform": "Higgsfield API", "url": HF_API, "draft": 0.049, "r1080": 0.197, "final": 0.197,
     "variant": "Text or image to video", "status": "list price",
     "quote": "Rates in USD per video second: 480p draft: $0.049; 1080p: $0.197. … "
              "A draft and its finalization are billed separately: the 480p draft at $0.049 per second, "
              "then Finalize Draft at $0.197 per second of the draft."},
    {"platform": "Kling API (official)", "url": KLING_API, **typed_sales.figures(KLING_OFFER),
     "variant": "No input video; sold in prepaid packs",
     "status": _offer_status(KLING_OFFER, "$0.066 / $0.246"),
     "quote": typed_sales.get(KLING_OFFER)["quote"]},
    # Runware's 20% off is a typed sale: its list price comes back on its own when the end passes.
    {"platform": "Runware", "url": RUNWARE, **typed_sales.figures(RUNWARE_SALE),
     "variant": "Text or image to video", "status": _runware_status(),
     "quote": typed_sales.get(RUNWARE_SALE)["quote"]},
    {"platform": "Atlas Cloud", "url": ATLAS, **typed_sales.figures(ATLAS_SALE),
     "variant": "Text to video; draft complete for finals",
     "status": _offer_status(ATLAS_SALE, "about $0.086 / $0.32"),
     "quote": typed_sales.get(ATLAS_SALE)["quote"]},
    {"platform": "WaveSpeed", "checked": "2026-12-30", "url": WAVE, **typed_sales.figures(WAVE_SALE), "final": None,
     "variant": "Text to video; a 480p run cannot be finalized",
     "status": _offer_status(WAVE_SALE, "$0.066 / $0.246"),
     "quote": typed_sales.get(WAVE_SALE)["quote"] + ". "
              "To move from a 480p preview to 1080p, submit a new generation at 1080p."},
    {"platform": "loopling", "checked": "2026-12-28", "url": "https://loopling.ai/developers/pricing", "draft": 0.0295, "r1080": 0.1398, "final": None,
     "variant": "Text or frames; the page does not list a draft-to-1080p finalization price", "status": "list price",
     "quote": "Kling 4.5 · Text · Frames 3–45 s $0.0295/s Not offered $0.1398/s"},
    {"platform": "GenMagic", "checked": "2026-12-29", "url": "https://genmagic.co/api/v1/models?category=video", "draft": 0.0672, "r1080": 0.26865, "final": None,
     "variant": "Kling 4.5 Preview; the list does not state a draft-to-1080p finalization price", "status": "list price",
     "quote": "\"id\":\"kwaivgi/kling-v4.5-preview\" … \"usd_per_second\":{\"480p\":0.0672,\"1080p\":0.26865}"},
]

# Higgsfield web app, from Higgsfield's own Kling 4.5 post (the pricing page's credit table
# does not list Kling 4.5 yet): 2 credits per second for a 480p draft, 7.75 at 1080p.
HF_CREDITS = {"draft": 2.0, "r1080": 7.75}
HF_CREDIT_QUOTE = "Kling 4.5 Preview costs 2 credits per second for a 480p draft and 7.75 credits per second at 1080p."
HF_PROMO_QUOTE = typed_sales.get(HF_PROMO)["quote"]
# Higgsfield's banner states a date only; the typed sale's ends_at is the start of that day in UTC.
_HF_PROMO_DAY = datetime.date.fromisoformat(typed_sales.get(HF_PROMO)["ends_at"][:10])
HF_PROMO_END_TEXT = f"{_HF_PROMO_DAY:%B} {_HF_PROMO_DAY.day}, {_HF_PROMO_DAY.year}"
HF_LAUNCH_QUOTE = "As part of the launch offer, eligible Higgsfield users can try Kling 4.5 Preview for free"

# Free Kling 4.5 generations on Higgsfield plans (higgsfield.ai/pricing.md), web app only.
FREE_GENS = [
    ("Starter", 3, "2 drafts at 480p and 1 video at 1080p, made new or upscaled from a draft, up to 45 seconds each."),
    ("Plus and Ultra", 6, "4 drafts at 480p and 2 videos at 1080p, made new or upscaled from a draft, up to 45 seconds each."),
]
FREE_WHERE = "Unlimited access and free generations are not available in MCP/CLI, Canvas, or Supercomputer."

# Checked, but no Kling 4.5 price shown.
NOT_LISTED = [
    ("Picsart", PICSART, "its Kling 4.5 Preview page shows no Kling 4.5 price"),
    ("Kling app (kling.ai)", "https://kling.ai/app/membership/membership-plan",
     "Kling's membership page shows no Kling 4.5 credit cost"),
]


def checked_label(date=CHECKED):
    return timefmt.day_label(date)


def _key(key):
    return lambda r: (r.get(key) is None, r.get(key) or 0, r.get("draft") or 0, r["platform"].lower())


def cheapest(key="r1080", rows=None):
    rows = [r for r in (rows or ROWS) if r.get(key) is not None]
    return min(rows, key=_key(key))


def ties(key, value, rows=None):
    """Sellers whose rate shows the same as `value` at four decimals, cheapest draft first."""
    return [r["platform"] for r in sorted((rows or ROWS), key=_key(key))
            if r.get(key) is not None and round(r[key], 4) == round(value, 4)]


def join(names):
    names = list(names)
    if len(names) <= 2:
        return " and ".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def break_even(draft, final, direct):
    """Takes per kept clip above which drafting first is cheaper: n*direct > n*draft + final."""
    return final / (direct - draft)


def min_takes(draft, final, direct):
    """The smallest whole number of takes at which drafting first is cheaper."""
    return math.floor(break_even(draft, final, direct)) + 1


def take_costs(secs, draft, final, direct, takes):
    """(make every take at 1080p, draft every take then finalize one) for `takes` takes per kept clip."""
    return direct * secs * takes, draft * secs * takes + final * secs


def draft_seller():
    """The seller whose draft-then-finalize route is cheapest (it must sell all three)."""
    rows = [r for r in ROWS if None not in (r.get("draft"), r.get("final"), r.get("r1080"))]
    return min(rows, key=lambda r: (r["draft"] + r["final"], r["platform"].lower()))


def plan_rows(g):
    """Higgsfield plans from data/prices.json (an ended sale falls back to its regular price)."""
    out = []
    for p in magi2_guide.hf_plans(g):
        row = {"platform": "Higgsfield", "plan": p["name"], "url": HF_PLANS, "sale": p["sale"],
               "regular": p["regular"], "usd_month": p["usd_month"], "credits": p["credits"], "bill": p["bill"]}
        for key, cps in HF_CREDITS.items():
            # usd × cps / credits keeps exact halves (e.g. $0.2325) for half-up rounding.
            row[key] = p["usd_month"] * cps / p["credits"]
        out.append(row)
    return out


def best_plan(g):
    return min(plan_rows(g), key=lambda r: r["r1080"])


def blurb(g):
    b, d, bp = cheapest("r1080"), cheapest("draft"), best_plan(g)
    rm = g["rate_money"]
    if bp["r1080"] < b["r1080"]:
        text = (f"Kling 4.5 Preview costs from {rm(bp['r1080'])}/s at 1080p on Higgsfield {bp['plan']} "
                f"if every credit is used ({bp['bill']}). Pay as you go from {rm(b['r1080'])}/s at 1080p on {b['platform']}. ")
    else:
        text = (f"Kling 4.5 Preview costs from {rm(b['r1080'])}/s at 1080p pay as you go on {b['platform']} "
                f"({g['cost_money'](b['r1080'] * MAX_S)} for a full {MAX_S}-second clip) and {rm(d['draft'])}/s for a 480p draft. ")
    if bp["r1080"] < b["r1080"]:
        text += f"A 480p draft is {rm(d['draft'])}/s on {d['platform']}."
    else:
        text += (f"No Higgsfield plan beats that per second at 1080p; the lowest is {rm(bp['r1080'])}/s on {bp['plan']}, "
                 "if every credit is used.")
    return text


def description(g):
    b, d, bp = cheapest("r1080"), cheapest("draft"), best_plan(g)
    rm = g["rate_money"]
    plan_bit = (
        f"Kling 4.5 Preview from {rm(bp['r1080'])}/s at 1080p on Higgsfield if every credit is used, "
        f"or {rm(b['r1080'])}/s pay as you go. "
        if bp["r1080"] < b["r1080"] else
        f"Kling 4.5 Preview from {rm(b['r1080'])}/s at 1080p and {rm(d['draft'])}/s for a 480p draft. "
    )
    options = [
        plan_bit + f"{len(ROWS)} APIs, Higgsfield plans, free gens and draft math. Checked {checked_label(b.get('checked') or CHECKED)}.",
        plan_bit + "APIs, plans and draft math.",
        (f"Kling 4.5 Preview from {rm(bp['r1080'])}/s at 1080p on Higgsfield if every credit is used. Pay as you go from {rm(b['r1080'])}/s."
         if bp["r1080"] < b["r1080"] else plan_bit + "APIs and plans compared."),
    ]
    for text in options:
        if len(text) <= 160:
            return text
    raise SystemExit(f"{PATH} meta description is over 160 characters")


def render(g):
    e, root, rate_money, plat_link, outbound = g["e"], g["root"], g["rate_money"], g["plat_link"], g["outbound"]
    cost_money = g["cost_money"]
    g["SITEMAP_LASTMOD"][PATH] = CHECKED

    def src(url, text="source"):
        href, rel = outbound(url)
        return f'<a href="{e(href)}" rel="{rel}" target="_blank">{e(text)}</a>'

    def cell(v, secs=None, plan=False):
        if v is None:
            return '<td class="num">not listed</td>'
        text = rate_money(v) if secs is None else cost_money(v * secs)
        if plan and secs is None:
            text += '<div class="small">every credit used</div>'
        return f'<td class="num">{text}</td>'

    plans = plan_rows(g)
    head = ("<thead><tr><th>Where</th><th>Type</th><th>$/s 1080p</th><th>$/s 480p draft</th>"
            f"<th>{MAX_S} s at 1080p</th><th>{MAX_S} s draft</th><th>Status</th><th>Source</th></tr></thead>")

    def api_tr(r):
        return (
            "<tr>"
            f"<td>{plat_link(r['platform'], r['url'])}<div class=\"small\">{e(r['variant'])}</div></td>"
            "<td>pay-as-you-go API</td>"
            + cell(r["r1080"]) + cell(r["draft"]) + cell(r["r1080"], MAX_S) + cell(r["draft"], MAX_S) +
            f"<td>{e(r['status'])}</td>"
            f'<td><details class="src"><summary>source</summary><div class="math">Page lists: {e(r["quote"])} '
            f'{src(r["url"], "pricing page")} · {e(r.get("checked") or CHECKED)}</div></details></td>'
            "</tr>"
        )

    def plan_tr(r):
        status = "plan rate"
        if r["sale"]:
            status = f"sale price until about {timefmt.et_pt(r['sale']['ends_at'])}"
        note = (f"${r['usd_month']:g}/mo ÷ {r['credits']:,} credits × {HF_CREDITS['r1080']:g} credits per second at 1080p "
                f"({HF_CREDITS['draft']:g} for a 480p draft). Higgsfield: “{HF_CREDIT_QUOTE}”")
        if r["sale"] and r["regular"]:
            note += (f" The regular annual price is ${r['regular']:g}/mo, "
                     f"{rate_money(r['regular'] * HF_CREDITS['r1080'] / r['credits'])}/s at 1080p.")
        return (
            "<tr>"
            f"<td>{plat_link(r['platform'], r['url'])} · {e(r['plan'])}<div class=\"small\">{e(r['bill'])}</div></td>"
            "<td>credit plan</td>"
            + cell(r["r1080"], plan=True) + cell(r["draft"], plan=True) + cell(r["r1080"], MAX_S) + cell(r["draft"], MAX_S) +
            f"<td>{e(status)}</td>"
            f'<td><details class="src"><summary>source</summary><div class="math">{e(note)} '
            f'{src(HF_BLOG, "Higgsfield Kling 4.5 post")} · {src(r["url"], "plan prices")} · {e(CHECKED)}</div></details></td>'
            "</tr>"
        )

    items = [("a", r) for r in ROWS] + [("p", r) for r in plans]
    items.sort(key=lambda x: (x[1].get("r1080") is None, x[1].get("r1080") or 0, x[0],
                              x[1].get("draft") or 0, x[1]["platform"].lower(), x[1].get("plan", "")))
    body_rows = "".join(api_tr(r) if k == "a" else plan_tr(r) for k, r in items)
    table = f'<div class="tblwrap fit"><table>{head}<tbody>{body_rows}</tbody></table></div>'

    b, d = cheapest("r1080"), cheapest("draft")
    low1080, lowdraft = ties("r1080", b["r1080"]), ties("draft", d["draft"])
    bp = best_plan(g)
    hf = sorted(plans, key=lambda r: r["r1080"])
    plan_wins = bp["r1080"] < b["r1080"]
    beating = [r for r in hf if r["r1080"] < b["r1080"]]
    official = next((r for r in ROWS if r["platform"] == "Kling API (official)"), None)
    offer_on = typed_sales.active(KLING_OFFER)
    hf_promo_on = typed_sales.active(HF_PROMO)

    # Draft-first math on the cheapest seller that sells a draft, a finalization and 1080p.
    m = draft_seller()
    be = break_even(m["draft"], m["final"], m["r1080"])
    n_min = min_takes(m["draft"], m["final"], m["r1080"])
    dtable_rows = ""
    for n in (1, 2, 3, 4):
        direct, drafted = take_costs(MAX_S, m["draft"], m["final"], m["r1080"], n)
        better = "draft first" if drafted < direct - 1e-9 else ("same" if abs(drafted - direct) < 1e-9 else "go straight to 1080p")
        dtable_rows += (f"<tr><td class=\"num\">{n}</td><td class=\"num\">{cost_money(direct)}</td>"
                        f"<td class=\"num\">{cost_money(drafted)}</td><td>{better}</td></tr>")
    dtable = ('<div class="tblwrap fit"><table><thead><tr><th>Takes per clip you keep</th>'
              f"<th>Every take at 1080p</th><th>Every take as a 480p draft, then finalize one</th><th>Cheaper</th></tr></thead>"
              f"<tbody>{dtable_rows}</tbody></table></div>")
    d1, f1 = take_costs(MAX_S, m["draft"], m["final"], m["r1080"], 1)
    d3, f3 = take_costs(MAX_S, m["draft"], m["final"], m["r1080"], 3)

    official_text = ""
    if official:
        official_text = (f"Kling's own API lists {rate_money(official['r1080'])}/s at 1080p and {rate_money(official['draft'])}/s for a draft"
                         + (", as a limited-time offer with no end date. " if offer_on else ". "))

    lead = (
        f"Kling 4.5 Preview came out on {LAUNCHED}. "
        + (f"The cheapest 1080p rate is {rate_money(bp['r1080'])}/s on Higgsfield {bp['plan']}"
           + (" (a sale price)" if bp["sale"] else "")
           + f" if every credit is used. That rate needs the subscription: the plan is {bp['bill']} and unused credits do not roll over. "
           f"Pay as you go, the lowest 1080p price is {rate_money(b['r1080'])}/s on {join(low1080)}, "
           f"so a full {MAX_S}-second clip costs {cost_money(b['r1080'] * MAX_S)}. "
           if plan_wins else
           f"On {checked_label(b.get('checked') or CHECKED)} the lowest pay-as-you-go price we found is "
           f"{rate_money(b['r1080'])}/s at 1080p on {join(low1080)}, so a full {MAX_S}-second clip costs {cost_money(b['r1080'] * MAX_S)}. ")
        + f"A 480p draft is {rate_money(d['draft'])}/s on {join(lowdraft)}. " + official_text
        + ("" if plan_wins else
           f"No Higgsfield credit plan beats that at 1080p right now; the lowest is {rate_money(bp['r1080'])}/s on {bp['plan']}, "
           "if every credit is used. ")
        + "Affiliate links never change this price order."
    )

    a1 = (
        (f"The cheapest 1080p rate is {rate_money(bp['r1080'])}/s on Higgsfield {bp['plan']} if every credit is used "
         f"({bp['bill']}). That rate needs the subscription. " if plan_wins else "")
        + f"Pay as you go: {rate_money(b['r1080'])}/s at 1080p on {join(low1080)} "
        f"({cost_money(b['r1080'] * 10)} for 10 seconds, {cost_money(b['r1080'] * MAX_S)} for {MAX_S}). "
        f"A 480p draft is {rate_money(d['draft'])}/s on {join(lowdraft)}. "
        + (f"With a subscription, {len(beating)} Higgsfield plan{'s' if len(beating) > 1 else ''} beat{'' if len(beating) > 1 else 's'} that at 1080p "
           "if every credit is used: "
           + "; ".join(f"{r['plan']} at {rate_money(r['r1080'])}/s ({r['bill']})" for r in beating)
           + ". Unused credits do not roll over. "
           if beating else
           f"No Higgsfield plan beats that per second at 1080p; the lowest is {rate_money(bp['r1080'])}/s on {bp['plan']} "
           f"({bp['bill']}), if every credit is used. ")
        + f"If a clip usually takes {n_min} or more tries, draft at 480p first: see the draft table below. "
        "Higgsfield's paid plans also include a few free Kling 4.5 generations on its website."
    )

    a_draft = (
        f"Draft mode makes a 480p version first, and you pay again to turn the one you like into 1080p. "
        f"On {m['platform']}, the cheapest place to draft, a {MAX_S}-second take is {cost_money(m['r1080'] * MAX_S)} at 1080p or "
        f"{cost_money(m['draft'] * MAX_S)} as a draft, and finalizing a draft is {cost_money(m['final'] * MAX_S)}. "
        f"If your first take is a keeper, drafting costs more: {cost_money(f1)} against {cost_money(d1)}. "
        f"Drafting pays off once you average more than {be:.2f} takes per clip you keep: "
        f"at 3 takes it is {cost_money(f3)} against {cost_money(d3)}. "
        "Finalizing reuses the draft's prompt, frames, duration and aspect ratio, and it has to happen within 14 days of the draft. "
        "WaveSpeed sells 480p and 1080p runs but no finalization, so a 480p run there is only a preview."
    )

    free_text = "; ".join(f"{name}: {n} free generations, {text.rstrip('.')}" for name, n, text in FREE_GENS)
    a_free = (
        f"Yes, on Higgsfield's paid plans. Higgsfield: “{HF_LAUNCH_QUOTE}”. {free_text}. "
        f"They work on higgsfield.ai only: “{FREE_WHERE}” Higgsfield's free plan does not list them, "
        "and Higgsfield states no end date for them. No other seller we checked lists free Kling 4.5 generations."
    )

    sale_text = ""
    on_sale = [r for r in hf if r["sale"]]
    if on_sale:
        end = timefmt.et_pt(on_sale[0]["sale"]["ends_at"])
        sale_text = (
            f" The annual prices are a sale that ends about {end}; at the regular annual prices the 1080p rates are "
            + "; ".join(f"{r['plan']} {rate_money(r['regular'] * HF_CREDITS['r1080'] / r['credits'])}/s" for r in on_sale if r["regular"])
            + "."
        )
    hf_api = next((r for r in ROWS if r["platform"] == "Higgsfield API"), None)
    promo_text = (f" Its pricing page also says “{HF_PROMO_QUOTE}”, without saying which rate that discount applies to, "
                  f"so these credit rates may change after {HF_PROMO_END_TEXT}." if hf_promo_on else "")
    a_hf = (
        f"Higgsfield's Kling 4.5 post lists {HF_CREDITS['draft']:g} credits per second for a 480p draft and "
        f"{HF_CREDITS['r1080']:g} credits per second at 1080p, so a {MAX_S}-second 1080p clip takes {HF_CREDITS['r1080'] * MAX_S:g} credits. "
        "On its plans that is "
        + "; ".join(f"{rate_money(r['r1080'])}/s on {r['plan']}" for r in hf)
        + " at 1080p, if every credit is used." + sale_text + promo_text
        + (f" The Higgsfield API is {rate_money(hf_api['draft'])}/s for a draft and {rate_money(hf_api['r1080'])}/s at 1080p."
           if hf_api else "")
        + " Where Higgsfield fits: a plan only beats the API per second if its credits are cheap enough and you spend them, "
        "and the credits also cover its other models."
    )

    faqs = [
        (QUESTION, a1),
        ("When does a 480p draft save money?", a_draft),
        ("Can you use Kling 4.5 Preview for free?", a_free),
        ("What does Kling 4.5 Preview cost on Higgsfield?", a_hf),
        ("How do we calculate this?", (
            "Pay-as-you-go rates are the dollars per second each seller's own page states for Kling 4.5 Preview output, "
            "which includes its native audio; no seller lists a separate audio charge. "
            "A credit-plan figure is plan price × credits per second ÷ plan credits, and it assumes every credit you pay for is used. "
            f"A {MAX_S}-second clip cost is the rate times {MAX_S}. The draft table assumes every take is the full {MAX_S} seconds "
            "and that you finalize one draft per clip you keep. "
            f"These figures were read from each seller's page. Earlier sellers were read on {checked_label()}; loopling was read on Dec 28, 2026; GenMagic was read on Dec 29, 2026. The list rates are also on the Kling 4.5 Preview model page and in the credit calculator. "
            "Higgsfield plan prices come from the catalog's plan data. The full method is on the about page."
        )),
    ]

    sales_end = []
    sales_end.append(f"Runware: {_runware_status()} ({src(RUNWARE, 'Runware')}).")
    if official:
        sales_end.append(f"Kling's own API: {official['status']} ({src(KLING_API, 'Kling API pricing')}).")
    sales_end.append(f"Atlas Cloud: {next(r for r in ROWS if r['platform'] == 'Atlas Cloud')['status']} ({src(ATLAS, 'Atlas Cloud')}).")
    if hf_promo_on:
        sales_end.append(f"Higgsfield's Kling 4.5 discount runs until {HF_PROMO_END_TEXT} ({src(HF_PLANS, 'Higgsfield pricing')}).")

    hidden = [
        ("Drafts are billed twice",
         f"A draft and its 1080p finalization are separate charges. Finalizing bills the draft's full duration at the 1080p rate "
         f"({src(FAL_DRAFT, 'fal draft-to-video')}, {src(HF_API, 'Higgsfield API')}, {src(KREA_MODEL, 'Krea')})."),
        ("Leaving duration empty",
         f"fal's Kling 4.5 page says the default duration is 10 seconds, but also that with no duration set the model reads it "
         f"from your prompt and uses 30 seconds if none is given ({src(FAL_HUB, 'fal Kling 4.5')}). Set the duration yourself "
         f"so a test clip does not bill 30 seconds ({cost_money(b['r1080'] * 30)} at 1080p)."),
        ("Preview prices",
         f"{PREVIEW_NOTE} Several of these rates are launch offers"
         + (f": Kling's own API shows a list price of {rate_money(0.246)}/s at 1080p behind its {rate_money(0.197)}/s offer" if offer_on else "")
         + ". Expect them to move."),
        ("Sales and offers", " ".join(sales_end)),
        ("Credit plans",
         f"Plan rates assume every credit is used on Kling 4.5. Higgsfield plan credits do not roll over ({src(HF_PLANS, 'Higgsfield pricing')})."),
        ("No reference images yet",
         f"fal's page says reference images are not in the preview, and points to Kling 4.0 for reference-to-video and video editing "
         f"({src(FAL_HUB, 'fal Kling 4.5')})."),
    ]
    hidden_html = "".join(f"<h3>{e(t)}</h3><p>{body}</p>" for t, body in hidden)

    not_listed = "".join(f"<li>{e(name)}: {e(why)} ({src(url, name)}).</li>" for name, url, why in NOT_LISTED)

    unknown = []
    if typed_sales.active(RUNWARE_SALE):
        unknown.append("the hour on December 21 that Runware's 20% off ends")
    if offer_on:
        unknown.append("when Kling's own limited-time offer ends")
    if hf_promo_on:
        unknown.append("which Higgsfield rate its “up to 68% off” applies to")
    unknown_text = ("; ".join(unknown) + ". " if unknown else "") + "Invented figures are not shown for those gaps."

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p>{e(PREVIEW_NOTE)} <span class="small">({src(KLING_RELEASE, "Kling 4.5 Preview release note")})</span></p>
<p class="small">Kling 4.5 Preview seller pages checked {e(CHECKED_AT)}. Krea and WaveSpeed checked Dec 30, 2026, 9:57 PM ET (6:57 PM PT). loopling checked Dec 28, 2026, 10:15 PM ET (7:15 PM PT). GenMagic checked Dec 29, 2026, 8:17 PM ET (5:17 PM PT).</p>
{g["checked_line"]()}
{contests_page.for_model(g, "kling-4-5")}
<p>Related: <a href="{root("/guides/cheapest-kling-4-0/")}">Cheapest Kling 4.0</a> · <a href="{root("/guides/kling-4-0-vs-kling-3-0/")}">Kling 4.0 vs Kling 3.0</a> · <a href="{root("/guides/kling-ai-pricing/")}">Kling AI pricing and credits</a> · <a href="{root("/guides/higgsfield-vs-kling/")}">Higgsfield vs Kling</a> · <a href="{root("/deals/")}">all live deals</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>

<h2>Every Kling 4.5 Preview price, cheapest first</h2>
<p>Dollars per second of output, lowest 1080p rate first, with the cost of a full {MAX_S}-second clip. Every rate includes Kling 4.5's native audio; no seller lists a separate audio charge. Plan rates assume every paid credit is used.</p>
{table}
<p>Who each option suits: {e(join(low1080))} for the lowest rate with no subscription; Kling's own API if you want to buy direct and can prepay; a Higgsfield plan only if its per-second rate beats the API and you will spend its credits.</p>

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_draft)}</p>
{dtable}
<p class="small">{e(m['platform'])} rates, a full {MAX_S}-second take each time.</p>

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_free)} <span class="small">({src(HF_MODEL, "Higgsfield Kling 4.5")}, {src(HF_PLANS, "Higgsfield pricing")})</span></p>

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_hf)}</p>

<h2>Hidden costs</h2>
{hidden_html}

<h2>What is confirmed, and what is not</h2>
<p><b>Confirmed {e(CHECKED_AT)} on each seller's own page:</b> the rates in the price table, with the page's wording under each row's source link. Higgsfield's credit rates come from Higgsfield's own Kling 4.5 post, because its pricing page does not list Kling 4.5 credits yet. Krea and WaveSpeed were read Dec 30, 2026, 9:57 PM ET (6:57 PM PT). loopling Kling 4.5 was read Dec 28, 2026, 10:15 PM ET (7:15 PM PT): $0.0295/s at 480p and $0.1398/s at 1080p, with no scheduled change on that page. GenMagic was read Dec 29, 2026, 8:17 PM ET (5:17 PM PT): Kling 4.5 Preview, the same model name as this guide, $0.0672/s at 480p and $0.26865/s at 1080p, audio always included, clips from 3 to 45 seconds. The list does not state a price to finalize a 480p draft.</p>
<p><b>Checked, but no Kling 4.5 price shown:</b></p>
<ul class="small">{not_listed}</ul>
<p><b>Unknown:</b> {e(unknown_text)}</p>
{g["how_block"](faqs[4][1])}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
