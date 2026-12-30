"""Guide: The cheapest way to use Kling 4.0.

Imported by scripts/build_site.py. Built on the layout of the cheapest MAGI-2
guide. Kling 4.0 is not in the VidFare catalog (data/prices.json lists it under
"unverified" because input video changes the billed duration), so every Kling 4.0
figure below is a vendor-page fact typed in from the page named next to it, with
the date it was read. Rates here are for output with no input video, where the
billed duration is the output duration. The input-video rule is explained in its
own section instead of being folded into a single $/s.
"""
import timefmt
import typed_sales
import magi2_guide

PATH = "/guides/cheapest-kling-4-0/"
LABEL = "Cheapest Kling 4.0"
PHRASE = "The cheapest way to use Kling 4.0"
QUESTION = "What is the cheapest way to use Kling 4.0?"

CHECKED = "2026-12-13"
CHECKED_AT = "Dec 13, 2026, 12:50 PM ET (9:50 AM PT)"

KLING_API = "https://kling.ai/document-api/pricing/base/video.md"
KREA = "https://www.krea.ai/docs/api-reference/video/kling-40"
KREA_FLASH = "https://www.krea.ai/docs/api-reference/video/kling-40-flash"
KIE_FLASH = "https://kie.ai/kling-4-0-flash"
HF_API = "https://open.higgsfield.ai/models/kling-video/v4.0/text-to-video/playground"
HF_PLANS = "https://higgsfield.ai/pricing"
WAVE = "https://wavespeed.ai/models/kwaivgi/kling-v4.0/text-to-video"
KIE = "https://kie.ai/kling-4-0"
FAL = "https://fal.ai/models/kling/v4/image-to-video"
RUNWAY = "https://docs.dev.runwayml.com/guides/pricing/"
RUNWARE = "https://runware.ai/models/klingai-video-4-0"
RUNWARE_FLASH = "https://runware.ai/models/klingai-video-4-0-flash"
SEGMIND = "https://www.segmind.com/models/kling-4-reference-to-video/pricing"
HF_FLASH = "https://open.higgsfield.ai/models/kling-video/v4.0-flash/text-to-video/playground"
ATLAS = "https://www.atlascloud.ai/models/kling-v4"
KLING_PLANS = "https://kling.ai/app/membership/membership-plan"

# Dollars per second of output with no input video, as each page states it.
# None = the page lists no price at that resolution.
ROWS = [
    {"platform": "Krea API", "url": KREA, "r720": 0.126, "r1080": 0.188, "r4k": 0.439,
     "variant": "kling-4 (SDR)", "status": "list price",
     "quote": "Kling 4.0: $0.126/sec at 720p, $0.188/sec at 1080p, $0.439/sec at 4k."},
    {"platform": "Higgsfield API", "url": HF_API, "r720": 0.1257, "r1080": 0.1879, "r4k": 0.549,
     "variant": "Text to video (SDR)", "status": "standard self-serve rate",
     "quote": "Standard self-serve rates in USD per video second: 720p: $0.1257; 1080p: $0.1879; 4K: $0.549."},
    # WaveSpeed's 10% off is a typed sale (data/typed_sales.json): its list price comes back on its own when an end is recorded and passes.
    {"platform": "WaveSpeed", "url": WAVE, **typed_sales.figures("wavespeed-kling4-10"),
     "variant": "Text to video",
     "status": typed_sales.status("wavespeed-kling4-10") + " (list $0.157 / $0.235 / $0.549)",
     "quote": typed_sales.get("wavespeed-kling4-10")["quote"]},
    {"platform": "Kie.ai", "url": KIE, "r720": 0.1425, "r1080": 0.2125, "r4k": 0.495,
     "variant": "Kling 4.0, no video input", "status": "list price (credits at $0.005 each)",
     "quote": "720P: 17 credits/s ($0.085/s, with video) | 28.5 credits/s ($0.1425/s, no video) 1080P: 25.5 credits/s ($0.1275/s, with video) | 42.5 credits/s ($0.2125/s, no video) 4K: 59 credits/s ($0.295/s, with video) | 99 credits/s ($0.495/s, no video)"},
    {"platform": "Kling API (official)", "url": KLING_API, "r720": 0.157, "r1080": 0.235, "r4k": 0.549,
     "variant": "Kling 4.0, no input video", "status": "official list price; sold in prepaid packs",
     "quote": "Kling 4.0 · No Input Video · 1.0 Unit ($0.157) /s | 1.5 Units ($0.235) /s | 3.5 Units ($0.549) /s"},
    {"platform": "fal", "url": FAL, "r720": 0.157, "r1080": 0.235, "r4k": 0.549,
     "variant": "Image to video", "status": "list price",
     "quote": "Each second of output costs $0.157 at 720p, $0.235 at 1080p, or $0.549 at 4K."},
    {"platform": "Runway API", "url": RUNWAY, "r720": 0.157, "r1080": 0.235, "r4k": None,
     "variant": "Kling 4.0, no input video", "status": "list price since Dec 1, 2026 (1 credit = $0.01)",
     "quote": "15.7 credits per second at 720p and 23.5 at 1080p with no input video"},
    {"platform": "Runware", "url": RUNWARE, "r720": 0.157, "r1080": None, "r4k": None,
     "variant": "720p, no video input", "status": "list price",
     "quote": "$0.157/ second720p · No video input"},
    {"platform": "Segmind", "url": SEGMIND, "r720": 0.1661375661, "r1080": 0.2486772487, "r4k": None,
     "variant": "Reference to video, no reference videos", "status": "list price",
     "quote": "$0.1661375661 per second (720p) · $0.2486772487 per second (1080p)"},
    {"platform": "loopling", "checked": "2026-12-28", "url": "https://loopling.ai/developers/pricing", "r720": 0.0905, "r1080": 0.1355, "r4k": None,
     "variant": "Text, frames or references, no input video", "status": "list price",
     "quote": "Kling 4.0 · Text · Frames · References 4–30 s Not offered $0.0905/s $0.1355/s"},
    {"platform": "GenMagic", "checked": "2026-12-29", "url": "https://genmagic.co/api/v1/models?category=video", "r720": 0.225, "r1080": 0.345, "r4k": None,
     "variant": "Text to video; audio always included; 4K not listed", "status": "list price",
     "quote": "\"id\":\"kwaivgi/kling-v4.0\" … \"usd_per_second\":{\"720p\":0.225,\"1080p\":0.345}"},
]

# Kling 4.0 Flash: 720p only, no input video.
FLASH_ROWS = [
    {"platform": "Krea API", "url": KREA_FLASH, "r720": 0.075,
     "quote": "Kling 4.0 Flash: $0.075/sec at 720p."},
    {"platform": "Kie.ai", "url": KIE_FLASH, "r720": 0.085,
     "quote": "720P: 17 credits/s ($0.085/s) — billed on the output duration (3–20 s)."},
    {"platform": "Kling API (official)", "url": KLING_API, "r720": 0.094,
     "quote": "Kling 4.0 Flash · No Input Video · 0.6 Units ($0.094) /s"},
    {"platform": "Higgsfield API", "url": HF_FLASH, "r720": 0.094,
     "quote": "Video costs $0.094 per second at 720p, for 3, 10 or 20 second clips."},
    {"platform": "Runway API", "url": RUNWAY, "r720": 0.094,
     "quote": "Kling 4.0 Flash (720p): 9.4 credits per second with no input video"},
    {"platform": "Runware", "url": RUNWARE_FLASH, "r720": 0.094,
     "quote": "$0.094/ second720p · No video input"},
]

# Higgsfield web app, from its pricing page: "Kling 4.0 720p 12.5 credits/5s",
# "Kling 4.0 1080p 18.75 credits/5s", "Kling 4.0 Flash 720p 7.5 credits/5s".
HF_CREDITS = {"r720": 2.5, "r1080": 3.75, "flash": 1.5}
HF_CREDIT_QUOTE = "Kling 4.0 720p 12.5 credits/5s · Kling 4.0 1080p 18.75 credits/5s · Kling 4.0 Flash 720p 7.5 credits/5s"

# Official rates with an input video (reference video or video character element).
INPUT_RATES = [("720p", 0.094), ("1080p", 0.141), ("4K", 0.329)]
FLASH_INPUT = 0.063
HDR = [("1080p", 0.047), ("4K", 0.078)]


def checked_label(date=CHECKED):
    return timefmt.day_label(date)


def cheapest(key="r720", rows=None):
    rows = [r for r in (rows or ROWS) if r.get(key) is not None]
    return min(rows, key=lambda r: (r[key], r["platform"]))


def _next_720(best):
    """Name the next pay-as-you-go seller after the cheapest 720p rate."""
    rest = sorted((r for r in ROWS if r.get("r720") is not None and r["platform"] != best["platform"]),
                  key=lambda r: (r["r720"], r["platform"]))
    if not rest:
        return ""
    return f"{rest[0]['platform']} is next. "



def official():
    return next(r for r in ROWS if r["platform"] == "Kling API (official)")


def ties(key, value, rows=None):
    """Sellers whose rate shows the same as `value` at three decimals."""
    return sorted(r["platform"] for r in (rows or ROWS) if r.get(key) is not None and round(r[key], 3) == round(value, 3))


def plan_rows(g):
    """Higgsfield plans from data/prices.json (an ended sale falls back to its regular price)."""
    out = []
    for p in magi2_guide.hf_plans(g):
        row = {"platform": "Higgsfield", "plan": p["name"], "url": HF_PLANS, "sale": p["sale"],
               "regular": p["regular"], "usd_month": p["usd_month"], "credits": p["credits"], "bill": p["bill"],
               "checked": p["checked"]}
        for key, cps in HF_CREDITS.items():
            row[key] = p["per_credit"] * cps
        out.append(row)
    return out


def best_plan(g):
    return min(plan_rows(g), key=lambda r: r["r720"])


def blurb(g):
    b, f, bp = cheapest(), cheapest(rows=FLASH_ROWS), best_plan(g)
    if bp["r720"] < b["r720"]:
        return (
            f"Kling 4.0 costs from {g['rate_money'](bp['r720'])}/s at 720p on Higgsfield {bp['plan']} if every credit is used ({bp['bill']}). "
            f"Pay as you go from {g['rate_money'](b['r720'])}/s on {b['platform']}. Kling 4.0 Flash starts at {g['rate_money'](f['r720'])}/s."
        )
    return (
        f"The lowest pay-as-you-go Kling 4.0 rate we found is {g['rate_money'](b['r720'])}/s at 720p on {b['platform']}, "
        f"against {g['rate_money'](official()['r720'])}/s on Kling's own API. Higgsfield {bp['plan']} works out to "
        f"{g['rate_money'](bp['r720'])}/s if every credit is used ({bp['bill']}). Kling 4.0 Flash starts at {g['rate_money'](f['r720'])}/s."
    )


def description(g):
    b = cheapest()
    bp = best_plan(g)
    if bp["r720"] < b["r720"]:
        options = [
            f"Kling 4.0 from {g['rate_money'](bp['r720'])}/s at 720p on Higgsfield if every credit is used. "
            f"Pay as you go from {g['rate_money'](b['r720'])}/s. Checked {checked_label(b.get('checked') or CHECKED)}.",
            f"Kling 4.0 from {g['rate_money'](bp['r720'])}/s at 720p on a Higgsfield plan if every credit is used. APIs and Flash compared.",
        ]
    else:
        options = [
            f"Kling 4.0 from {g['rate_money'](b['r720'])}/s at 720p pay as you go vs {g['rate_money'](official()['r720'])}/s official. "
            f"{len(ROWS)} APIs, Higgsfield plans and Flash compared. Checked {checked_label(b.get('checked') or CHECKED)}.",
            f"Kling 4.0 from {g['rate_money'](b['r720'])}/s at 720p pay as you go. APIs, Higgsfield plans and Flash compared.",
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
    head = ("<thead><tr><th>Where</th><th>Type</th><th>$/s 720p</th><th>$/s 1080p</th><th>$/s 4K</th>"
            "<th>30 s at 720p</th><th>30 s at 1080p</th><th>Status</th><th>Source</th></tr></thead>")

    def api_tr(r):
        return (
            "<tr>"
            f"<td>{plat_link(r['platform'], r['url'])}<div class=\"small\">{e(r['variant'])}</div></td>"
            "<td>pay-as-you-go API</td>"
            + cell(r["r720"]) + cell(r["r1080"]) + cell(r["r4k"]) + cell(r["r720"], 30) + cell(r["r1080"], 30) +
            f"<td>{e(r['status'])}</td>"
            f'<td><details class="src"><summary>source</summary><div class="math">Page lists: {e(r["quote"])} '
            f'{src(r["url"], "pricing page")} · {e(r.get("checked") or CHECKED)}</div></details></td>'
            "</tr>"
        )

    def plan_tr(r):
        status = "plan rate"
        if r["sale"]:
            status = f"sale price until about {timefmt.et_pt(r['sale']['ends_at'])}"
        note = (f"${r['usd_month']:g}/mo ÷ {r['credits']:,} credits × {HF_CREDITS['r720']:g} credits per second at 720p "
                f"({HF_CREDITS['r1080']:g} at 1080p). Pricing page: “{HF_CREDIT_QUOTE}”.")
        if r["sale"] and r["regular"]:
            note += f" The regular annual price is ${r['regular']:g}/mo, {rate_money(r['regular'] / r['credits'] * HF_CREDITS['r720'])}/s at 720p."
        return (
            "<tr>"
            f"<td>{plat_link(r['platform'], r['url'])} · {e(r['plan'])}<div class=\"small\">{e(r['bill'])}</div></td>"
            "<td>credit plan</td>"
            + cell(r["r720"], plan=True) + cell(r["r1080"], plan=True) + cell(None) + cell(r["r720"], 30) + cell(r["r1080"], 30) +
            f"<td>{e(status)}</td>"
            f'<td><details class="src"><summary>source</summary><div class="math">{e(note)} '
            f'{src(r["url"], "pricing page")} · {e(r.get("checked") or CHECKED)}</div></details></td>'
            "</tr>"
        )

    items = [("a", r) for r in ROWS] + [("p", r) for r in plans]
    items.sort(key=lambda x: (x[1]["r720"], x[0], x[1]["platform"]))
    body_rows = "".join(api_tr(r) if k == "a" else plan_tr(r) for k, r in items)
    table = f'<div class="tblwrap fit"><table>{head}<tbody>{body_rows}</tbody></table></div>'

    flash_items = [(r["platform"], r["url"], r["r720"], f"Page lists: {r['quote']}", "pay-as-you-go API") for r in FLASH_ROWS]
    for r in plans:
        flash_items.append((f"Higgsfield · {r['plan']}", HF_PLANS, r["flash"],
                            f"${r['usd_month']:g}/mo ÷ {r['credits']:,} credits × {HF_CREDITS['flash']:g} credits per second. Pricing page: “{HF_CREDIT_QUOTE}”.",
                            f"credit plan, every credit used; {r['bill']}"))
    flash_items.sort(key=lambda x: (x[2], x[0]))
    fhead = "<thead><tr><th>Where</th><th>Type</th><th>$/s 720p</th><th>10 s clip</th><th>20 s clip</th><th>Source</th></tr></thead>"
    fbody = "".join(
        f"<tr><td>{plat_link(name.split(' · ')[0], url)}{(' · ' + e(name.split(' · ')[1])) if ' · ' in name else ''}</td>"
        f"<td>{e(kind)}</td><td class=\"num\">{rate_money(v)}</td>"
        f"<td class=\"num\">{cost_money(v * 10)}</td><td class=\"num\">{cost_money(v * 20)}</td>"
        f'<td><details class="src"><summary>source</summary><div class="math">{e(q)} '
        f'{src(url, "pricing page")} · {e(CHECKED)}</div></details></td></tr>'
        for name, url, v, q, kind in flash_items
    )
    ftable = f'<div class="tblwrap fit"><table>{fhead}<tbody>{fbody}</tbody></table></div>'

    b720, b1080, off = cheapest("r720"), cheapest("r1080"), official()
    low720 = ties("r720", b720["r720"])
    low1080 = ties("r1080", b1080["r1080"])
    list_sellers = sorted(r["platform"] for r in ROWS if r["r720"] == off["r720"])
    save = 1 - b720["r720"] / off["r720"]
    fl = cheapest(rows=FLASH_ROWS)
    bp = best_plan(g)
    hf = sorted(plans, key=lambda r: r["r720"])

    plan_wins = bp["r720"] < b720["r720"]
    lead = (
        (
            f"The cheapest Kling 4.0 rate is {rate_money(bp['r720'])}/s at 720p on Higgsfield {bp['plan']}"
            + (" (a sale price)" if bp["sale"] else "")
            + f" if every credit is used. That rate needs the subscription: the plan is {bp['bill']} and unused credits do not roll over. "
            f"Pay as you go, the lowest price is about {rate_money(b720['r720'])}/s at 720p on {' and '.join(low720)}, "
            f"and about {rate_money(b1080['r1080'])}/s at 1080p on {' and '.join(low1080)}. "
            if plan_wins else
            f"The lowest pay-as-you-go Kling 4.0 price we found on {checked_label(b720.get('checked') or CHECKED)} is about {rate_money(b720['r720'])}/s at 720p "
            f"on {' and '.join(low720)}, and about {rate_money(b1080['r1080'])}/s at 1080p on {' and '.join(low1080)}. "
            f"A Higgsfield credit plan goes lower if you use every credit: {rate_money(bp['r720'])}/s at 720p on {bp['plan']}"
            + (" (a sale price)" if bp["sale"] else "")
            + f", but that plan is {bp['bill']} and unused credits do not roll over. "
        )
        + f"That pay-as-you-go rate is about {save:.0%} under Kling's own API ({rate_money(off['r720'])}/s and {rate_money(off['r1080'])}/s). "
        + f"If 720p is enough, Kling 4.0 Flash starts at {rate_money(fl['r720'])}/s on {fl['platform']}. "
        "Every rate here is for output with no input video. Affiliate links never change this price order."
    )

    a1 = (
        (f"The cheapest 720p rate is {rate_money(bp['r720'])}/s on Higgsfield {bp['plan']} if every credit is used "
         f"({bp['bill']}). That rate needs the subscription. " if plan_wins else "")
        + f"Pay as you go: {rate_money(b720['r720'])}/s at 720p on {' and '.join(low720)} "
        f"({cost_money(b720['r720'] * 30)} for a 30-second clip). " + _next_720(b720)
        + f"{', '.join(list_sellers)} charge Kling's list price of {rate_money(off['r720'])}/s at 720p. "
        f"With a subscription: Higgsfield plans work out to "
        + "; ".join(f"{rate_money(r['r720'])}/s on {r['plan']}" for r in hf)
        + " at 720p, if every credit is used. Those rates need the plan: "
        + "; ".join(f"{r['plan']} is {r['bill']}" for r in hf) + ", and unused credits do not roll over. "
        f"Kling 4.0 Flash, 720p only: from {rate_money(fl['r720'])}/s on {fl['platform']}."
    )

    a_input = (
        "Kling 4.0 bills more seconds than it makes when you add an input video (a reference video or a video character element). "
        "Kling's API lists a lower per-second rate for those jobs, "
        + ", ".join(f"{rate_money(v)}/s at {res}" for res, v in INPUT_RATES)
        + ", but the billed duration is the output duration times 2 when the input is no longer than the output, "
        "or the input duration plus the output duration when the input is longer. "
        f"So a 10-second 720p clip with a 5-second reference video bills 20 seconds: {cost_money(0.094 * 20)}, "
        f"against {cost_money(off['r720'] * 10)} with no input video. Kling 4.0 Flash with an input video is {rate_money(FLASH_INPUT)}/s "
        "under the same rule. Krea and Kie.ai use the same rule at their own rates. "
        "That is why the VidFare catalog does not list a single Kling 4.0 rate."
    )

    a_hdr = (
        "HDR is an extra charge on top of the base rate, on the output duration. Kling's API adds "
        + " and ".join(f"{rate_money(v)}/s at {res}" for res, v in HDR)
        + ". HDR is not offered at 720p."
    )

    sale_text = ""
    on_sale = [r for r in hf if r["sale"]]
    if on_sale:
        end = timefmt.et_pt(on_sale[0]["sale"]["ends_at"])
        sale_text = (
            f" The annual prices are a sale that ends about {end}; at the regular annual prices the 720p rates are "
            + "; ".join(f"{r['plan']} {rate_money(r['regular'] / r['credits'] * HF_CREDITS['r720'])}/s" for r in on_sale if r["regular"])
            + "."
        )
    hf_api = next(r for r in ROWS if r["platform"] == "Higgsfield API")
    a_hf = (
        f"Higgsfield's pricing page lists Kling 4.0 at 12.5 credits per 5 seconds at 720p, 18.75 at 1080p, and 7.5 for Kling 4.0 Flash "
        f"({HF_CREDITS['r720']:g}, {HF_CREDITS['r1080']:g} and {HF_CREDITS['flash']:g} credits per second). On its plans that is "
        + "; ".join(f"{rate_money(r['r720'])}/s on {r['plan']}" for r in hf)
        + " at 720p." + sale_text +
        f" The free plan does not include Kling 4.0. The Higgsfield API is {rate_money(hf_api['r720'])}/s at 720p, "
        f"{rate_money(hf_api['r1080'])}/s at 1080p and {rate_money(hf_api['r4k'])}/s at 4K, and {rate_money(0.094)}/s for Flash. "
        "Where Higgsfield fits: a plan beats every API per second only if you spend its credits, and the credits also cover its other models."
    )

    faqs = [
        (QUESTION, a1),
        ("What does Kling 4.0 cost on Higgsfield?", a_hf),
        ("How does input video change the price?", a_input),
        ("What does HDR cost?", a_hdr),
        ("How do we calculate this?", (
            "Pay-as-you-go rates are the dollars per second each seller's own page states for Kling 4.0 output with no input video. "
            "A credit-plan figure is plan price ÷ credits × credits per second, and it assumes every credit you pay for is used. "
            "A 30-second clip cost is the rate times 30. "
            f"Kling 4.0 is not in the VidFare price catalog, so these figures were read from each seller's page. Earlier sellers were read on {checked_label()}; loopling was read on Dec 28, 2026; GenMagic was read on Dec 29, 2026. "
            "Higgsfield plan prices come from the catalog's plan data. The full method is on the about page."
        )),
    ]

    hidden = [
        ("Prepaid packs on Kling's own API",
         f"Kling's developer API sells Kling 4.0 time in prepaid resource packs, not per call ({src(KLING_API, 'Kling API pricing')}). "
         "The resellers above bill as you go from a balance."),
        ("Sales end",
         (f"WaveSpeed's 10% off is shown on its page with no end date ({src(WAVE, 'WaveSpeed')}). " if typed_sales.active("wavespeed-kling4-10")
          else f"WaveSpeed's 10% off has ended; it is back to list price ({src(WAVE, 'WaveSpeed')}). ")
         + "Runway's API had 20% off "
         f"Kling 4.0 through Nov 30, 2026; it is back to list price ({src(RUNWAY, 'Runway API pricing')})."),
        ("Credit plans",
         f"Plan rates assume every credit is used on Kling 4.0. Higgsfield plan credits do not roll over ({src(HF_PLANS, 'Higgsfield pricing')})."),
        ("Clip length",
         "Full Kling 4.0 makes clips from 3 to 30 seconds. Kling 4.0 Flash is 720p only, up to 20 seconds."),
    ]
    hidden_html = "".join(f"<h3>{e(t)}</h3><p>{b}</p>" for t, b in hidden)

    not_ranked = [
        f"Atlas Cloud: the page shows both $0.11/s and $0.091/s for Kling 4.0, with no resolution ({src(ATLAS, 'Atlas Cloud')}).",
        f"Kling's web app and plans: Kling has not published a credit cost per second for Kling 4.0 that we could read ({src(KLING_PLANS, 'Kling plans')}).",
    ]

    ws_on = typed_sales.active("wavespeed-kling4-10")
    ws_suits = " WaveSpeed while its sale lasts;" if ws_on else ""
    ws_unknown = "when WaveSpeed's sale ends; " if ws_on else ""
    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › {e(LABEL)}</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{e(lead)}</p>
<p class="small">Kling 4.0 seller pages checked {e(CHECKED_AT)}. loopling checked Dec 28, 2026, 10:15 PM ET (7:15 PM PT). GenMagic checked Dec 29, 2026, 8:17 PM ET (5:17 PM PT).</p>
{g["checked_line"]()}
<p>Related: <a href="{root("/guides/kling-4-0-vs-kling-3-0/")}">Kling 4.0 vs Kling 3.0</a> · <a href="{root("/guides/cheapest-kling-3-0/")}">Kling 3.0 cost per second</a> · <a href="{root("/guides/kling-ai-pricing/")}">Kling AI pricing and credits</a> · <a href="{root("/guides/higgsfield-vs-kling/")}">Higgsfield vs Kling</a> · <a href="{root("/deals/")}">all live deals</a>.</p>

<h2>{e(QUESTION)}</h2>
<p>{e(a1)}</p>

<h2>Every Kling 4.0 price, cheapest first</h2>
<p>Dollars per second of output with no input video, lowest 720p rate first, with the cost of a full 30-second clip. Plan rates assume every paid credit is used.</p>
{table}
<p>Who each option suits: {' and '.join(low720)} for the lowest rate with no subscription;{ws_suits} Kling's own API if you want to buy direct and can prepay; a Higgsfield plan if you will spend its credits and its per-second rate is lower.</p>

<h2>Kling 4.0 Flash: the cheaper 720p version</h2>
<p>Kling 4.0 Flash is a faster, lower-cost version that only makes 720p, up to 20 seconds.</p>
{ftable}

<h2>{e(faqs[1][0])}</h2>
<p>{e(a_hf)}</p>

<h2>{e(faqs[2][0])}</h2>
<p>{e(a_input)}</p>

<h2>{e(faqs[3][0])}</h2>
<p>{e(a_hdr)}</p>

<h2>Hidden costs</h2>
{hidden_html}

<h2>What is confirmed, and what is not</h2>
<p><b>Confirmed {e(CHECKED_AT)} on each seller's own page:</b> the rates in both tables, with the page's wording under each row's source link. loopling Kling 4.0 was read Dec 28, 2026, 10:15 PM ET (7:15 PM PT): $0.0905/s at 720p and $0.1355/s at 1080p. GenMagic was read Dec 29, 2026, 8:17 PM ET (5:17 PM PT): $0.225/s at 720p and $0.345/s at 1080p, audio always included. The list does not offer Kling 4.0 at 4K.</p>
<p><b>Checked, but not ranked:</b></p>
<ul class="small">{"".join(f"<li>{x}</li>" for x in not_ranked)}</ul>
<p><b>Unknown:</b> {ws_unknown}Kling's own app credit cost for Kling 4.0. Invented figures are not shown for those gaps.</p>
{g["how_block"](faqs[4][1])}
"""

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
